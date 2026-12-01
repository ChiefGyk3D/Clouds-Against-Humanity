# Rate limiting at every layer, part 3: Lab exercises 3 to 7

<!-- BEGIN GENERATED PAGE CONTENTS: rewritten from the page's own headings by scripts/gen_wiki_nav.py; edit the headings, not this block -->
**On this page:**

- [Hands-on: exercises 3 to 7 (from the free path of the original page)](#hands-on-exercises-3-to-7-from-the-free-path-of-the-original-page)
  - [Exercise 3: a client that sees 429 and Retry-After](#exercise-3-a-client-that-sees-429-and-retry-after)
  - [Exercise 4: connections, not requests](#exercise-4-connections-not-requests)
  - [Exercise 5: spoof `X-Forwarded-For`, then fix it](#exercise-5-spoof-x-forwarded-for-then-fix-it)
  - [Exercise 6: read the evidence, then try the limit safely](#exercise-6-read-the-evidence-then-try-the-limit-safely)
  - [Exercise 7: the firewall layer, in a private namespace](#exercise-7-the-firewall-layer-in-a-private-namespace)
<!-- END GENERATED PAGE CONTENTS -->

Part 3 of 4 of [Rate limiting at every layer: deciding what to count, and where](Rate-Limiting-at-Every-Layer.md): Exercises 3 to 7 on the lab: 429 and Retry-After, connections, spoofing, the evidence and the firewall layer.

Previous: [Each layer, and the lab setup](Rate-Limiting-at-Every-Layer-Part-2-Each-Layer-and-the-Lab-Setup.md) / Next: [Quota, threat model and claims](Rate-Limiting-at-Every-Layer-Part-4-Quota-Threat-Model-and-Claims.md)

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: the algorithm demos, the Nginx container lab, the namespace firewall lab and the per-key quota demo were run on Linux; the PowerShell, Docker, macOS and Windows versions, the Cloudflare rule and the DNS, HAProxy and fail2ban snippets were not run.** On **2026-10-22** the author ran every Bash and Python command in the free path on a Debian-based Linux machine with Python 3.13, curl 8.21.0, Podman 5.4.2 (rootless), the `nginx:1.30.6-alpine` image and nftables 1.1.3, and pasted trimmed output from those runs. **Not run:** every PowerShell script (there was no PowerShell on the machine; they are written from Microsoft's documentation and marked **est.**), anything on Docker, Docker Desktop, macOS or Windows, the optional own-account path, and the configuration snippets for HAProxy, BIND, Unbound and fail2ban (they are read from each project's manual and are examples of shape, not tested setups). Vendor and standards claims were read on **2026-10-22**; the [claims register](Rate-Limiting-at-Every-Layer-Part-4-Quota-Threat-Model-and-Claims.md#claims-register) says what was read and what was run. Anything not in that register is general knowledge and marked **est.** where it matters. Rate limiting is a place where products change plan limits and defaults often, so treat every number taken from a vendor page as a snapshot.

> **Prerequisites.** A terminal and `curl` ([The terminal and your first script](Terminal-and-Your-First-Script.md)); Python 3 for the demos. For the Nginx lab, Podman or Docker on a machine you own. For the namespace lab, Linux. You do not need an account, a domain or any money. About 2 hours for the reading and the free exercises (est.).

## Hands-on: exercises 3 to 7 (from the free path of the original page)

### Exercise 3: a client that sees 429 and Retry-After

First, a small client. Save as `hits.sh`, then `chmod +x hits.sh`. It sends `COUNT` requests one after another and prints each status, then the `Retry-After` of the last `429`.

```bash
#!/usr/bin/env bash
# hits.sh URL COUNT [EXTRA curl args...]  - sends COUNT requests back to back, prints one status per request,
# then the Retry-After header of the last 429 (if any). Loopback lab use only.
url=$1; n=$2; shift 2
codes=(); ra=""
for ((i = 0; i < n; i++)); do
  out=$(curl -s -o /dev/null -D - -w '%{http_code}' "$@" "$url")
  code=${out: -3}
  codes+=("$code")
  [[ $code == 429 ]] && ra=$(grep -i '^retry-after:' <<<"$out" | tr -d '\r')
done
echo "${codes[*]}"
[[ -n $ra ]] && echo "last 429 carried: $ra"
exit 0
```

PowerShell (**est.**, PowerShell 7), `hits.ps1`:

```powershell
# hits.ps1 URL [COUNT]  - sends COUNT requests back to back, prints one status per request,
# then the Retry-After of the last 429 (if any). Needs PowerShell 7 (-SkipHttpErrorCheck). Loopback lab use only.
param([Parameter(Mandatory)][string]$Url, [int]$Count = 8)
$codes = @(); $ra = ''
for ($i = 0; $i -lt $Count; $i++) {
    $r = Invoke-WebRequest -Uri $Url -SkipHttpErrorCheck -UseBasicParsing
    $codes += [int]$r.StatusCode
    if ($r.StatusCode -eq 429 -and $r.Headers.ContainsKey('Retry-After')) {
        $ra = 'Retry-After: ' + ($r.Headers['Retry-After'] -join ',')
    }
}
$codes -join ' '
if ($ra) { "last 429 carried: $ra" }
```

**Predict.** `/strict` allows 2 requests a second with **no burst**. If you send 8 requests back to back, how many get `200`? Then `/burst` (burst of 4, `nodelay`): how many? Then `/smooth` (burst of 4, **with** delay), sent one after the other: how many `429`s?

**Do.**

```bash
./hits.sh http://127.0.0.1:8080/strict 8; sleep 3
./hits.sh http://127.0.0.1:8080/burst  8; sleep 3
./hits.sh http://127.0.0.1:8080/smooth 8
```

(PowerShell: `.\hits.ps1 http://127.0.0.1:8080/strict 8`, and so on, with `Start-Sleep 3` between.)

**Check.** On 2026-10-22:

```text
200 429 429 429 429 429 429 429
last 429 carried: Retry-After: 1
200 200 200 200 200 429 429 429
last 429 carried: Retry-After: 1
200 200 200 200 200 200 200 200
```

- `/strict`: one request passes, the rest are refused. With no burst, the second request in the same half-second is already too fast.
- `/burst`: five pass (the one allowed, plus a burst of four) and the rest are refused, immediately. That is `nodelay`.
- `/smooth`: all eight pass, and the whole run takes about three and a half seconds. Nginx **delayed** the excess requests to hold the 2-per-second pace instead of refusing them, and because this client waits for each answer before sending the next, it never has more than the burst waiting. A client that sends them **at the same time** is refused:

```bash
seq 8 | xargs -P 8 -I{} curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8080/smooth | sort | uniq -c
```

Expect about five `200`s (the first immediately, then four paced half a second apart) and about three `429`s (the pace and the burst setting decide the exact split; I got five and three). The difference between sequential and parallel clients is exactly why concurrency limits exist.

The `Retry-After: 1` is there because the lab's config added it. The server did not have to; RFC 6585 says it MAY. Check what your own tools do if it is missing.

**Now the polite client.** Save as `polite.sh`. It waits for the number of seconds the server asked for, adds a little random jitter, and tries again.

```bash
#!/usr/bin/env bash
# polite.sh URL COUNT - gets URL COUNT times. On a 429 it waits for the Retry-After the server sent
# (plus a little random jitter so many clients do not all return at the same instant), then tries again.
url=$1; want=$2; got=0; tries=0; waited=0
while ((got < want)); do
  out=$(curl -s -o /dev/null -D - -w '%{http_code}' "$url"); code=${out: -3}; tries=$((tries + 1))
  if [[ $code == 200 ]]; then
    got=$((got + 1))
  elif [[ $code == 429 ]]; then
    ra=$(grep -i '^retry-after:' <<<"$out" | tr -d '\r' | awk '{print $2}')
    ra=${ra:-1}                                          # no header: fall back to one second
    nap=$(awk -v r="$ra" -v j="$RANDOM" 'BEGIN { printf "%.2f", r + (j % 100) / 400 }')
    waited=$(awk -v w="$waited" -v n="$nap" 'BEGIN { printf "%.2f", w + n }')
    sleep "$nap"
  else
    echo "unexpected status $code" >&2; exit 1
  fi
done
echo "got $got successes in $tries tries, slept $waited s in total"
```

PowerShell (**est.**), `polite.ps1`:

```powershell
# polite.ps1 URL [WANT] - gets URL until it has WANT successes. On a 429 it waits for the Retry-After the
# server sent (seconds form only) plus a little random jitter, then tries again. Needs PowerShell 7.
param([Parameter(Mandatory)][string]$Url, [int]$Want = 6)
$got = 0; $tries = 0; $slept = 0.0
while ($got -lt $Want) {
    $r = Invoke-WebRequest -Uri $Url -SkipHttpErrorCheck -UseBasicParsing; $tries++
    if ($r.StatusCode -eq 200) { $got++ }
    elseif ($r.StatusCode -eq 429) {
        $ra = 1.0                                       # no usable header: fall back to one second
        if ($r.Headers.ContainsKey('Retry-After')) { [void][double]::TryParse(($r.Headers['Retry-After'] -join ''), [ref]$ra) }
        $nap = $ra + (Get-Random -Minimum 0.0 -Maximum 0.25)
        $slept += $nap
        Start-Sleep -Milliseconds ([int]($nap * 1000))
    }
    else { throw "unexpected status $($r.StatusCode)" }
}
"got $got successes in $tries tries, slept $([math]::Round($slept, 2)) s in total"
```

```bash
./polite.sh http://127.0.0.1:8080/strict 6
```

On 2026-10-22 it printed `got 6 successes in 11 tries, slept 5.65 s in total`; yours will differ by a try or two because of the jitter and the timing. It waits as asked instead of hammering. It handles only the number-of-seconds form of `Retry-After` (the HTTP-date form falls back to one second here); a real client library handles both. Compare the 11 tries with a client that ignores the header and retries at once: it would send hundreds in the same five seconds, all refused, all costing the server work.

**Undo.** Nothing to undo; the limiter forgets within seconds.

### Exercise 4: connections, not requests

A client that sends nothing fast but holds connections open uses up the server differently. `/slow` serves a 20 KB file at 2 KB a second (about ten seconds a request) and allows 2 connections per address; `/free` is the same file with no connection limit.

**Predict.** Start four slow downloads at once on `/slow`, then four on `/free`. How many of each are refused?

**Do.**

```bash
for i in 1 2 3 4; do curl -s -o /dev/null -m 4 -w "slow$i %{http_code}\n" http://127.0.0.1:8080/slow & done; wait
for i in 1 2 3 4; do curl -s -o /dev/null -m 4 -w "free$i %{http_code}\n" http://127.0.0.1:8080/free & done; wait
```

(`-m 4` stops each after four seconds so you do not wait ten. PowerShell, **est.**: `1..4 | ForEach-Object -Parallel { (Invoke-WebRequest http://127.0.0.1:8080/slow -SkipHttpErrorCheck -TimeoutSec 4).StatusCode }` may be cut off by the timeout before it returns; use WSL or Git Bash for this one.)

**Check.** Two of the four `/slow` calls got `429` and two got `200`; all four `/free` calls got `200` (the order of the lines varies). A request-rate limit would not have caught this: each client made one request. The manual's rule that a connection is counted only once its header has been read matters: a client that opens a connection and sends nothing is **not yet counted** by `limit_conn`, which is why timeouts for slow headers also matter (est.: Nginx has separate timeout settings for that; none are used in this lab).

**Undo.** Nothing.

### Exercise 5: spoof `X-Forwarded-For`, then fix it

The lab has an "application" that sits behind the proxy on port 8080 in two forms. `/naive/` counts by the **leftmost** address in `X-Forwarded-For`, which the client can write. `/fixed/` trusts the header only on a connection from the proxy (`set_real_ip_from 127.0.0.1`) and takes the **last** address, the one the proxy appended. Ports 8081 and 8082 are two "fixed" applications that you can reach **directly**, as if someone left the origin open: 8081 trusts only the proxy's address; 8082 trusts everyone (`set_real_ip_from 0.0.0.0/0`), which is the classic mistake.

Save the script as `spoof.sh`. It sends ten requests honestly, waits three seconds, then sends ten more with a different made-up `X-Forwarded-For` each time (addresses from the documentation range 203.0.113.0/24, [RFC 5737](https://www.rfc-editor.org/rfc/rfc5737.txt)).

```bash
#!/usr/bin/env bash
# spoof.sh URL  - 10 quick requests to URL, once honest and once with a different
# made-up X-Forwarded-For on every request (documentation addresses, RFC 5737). Prints the status codes.
base=$1
honest=(); spoofed=()
for i in $(seq 1 10); do
  honest+=("$(curl -s -o /dev/null -w '%{http_code}' "$base")")
done
sleep 3                                   # let the limiter forget the honest burst
for i in $(seq 1 10); do
  spoofed+=("$(curl -s -o /dev/null -w '%{http_code}' -H "X-Forwarded-For: 203.0.113.$i" "$base")")
done
echo "honest : ${honest[*]}"
echo "spoofed: ${spoofed[*]}"
```

PowerShell (**est.**), `spoof.ps1`:

```powershell
# spoof.ps1 URL  - 10 quick requests to URL, once honest and once with a different made-up
# X-Forwarded-For on every request (documentation addresses, RFC 5737). Needs PowerShell 7.
param([Parameter(Mandatory)][string]$Url)
function Get-Code([hashtable]$Headers) {
    [int](Invoke-WebRequest -Uri $Url -Headers $Headers -SkipHttpErrorCheck -UseBasicParsing).StatusCode
}
$honest  = 1..10 | ForEach-Object { Get-Code @{} }
Start-Sleep -Seconds 3                          # let the limiter forget the honest burst
$spoofed = 1..10 | ForEach-Object { Get-Code @{ 'X-Forwarded-For' = "203.0.113.$_" } }
"honest : $($honest -join ' ')"
"spoofed: $($spoofed -join ' ')"
```

**Predict.** Which of the four targets lets the spoofer through?

**Do.**

```bash
chmod +x spoof.sh
for u in http://127.0.0.1:8080/naive/ http://127.0.0.1:8080/fixed/ http://127.0.0.1:8081/ http://127.0.0.1:8082/; do
  echo "$u"; ./spoof.sh "$u"; sleep 3
done
```

**Check.** On 2026-10-22:

```text
http://127.0.0.1:8080/naive/
honest : 200 429 429 429 429 429 429 429 429 429
spoofed: 200 200 200 200 200 200 200 200 200 200
http://127.0.0.1:8080/fixed/
honest : 200 429 429 429 429 429 429 429 429 429
spoofed: 200 429 429 429 429 429 429 429 429 429
http://127.0.0.1:8081/
honest : 200 429 429 429 429 429 429 429 429 429
spoofed: 200 429 429 429 429 429 429 429 429 429
http://127.0.0.1:8082/
honest : 200 429 429 429 429 429 429 429 429 429
spoofed: 200 200 200 200 200 200 200 200 200 200
```

- **Naive** (counts the client-written value): ten different lies, ten fresh counters, no limit at all.
- **Fixed behind the proxy**: the proxy appended the true connection address on the right, the application trusted only that, and the lies did nothing.
- **Direct, trusting only the proxy (8081)**: the connection did not come from `127.0.0.1`, so the header was ignored and the spoof failed. This is the point of listing the trusted proxy by address.
- **Direct, trusting everyone (8082)**: the application believed the header from the world, and the spoof worked. Same code as the fixed one, one wrong trust list.

An honest limit on the container's own view: the container's port forwarding makes every request appear to come from one private address (the log shows it), so in this lab all "clients" share one counter. That is itself the NAT problem from earlier. Read the log (next exercise) to see both views. In the pasted logs on this page I replaced that private address with `192.0.2.10`; yours will show your runtime's own address, and with Docker it will be a different one (est.).

**Undo.** Nothing to undo; wait three seconds between runs.

### Exercise 6: read the evidence, then try the limit safely

Everything the limiter did is in the container's log. Count refusals and see who and when.

```bash
$RT logs rllab 2>&1 | grep -c -- 'limit=REJECTED'
$RT logs rllab 2>&1 | grep -- 'limit=REJECTED' | awk '{print substr($1,1,16)}' | sort | uniq -c    # per minute
$RT logs rllab 2>&1 | grep -- 'limit=REJECTED' | awk '{print $2}' | sort | uniq -c                  # per key (address)
$RT logs rllab 2>&1 | grep -- 'xff="203' | tail -3
```

PowerShell (**est.**):

```powershell
(& $RT logs rllab 2>&1 | Select-String 'limit=REJECTED').Count
& $RT logs rllab 2>&1 | Select-String 'limit=REJECTED' | ForEach-Object { $_.Line.Substring(0,16) } | Group-Object | Select-Object Count, Name
```

You will see log lines of this shape (the address replaced with `192.0.2.10`):

```text
2026-10-22T21:19:08+00:00 192.0.2.10 xff="203.0.113.9" GET /fixed/ -> 429 limit=-
2026-10-22T21:19:08+00:00 192.0.2.10 xff="203.0.113.10, 192.0.2.10" GET /ok.txt -> 429 limit=REJECTED
```

The first line is the **proxy's** view: it answered `429` because the application behind it did, and it did not itself limit (`limit=-`). The second is the **application's** view: its limiter refused (`limit=REJECTED`), and the header it saw was the client's lie followed by the address the proxy appended. This is also the evidence that shows spoofing: a header in which the first value is not a plausible client. Detection from this: alert when `xff` begins with a value that is not the connection address and the same connection address is refused many times.

**Dry run.** The `/dry` path has the same limit as `/strict` and `limit_req_dry_run on`. Send five requests:

```bash
sleep 3; ./hits.sh http://127.0.0.1:8080/dry 5
$RT logs rllab 2>&1 | grep '/dry' | grep -v warn | tail -3
```

All five return `200`, and the log says `limit=REJECTED_DRY_RUN` for the four that **would** have been refused. This is how to try a limit on live traffic without risking a real user: watch what it would block, adjust, and only then turn it on.

**Undo.** Nothing. To remove the lab, run the teardown line from the [lab setup](Rate-Limiting-at-Every-Layer-Part-2-Each-Layer-and-the-Lab-Setup.md#setup-for-the-nginx-lab-files-and-a-container).

### Exercise 7: the firewall layer, in a private namespace

A Linux **network namespace** is a private copy of the networking: its own interfaces, routing table, firewall rules and many kernel network settings. `unshare -rn` gives your command a new user namespace (you appear as root inside it, with no real privileges outside) and a new network namespace that has only a loopback interface, switched off. Rules you add there exist only inside it and vanish when the command ends; they never touch the host's firewall. Nothing leaves the namespace, because it has no network connection to anywhere.

This needs a Linux with unprivileged user namespaces enabled. Some distributions restrict them (Ubuntu 24.04 does by default through AppArmor, est.); if `unshare -rn true` fails, you can read this exercise instead, or run it inside a throwaway virtual machine. It is Linux only; on Windows, WSL 2 should work (est., not tried). Windows PowerShell has no equivalent here.

**nftables.** Save as `nsdemo.sh`, `chmod +x nsdemo.sh`, and run `unshare -rn ./nsdemo.sh nft`. The same script takes `ipt` for the iptables version below.

```bash
#!/usr/bin/env bash
# nsdemo.sh nft|ipt - runs INSIDE `unshare -rn`: a private network namespace with only its own loopback.
# Rules added here vanish when this script exits and never touch the host's real firewall.
set -u
case ${1:-nft} in nft | ipt) ;; *) echo "usage: nsdemo.sh nft|ipt" >&2; exit 2 ;; esac
ip link set lo up
python3 -I - <<'PY' &
import socket
s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("127.0.0.1", 9000)); s.listen(64)
while True:
    c, _ = s.accept(); c.close()
PY
srv=$!
sleep 0.5
try() {   # open N connections as fast as possible (0.3 s timeout each); print how many got through
  python3 -I - "$1" <<'PY'
import socket, sys
n, ok = int(sys.argv[1]), 0
for _ in range(n):
    s = socket.socket(); s.settimeout(0.3)
    try:
        s.connect(("127.0.0.1", 9000)); ok += 1
    except OSError:
        pass
    finally:
        s.close()
print(f"{ok} of {n} connections got through")
PY
}
echo "--- before any rule"; try 12
case ${1:-nft} in
  nft)
    nft -f - <<'NFT'
table inet lab {
  set rate_new { type ipv4_addr; flags dynamic; timeout 60s; }
  chain input {
    type filter hook input priority 0; policy accept;
    iifname "lo" tcp dport 9000 ct state new add @rate_new { ip saddr limit rate over 5/second burst 3 packets } counter drop
  }
}
NFT
    show() { nft list chain inet lab input | grep counter; } ;;
  ipt)
    iptables -A INPUT -i lo -p tcp --dport 9000 -m conntrack --ctstate NEW \
      -m hashlimit --hashlimit-above 5/second --hashlimit-burst 3 --hashlimit-mode srcip --hashlimit-name lab -j DROP
    show() { iptables -L INPUT -v -n | tail -2; } ;;
esac
echo "--- rule: more than 5 new connections per second per source address (burst 3) are dropped"; try 12
echo "--- the counter the rule kept:"; show
kill "$srv" 2>/dev/null
```

**Predict.** Twelve connections, as fast as one program can open them, to a listener on port 9000. Before the rule: how many get through? After a rule that drops new connections over 5 a second per source address, with a burst of 3?

**Check.** On 2026-10-22, three runs in a row printed the same:

```text
--- before any rule
12 of 12 connections got through
--- rule: more than 5 new connections per second per source address (burst 3) are dropped
8 of 12 connections got through
--- the counter the rule kept:
    ... limit rate over 5/second burst 3 packets } counter packets 4 bytes 240 drop
```

Eight got through and four were dropped, and the counter says four packets were dropped. I did not derive the exact arithmetic of "8" from the kernel's rules (it is the rate plus the burst plus timing, est.); the pattern is the point: a burst up to the allowance passes, the rest are cut. A dropped SYN gives the client no answer at all, so each of the four waited out its timeout. That silence is different from the `429` a web layer sends. The firewall cannot send a polite reason.

**iptables.** The same limit written with `hashlimit`, the older tool (on modern systems `iptables` is often a front end for nftables; mine reported `iptables v1.8.11 (nf_tables)`). Run `unshare -rn ./nsdemo.sh ipt`. Result on 2026-10-22: `12 of 12`, then `8 of 12`, and the rule's counter listing showed `4` packets dropped, with `limit: above 5/sec burst 3 mode srcip`.

**SYN cookies and the kernel's limits.** Save as `syn.sh`, run `unshare -rn ./syn.sh`. It reads the kernel's own settings and then floods a listener that never accepts, and shows the counters.

```bash
#!/usr/bin/env bash
# syn.sh - runs INSIDE `unshare -rn`, so every setting below belongs to this private namespace only.
# A listener that never calls accept(), then 20 quick connection attempts, with the kernel's own counters
# before and after. Run 1 uses the default (syncookies only when the SYN queue overflows); run 2 sets
# tcp_syncookies=2 (always send cookies), which the kernel documentation offers as a way to test.
ip link set lo up
echo "tcp_syncookies      = $(cat /proc/sys/net/ipv4/tcp_syncookies)"
echo "tcp_max_syn_backlog = $(cat /proc/sys/net/ipv4/tcp_max_syn_backlog)"
echo "somaxconn           = $(cat /proc/sys/net/core/somaxconn)"
if [[ -r /proc/sys/net/netfilter/nf_conntrack_max ]]; then
  echo "nf_conntrack_max    = $(cat /proc/sys/net/netfilter/nf_conntrack_max)"
else
  echo "nf_conntrack_max    : not available in this namespace"
fi
flood() {   # flood PORT BACKLOG
python3 -I - "$1" "$2" <<'PY'
import socket, sys, time
port, backlog = int(sys.argv[1]), int(sys.argv[2])
def counters():
    lines = open("/proc/net/netstat").read().splitlines()
    for h, v in zip(lines[::2], lines[1::2]):
        if h.startswith("TcpExt:"):
            d = dict(zip(h.split()[1:], map(int, v.split()[1:])))
            return {k: d[k] for k in ("ListenOverflows", "SyncookiesSent", "SyncookiesRecv") if k in d}
srv = socket.socket(); srv.bind(("127.0.0.1", port)); srv.listen(backlog)    # never accepted
before = counters()
clients = []
for _ in range(20):
    c = socket.socket(); c.setblocking(False)
    try: c.connect(("127.0.0.1", port))
    except BlockingIOError: pass
    clients.append(c)
time.sleep(0.5)
print("  before:", before); print("  after :", counters())
PY
}
echo "run 1: default syncookies, listen backlog 1";  flood 9100 1
sysctl -qw net.ipv4.tcp_syncookies=2
echo "run 2: tcp_syncookies=2, listen backlog 128";  flood 9101 128
```

On 2026-10-22:

```text
tcp_syncookies      = 1
tcp_max_syn_backlog = 2048
somaxconn           = 4096
nf_conntrack_max    = 262144
run 1: default syncookies, listen backlog 1
  before: {'ListenOverflows': 0, 'SyncookiesSent': 0, 'SyncookiesRecv': 0}
  after : {'ListenOverflows': 18, 'SyncookiesSent': 0, 'SyncookiesRecv': 0}
run 2: tcp_syncookies=2, listen backlog 128
  before: {'ListenOverflows': 18, 'SyncookiesSent': 0, 'SyncookiesRecv': 0}
  after : {'ListenOverflows': 18, 'SyncookiesSent': 20, 'SyncookiesRecv': 20}
```

Read this carefully, because it surprised me. In run 1, a listener with a tiny accept queue (backlog 1) overflowed (18 `ListenOverflows`), but **no SYN cookies were sent**: the kernel's documentation says cookies are sent when the **SYN backlog** overflows, and that is a different queue, sized by `tcp_max_syn_backlog` (2048 here), not by the program's `listen` call. A full accept queue just drops. In run 2, setting `tcp_syncookies=2` (the documentation's way "to test which effects syncookies have to your network connections") made the kernel send a cookie for every connection: `SyncookiesSent` and `SyncookiesRecv` both went to 20, which means the cookies worked as designed, because each client's final ACK validated and rebuilt the connection with nothing stored in between. The settings printed are this namespace's; yours will differ. `nf_conntrack_max` was readable here; it may not be on your system (est.).

**Undo.** Nothing: the namespace, its rules and its sysctl change ended with each command. Run `sudo nft list ruleset` on the host if you want proof that nothing changed there (it needs your password; I did not run it as root for this page).
