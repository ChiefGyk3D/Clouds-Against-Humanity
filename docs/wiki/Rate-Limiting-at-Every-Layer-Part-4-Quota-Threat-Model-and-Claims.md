# Rate limiting at every layer, part 4: Quota, threat model and claims

<!-- BEGIN GENERATED PAGE CONTENTS: rewritten from the page's own headings by scripts/gen_wiki_nav.py; edit the headings, not this block -->
**On this page:**

- [Hands-on: exercise 8, a quota per API key (from the free path of the original page)](#hands-on-exercise-8-a-quota-per-api-key-from-the-free-path-of-the-original-page)
- [Optional: your own accounts](#optional-your-own-accounts)
- [Build, break, detect, evade, defend](#build-break-detect-evade-defend)
- [A threat model for a limiter](#a-threat-model-for-a-limiter)
- [Checkpoint](#checkpoint)
- [Common mistakes](#common-mistakes)
- [Claims register](#claims-register)
<!-- END GENERATED PAGE CONTENTS -->

Part 4 of 4 of [Rate limiting at every layer: deciding what to count, and where](Rate-Limiting-at-Every-Layer.md): Exercise 8, your own accounts, build, break and defend, the threat model, the checkpoint, the mistakes and the claims register.

Previous: [Lab exercises 3 to 7](Rate-Limiting-at-Every-Layer-Part-3-Lab-Exercises-3-to-7.md)

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: the algorithm demos, the Nginx container lab, the namespace firewall lab and the per-key quota demo were run on Linux; the PowerShell, Docker, macOS and Windows versions, the Cloudflare rule and the DNS, HAProxy and fail2ban snippets were not run.** On **2026-10-22** the author ran every Bash and Python command in the free path on a Debian-based Linux machine with Python 3.13, curl 8.21.0, Podman 5.4.2 (rootless), the `nginx:1.30.6-alpine` image and nftables 1.1.3, and pasted trimmed output from those runs. **Not run:** every PowerShell script (there was no PowerShell on the machine; they are written from Microsoft's documentation and marked **est.**), anything on Docker, Docker Desktop, macOS or Windows, the optional own-account path, and the configuration snippets for HAProxy, BIND, Unbound and fail2ban (they are read from each project's manual and are examples of shape, not tested setups). Vendor and standards claims were read on **2026-10-22**; the [claims register](Rate-Limiting-at-Every-Layer-Part-4-Quota-Threat-Model-and-Claims.md#claims-register) says what was read and what was run. Anything not in that register is general knowledge and marked **est.** where it matters. Rate limiting is a place where products change plan limits and defaults often, so treat every number taken from a vendor page as a snapshot.

> **Prerequisites.** A terminal and `curl` ([The terminal and your first script](Terminal-and-Your-First-Script.md)); Python 3 for the demos. For the Nginx lab, Podman or Docker on a machine you own. For the namespace lab, Linux. You do not need an account, a domain or any money. About 2 hours for the reading and the free exercises (est.).

## Hands-on: exercise 8, a quota per API key (from the free path of the original page)

### Exercise 8: a token bucket per API key, with a quota

Back to Python. One script starts a tiny API on `127.0.0.1` (a random free port), makes two API keys **at run time** (random values that are never printed or saved), and shows: a rate limit per key, a different bucket per key, a stricter limit for callers with no key (counted by address), `Retry-After` computed exactly from the bucket, and a **quota** that does not come back in seconds.

**Predict.** Key A makes 8 quick calls. Key B then makes 3. Does key A's trouble affect key B?

**Do.** Save as `apikeys.py`, run `python3 -I apikeys.py` (it takes about eight seconds).

```python
# apikeys.py - a token bucket per API key, plus a separate quota, on 127.0.0.1 only.
# Keys are made up at run time and never printed; the script shows their labels instead.
import http.server, json, math, secrets, threading, time, urllib.request, urllib.error

CAPACITY, REFILL = 5, 1.0          # per key: 5-token bucket, one token back each second (the rate limit)
QUOTA = 12                         # per key: 12 requests in total in this run (the quota)
ANON_CAPACITY, ANON_REFILL = 2, 0.2   # callers with no key: counted by connection address instead

class Bucket:
    def __init__(self, cap, refill):
        self.cap, self.refill, self.tokens, self.last, self.used = cap, refill, float(cap), time.monotonic(), 0
    def take(self):
        now = time.monotonic()
        self.tokens = min(self.cap, self.tokens + (now - self.last) * self.refill)
        self.last = now
        if self.tokens >= 1:
            self.tokens -= 1
            self.used += 1
            return True, 0
        return False, math.ceil((1 - self.tokens) / self.refill)   # whole seconds until one token is back

buckets, lock = {}, threading.Lock()

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        auth = self.headers.get("Authorization", "")
        if auth.startswith("Bearer "):
            who, make = "key:" + auth[7:], lambda: Bucket(CAPACITY, REFILL)
        else:
            who, make = "addr:" + self.client_address[0], lambda: Bucket(ANON_CAPACITY, ANON_REFILL)
        with lock:
            b = buckets.setdefault(who, make())
            if who.startswith("key:") and b.used >= QUOTA:
                ok, wait, why = False, 86400, "quota used up"      # a quota does not refill in seconds
            else:
                ok, wait = b.take()
                why = "rate limit"
            left = int(b.tokens)
        self.send_response(200 if ok else 429)
        self.send_header("X-RateLimit-Remaining", str(left))
        if not ok:
            self.send_header("Retry-After", str(wait))
        self.end_headers()
        self.wfile.write(json.dumps({"ok": ok, **({} if ok else {"why": why})}).encode())

def call(port, key=None):
    req = urllib.request.Request(f"http://127.0.0.1:{port}/")
    if key:
        req.add_header("Authorization", "Bearer " + key)
    try:
        r = urllib.request.urlopen(req)
        return r.status, None
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Retry-After")

srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
key_a, key_b = secrets.token_hex(8), secrets.token_hex(8)       # run-time secrets: never printed

print("key A, 8 quick calls :", [call(port, key_a)[0] for _ in range(8)])
print("key B, 3 quick calls :", [call(port, key_b)[0] for _ in range(3)], "<- B has its own bucket")
print("no key, 4 quick calls:", [call(port)[0] for _ in range(4)], "<- counted by address")
code, wait = call(port, key_a)
print(f"key A again          : {code}, Retry-After: {wait}")
time.sleep(int(wait) + 0.1)
print("after waiting        :", call(port, key_a)[0])
for _ in range(20):                                              # spend the quota politely, one per second
    code, wait = call(port, key_a)
    if code == 429 and int(wait) >= 3600:
        break
    time.sleep(1.05 if code == 429 else 0.0)
print(f"key A when the quota is gone: {code}, Retry-After: {wait} s, a day, not a second")
srv.shutdown()
```

**Check.** On 2026-10-22:

```text
key A, 8 quick calls : [200, 200, 200, 200, 200, 429, 429, 429]
key B, 3 quick calls : [200, 200, 200] <- B has its own bucket
no key, 4 quick calls: [200, 200, 429, 429] <- counted by address
key A again          : 429, Retry-After: 1
after waiting        : 200
key A when the quota is gone: 429, Retry-After: 86400 s, a day, not a second
```

Five calls fit in key A's bucket and three were refused; key B had its own full bucket and was not affected; the no-key caller got a smaller allowance and was counted by address (that is the NAT problem again for anyone not using a key); the `429` after the wait carried the time to the next token; and when the quota ran out, `Retry-After` was a day, because waiting a second does not refill a quota. A client that treats both the same will keep hammering a door that is shut for the month. The server code is also a reminder of what you must decide: the bucket size, the refill rate, what to do for keyless callers, and what a refusal costs the server. Real systems also expire idle buckets; this toy keeps them for the life of the process.

**Undo.** The server stops when the script ends; nothing is written to disk. The two keys existed only in memory.

## Optional: your own accounts

Nothing above needs an account. If you want to see a CDN-level limit on something you own, this uses your own accounts and domain. The reading and exercises on this page are free and always will be; this part uses your own provider bill. I did not do this part. The steps and menu names are read from Cloudflare's documentation (2026-10-22) and are **est.** as a procedure.

> **Warning.** Do this only on a domain you own, with a test path you create, and never on this project's domains.

**Cost and teardown, first.** Cloudflare's rate limiting page (read 2026-10-22) lists rate limiting rules on the Free plan, with one rule that counts by IP address with a ten-second period; more rules and keys on paid plans. I read no price for this page; read the current plans page and [How money works in the cloud](How-Money-Works-in-the-Cloud.md) first, and use the Free plan. Teardown: delete the rule (**Security**, **Security rules**, the rate limiting rule, **Delete**; menu names est.), and confirm the dashboard shows no rate limiting rule. The [DNS and Cloudflare lesson](DNS-Cloudflare-and-Hosting-Your-Own-Website.md) covers getting a domain behind Cloudflare.

**Steps.** Create a rule matching a path such as `/rl-test`, counting by IP, with a low threshold, and set the action to **Log** first (the documentation recommends this). Send a few requests from your own machine to your own site, look at the Security Events or analytics for the matches, then change the action to **Block** and watch the `429`. Look for the header the response carries and for whether `Retry-After` appears (est.: I do not know whether it does). Then delete the rule.

## Build, break, detect, evade, defend

The same loop the rest of the project uses ([Why this exists](Why-This-Exists.md)), run on a limiter. You need the Nginx lab and the scripts from Exercises 3 to 6, and the simulations from Exercises 1 and 2. All of it runs on your computer against your own container; nothing is sent anywhere else.

**Build.** The `/strict` rule: two requests a second per connection address. It also has a log line that records the result of the limiter, and you read it in Exercise 6. You built a limiter, you can say what it counts by, and you know it answers `429` with `Retry-After: 1`.

**Break.** Take the rule apart from the outside, in three ways, all of which you have already done:

1. **Lie about the key.** Send a different `X-Forwarded-For` on each request to `/naive/` (Exercise 5). Ten requests, ten fresh counters, no limit.
2. **Find the side door.** Send the same lie directly to port 8082, the application that trusts every address. Same result with the "fixed" code, because the trust list was wrong.
3. **Stay under the line.** In Exercise 1, scenario 3, a client sending exactly at the average rate was never refused by any of the four algorithms.

**Detect.** Predict first: what would you see in the logs from each of those three?

- The header lie leaves a line where `xff` starts with an address that is not the connection address, and where the same connection address keeps coming back. Count distinct `xff` values per connection address (Exercise 6 prints the lines). Hundreds of distinct values from one address in a minute is not a household.
- The side door shows as requests hitting the application's port directly and not through the proxy. The lab logs both listeners; a real system would compare "requests the application saw" with "requests the proxy forwarded". A mismatch means traffic is bypassing the front.
- The slow client leaves **nothing** unusual in a per-minute rate: that is the point. What it leaves is a long-window pattern: the same key, at a perfectly regular interval, for hours, against the same path. A baseline of how real users behave on that path (see [baselines](Logs-SIEM-and-Detection-Basics.md#rules-baselines-and-the-two-ways-to-be-wrong)) catches it; a threshold does not.
- The Nginx dry-run status (`REJECTED_DRY_RUN`) and Cloudflare's Log action are the detection of **your own** limit before it bites.

**Evade.** Now describe the careful attacker, in words and on your own toy only.

- **Slow and low.** Stay under the rate and use the full time: one guess per account per hour, across a million accounts, is a million guesses a day that no per-account limit sees. The defender watches **totals over a long window** and counts distinct accounts tried from one source or one network.
- **Distributed.** Many addresses, one request each (Exercise 2). The defender counts by what does not rotate (the account, the path, the product being scraped), and puts a global ceiling on what is expensive.
- **Imitation.** Send the headers, cookies and timing of a real browser, so a challenge or reputation check passes. The defender looks at behavior over a session, not one request.
- **Spread across the edge.** Because Cloudflare's counters are per data center, traffic spread across regions can stay under each. The defender uses a key that is global in the application, behind the edge.
- **Go around.** Find the origin's real address and skip the edge entirely. The defender allows only the edge's address ranges (or a tunnel, or an origin certificate check) at the origin, and does not publish the origin's address in DNS history or error pages (est.).
- **Abuse the defense.** Deliberately fail logins for a victim's account to lock them out, or send a flood from addresses forged to look like a good customer so the limiter blocks the customer. The defender prefers delays and challenges to hard lockouts, and does not count requests whose sender could not have completed a handshake.

None of this is a reason not to limit. It is the reason limits come in layers, with different keys, and with logs.

**Defend.** What changes:

1. Name the reason (volume, guessing, scraping, cost, weak backend) before choosing the number.
2. Pick the key the layer can actually trust, and the second key that does not rotate.
3. Trust a forwarded header only from the proxy that wrote it, and close the side door.
4. Make outer layers looser and inner layers stricter, with the database pool never first.
5. Dry-run, then enforce, then watch the false positives.
6. Choose fail open or fail closed for each layer and test it.
7. Log every refusal with its key and layer; alert on changes, not every block.
8. Send `429` with `Retry-After`, and write clients that obey it.

### Flip the board

You built the limiter. Now do the other two jobs.

**The attacker.** You have permission to test your own lab (and only that). The owner runs "two requests a second per address" at a login path, with an account lockout at ten failures. List at least four ways to get more guesses in, and for each one thing the defender can watch to catch it anyway. (Answers below.)

<details>
<summary>What to find</summary>

1. **Rotate addresses.** A defender counts failures per account, not only per address.
2. **Slow down to just under the rate.** A defender watches totals over hours and a regular rhythm.
3. **Spray one password across many accounts**, so no account reaches ten. A defender counts distinct accounts tried from one source or network, and the service-wide failure rate.
4. **Lie in `X-Forwarded-For`** if the application trusts it. A defender checks that the header's rightmost value is the proxy's observation and logs the connection address next to the header.
5. **Hit the origin directly.** A defender restricts the origin to the edge and compares edge and origin counts.

</details>

**The reviewer.** You are given this proposed change to a shop's checkout API and asked if it is ready to ship. Find at least five problems without running it.

```text
Change: add a rate limit to /api/checkout.
  - Count by the first address in X-Forwarded-For.
  - 5 requests per minute per address, fixed window, reset on the minute.
  - If the limit store (Redis) is down, allow the request.
  - Return 500 when the limit is exceeded.
  - No logging, "to keep the logs small".
```

<details>
<summary>What to find</summary>

1. **The key is client-writable.** The first address in `X-Forwarded-For` is what the client chose. Anyone can send a new one each time. Use the address the trusted proxy added, and only trust the header from the proxy.
2. **Five a minute per address will block shared addresses** (an office buying together, a shop's own staff entering orders, a mobile carrier) and is trivially exceeded by one customer who retries after an error. It also says nothing about the thing that matters on a checkout: attempts per card or per account (card testing).
3. **A fixed window** allows ten requests across a boundary and has a sharp edge on reset. A sliding window or a token bucket is gentler for real users.
4. **Fail open on the store, on a payment endpoint.** When Redis is down, the protection vanishes at the moment the service is least healthy. Decide on purpose; for a payment path a local, stricter fallback is likely better than allowing everything (est.).
5. **A `500` is the wrong status.** It tells clients and monitors the server broke; it will page the on-call engineer and clients will retry at once. Use `429` with `Retry-After`.
6. **No logging** means nobody can tell a limit from an outage, measure false positives or detect an attack. Log every refusal with its key.
7. **No dry run, owner or review date**, and no test of what happens when the limit is hit.

</details>

## A threat model for a limiter

A short one, in the format of [Threat model](Threat-Model.md). The system: a limiter at some layer, protecting a service behind it. The point of writing it down is to see that the limiter is itself an asset to protect and a thing that can be turned against you.

**Assets.** The service's availability; the accounts behind a login; the weak backend (a database, a metered API); the bill; the limiter's own state and configuration; the logs that show what it did.

**Actors.** A single script (scraper or guesser); a distributed botnet or proxy pool; a slow, patient attacker; someone using your service as a weapon against a third party (reflection); a legitimate heavy user; an insider or a mistaken change; the provider whose limits sit under yours.

**Trust boundaries.** Client to edge; edge to origin (the header and the address you believe); proxy to application (the forwarded header); application to its shared state; application to database.

| Abuse case | Impact | What the attacker needs | Mitigation | How to verify |
|---|---|---|---|---|
| Forge the forwarded header to get a fresh counter | The limit does nothing | The application trusts a client-writable value | Trust only the proxy's address; count the rightmost trusted value; close direct access | Exercise 5, all four targets; a test that sends a spoofed header and expects `429` |
| Reach the origin around the edge | Edge limits and rules skipped | The origin's address and a reachable port | Allow only the edge's ranges, a tunnel or origin authentication at the origin | Try the origin directly from a non-edge address you own; expect refusal |
| Spread traffic over many addresses (distributed) | Per-address limits rarely fire | A botnet or proxy pool, or an IPv6 block | Count by a key that does not rotate; global ceiling on expensive endpoints; challenges; reputation | Simulate with Exercise 2; alert on total failures per account |
| Slow and low | Passes every rate; the cost accumulates | Patience | Long-window totals, distinct-account counts, baselines | Replay a slow sequence through the detection rule |
| Lock a victim out (abuse the defense) | A person cannot log in | Knowledge of the username | Delay and challenge in preference to hard lockout; recovery path that still works | Fail a test account's logins on purpose and confirm the owner can still recover |
| Exhaust the limiter's own memory or table | New keys refused or old state evicted | Many distinct keys | Size zones; LRU eviction; key on bounded values; alert on evictions | Fill a small zone in the lab and read the log (the manual describes the behavior) |
| The shared store goes down | Fail open (no protection) or closed (outage) | A fault or an attack on the store | A tested policy per layer; local stricter fallback | Stop the store in a lab; observe the answers |
| Retry storm from clients | A short overload becomes a long one | A `429` without `Retry-After`, or clients that ignore it | `Retry-After`, jitter, retry caps at one layer | Exercise 3's two clients, counted |
| Reflection through your DNS or UDP service | Your server hits a victim; your IP gets a bad reputation | A server that answers anyone | Response rate limiting; close open resolvers | Query rates against your own authoritative server in a lab (not run here) |
| Mistaken or unreviewed change | Real users blocked | A config edit | Dry run; review; dated change record; false-positive metric | Exercise 6's dry run |

**Residual risk.** A patient, well-resourced attacker with many addresses and human-like behavior is **not stopped** by rate limiting; they are made slower and more expensive, which is its honest job. A limit is a speed bump with a log, and the log is how you notice the attacker is still there.

## Checkpoint

- Name the five reasons to rate limit, and say which one a plain request-rate cap does **not** help.
- Which of the four algorithms allowed ten requests in one second in Exercise 1, and why?
- Why is "what to count by" the hard part? Give two keys and one way each breaks.
- What does a limiter that trusts the first address in `X-Forwarded-For` actually count? What does Nginx's `set_real_ip_from` change?
- For three layers of your choice, say what each can see, what it cannot, and one way each fails.
- What is the difference between `429` and `503`, and what does `Retry-After` let a client do?
- A teammate says "we have a Cloudflare rate limit, so the login is protected." What three questions do you ask? (Can the origin be reached without it? What does it count by? Where do the logs of what it blocked go?)
- Why does fail open versus fail closed need an explicit decision?

Answers are in the sections above.

## Common mistakes

| Symptom | Most likely cause | What to check |
|---|---|---|
| A limit seems to do nothing | Something answers before the limiter (an Nginx `return` runs in the rewrite phase, before `limit_req`); or the key is empty so nothing is counted; or the traffic goes around the layer | What serves the location; `$limit_req_status` in the log; whether the origin is reachable directly |
| Everyone is blocked at once | The key is the proxy's address (every client looks the same); or a shared NAT | Log the key; trust the forwarded header only from the proxy |
| Nobody is ever blocked | The key is client-writable (spoofed header), or traffic is spread across more keys than the limit sees | Send a spoofed request; count by something that does not rotate |
| `429`s with no explanation, from a layer nobody owns | Two layers with different numbers; the outer one is stricter than the inner | Write down each layer's limit and owner |
| The limit works in testing and not in production | Several instances each count alone; the shared zone is not shared | One instance, or a shared store; compare the fleet's total allowance |
| Clients make the overload worse | They retry at once on a `429` | `Retry-After`, jitter and a retry cap; fix the client |
| Alerts on every block | The rule is "each refusal" rather than a change | Alert on rate of refusals and top keys, with a baseline |
| A container will not start in the lab | A port is in use, or SELinux blocks the mount | Change the port on both sides; add `,Z` to the mounts |
| `unshare -rn` says operation not permitted | Unprivileged user namespaces are restricted on this system | Read the exercise instead, or use a throwaway virtual machine (est.) |
| A PowerShell script will not run | Execution policy, or the wrong folder, or PowerShell 5.1 (the scripts need 7) | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` for this window only, `.\` before the name, and `$PSVersionTable.PSVersion` (**est.**) |

## Claims register

All read-only requests with `curl`, retrieved 2026-10-22 unless stated. "Run" means I ran it that day on the machine described in the status banner.

| Claim | Source | Status |
|---|---|---|
| Nginx `limit_req` uses the "leaky bucket" method; key, `burst`, `nodelay`, `delay` (1.15.7), `limit_req_status` (default 503), `limit_req_dry_run` (1.17.1), `limit_req_log_level`; requests with an empty key are not accounted; 1 MB holds about 16 thousand 64-byte or 8 thousand 128-byte states; least recently used state removed, then an error; `sync` listed under the commercial subscription; `$limit_req_status` (1.17.6) values `PASSED`, `DELAYED`, `REJECTED` and dry-run variants | [ngx_http_limit_req_module](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html) | Read; behavior of burst, nodelay, delay, dry run and the status variable run in the lab |
| `limit_conn` counts a connection only when a request is being processed and the whole header has been read; each concurrent request counts in HTTP/2 and HTTP/3 | [ngx_http_limit_conn_module](https://nginx.org/en/docs/http/ngx_http_limit_conn_module.html) | Read; the two-connection limit run |
| `set_real_ip_from`, `real_ip_header`, `real_ip_recursive` semantics (last address when off; last non-trusted when on); the module is not built by default | [ngx_http_realip_module](https://nginx.org/en/docs/http/ngx_http_realip_module.html) | Read; the image used had the module and the `off` behavior was run |
| `limit_req` and `limit_conn` run in the preaccess phase, after the rewrite phases | [Nginx development guide](https://nginx.org/en/docs/dev/development_guide.html) | Read; the consequence (`return` skipping the limit) observed while building the lab |
| Cloudflare rate limiting rule parameters (characteristics, period, requests, mitigation timeout); plan table (Free: IP only, 10 s period, 1 rule at the time of reading; richer keys on higher plans); default block status 429; "not designed to allow a precise number of requests"; counters per data center | [Rate limiting rules](https://developers.cloudflare.com/waf/rate-limiting-rules/), [parameters](https://developers.cloudflare.com/waf/rate-limiting-rules/parameters/), [request rate](https://developers.cloudflare.com/waf/rate-limiting-rules/request-rate/) | Read. Plans change; check the page. **Not run:** I used no Cloudflare account |
| "IP with NAT support" relies on the `_cfuvid` cookie; visitors who do not accept cookies share one counter | [parameters](https://developers.cloudflare.com/waf/rate-limiting-rules/parameters/) | Read |
| Cloudflare recommends deploying a rule with the Log action first | [Find an appropriate rate limit](https://developers.cloudflare.com/waf/rate-limiting-rules/find-rate-limit/) | Read |
| Cloudflare counting expressions can include the response code; the guidance warns about path normalization | [Rate limiting best practices](https://developers.cloudflare.com/waf/rate-limiting-rules/best-practices/) | Read |
| `CF-Connecting-IP` and `X-Forwarded-For` behavior; origin protection options (allowlist ranges, Authenticated Origin Pulls, Tunnel) | [Cloudflare HTTP headers](https://developers.cloudflare.com/fundamentals/reference/http-headers/), [Protect your origin server](https://developers.cloudflare.com/fundamentals/security/protect-your-origin-server/) | Read |
| HAProxy stick tables, `http_req_rate(<period>)`, `track-sc0`, `sc_http_req_rate`, `deny` default 403 and `deny_status`, `peers`; IPv4 mapped on IPv6 tables | [HAProxy 3.0 configuration manual](https://docs.haproxy.org/3.0/configuration.html) (version 3.0.30-2 as fetched) | Read. **Not run:** the snippet is an example of shape |
| nftables dynamic sets and meters (`update @set { ip saddr limit rate ... }`), meters replace iptables hashlimit, `ct count` since 4.18 | [nftables wiki: Meters](https://wiki.nftables.org/wiki-nftables/index.php/Meters) (page last edited 2023-08-15) | Read; a meter-style rule with `add` and `limit rate over ... burst` run in a private namespace on nftables 1.1.3 |
| `limit` is a token bucket filter; `hashlimit` rate-limits per group (source, destination, port) | [iptables-extensions](https://ipset.netfilter.org/iptables-extensions.man.html) | Read; `hashlimit --hashlimit-above 5/second --hashlimit-burst 3 --hashlimit-mode srcip` run in a private namespace |
| `tcp_syncookies` default 1, sent when the SYN backlog overflows, "fallback facility", can degrade services, value 2 sends always; `tcp_max_syn_backlog` is per listener; `nf_conntrack_max` entries are added twice | [Kernel networking sysctl](https://docs.kernel.org/networking/ip-sysctl.html), [nf_conntrack sysctl](https://docs.kernel.org/networking/nf_conntrack-sysctl.html) | Read; the counters in the SYN exercise run |
| SYN cookies encode connection state in the SYN-ACK sequence number and allocate no state; they are incompatible with some TCP options | [RFC 4987](https://www.rfc-editor.org/rfc/rfc4987.txt) | Read section 3.6 |
| fail2ban scans logs and updates firewall rules to ban addresses; it cannot eliminate the risk of weak authentication; IPv6 matching since v0.10 | [fail2ban README](https://github.com/fail2ban/fail2ban/blob/master/README.md) | Read. **Not run:** fail2ban was not installed |
| BIND `rate-limit`: credit or token bucket per identical response and client; intended for authoritative servers; slows some applications on recursive servers; closing open recursive servers is better | [BIND 9 reference](https://bind9.readthedocs.io/en/latest/reference.html) | Read. **Not run:** the snippet is an example of shape |
| Unbound `ratelimit` (per-zone recursion queries; not spoofed reflection) and `ip-ratelimit` (per client address, before the cache; valid DNS cookie bypasses it); both marked experimental | [unbound.conf manual](https://unbound.docs.nlnetlabs.nl/en/latest/manpages/unbound.conf.html) | Read. **Not run** |
| 429 Too Many Requests; the response MAY include `Retry-After`; the RFC does not define how users are identified or requests counted; 429 responses MUST NOT be stored by a cache | [RFC 6585 section 4](https://www.rfc-editor.org/rfc/rfc6585.txt) | Read |
| `Retry-After` is an HTTP date or a number of seconds | [RFC 9110 section 10.2.3](https://www.rfc-editor.org/rfc/rfc9110.txt) | Read |
| `RateLimit-Policy` and `RateLimit` header fields are defined by an Internet-Draft (revision 11, expires 24 November 2026); a draft, not a standard | [draft-ietf-httpapi-ratelimit-headers](https://datatracker.ietf.org/doc/draft-ietf-httpapi-ratelimit-headers/) | Read the header and status; may be revised or expire |
| `X-Forwarded-For`: leftmost values are client-writable; only addresses added by a trusted proxy may be used for rate limiting; rightmost is the nearest hop | [MDN: X-Forwarded-For](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Forwarded-For) | Read |
| Home sites should be given significantly more than a single /64 (IPv6 prefix, not address, is the unit a site controls) | [RFC 6177](https://www.rfc-editor.org/rfc/rfc6177.txt) | Read the relevant paragraphs |
| IPv6 temporary addresses change over time | [RFC 4941](https://www.rfc-editor.org/rfc/rfc4941.txt) | Read the abstract |
| Documentation address ranges (192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24; 2001:db8::/32) | [RFC 5737](https://www.rfc-editor.org/rfc/rfc5737.txt), [RFC 3849](https://www.rfc-editor.org/rfc/rfc3849.txt) | Read |
| API Gateway throttles with the token bucket algorithm, returns 429, and limits are best-effort targets | [AWS API Gateway throttling](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-request-throttling.html) | Read |
| OWASP API4:2023: limit how often a client can execute an operation (OTP validation, password recovery); the US$13 to US$8k cost example | [OWASP API4:2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) | Read |
| OWASP: count failed logins per account; lockout can be abused for denial of service; CAPTCHA is defense in depth | [Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) | Read |
| NIST SP 800-63B-4 section 3.2.2: no more than 100 consecutive failed attempts per authenticator on an account, reducing lockout risk with challenges and growing waits | [NIST SP 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b.html) | Read |
| PostgreSQL `max_connections` default is typically 100; PgBouncer `max_client_conn` and its file descriptor note | [PostgreSQL 18: connections](https://www.postgresql.org/docs/current/runtime-config-connection.html), [PgBouncer config](https://www.pgbouncer.org/config.html) | Read |
| The outputs of Exercises 1 to 8 (algorithm counts, key table, status runs, spoof table, namespace counts, SYN counters, per-key demo) | Run on 2026-10-22: Python 3.13, curl 8.21.0, Podman 5.4.2, `nginx:1.30.6-alpine`, nftables 1.1.3, iptables 1.8.11 (nf_tables) | Observed. The private container address in the logs was replaced with `192.0.2.10` |
| The definitions of fixed and sliding windows and of the leaky bucket as a queue; upstream provider and DDoS scrubbing behavior; carrier-grade NAT sharing; IPv6 prefix grouping lengths; load balancer cascade; the retry-storm pattern; the "atomic increment" remedy | General knowledge | **est.**; no single source read for each |

Not verified, plainly: every PowerShell script and command on this page (written from Microsoft's documentation, never run, with a real chance of a typo, and `Invoke-WebRequest -SkipHttpErrorCheck` needs PowerShell 7); Docker, Docker Desktop, macOS and Windows (only rootless Podman on Linux was used, so the address the application sees through the port forward, and whether `127.0.0.1` could ever be it, is unchecked for Docker); the namespace exercise on any distribution other than the test machine, including the AppArmor restriction note; the Cloudflare rule steps and whether its `429` includes `Retry-After`; the HAProxy, BIND, Unbound and fail2ban snippets; the exact arithmetic behind "8 of 12" in the nftables and iptables runs; any figure for how many people share a mobile carrier's address; and everything provider-side about upstream network defense. The Cloudflare plan limits are a dated snapshot and will drift.

Next: [Detection, Wazuh and the landscape](Detection-and-Monitoring-Wazuh-and-the-Landscape.md), where the detect job is spread across real products.
