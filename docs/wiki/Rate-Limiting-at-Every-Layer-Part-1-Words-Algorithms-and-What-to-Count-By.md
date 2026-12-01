# Rate limiting at every layer, part 1: Words, algorithms and what to count by

Part 1 of 4 of [Rate limiting at every layer: deciding what to count, and where](Rate-Limiting-at-Every-Layer.md): the words, the algorithms with Exercise 1, and what to count by with Exercise 2.

Next: [Each layer, and the lab setup](Rate-Limiting-at-Every-Layer-Part-2-Each-Layer-and-the-Lab-Setup.md)

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: the algorithm demos, the Nginx container lab, the namespace firewall lab and the per-key quota demo were run on Linux; the PowerShell, Docker, macOS and Windows versions, the Cloudflare rule and the DNS, HAProxy and fail2ban snippets were not run.** On **2026-10-22** the author ran every Bash and Python command in the free path on a Debian-based Linux machine with Python 3.13, curl 8.21.0, Podman 5.4.2 (rootless), the `nginx:1.30.6-alpine` image and nftables 1.1.3, and pasted trimmed output from those runs. **Not run:** every PowerShell script (there was no PowerShell on the machine; they are written from Microsoft's documentation and marked **est.**), anything on Docker, Docker Desktop, macOS or Windows, the optional own-account path, and the configuration snippets for HAProxy, BIND, Unbound and fail2ban (they are read from each project's manual and are examples of shape, not tested setups). Vendor and standards claims were read on **2026-10-22**; the [claims register](Rate-Limiting-at-Every-Layer-Part-4-Quota-Threat-Model-and-Claims.md#claims-register) says what was read and what was run. Anything not in that register is general knowledge and marked **est.** where it matters. Rate limiting is a place where products change plan limits and defaults often, so treat every number taken from a vendor page as a snapshot.

> **Prerequisites.** A terminal and `curl` ([The terminal and your first script](Terminal-and-Your-First-Script.md)); Python 3 for the demos. For the Nginx lab, Podman or Docker on a machine you own. For the namespace lab, Linux. You do not need an account, a domain or any money. About 2 hours for the reading and the free exercises (est.).

## What you will be able to do

- Say why a service limits how fast it is used, and name the five reasons: abuse, password guessing, scraping, cost, and protecting a weak backend.
- Explain fixed window, sliding window, token bucket and leaky bucket in plain words, run all four, and say which one allows a doubled burst at a window boundary.
- Explain why the hardest question is not "how many" but **what to count by** (address, account, token, session, network, path), and how shared NAT, IPv6 prefixes, proxies and the `X-Forwarded-For` header break per-address limits.
- Say, for DNS, the CDN edge, the load balancer, the reverse proxy, the application, the login endpoint, the API, the database pool, the host kernel and the upstream network, what that layer can see, what it cannot, what it is good at limiting and how it fails.
- Read and send `429 Too Many Requests` and `Retry-After`, and write a client that backs off politely.
- Spoof `X-Forwarded-For` against a deliberately naive limiter on your own machine, and fix it by trusting the header only from the proxy.
- Put a rate limit in a private network namespace with nftables and iptables, and watch the kernel's SYN cookie counters.
- Say what a distributed attack does to per-address limits, why fail-open and fail-closed both cost something, and what to log so a limit is not a silent outage.
- Run Build, Break, Detect, Evade, Defend on a limiter, then flip the board.

The maintainer's words for this topic were: "rate limiting requires, like, we need to think thoroughly at each level." That is the shape of the page. It is not a recipe with numbers to copy. It is a way to ask the same four questions at every layer: what can this layer see, what should it count, what happens to a real person when it says no, and what happens to the rest of the system when it fails.

## What the wiki already says (and the gap)

I searched the wiki before writing this page.

| Idea | Where it is today | The gap this page fills |
|---|---|---|
| A rate limit is a cap on requests in a time window, answered with `429` | [APIs and tokens: rate limits and pagination](APIs-and-Tokens-From-Zero.md#rate-limits-and-pagination) is one paragraph and the `Retry-After` row of a header table. | How a limiter works inside, what it counts, and what the client should do on a `429`. |
| Rate limiting and bot management at concept level, plus a login limit in a lab | The WordPress at scale lesson ([WordPress at scale: CDN, WAF and CI](WordPress-at-Scale-CDN-WAF-and-CI.md)) has a short concept section, a login-path limit in its Nginx edge and a toy WAF, all aimed at WordPress. | The general reasoning for every layer, the algorithms, the keys and the failure modes. This page reuses that lesson's words (edge, origin, noisy neighbor) and does not repeat its lab. |
| Firewalls, NAT, default deny and stateful rules | [Subnets, NAT and firewalls by hand](Subnets-NAT-and-Firewalls-By-Hand.md) and [DigitalOcean network and firewalls](DigitalOcean-Network-and-Firewalls.md). | Rules that count (a rate) instead of only allow or deny. |
| Detecting brute force by counting failures | [Logs, SIEM and detection basics](Logs-SIEM-and-Detection-Basics.md) builds a "five failures in sixty seconds" rule and shows how a slow attacker walks under it. | The same counting idea used as a **control** (it refuses) instead of a **detection** (it tells you), and the difference between them. |
| Proxies, CDNs and load balancers in one sentence each | [How a web request works](How-a-Web-Request-Works.md#caching-cdns-proxies-and-load-balancers-a-sentence-each). | What each can see, and why a limit placed at the wrong one counts the wrong thing. |
| DNS and where it is answered | [DNS, Cloudflare and hosting your own website](DNS-Cloudflare-and-Hosting-Your-Own-Website.md). | Response rate limiting, and why DNS is a place attackers borrow rather than attack. |

## First, the words

- **Request**: one thing a client asks of a server. **Rate**: requests per unit of time. **Limit**: the most the owner will allow. **Throttle** means slow a client down; **block** means refuse it. Both are rate limiting.
- **Window**: the stretch of time a count covers ("per minute"). **Burst**: a short run of requests faster than the average rate. A limit that allows 60 a minute may or may not allow all 60 in the first second; that choice is the burst setting.
- **Key**: whatever the limiter counts by. In practice a limit is "N per window **per key**". Choosing the key is most of the work, and it gets its own section.
- **Quota**: a total allowance over a long period ("10,000 calls this month"). A **rate limit** protects the service right now; a **quota** is a business rule about a total. They are different tools and are often confused. The API section shows both.
- **HTTP 429 Too Many Requests**: the status code that means "you are being limited". [RFC 6585](https://www.rfc-editor.org/rfc/rfc6585.txt) defines it and says the response MAY carry a `Retry-After` header saying how long to wait. The same RFC says plainly that it does not define how a server identifies the user or counts requests: those are the server's choices.
- **Fail open** means that when the limiter itself breaks, requests are let through. **Fail closed** means they are refused. Neither is free, and a later section is about choosing.
- **Origin**: the real server behind a CDN or proxy. **Edge**: the CDN or proxy at the front.

## Why rate limit

Five different reasons. They lead to different limits, so name which one you are serving before you set a number.

1. **Abuse and denial of service.** One client, or many, sends so much that real users cannot get through. This is the "volume" reason and it is the only one that a plain total cap helps.
2. **Password guessing.** An attacker tries many passwords against one account (brute force), or one common password against many accounts (spraying), or leaked username and password pairs from another breach (credential stuffing). The limit is not about volume at all: 100 guesses a day is no load to a server, and it is still a problem. NIST's digital identity guideline requires a limit on failed attempts per account for this reason ([claims register](Rate-Limiting-at-Every-Layer-Part-4-Quota-Threat-Model-and-Claims.md#claims-register)).
3. **Scraping.** Someone copies your whole catalog, price list or user directory by walking every page. Each request is polite; the total is not.
4. **Cost.** In a cloud, requests turn into money: compute time, bandwidth, per-call fees to another service, even a language model's tokens. OWASP's API Security list gives a worked example in which a file that grew past a cache's size limit made every client pull it from storage and a monthly bill went from about US$13 to about US$8,000, with no cost alert and no spending cap in place ([OWASP API4:2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/), read 2026-10-22). A rate limit is also a **spending limit**. See [How money works in the cloud](How-Money-Works-in-the-Cloud.md) for the billing alert that belongs next to it.
5. **Protecting a weak backend.** Some component cannot take the load the front door can: a database with a hundred connection slots, a legacy system, a search that scans the whole table, a payment API with its own limits. The limit's job is to keep the weak part alive.

Two things a rate limit is **not**:

- It is **not authentication**. It does not decide who you are or what you may do ([APIs and tokens](APIs-and-Tokens-From-Zero.md#authentication-and-authorization)). It decides how often.
- It is **not a fix for a bug**. If one request can take down the server, slowing the attacker to a request a minute still takes it down. Fix the request; limit as well.

## The algorithms

A limiter answers one question many times a second: "may this request pass?" Four ways of answering are in common use. The names are used loosely by vendors, so read what a product's manual says it does.

- **Fixed window.** Cut time into clock-aligned windows (say ten seconds). Keep a count per key per window; refuse once the count passes the limit; reset at the next boundary. It is the cheapest to store (one number per key). Its flaw is the **boundary**: a client can use the whole allowance in the last second of one window and again in the first second of the next, so the real worst case is **twice the limit** in a short span.
- **Sliding window.** Count requests in the last N seconds, measured back from now, not from a clock boundary. The exact version keeps a list of timestamps per key (accurate and larger); approximations blend the current and previous fixed windows to save space. There is no boundary doubling.
- **Token bucket.** A bucket holds up to `capacity` tokens and refills at a steady `rate`. Each request takes one token; with none left, the request is refused. The bucket is the **burst**: a quiet client saves up tokens and can then send `capacity` requests at once, after which it is held to the refill rate. This is the model most API gateways describe; AWS says API Gateway "throttles requests to your API using the token bucket algorithm, where a token counts for a request" ([AWS docs](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-request-throttling.html), read 2026-10-22), and the `limit` match in `iptables` is documented as "a token bucket filter" ([iptables-extensions](https://ipset.netfilter.org/iptables-extensions.man.html), read 2026-10-22).
- **Leaky bucket.** Requests pour into a bucket and leak out at a fixed rate; if the bucket is full, the new request is refused. Used as a **queue** it makes the output perfectly smooth: the server sees a request every `1/rate` seconds no matter how bursty the input was, and the price is delay. Used as a **meter** (a counter that drains) it behaves almost the same as a token bucket. The Nginx manual says its `limit_req` module "is done using the 'leaky bucket' method" ([ngx_http_limit_req_module](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html), read 2026-10-22); with the `burst` setting it holds excess requests briefly and lets them out at the configured rate, and with `nodelay` it lets the burst pass at once and refuses what is beyond it. The Nginx lab below shows both.

| Property | Fixed window | Sliding window | Token bucket | Leaky bucket (queue) |
|---|---|---|---|---|
| Memory per key | one counter | a list of times, or two counters (approximate) | a number and a time | a queue length and a time |
| Allows a burst? | Yes, and up to double at a boundary | Up to the limit; no boundary doubling | Up to `capacity`, then the refill rate | Absorbed and smoothed into a steady rate |
| Smooth output? | No | No | No | Yes |
| What the client feels | Sudden refusals, then a reset | Refusals that ease off gradually | Fast until the bucket empties, then paced | Everything is delayed rather than refused, until the queue is full |
| Typical use | Cheap per-minute counters, daily quotas | Login attempts, "last hour" rules | API quotas, gateways, firewalls | Protecting a backend that wants an even load |

### Exercise 1: run all four and watch the burst

This is a simulation. It uses a pretend clock, so it does not sleep, opens no network connection and finishes at once. The limit everywhere is **5 requests per 10 seconds on average**.

**Predict.** In scenario 2, five requests arrive just before a window boundary and five just after it. Which of the four algorithms lets all ten through? Write down your guess, then run it.

**Do.** Save this as `algos.py` and run `python3 -I algos.py` (PowerShell: the same command, if `python3` is on your path; otherwise `py -3 -I algos.py`, **est.**).

```python
# algos.py - four rate limiters on a SIMULATED clock (no sleeping, no network).
# Each class answers one question: "may a request arriving at time t be served?"
# Limit used everywhere: 5 requests per 10 seconds on average.

class FixedWindow:
    """Count requests in clock-aligned windows of `size` seconds; the count resets at each boundary."""
    def __init__(self, limit, size):
        self.limit, self.size, self.window, self.count = limit, size, None, 0
    def allow(self, t):
        w = int(t // self.size)
        if w != self.window:
            self.window, self.count = w, 0
        if self.count < self.limit:
            self.count += 1
            return True
        return False

class SlidingWindowLog:
    """Remember every accepted timestamp; allow if fewer than `limit` fall in the last `size` seconds."""
    def __init__(self, limit, size):
        self.limit, self.size, self.log = limit, size, []
    def allow(self, t):
        self.log = [x for x in self.log if x > t - self.size]
        if len(self.log) < self.limit:
            self.log.append(t)
            return True
        return False

class TokenBucket:
    """A bucket holds up to `capacity` tokens and refills at `rate` per second; a request spends one."""
    def __init__(self, capacity, rate):
        self.capacity, self.rate, self.tokens, self.last = capacity, rate, float(capacity), 0.0
    def allow(self, t):
        self.tokens = min(self.capacity, self.tokens + (t - self.last) * self.rate)
        self.last = t
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False

class LeakyBucketQueue:
    """A queue of at most `capacity` waiting requests that drains at a fixed `rate` per second.
    allow() returns the time the request will be SERVED (smooth output), or None if the queue is full.
    One request is served at once and up to `capacity` more may wait behind it."""
    def __init__(self, capacity, rate):
        self.capacity, self.gap, self.next_free, self.waiting = capacity, 1.0 / rate, 0.0, []
    def allow(self, t):
        self.waiting = [d for d in self.waiting if d > t]          # already served by now
        if len(self.waiting) >= self.capacity:
            return None
        depart = max(t, self.next_free)
        self.next_free = depart + self.gap
        self.waiting.append(depart)
        return depart

def run(name, make, times):
    lim = make()
    out = [lim.allow(t) for t in times]
    ok = [t for t, r in zip(times, out) if r is not None and r is not False]
    print(f"{name:22} allowed {len(ok):2} of {len(times)}")
    return lim, out

def scenario(title, times):
    print(f"\n{title}  ({len(times)} requests)")
    run("fixed window", lambda: FixedWindow(5, 10), times)
    run("sliding window log", lambda: SlidingWindowLog(5, 10), times)
    run("token bucket (cap 5)", lambda: TokenBucket(5, 0.5), times)
    lim, out = run("leaky bucket (queue 5)", lambda: LeakyBucketQueue(5, 0.5), times)
    served = [round(d, 1) for d in out if d is not None]
    print(f"{'':22} served at {served[:8]}{' ...' if len(served) > 8 else ''}")

# 1. A burst: 12 requests in the same instant.
scenario("Scenario 1: 12 requests at t=0", [0.0] * 12)

# 2. The boundary trick: 5 requests just before a window ends, 5 just after it starts.
scenario("Scenario 2: 5 requests at t=9.5, 5 at t=10.5",
         [9.5] * 5 + [10.5] * 5)

# 3. A polite client: one request every 2 seconds for a minute (exactly the average rate).
scenario("Scenario 3: one request every 2 s for 60 s", [i * 2.0 for i in range(30)])
```

**Check.** On 2026-10-22 it printed:

```text

Scenario 1: 12 requests at t=0  (12 requests)
fixed window           allowed  5 of 12
sliding window log     allowed  5 of 12
token bucket (cap 5)   allowed  5 of 12
leaky bucket (queue 5) allowed  6 of 12
                       served at [0.0, 2.0, 4.0, 6.0, 8.0, 10.0]

Scenario 2: 5 requests at t=9.5, 5 at t=10.5  (10 requests)
fixed window           allowed 10 of 10
sliding window log     allowed  5 of 10
token bucket (cap 5)   allowed  5 of 10
leaky bucket (queue 5) allowed  6 of 10
                       served at [9.5, 11.5, 13.5, 15.5, 17.5, 19.5]

Scenario 3: one request every 2 s for 60 s  (30 requests)
fixed window           allowed 30 of 30
sliding window log     allowed 30 of 30
token bucket (cap 5)   allowed 30 of 30
leaky bucket (queue 5) allowed 30 of 30
                       served at [0.0, 2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 14.0] ...
```

The fixed window let all ten through in scenario 2, ten requests in one second, twice the limit. The other three held it to five, or to five plus the one the leaky queue is serving. The leaky bucket's "allowed" count is six rather than five for a reason worth understanding: it never refused a request while its queue had room, it spread them out (see `served at`, two seconds apart), and the first one is served at once. It converts a burst into steady, slower traffic. In scenario 3 the client sends exactly at the average rate (one request every two seconds), and **all four allow every request**. Keep that in mind: a limit on average rate is no obstacle to a client that stays just under it. That is the "slow and low" idea the Evade step uses.

**Undo.** Nothing was written except `algos.py`. Delete it if you like.

## What to count by

Every limit is, in effect, "N per window per **key**". The key is what makes the count belong to someone. The same traffic gives different results with different keys, and the wrong key either blocks the innocent or lets the guilty through.

| Key | Good for | Breaks when |
|---|---|---|
| **Source IP address** | The only key you have before anyone logs in. Cheap. The right first choice for volume. | Many people share one address (NAT); one person has many addresses (IPv6, proxies, botnets); the address you see is a proxy's, not the client's. |
| **Account or username** | Password guessing: count failures **per account**, wherever they come from. OWASP's authentication guide says the failed-login counter should be tied to the account, "rather than the source IP address, in order to prevent an attacker from making login attempts from a large number of different IP addresses" ([OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html), read 2026-10-22). | An attacker can lock out a victim on purpose (a denial of service on one person). Only works after the username is known. |
| **API key or token** | APIs: each customer gets their own bucket and quota. | A leaked or shared token gets one customer's allowance used by two parties; a free-trial signup lets one person mint many tokens. |
| **Session or cookie** | Telling people behind one NAT address apart. | A bot simply does not send the cookie, or throws it away each request. Cloudflare's "IP with NAT support" works this way and the vendor says visitors who clear cookies, use private browsing or reject cookies "will not be individually identified" and share one counter ([Cloudflare](https://developers.cloudflare.com/waf/rate-limiting-rules/parameters/), read 2026-10-22). |
| **Network (ASN) or country** | Slowing a whole hosting provider or region that sends only attackers. | Blocks real people on that network; countries are crude. |
| **Path or operation** | Making an expensive endpoint (search, export, password reset) stricter than a cheap one. | Different spellings of the same path (encoding, case, trailing slash) can miss the rule. Cloudflare's own rate limiting guide warns that origins and frameworks "may normalize or decode paths differently", so test every path form your application accepts. |
| **A combination** | Most real rules: "per IP **and** path", "per account **and** IP". | More keys means more memory and more ways to be wrong; an attacker rotating one part of the key escapes. |

### The three ways an address lies

1. **Shared NAT (many people, one address).** NAT, covered in [Subnets, NAT and firewalls by hand](Subnets-NAT-and-Firewalls-By-Hand.md#nat-and-port-forwarding), lets a whole office, campus, hotel, school or mobile carrier appear as one address (carrier-grade NAT; how many people share one address varies a lot and I do not give a number, est.). A per-address limit tight enough to stop an attacker will block the real people sharing the address. Exercise 2 puts numbers on this.
2. **IPv6 (one person, many addresses).** In IPv6, a home or small site is normally handed a block of addresses, not one. [RFC 6177](https://www.rfc-editor.org/rfc/rfc6177.txt) says home sites should get "significantly more than a single /64" (a **/64** is a block of 2^64 addresses; the number after the slash is how many leading bits are fixed). A device is also expected to change the address it uses over time: [RFC 4941](https://www.rfc-editor.org/rfc/rfc4941.txt) defines temporary addresses whose interface part "change over time". So a limit keyed on the single IPv6 address is trivially escaped: the owner of one block rotates through addresses. The usual response is to key IPv6 on the **prefix** (a /64, sometimes a larger block) instead of the single address. The cost is the reverse of NAT: a prefix may be one household or a whole small site. The right prefix length is a judgment call (est.).
3. **Proxies (the address you see is not the client).** When a CDN, load balancer or proxy sits in front of your server, the connection arrives from the proxy, so every client looks like the same address. The proxy passes the real client address along in a header, most often `X-Forwarded-For`. The next section is about why you cannot just believe that header.

### Trusting `X-Forwarded-For`

`X-Forwarded-For` (XFF) is a request header that carries a list of addresses: the client first, then each proxy that handled the request, each one appending the address it received the connection from. Because it is just text in the request, **anyone can send one**. MDN puts the rule plainly: if the server can be reached directly from the internet, "no part of the X-Forwarded-For IP list can be considered trustworthy or safe for security-related uses", and "any security-related use of X-Forwarded-For (such as for rate limiting or IP-based access control) must only use IP addresses added by a trusted proxy" ([MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Forwarded-For), read 2026-10-22). It names "rate-limiter avoidance" as a consequence.

Three rules follow:

- **Count the address a trusted proxy added, not the one the client wrote.** Each proxy appends to the right, so the **rightmost** value is the most recent hop. If you have exactly one trusted proxy in front, the rightmost value is the client as that proxy saw it. The leftmost value is whatever the client chose to claim.
- **Only trust the header from the proxy's own address.** Nginx's real-address module does this with `set_real_ip_from` ("defines trusted addresses that are known to send correct replacement addresses") and `real_ip_header`; `real_ip_recursive` controls whether it takes the last address or the last one that is not itself trusted ([ngx_http_realip_module](https://nginx.org/en/docs/http/ngx_http_realip_module.html), read 2026-10-22).
- **Close the side door.** If an attacker can reach your origin directly, they can send the proxy's address in the header or skip the proxy and its limits entirely. Cloudflare's guidance for protecting an origin lists allowing only Cloudflare's address ranges at the origin, Authenticated Origin Pulls, and Cloudflare Tunnel ([Cloudflare](https://developers.cloudflare.com/fundamentals/security/protect-your-origin-server/), read 2026-10-22). Cloudflare also sends the client address in its own header, `CF-Connecting-IP`, which it says is sent only on traffic from Cloudflare's edge to your origin web server ([Cloudflare HTTP headers](https://developers.cloudflare.com/fundamentals/reference/http-headers/), read 2026-10-22); that header is only worth believing if nothing but Cloudflare can reach you.

### Exercise 2: count by the wrong key and see who gets hurt

A simulated minute again, no network. Forty office workers share one NAT address and each makes a request every five seconds. One attacker owns an IPv6 /64 and sends 600 requests from 600 different addresses, all aimed at **one** account. The limit is 60 per minute per key. The addresses are from the documentation ranges ([RFC 5737](https://www.rfc-editor.org/rfc/rfc5737.txt) for IPv4, [RFC 3849](https://www.rfc-editor.org/rfc/rfc3849.txt) for IPv6), so nothing here is a real network.

**Predict.** Which key protects the office and stops the attacker? Is there a key that does only one of the two?

**Do.** Save as `keys.py` and run `python3 -I keys.py`.

```python
# keys.py - what you COUNT BY decides who gets hurt. A simulated minute, no network.
# Addresses are documentation ranges (RFC 5737 for IPv4, RFC 3849 for IPv6). Limit: 60 requests per minute per key.
import ipaddress
from collections import Counter

LIMIT = 60

def run(events, keyfn):
    """events: (second, ip, account, is_attacker). Returns (served, blocked) split by who sent them."""
    seen, served, blocked = Counter(), Counter(), Counter()
    for sec, ip, acct, bad in sorted(events):
        k = keyfn(ip, acct)
        seen[k] += 1                                   # one fixed one-minute window: enough for the point
        (served if seen[k] <= LIMIT else blocked)["attacker" if bad else "legit"] += 1
    return served, blocked

events = []
# A. 40 office workers behind one shared NAT address, one request every 5 seconds each (480 in the minute).
for u in range(40):
    for s in range(0, 60, 5):
        events.append((s + u / 40, "198.51.100.7", f"worker{u}", False))
# B. One attacker who owns a whole IPv6 /64 and uses 600 different addresses, 1 request each, all at ONE account.
net = ipaddress.ip_network("2001:db8:abcd:12::/64")
for i in range(600):
    events.append((i / 10, str(net[1000 + i]), "victim", True))

def per_ip(ip, acct):      return ip                                   # every address its own key
def per_v6_64(ip, acct):   # IPv4 as is; IPv6 grouped by its /64
    a = ipaddress.ip_address(ip)
    return str(ipaddress.ip_network(f"{a}/64", strict=False)) if a.version == 6 else ip
def per_account(ip, acct): return acct

for name, fn in (("per address (each /128 alone)", per_ip), ("per address, IPv6 grouped by /64", per_v6_64), ("per account", per_account)):
    served, blocked = run(events, fn)
    print(f"{name:34} legit blocked {blocked['legit']:3} of {served['legit']+blocked['legit']:3}   "
          f"attacker blocked {blocked['attacker']:3} of {served['attacker']+blocked['attacker']:3}")
```

**Check.** On 2026-10-22:

```text
per address (each /128 alone)      legit blocked 420 of 480   attacker blocked   0 of 600
per address, IPv6 grouped by /64   legit blocked 420 of 480   attacker blocked 540 of 600
per account                        legit blocked   0 of 480   attacker blocked 540 of 600
```

Counting each IPv6 address alone blocks none of the attacker's 600 requests (each address sent one) and blocks 420 of the office's 480, because the office is one address. Grouping IPv6 by /64 stops 540 of the attacker's requests and still hurts the office. Counting **per account** stops the attacker (the account sees 600 attempts) and leaves the office alone, because each worker is a separate account. Two honest cautions: this simulation is built so that per-account wins, and in the real world per-account counting is available **only where an account is known** (a login form, not a public page), and it lets an attacker deliberately lock the victim out. No single key is right; layers use different ones.

**Undo.** Nothing but the file.
