# Rate limiting at every layer, part 2: Each layer, and the lab setup

<!-- BEGIN GENERATED PAGE CONTENTS: rewritten from the page's own headings by scripts/gen_wiki_nav.py; edit the headings, not this block -->
**On this page:**

- [Think at each level](#think-at-each-level)
- [When one address is not one attacker](#when-one-address-is-not-one-attacker)
- [Fail open or fail closed](#fail-open-or-fail-closed)
- [The honest cost to real people](#the-honest-cost-to-real-people)
- [Observability: a limit nobody can see is an outage nobody can explain](#observability-a-limit-nobody-can-see-is-an-outage-nobody-can-explain)
- [Layers must not hide each other](#layers-must-not-hide-each-other)
- [Only your own lab](#only-your-own-lab)
- [Free path: a lab on your own computer](#free-path-a-lab-on-your-own-computer)
<!-- END GENERATED PAGE CONTENTS -->

Part 2 of 4 of [Rate limiting at every layer: deciding what to count, and where](Rate-Limiting-at-Every-Layer.md): what to do at each level, the cost and the observability, then the free lab setup.

Previous: [Words, algorithms and what to count by](Rate-Limiting-at-Every-Layer-Part-1-Words-Algorithms-and-What-to-Count-By.md) / Next: [Lab exercises 3 to 7](Rate-Limiting-at-Every-Layer-Part-3-Lab-Exercises-3-to-7.md)

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: the algorithm demos, the Nginx container lab, the namespace firewall lab and the per-key quota demo were run on Linux; the PowerShell, Docker, macOS and Windows versions, the Cloudflare rule and the DNS, HAProxy and fail2ban snippets were not run.** On **2026-10-22** the author ran every Bash and Python command in the free path on a Debian-based Linux machine with Python 3.13, curl 8.21.0, Podman 5.4.2 (rootless), the `nginx:1.30.6-alpine` image and nftables 1.1.3, and pasted trimmed output from those runs. **Not run:** every PowerShell script (there was no PowerShell on the machine; they are written from Microsoft's documentation and marked **est.**), anything on Docker, Docker Desktop, macOS or Windows, the optional own-account path, and the configuration snippets for HAProxy, BIND, Unbound and fail2ban (they are read from each project's manual and are examples of shape, not tested setups). Vendor and standards claims were read on **2026-10-22**; the [claims register](Rate-Limiting-at-Every-Layer-Part-4-Quota-Threat-Model-and-Claims.md#claims-register) says what was read and what was run. Anything not in that register is general knowledge and marked **est.** where it matters. Rate limiting is a place where products change plan limits and defaults often, so treat every number taken from a vendor page as a snapshot.

> **Prerequisites.** A terminal and `curl` ([The terminal and your first script](Terminal-and-Your-First-Script.md)); Python 3 for the demos. For the Nginx lab, Podman or Docker on a machine you own. For the namespace lab, Linux. You do not need an account, a domain or any money. About 2 hours for the reading and the free exercises (est.).

## Think at each level

A request passes through a chain of layers on its way to the data. Each layer can limit, and each sees something the others cannot. A limit is only as good as the information at the layer that makes it. The table is the whole idea of this page; the sections after it fill it in. Read it from the outside (where the attacker is) inward (where the data is).

| Layer | What it can see | What it cannot see | Good to limit | How it fails |
|---|---|---|---|---|
| **Upstream network (your ISP or transit provider)** | Bytes and packets on your link | Requests, accounts, anything inside encrypted traffic | Volume that would fill your link; the provider's own tools decide the rest | The link is full before any of your rules see the traffic. You cannot fix this from inside; it is a contract and a call to the provider (est.). |
| **DNS** (authoritative and recursive servers) | The source address of the query (often a **resolver**, not the person) and the name and type asked for | Who the person is; the web request that follows | Identical responses per second per client (response rate limiting) on authoritative servers; queries per address on resolvers | Spoofed source addresses make you limit the victim; a limit per resolver address blocks everyone using that resolver; open resolvers are abused for amplification. |
| **CDN or WAF edge** | The full HTTP request: path, method, headers, cookies, address, network, country, sometimes body and response code | The application's idea of "who" (until it logs in); traffic that skips the edge | Per-address and per-path rates, login and search paths, bots by reputation, challenges | Counters are not exact or global (Cloudflare counts per data center); the origin is reachable around the edge; per-address keys hit NAT. |
| **Load balancer** | Connections and requests across all the servers; backend health | Application users | Concurrent connections, queue length, connection rate per client, per-backend concurrency | Overload makes health checks fail, servers are removed, the rest get more load and fail too (est.: a general pattern, not read from one source). |
| **Reverse proxy** (Nginx, HAProxy) | The request headers, the connection address, the upstream's response status | Which user the application thinks it is | Request rate and concurrent connections per key, per route; body size; timeouts | Wrong key (header spoofed); counts per instance, not per fleet; a rewrite step that answers before the limiter runs. |
| **Application or framework** | The authenticated user, tenant, plan, what the endpoint costs | Anything that never reached it (dropped earlier) | Per-user and per-tenant rates, expensive operations, business rules | Each server instance counts alone unless the state is shared; the shared store is down; the check and the update are not atomic (est.); everything is limited at the same rate whatever it costs. |
| **Login, reset and OTP endpoints** | The username, whether the guess was right, the address | The person behind the address | Failures **per account**, per address and across the whole service | Account lockout becomes a way to attack the victim; a limit that is too tight locks out the owner; a limit that is too loose lets a six-digit code be guessed. |
| **API per-token quotas** | The token, the plan, the endpoint, sometimes the cost | Whether two tokens belong to one attacker | A token bucket per token, a quota per plan, a cost-based budget | One tenant's hard limit starves a shared service; a leaked token spends the owner's quota; clients that retry at once on a `429` make it worse. |
| **Database and connection pools** | Connection counts, queue depth, query time | Where the load came from | Pool size, queue length, statement timeouts, connections per role | The pool is exhausted, application threads wait, everything times out together. |
| **Host firewall and kernel** | Packets, new connections, source addresses, the connection table | HTTP content, accounts, paths | New connections per source, the SYN backlog, the size of the connection tracking table | The table fills and drops everyone's new connections; spoofed sources get the wrong host blocked; a per-address limit hits NAT. |

Now each layer in a little more detail. The point is not to memorize it. The point is to notice the pattern: **limit as early as the information allows, and again later where the information is better.**

### The upstream network

Everything you build runs on a link of finite size. A flood that is bigger than the link cannot be stopped by any rule on your side of it, because the packets have already used up the capacity by the time they reach your firewall. This is why the answer to a large flood is usually bought or arranged in advance: a CDN or scrubbing provider that absorbs traffic on its own very large network, or a request to your provider to filter upstream. I did not read a source for the provider-side mechanisms and I will not describe them as fact (est.). The lesson for a learner is the boundary: **a rate limit in your own firewall is not a defense against a flood bigger than your connection.** It is a defense against a flood that fits.

### DNS

DNS answers over UDP, which has no handshake. A server that answers anyone who asks can be used to hit a **third party**: an attacker sends queries with the victim's address forged as the source, and the server sends its (usually much larger) answers to the victim. That is a **reflection and amplification** attack, and the server is the weapon, not the target. Rate limiting is the standard fix on the server side.

- **BIND**'s `rate-limit` block "controls excessive UDP responses, to prevent BIND 9 from being used to amplify reflection denial-of-service (DoS) attacks". It uses "a 'credit' or 'token bucket' scheme": each combination of identical response and client has an account that earns credits each second, and a response costs one; when the account is negative, responses are dropped or truncated. The manual says the mechanism is "intended for authoritative DNS servers" and that on recursive servers it "can slow applications such as SMTP servers (mail receivers) and HTTP clients (web browsers) that repeatedly request the same domains", adding that "when possible, closing 'open' recursive servers is better" ([BIND 9 reference](https://bind9.readthedocs.io/en/latest/reference.html), read 2026-10-22). The truncation trick is clever: a short answer with the TC bit set tells a real client to retry over TCP, which cannot be spoofed, while a victim of forged queries just gets a small packet.
- **Unbound** has two. `ratelimit` limits queries it sends upstream for recursion per zone ("This stops recursive floods, eg. random query names, but not spoofed reflection floods"); `ip-ratelimit` limits queries accepted per client address, before the cache, and its manual says it "may be useful for mitigating amplification attacks" and that clients with a valid DNS cookie bypass it. Both are marked experimental in the manual page I read ([Unbound manual](https://unbound.docs.nlnetlabs.nl/en/latest/manpages/unbound.conf.html), read 2026-10-22).

A shape (not run, **est.**; check the manual for your version before using any of it):

```text
# BIND, in named.conf (authoritative server)
options {
    rate-limit {
        responses-per-second 10;
        window 5;
    };
};

# Unbound, in unbound.conf (resolver for your own network only)
server:
    ip-ratelimit: 200
```

What DNS cannot see is the person. The client address is usually the person's **resolver**, shared by everyone who uses it, so a per-address limit on a busy resolver's address punishes all of them. And a DNS limit never helps with the web request that comes after the lookup. If you host DNS through a provider ([DNS, Cloudflare and hosting your own website](DNS-Cloudflare-and-Hosting-Your-Own-Website.md)), this layer is the provider's job, and the useful question is whether they say how they handle it.

### The CDN or WAF edge

A CDN (content delivery network) answers from servers near the visitor, and a WAF (web application firewall) inspects requests for attack patterns; both are described in [How a web request works](How-a-Web-Request-Works.md#caching-cdns-proxies-and-load-balancers-a-sentence-each). The edge is the first layer that sees the whole HTTP request, and it sits where it can absorb volume before it reaches you. It is the best first place for per-address and per-path limits on a login page or a search.

Facts from Cloudflare's rate limiting rules documentation (read 2026-10-22; plan details change, so check the page): a rule has **characteristics** (what to count by), a **period**, a **request count**, and a **mitigation timeout** (how long to keep blocking once the rate is reached). The Free plan offered one rule counting by IP with a ten-second period; richer keys (header, cookie, ASN, country, path, JSON field, TLS fingerprint) and longer periods were on higher plans, and some need extra products. The default response status for a block is `429`. The most important sentences are about what it does **not** promise: rate limiting rules "are not designed to allow a precise number of requests to reach your origin server", because there can be "a delay of up to a few seconds between detecting a request and updating rate counters"; and "counters are not shared across data centers, with the exception of data centers associated with the same geographical location", because every rule includes the data center ID as a characteristic ([Cloudflare](https://developers.cloudflare.com/waf/rate-limiting-rules/) and [how the rate is determined](https://developers.cloudflare.com/waf/rate-limiting-rules/request-rate/), read 2026-10-22). In plain words: a limit of 100 a minute at the edge is "about 100 a minute per place the traffic enters", and an attacker spread across regions gets more.

Its best-practice guidance includes a step I want every beginner to copy: **start with the Log action** and look at what would have been blocked, then change to block or challenge ([Cloudflare: find an appropriate rate limit](https://developers.cloudflare.com/waf/rate-limiting-rules/find-rate-limit/), read 2026-10-22). Nginx has the same idea as `limit_req_dry_run`, and the lab uses it.

The edge cannot see the application's idea of a user, with one useful exception: on plans that support a custom counting expression, Cloudflare lets you **count only requests whose response was a failure** (a counting expression that includes the response code), so a login rule can count only `401` and `403` answers from your origin. That folds application knowledge into an edge rule. And the edge is useless if the origin can be reached without it, which is the side-door point from earlier.

### The load balancer

A load balancer spreads requests over several servers and stops sending to one that failed. What it can limit is **concurrency**, not only rate: how many connections or requests are in flight at once per client, per backend, and how long a queue may grow. This matters because slow requests, not fast ones, hold resources: a thousand clients each sending one byte a second can hold a thousand connections open for a long time without exceeding any request rate. A concurrency limit (`limit_conn` in Nginx, connection counts in HAProxy) catches that; a rate limit does not. The failure mode to know is the cascade: overload makes health checks fail, the balancer removes the struggling servers, the survivors take more load and fail in turn. Limits that shed load early, with a clear `429` or `503`, keep a smaller working system standing instead of a bigger dead one (est.: a general pattern; I did not read a source for it).

### The reverse proxy: Nginx and HAProxy

A reverse proxy (see the Glossary) is the layer most beginners will configure themselves, and the lab below uses one.

**Nginx** (`limit_req`, `limit_conn`):

- `limit_req_zone` defines the key and the rate and a shared-memory zone that stores the state. One megabyte "can keep about 16 thousand 64-byte states or about 8 thousand 128-byte states", and when the zone is full "the least recently used state is removed"; if a new state still cannot be created, the request is refused. **Requests with an empty key are not accounted at all**, so a key built from a header that the client can leave out is a limit that can be skipped.
- `burst` sets how many excess requests are held, `nodelay` lets them through at once instead of pacing them, and `delay` sets where pacing starts. `limit_req_status` sets the refusal code (the default is `503`; this lab sets `429`). `limit_req_dry_run` counts without refusing. The variable `$limit_req_status` records `PASSED`, `DELAYED`, `REJECTED` and the dry-run versions, which is what you want in your access log.
- `limit_conn` limits concurrent connections per key, and a connection is counted only while a request is being processed and "the whole request header has already been read". In HTTP/2 and HTTP/3 each concurrent request counts as one.
- Both modules work in the "preaccess" phase of request handling, which comes **after** the rewrite phase ([Nginx development guide](https://nginx.org/en/docs/dev/development_guide.html), read 2026-10-22). I found the consequence while building the lab: a location that answers with `return 200 ...` ends the request in the rewrite phase, before `limit_req` runs, so the limit silently never applied (every request got `200`). If a limit seems to do nothing, check what answers first.
- Each Nginx instance keeps its own zone. Two proxies each enforce the limit separately, so the fleet allows twice the number. The `sync` parameter that shares a zone across instances is listed in the manual as part of the commercial subscription.

**HAProxy** keeps counters in **stick tables**: a table keyed by (for example) the source address that stores data such as `http_req_rate(<period>)`, "the average HTTP request rate over that period"; a rule tracks the request into the table and another denies when the stored rate is too high. Tables can be replicated between HAProxy instances with `peers` ([HAProxy 3.0 configuration manual](https://docs.haproxy.org/3.0/configuration.html), read 2026-10-22). A shape (not run, **est.**):

```text
frontend web
    bind :80
    stick-table type ipv6 size 100k expire 10m store http_req_rate(10s)
    http-request track-sc0 src
    http-request deny deny_status 429 if { sc_http_req_rate(0) gt 20 }
```

The manual says a plain `deny` returns 403 by default and that `deny_status` changes it. It also notes that on an IPv6 table, IPv4 addresses are mapped into IPv6 form. The manual says of `http_req_rate` that "it does not matter whether they are valid requests or not", which means the counter sees bad requests too.

### The application and the framework

Only the application knows who is logged in, which plan they pay for, and what a request costs. So per-user, per-tenant and per-operation limits belong here: "10 exports an hour", "50 searches a minute", "at most 3 concurrent uploads". Frameworks and libraries have rate limiting add-ons; I name none and recommend none, because that choice depends on your stack.

The hard problem in the application is **shared state**. If four copies of the application run behind a balancer and each counts alone, the user gets four times the limit. Counting in a shared store (a cache like Redis) fixes that, and creates two new problems: the store is a dependency (what happens when it is down? see fail open and fail closed below), and an update done as "read the count, add one, write it back" can lose counts when two requests overlap (est.: the usual remedy is an atomic increment in the store). One more design question: should a cheap request and an expensive one cost the same? A limiter that charges by cost (a search that scans a table costs ten times a lookup) is fairer to users and harder to build. Cloudflare's Enterprise plan with Advanced Rate Limiting lists a "complexity score" counting model for the same reason (read 2026-10-22).

### Login, password reset and one-time codes

These are the endpoints where the limit is about guessing, not volume, so the key is the **account**, and the numbers are small.

- OWASP's guide describes **login throttling** and **account lockout**: lock after a threshold of failures in an observation window for a duration; or use an exponential delay that starts tiny and doubles. It warns that lockout can itself be used to cause a denial of service by locking out other users' accounts, and suggests letting the forgotten-password flow still work for a locked account. It treats a CAPTCHA as "a defense-in-depth control to make brute-force attacks more time-consuming and expensive, rather than as a preventative", best shown after a few failures ([OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html), read 2026-10-22).
- NIST's digital identity guideline (SP 800-63B-4, section 3.2.2) says a verifier SHALL limit consecutive failed attempts on an account to **no more than 100**, calls that an upper bound that organizations may lower, and lists ways to reduce the chance an attacker locks the real user out: a bot-detection challenge, a wait that grows toward the limit (it gives "30 seconds up to an hour" as an example) and risk-based checks. It explains the 100 by weighing "100 attempts against a six-digit decimal OTP" ([NIST](https://pages.nist.gov/800-63-4/sp800-63b.html), read 2026-10-22). Do the arithmetic yourself: a six-digit code has 1,000,000 values, so 100 guesses succeed 1 time in 10,000, or 0.01 percent. Without a limit, a computer tries a million codes in minutes (est.).
- OWASP's API guidance names the same operations: limit "how many times or how often a single API client/user can execute a single operation (e.g. validate an OTP, or request password recovery without visiting the one-time URL)" ([OWASP API4:2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/)).

Put per-account, per-address and a global ceiling together. Per-account stops a distributed guess at one person; per-address stops one machine trying many people; the global ceiling notices a spray that stays under both.

### API per-token quotas

An API (see [APIs and tokens](APIs-and-Tokens-From-Zero.md)) has a built-in key: the token. A token bucket per token gives each customer a fair, separate allowance. Two numbers matter: the **refill rate** (steady) and the **capacity** (burst). AWS's description is useful because it admits the limits are soft: "throttles and quotas are applied on a best-effort basis and should be thought of as targets rather than guaranteed request ceilings" (AWS, read 2026-10-22). Exercise 8 builds a per-key limiter with a rate limit and a separate quota.

How should the server tell the client? Use `429` and a `Retry-After`. RFC 9110 defines `Retry-After` as either a number of seconds or an HTTP date ([RFC 9110, section 10.2.3](https://www.rfc-editor.org/rfc/rfc9110.txt), read 2026-10-22). Many services also send headers saying how much is left. There is a work in progress to standardize them: an Internet-Draft, `draft-ietf-httpapi-ratelimit-headers`, which at revision 11 defines `RateLimit-Policy` and `RateLimit` header fields and is marked to expire on 24 November 2026. **It is a draft, not a standard**, and the headers you meet in the wild (`X-RateLimit-Remaining` and others) are vendor choices ([IETF datatracker](https://datatracker.ietf.org/doc/draft-ietf-httpapi-ratelimit-headers/), read 2026-10-22).

The client's side is half of the system. A well-behaved client reads `Retry-After`, waits at least that long, adds a little random **jitter** (so a thousand clients that were all told "wait one second" do not return in the same instant), and does not retry forever. A badly behaved client retries instantly, which turns a limit into a **retry storm** that makes the overload worse. Exercise 3 writes the polite one.

### Database and connection pools

The deepest layer is often the weakest. PostgreSQL's `max_connections` has a default that "is typically 100 connections" (PostgreSQL 18 documentation, read 2026-10-22), and each connection uses memory. An application that opens a connection per request falls over at a hundred simultaneous requests whatever rate limit sits in front. The usual answer is a **connection pool**: a fixed number of connections shared by many requests, with the rest waiting in a queue. PgBouncer is a well-known pooler for PostgreSQL; its `max_client_conn` caps client connections, and its manual warns that raising it may mean raising the operating system's file descriptor limits ([PgBouncer configuration](https://www.pgbouncer.org/config.html), read 2026-10-22).

This is a rate limit by another name: pool size is a concurrency limit and the queue length is a burst. The failure mode is a stall: when every connection is busy with slow queries, every request waits, the application's own threads pile up, timeouts expire and the whole service looks dead although no one sent a large number of requests. The defenses are timeouts (on the queue and on the statement), a bounded queue that fails fast, and limits above that stop the pile before it starts. Every layer above should be stricter than this one, so the weakest component is never the first to learn about a surge.

### The host firewall and the kernel

The operating system sees packets and connections, not requests. Three things are worth knowing.

1. **Per-source limits on new connections** are what `nftables` and `iptables` offer. In nftables, a **meter** or dynamic set keeps state per key; the nftables wiki shows `update @set { ip saddr limit rate 3/minute }`, notes that "Meters replace iptables hashlimit in nft", and that `ct count` (since kernel 4.18) limits the number of connections per key ([nftables wiki: Meters](https://wiki.nftables.org/wiki-nftables/index.php/Meters), last edited 2023-08-15, read 2026-10-22). In iptables, `limit` is "a token bucket filter" for the rule as a whole, and `hashlimit` does the same per group of connections (per source, per destination, per port) ([iptables-extensions](https://ipset.netfilter.org/iptables-extensions.man.html)). Exercise 7 runs both in a private namespace.
2. **SYN cookies.** A TCP connection starts with a three-step handshake (SYN, SYN-ACK, ACK; see the Glossary). A **SYN flood** sends many SYNs and never finishes; the server keeps half-open connections in a queue until it fills and real clients are refused. A **SYN cookie** avoids keeping that state: the server encodes what it needs in the sequence number of its reply and allocates nothing until a valid ACK comes back, which a spoofed sender cannot produce ([RFC 4987](https://www.rfc-editor.org/rfc/rfc4987.txt), read 2026-10-22). The kernel's documentation says cookies are sent "when the syn backlog queue of a socket overflows", that the default is 1, and that syncookies is "fallback facility. It MUST NOT be used to help highly loaded servers to stand against legal connection rate"; it also warns that cookies "seriously violate TCP protocol" and can degrade some services. `tcp_max_syn_backlog` is "a per-listener limit" ([kernel networking sysctl documentation](https://docs.kernel.org/networking/ip-sysctl.html), read 2026-10-22). Exercise 7 shows the counters move.
3. **The connection tracking table.** A stateful firewall remembers every connection. The table has a maximum (`nf_conntrack_max`); when it is full, new connections are dropped for everyone. The kernel documentation notes that each entry is added twice, once per direction. A flood of spoofed connections, or simply a service that holds many, can fill it (est.: the exact failure message and defaults depend on the distribution). A per-source connection limit upstream of the table keeps one source from using it all.

What the kernel cannot see is anything inside the connection. It cannot count login failures or paths. Its keys are addresses, so NAT and IPv6 hurt here exactly as they do at the edge. A **fail2ban**-style tool bridges the gap: it "scans log files like /var/log/auth.log and bans IP addresses conducting too many failed login attempts" by "updating system firewall rules to reject new connections from those IP addresses, for a configurable amount of time", and the project says plainly that it "cannot eliminate the risk presented by weak authentication" ([fail2ban README](https://github.com/fail2ban/fail2ban/blob/master/README.md), read 2026-10-22). That makes it a **slow, log-driven** limiter: the damage happens first, then the ban. It belongs on the file-integrity and alerting lesson as much as this one ([File integrity and alerting](File-Integrity-and-Alerting-Tripwire-AIDE-Wazuh.md)).

## When one address is not one attacker

A limit per address assumes an attacker has few addresses. A botnet of ten thousand machines, a pool of residential proxies or an IPv6 block breaks that. Each address sends a handful of requests, none of which exceeds any limit, and the total is an attack. What helps instead of a smaller per-address number (which only hurts real users sooner):

- **Count something that does not rotate.** The account being attacked (credential stuffing), the path being hit, the target being scraped. Exercise 2 showed this.
- **A global ceiling** on an expensive endpoint, so the whole service refuses the surplus no matter who sends it. It is blunt: real users get refused during the attack. It protects the backend at the cost of availability.
- **A challenge** instead of a block: a proof of work, a browser check, a CAPTCHA, an extra factor. It costs real users a little and costs a bot farm money. OWASP and NIST both present challenges as a cost-raiser, not a wall (see above).
- **Reputation and context.** Known-bad networks, hosting providers, fingerprints of a client library (Cloudflare can count by a TLS fingerprint on its top plans), a login from an address that has just failed at a hundred other sites. Detection rather than counting; see [IDS and IPS](IDS-and-IPS-Snort-and-Suricata.md) and [Logs, SIEM and detection basics](Logs-SIEM-and-Detection-Basics.md).
- **Cost caps.** If the real danger is a bill, a hard spending limit or an alert at the provider stops the damage even when no rate limit caught the cause.

## Fail open or fail closed

Your limiter has a state store (memory, a cache, a database) and rules (a config). Either can break. The choice of what happens next is a decision, not a default, and it should be made on purpose for each layer.

- **Fail open**: if the limiter cannot decide, let the request through. Real users are served; the protection is gone. Pick this when availability is the product (a public web page) and a backend can survive a surge for a while.
- **Fail closed**: if the limiter cannot decide, refuse. The protection holds; the limiter's outage is now your outage. Pick this when the thing being protected must not be exposed uncounted (a login, an OTP check, a payment) even at the price of turning away real users.
- It does not have to be all or nothing. A limiter that cannot reach its shared store can fall back to a **local, stricter** count on each instance.
- Nginx gives one concrete example: when its zone is full and cannot create a state, "the request is terminated with an error" (the manual's words), which is fail closed for that key under memory pressure. Another: an empty key is "not accounted", which is fail open for requests without the header.

Write the choice down, and **test** it: stop the store in a lab and see what users get. A choice nobody has tried is a guess.

## The honest cost to real people

A rate limit tight enough to stop an attacker will usually refuse some real people too. The ones who pay are rarely the ones you imagine.

- **Shared addresses.** An office, a school, a hotel, a coffee shop and a mobile carrier put many people behind one address. A limit that stops a script in a minute can stop a whole branch office in the same minute.
- **People with accessibility needs and slow connections**, who retry or reload because pages are slow, look like a client that hammers.
- **Mobile apps** retrying on a flaky network. **Browsers** that open many parallel requests for one page. A single page load can legitimately make dozens of requests.
- **Support staff** reviewing one customer's account quickly; **monitoring tools and health checks** that you forgot to exempt; **search engines** that you may want to allow at a gentler rate. Cloudflare warns that limiting verified bots might affect search ranking (read 2026-10-22).
- **A locked-out account** is a denial of service on one person, and for a person who needs the account (a bank, a medical portal) it is serious.

Mitigations, each with its own cost: generous limits with short windows (so a mistake lasts seconds); a **challenge before a block**; exemptions for known-good health checks and partners, kept short and reviewed; a clear error that says how long to wait (`Retry-After`) and how to reach a human; and a way for support to see and lift a block. Measure false positives: if you do not count how often real users were refused, you do not know the cost of your limit.

## Observability: a limit nobody can see is an outage nobody can explain

A limiter changes the answer a client receives. If you cannot see that it did, then every complaint is a mystery and every attack is invisible.

- **Log every refusal**, with the key, the rule that refused, the path, and the time. In Nginx, log `$limit_req_status` in the access log (the lab's config does, and Exercise 6 reads it) and set `limit_req_log_level` so refusals appear in the error log.
- **Alert on the rate of refusals**, not each one. A burst of `429`s on the login path at 03:00 is a signal; a steady trickle of them from one office is a tuning problem. This is the "rule or baseline" question of [Logs, SIEM and detection basics](Logs-SIEM-and-Detection-Basics.md#rules-baselines-and-the-two-ways-to-be-wrong): alert on a change from normal. Avoid [alert fatigue](Logs-SIEM-and-Detection-Basics.md#alert-fatigue) by alerting on top keys and sudden changes, not every block.
- **Dashboard the shape**: refusals per layer per minute, top keys, the share of traffic limited, the per-endpoint response codes, and how close the busiest legitimate clients come to the limit. If your heaviest honest customer is at 90 percent of the limit all day, it is a bad limit.
- **Dry-run new rules** (Nginx `limit_req_dry_run`, Cloudflare's Log action) and look before enforcing.
- **Record what changed**: a limit that changes without a ticket and a date is a future mystery ([Working in a company](Working-in-a-Company-Tickets-Change-On-Call-and-Documentation.md)).

## Layers must not hide each other

Layers fight if you let them.

- **A refusal early hides the signal later.** If the edge blocks the noisy address, the origin never sees it, and its logs say all is calm. Keep the edge's logs and the origin's logs, and read both. In the lab, the edge's log line for a refused request says `limit=-` (the edge did not refuse it) while the application's says `limit=REJECTED`: two layers, two different views of one request.
- **A limit later can be blind to the identity.** The application behind a proxy sees only the proxy's address unless the header is trusted correctly; a limit there counts the whole internet as one client.
- **Limits can contradict.** An edge that allows 100 a minute and an origin that allows 10 a minute means clients see mysterious `429`s from a layer the edge team does not own. Write down each layer's number, who owns it, and which is meant to bite first. The usual rule: the **outer** layers are looser and absorb volume; the **inner** layers are stricter about the things only they can see, and the innermost (the database pool) is the one you never want to reach.
- **Retries multiply.** If every layer retries a refused request three times, one request becomes twenty-seven. Retry only at one layer, with backoff and a cap.
- **Make `429` and `503` distinguishable.** `429` means "you are going too fast"; `503` means "I am unable"; clients and alerts should treat them differently.

## Only your own lab

Everything above is for systems you own or are explicitly authorized to test. The exercises on this page run on your own computer and send traffic only to `127.0.0.1` or to a private network namespace with nothing else in it. Do not run a rate limit test, a "burst", a spoofed-header test or a load loop against a service you do not own: a public API's terms usually forbid it, it can look like an attack, it can get your address banned, and in many places it is a crime. If you want to see a vendor's limits, read their documentation, which is what the [claims register](Rate-Limiting-at-Every-Layer-Part-4-Quota-Threat-Model-and-Claims.md#claims-register) records. The same applies to the public sites in the other exercises of this wiki: send each of them a handful of requests, not a loop.

## Free path: a lab on your own computer

All of this runs on one computer you own, uses no account and costs nothing. Exercises 1 and 2 (in [part 1](Rate-Limiting-at-Every-Layer-Part-1-Words-Algorithms-and-What-to-Count-By.md)) need only Python. The rest use a container with Nginx (Exercises 3 to 6), a Linux network namespace (Exercise 7) and Python again (Exercise 8). The reading and the exercises are free and always will be.

### Setup for the Nginx lab: files and a container

You need Podman or Docker. The container publishes ports on **127.0.0.1 only**, mounts two folders read-only, does not run privileged and does not get the container runtime's socket. It is a local test and not a production configuration. Pick the runtime once:

```bash
RT=podman        # or: RT=docker
mkdir -p rl-lab/data && cd rl-lab
echo ok > data/ok.txt
head -c 20480 /dev/zero > data/blob.bin     # 20 KB, served slowly on purpose
```

PowerShell (**est.**, not run; needs PowerShell 7 for the later scripts):

```powershell
$RT = 'podman'   # or 'docker'
New-Item -ItemType Directory -Force rl-lab/data | Out-Null; Set-Location rl-lab
Set-Content -Path data/ok.txt -Value 'ok'
[System.IO.File]::WriteAllBytes("$PWD/data/blob.bin", [byte[]]::new(20480))
```

Save this as `nginx.conf` in the `rl-lab` folder. Read the comments; every line has a purpose in one of the next four exercises.

```nginx
# rl-lab nginx.conf - a rate limiting lab for 127.0.0.1 only. Not a production configuration.
worker_processes 1;
pid /run/nginx.pid;   # inside the container, as the official image does
error_log /dev/stderr notice;
events { worker_connections 256; }

http {
  # A log line that shows what the limiter saw: the connection address, the header, the status.
  log_format rl '$time_iso8601 $remote_addr xff="$http_x_forwarded_for" $request_method $uri -> $status limit=$limit_req_status';
  access_log /dev/stdout rl;

  # --- Zones: 1 MB of state holds about 16,000 addresses (nginx docs) ---
  limit_req_zone  $binary_remote_addr zone=perip:1m   rate=2r/s;     # by connection address
  limit_conn_zone $binary_remote_addr zone=connip:1m;
  # NAIVE key: the leftmost value of X-Forwarded-For, which the client can write.
  map $http_x_forwarded_for $leftmost { ~^\s*(?<first>[^,\s]+) $first; default $remote_addr; }
  limit_req_zone  $leftmost zone=naive:1m rate=2r/s;

  limit_req_status  429;
  limit_conn_status 429;
  limit_req_log_level warn;

  server {
    listen 8080;
    # --- Burst, delay and nodelay (the same 2 requests per second on each path) ---
    location = /strict  { limit_req zone=perip;                 alias /data/ok.txt; }
    location = /burst   { limit_req zone=perip burst=4 nodelay; alias /data/ok.txt; }
    location = /smooth  { limit_req zone=perip burst=4;         alias /data/ok.txt; }
    # Dry run: count and log what WOULD be refused, but refuse nothing. How to try a limit safely.
    location = /dry     { limit_req zone=perip; limit_req_dry_run on; alias /data/ok.txt; }
    # Make a 429 say how long to wait (RFC 6585 says a 429 MAY carry Retry-After).
    error_page 429 = @limited;
    location @limited { add_header Retry-After 1 always; return 429 "slow down\n"; }

    # --- Connections, not requests. /slow sends 20 KB at 2 KB per second, about 10 s per request ---
    location = /slow { limit_conn connip 2; limit_rate 2k; alias /data/blob.bin; }
    location = /free { limit_rate 2k; alias /data/blob.bin; }

    # --- Behind a proxy. The "edge" appends to X-Forwarded-For (nginx default behavior). ---
    location /naive/ { proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for; proxy_pass http://127.0.0.1:9001/; }
    location /fixed/ { proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for; proxy_pass http://127.0.0.1:9002/; }
  }

  # The "application" that trusts the header's leftmost value. This is the bug.
  server {
    listen 127.0.0.1:9001;
    location / { limit_req zone=naive; root /data; rewrite ^ /ok.txt break; }
  }

  # The "application" that trusts the header only when the connection comes from the proxy (127.0.0.1).
  # With real_ip_recursive off, nginx takes the LAST address in the header: the one the proxy appended.
  server {
    listen 127.0.0.1:9002;
    set_real_ip_from 127.0.0.1;
    real_ip_header X-Forwarded-For;
    real_ip_recursive off;
    location / { limit_req zone=perip; root /data; rewrite ^ /ok.txt break; }
  }

  # Two more copies of the "fixed" application, reachable DIRECTLY (as if the origin were left open).
  # 8081 trusts the header only from the proxy's address. 8082 trusts everybody: the classic mistake.
  server {
    listen 8081;
    set_real_ip_from 127.0.0.1;
    real_ip_header X-Forwarded-For;
    location / { limit_req zone=perip; root /data; rewrite ^ /ok.txt break; }
  }
  server {
    listen 8082;
    set_real_ip_from 0.0.0.0/0;
    real_ip_header X-Forwarded-For;
    location / { limit_req zone=perip; root /data; rewrite ^ /ok.txt break; }
  }
}
```

Start it:

```bash
$RT run -d --name rllab \
  -p 127.0.0.1:8080:8080 -p 127.0.0.1:8081:8081 -p 127.0.0.1:8082:8082 \
  -v "$PWD/nginx.conf:/etc/nginx/nginx.conf:ro" -v "$PWD/data:/data:ro" \
  docker.io/library/nginx:1.30.6-alpine
sleep 2; curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8080/free
```

PowerShell (**est.**):

```powershell
& $RT run -d --name rllab -p 127.0.0.1:8080:8080 -p 127.0.0.1:8081:8081 -p 127.0.0.1:8082:8082 `
  -v "${PWD}/nginx.conf:/etc/nginx/nginx.conf:ro" -v "${PWD}/data:/data:ro" `
  docker.io/library/nginx:1.30.6-alpine
Start-Sleep 2; (Invoke-WebRequest http://127.0.0.1:8080/free -SkipHttpErrorCheck).StatusCode
```

The first run pulls the image (a few tens of megabytes, est.). The check should print `200`. On a machine with SELinux, add `,Z` after `ro` on each `-v`. If a port is busy, stop what holds it or change the number on both sides of the colon in the command and in the exercises.

> **Screenshot to take yourself:** your terminal after the setup check prints `200`.
> Capture: the `run` command and the `200`.
> Look for: all three `-p` options start with `127.0.0.1:`, meaning nothing outside your machine can reach the lab.
> Redact: your username and the path in the prompt if they identify you.

**Teardown (do this when you finish):** `$RT rm -f rllab`. PowerShell: `& $RT rm -f rllab`. Then delete the `rl-lab` folder. Check nothing is left with `$RT ps -a`.
