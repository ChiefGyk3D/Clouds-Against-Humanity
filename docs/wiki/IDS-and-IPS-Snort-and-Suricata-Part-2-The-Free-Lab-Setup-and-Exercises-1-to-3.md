# IDS and IPS: Snort and Suricata, part 2: The free lab setup and exercises 1 to 3

<!-- BEGIN GENERATED PAGE CONTENTS: rewritten from the page's own headings by scripts/gen_wiki_nav.py; edit the headings, not this block -->
**On this page:**

- [Free path: a sensor on your own computer, offline](#free-path-a-sensor-on-your-own-computer-offline)
  - [Ground rules](#ground-rules)
  - [Where the Suricata comes from, and how far to trust it](#where-the-suricata-comes-from-and-how-far-to-trust-it)
  - [Setup](#setup)
  - [Exercise 1: check your tools, pull the image, prove it is offline](#exercise-1-check-your-tools-pull-the-image-prove-it-is-offline)
  - [Exercise 2: build the capture, and read it before Suricata does](#exercise-2-build-the-capture-and-read-it-before-suricata-does)
  - [Exercise 3: run the rules and read the alert](#exercise-3-run-the-rules-and-read-the-alert)
<!-- END GENERATED PAGE CONTENTS -->

Part 2 of 4 of [IDS and IPS: Snort and Suricata](IDS-and-IPS-Snort-and-Suricata.md): the free path: ground rules, the lab files, then Exercises 1 to 3, checking your tools, building the capture and running the rules.

Previous: [Concepts, engines, rules and tuning](IDS-and-IPS-Snort-and-Suricata-Part-1-Concepts-Engines-Rules-and-Tuning.md) / Next: [Exercises 4 to 8: breaking, tuning and evading](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md)

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: the Suricata exercises were run once on Linux, offline, in a container; everything else was not.** On **2026-10-22** the author ran every Bash command and Python script in Exercises 1 to 8 ([Exercises 1 to 3](IDS-and-IPS-Snort-and-Suricata-Part-2-The-Free-Lab-Setup-and-Exercises-1-to-3.md#free-path-a-sensor-on-your-own-computer-offline), then [Exercises 4 to 8](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#free-path-continued-exercises-4-to-8-from-the-free-path-section-of-the-original-page)) on a Debian-based Linux machine as an ordinary user, with no `sudo`, using Suricata **8.0.7** from a container image under rootless Podman (the container had no network), Python 3, `tcpdump` and `tshark`. The output pasted in those exercises is trimmed from those runs. **Not run:** every PowerShell command (written from the Podman and PowerShell documentation, marked **est.**), anything on Windows or macOS, Docker (the commands are the same shape, but I did not run them), **Snort** in any version (the Snort rule shown is **est.**), a live capture on a network interface, an in-line (IPS) setup on any machine, the Emerging Threats Open ruleset (I read its pages and license; I did not download the rules), Wazuh, pfSense, OPNsense, any cloud traffic mirror, and TLS inspection. Those parts are written from each project's own pages, listed in the [claims register](IDS-and-IPS-Snort-and-Suricata-Part-4-Live-Sensor-Threat-Model-the-Loop-and-Claims.md#claims-register), and say so where it matters. Versions change; trust your terminal over this page.

> **Prerequisites.** You can open a terminal and run a command ([The terminal and your first script](Terminal-and-Your-First-Script.md)), you know what a port, TCP and a firewall rule are ([Networking basics](Networking-Basics-for-This-Project.md)), and you have read what a log, a rule and a false positive are ([Logs, SIEM and detection basics](Logs-SIEM-and-Detection-Basics.md#rules-baselines-and-the-two-ways-to-be-wrong)). For the hands-on part: Python 3, `tcpdump` or `tshark` (to look at the capture), and Podman or rootless Docker (to run Suricata without installing it). About four hours for the reading and the free exercises (est.).

## Free path: a sensor on your own computer, offline

Everything here runs on your computer, reads a capture file you build yourself, and sends nothing anywhere. It costs nothing but disk space and a few minutes of CPU. The reading in [part 1](IDS-and-IPS-Snort-and-Suricata-Part-1-Concepts-Engines-Rules-and-Tuning.md) is the free path too; this part is the practice.

### Ground rules

1. **A capture file, not a wire.** Suricata reads `lab.pcap`, a file. It does not sniff your home or work network, and neither should you "to see what is there". Other people's traffic is theirs, and the packets you did not make may hold passwords. One exercise ([Exercise 7](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#exercise-7-optional-capture-your-own-loopback-traffic), optional) captures traffic on your own loopback interface (`127.0.0.1`), which never leaves your computer.
2. **The container has no network.** Every run uses `--network none`: the container gets a loopback interface and nothing else (Exercise 1 proves it). The Docker or Podman socket is never mounted, and the only folder shared is the lab folder.
3. **Documentation addresses.** The capture uses `192.0.2.0/24` and `198.51.100.0/24` ([RFC 5737](https://www.rfc-editor.org/rfc/rfc5737)), ranges reserved for examples, and `example.com`. No real host is involved.
4. **A pcap is data.** A real capture holds everything that crossed the wire. Delete `.pcap` files you no longer need, and never post one.
5. **No `sudo`, no system packages.** Nothing here installs software on your machine except pulling one container image.

### Where the Suricata comes from, and how far to trust it

You do not need to install Suricata on your machine. The exercises run the **8.0.7** release from the container image `docker.io/jasonish/suricata:8.0.7`. About that name, honestly: it is published by Jason Ish, who appears among the top contributors to the `OISF/suricata` repository on GitHub (the contributors list, read 2026-10-22). The Suricata documentation I read does not link to it, so I cannot call it the project's official image. Its README says tags follow Suricata versions and that the image is also on `quay.io` and `ghcr.io` ([README](https://github.com/jasonish/docker-suricata), read 2026-10-22). If that is not enough trust for you, the project's own routes are in its [install guide](https://docs.suricata.io/en/suricata-8.0.7/install.html): your distribution's package, the OISF packages for Ubuntu, Debian-family and RPM systems, or building the signed source from [suricata.io](https://suricata.io/download/). Do that in a disposable virtual machine and replace the `podman run` line in `run.sh` with a `suricata` command; every other file stays the same. A version tag is better than `latest` but it is still a mutable registry label: a later pull of `8.0.7` could in principle return different bytes. This lesson does not verify a signature (I did not find a published one). What it does instead: Exercise 1 has you record the image's digest after the pull, and `run.sh` takes an `IMAGE` variable so you can run by that digest (`docker.io/jasonish/suricata@sha256:...`) and know every later run uses the same bytes. The container has no network, no socket and only the lab folder mounted, which limits what a swapped image could reach; it is still third-party code, so do not mount anything else. For stronger assurance, use one of the project's own routes above.

Runtime note: the wrappers use Podman by default; set `RUNTIME=docker` (Bash) or `$env:RUNTIME = 'docker'` (PowerShell) to use rootless Docker instead (**est.**, not run).

Rootless Podman note: the Suricata security page says "Suricata will not work with rootless Podman" for live capture, because it needs privileges to open a network interface. Reading a file needs none of that, and the exercises ran this way. Rootless Docker should behave the same (**est.**, not run). A normal (rootful) Docker would write root-owned output files; use Podman or rootless Docker.

### Setup

```bash
mkdir -p ~/ids-lab && cd ~/ids-lab
```

PowerShell (**est.**):

```powershell
New-Item -ItemType Directory -Force $HOME\ids-lab | Out-Null
Set-Location $HOME\ids-lab
```

Save these files in that folder. The Python scripts use only the standard library and run the same on Linux, macOS and Windows.

**`make_pcap.py`** builds the capture by hand: Ethernet, IP and TCP headers with real checksums, a three-way handshake, one HTTP request and response per connection. It holds one ordinary page request, one request for the path our first rule watches for, and twelve health-check requests from a made-up monitoring system.

```python
#!/usr/bin/env python3
# make_pcap.py - writes lab.pcap, a SYNTHETIC capture built from scratch with the standard library.
# Nothing in it came from a real network. Addresses are RFC 5737 documentation ranges.
# It holds three kinds of web traffic between made-up hosts:
#   1. one ordinary page request from 192.0.2.10
#   2. one request for /cah-lab/probe from 192.0.2.10 (the thing our first rule looks for)
#   3. twelve /healthcheck requests from 192.0.2.50, a pretend monitoring system (the noisy one)
import struct, sys

# "python3 -I make_pcap.py" writes lab.pcap. "python3 -I make_pcap.py case" writes lab-case.pcap, which holds
# only the probe request with its path in capital letters (used in the Evade step).
VARIANT = sys.argv[1] if len(sys.argv) > 1 else ""

SERVER_IP, SERVER_MAC = "198.51.100.20", "02:00:00:00:00:02"
CLIENT_MAC = "02:00:00:00:00:01"

def mac(s): return bytes(int(x, 16) for x in s.split(":"))
def ip4(s): return bytes(int(x) for x in s.split("."))

def csum(data):
    if len(data) % 2: data += b"\x00"
    total = sum(struct.unpack("!%dH" % (len(data) // 2), data))
    while total >> 16: total = (total & 0xFFFF) + (total >> 16)
    return (~total) & 0xFFFF

def frame(src, dst, sport, dport, seq, ack, flags, payload, ident):
    tcp = struct.pack("!HHIIBBHHH", sport, dport, seq, ack, 5 << 4, flags, 64240, 0, 0)
    pseudo = ip4(src) + ip4(dst) + struct.pack("!BBH", 0, 6, len(tcp) + len(payload))
    c = csum(pseudo + tcp + payload)
    tcp = tcp[:16] + struct.pack("!H", c) + tcp[18:]
    iph = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + len(tcp) + len(payload), ident, 0x4000, 64, 6, 0, ip4(src), ip4(dst))
    iph = iph[:10] + struct.pack("!H", csum(iph)) + iph[12:]
    smac, dmac = (CLIENT_MAC, SERVER_MAC) if dst == SERVER_IP else (SERVER_MAC, CLIENT_MAC)
    return mac(dmac) + mac(smac) + b"\x08\x00" + iph + tcp + payload

SYN, ACK, PSH, FIN = 0x02, 0x10, 0x08, 0x01
packets, clock, ident = [], [1700000000.0], [1]

def emit(data, dt=0.001):
    clock[0] += dt
    packets.append((clock[0], data))
    ident[0] += 1

def conversation(client, sport, request, response):
    c_seq, s_seq = 1000, 5000
    def c2s(flags, payload=b"", seq=None, ack=None):
        emit(frame(client, SERVER_IP, sport, 80, seq, ack, flags, payload, ident[0]))
    def s2c(flags, payload=b"", seq=None, ack=None):
        emit(frame(SERVER_IP, client, 80, sport, seq, ack, flags, payload, ident[0]))
    c2s(SYN, seq=c_seq, ack=0)
    s2c(SYN | ACK, seq=s_seq, ack=c_seq + 1)
    c2s(ACK, seq=c_seq + 1, ack=s_seq + 1)
    c2s(PSH | ACK, request, seq=c_seq + 1, ack=s_seq + 1)
    s2c(ACK, seq=s_seq + 1, ack=c_seq + 1 + len(request))
    s2c(PSH | ACK, response, seq=s_seq + 1, ack=c_seq + 1 + len(request))
    c2s(ACK, seq=c_seq + 1 + len(request), ack=s_seq + 1 + len(response))
    c2s(FIN | ACK, seq=c_seq + 1 + len(request), ack=s_seq + 1 + len(response))
    s2c(FIN | ACK, seq=s_seq + 1 + len(response), ack=c_seq + 2 + len(request))
    c2s(ACK, seq=c_seq + 2 + len(request), ack=s_seq + 2 + len(response))

def get(path, host="example.com", extra=""):
    return ("GET %s HTTP/1.1\r\nHost: %s\r\nUser-Agent: lab-client/1.0\r\n%sConnection: close\r\n\r\n" % (path, host, extra)).encode()

OK = b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: 3\r\nConnection: close\r\n\r\nok\n"

if VARIANT == "case":
    conversation("192.0.2.10", 40003, get("/CAH-LAB/PROBE?id=1"), OK)
    OUTFILE = "lab-case.pcap"
else:
    conversation("192.0.2.10", 40001, get("/index.html"), OK)
    clock[0] += 5
    conversation("192.0.2.10", 40002, get("/cah-lab/probe?id=1", extra="X-CAH-Lab: ids-exercise\r\n"), OK)
    for i in range(12):
        clock[0] += 5
        conversation("192.0.2.50", 41000 + i, get("/healthcheck", host="monitor.example.com"), OK)
    OUTFILE = "lab.pcap"

with open(OUTFILE, "wb") as f:
    f.write(struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1))   # classic pcap header, Ethernet
    for ts, data in packets:
        sec = int(ts); usec = int((ts - sec) * 1_000_000)
        f.write(struct.pack("<IIII", sec, usec, len(data), len(data)) + data)
print("wrote %s with %d packets" % (OUTFILE, len(packets)))
```

**`local.rules`** has our two rules. The first looks for a request whose path starts with `/cah-lab/probe`. The second is deliberately noisy: it fires on any request whose path contains `/healthcheck`, which a monitoring system makes every few seconds.

```text
# local.rules - our own rules. sids 1000000-1999999 are the range reserved for local use.
alert http any any -> any any (msg:"CAH LAB request for the probe path"; flow:established,to_server; http.uri; content:"/cah-lab/probe"; startswith; classtype:misc-activity; sid:1000001; rev:1;)
alert http any any -> any any (msg:"CAH LAB any request for a health check"; flow:established,to_server; http.uri; content:"/healthcheck"; classtype:misc-activity; sid:1000002; rev:1;)
```

**`run.sh`** runs Suricata over a capture inside the container. Read the flags once: `-r` reads the capture, `-S` loads only our rule file ("loaded exclusively, regardless of the rules set in the yaml"), `-l` is the output folder, `-k none` turns off checksum checks, `--set vars.address-groups.HOME_NET=...` sets `$HOME_NET` to our two documentation ranges, `--network none` and `--cap-drop all` shrink the container's powers (`dac_override` is added back because the image's configuration files are readable only by an account inside it).

```bash
#!/usr/bin/env bash
# run.sh RULES_FILE OUT_DIR [extra suricata args...]  - offline run over lab.pcap in a container with NO network.
set -u
rules=$1; out=$2; shift 2
mkdir -p "$out"
"${RUNTIME:-podman}" run --rm --network none --cap-drop all --cap-add dac_override --entrypoint suricata \
  -v "$PWD:/work:Z" -w /work "${IMAGE:-docker.io/jasonish/suricata:8.0.7}" \
  -c /etc/suricata/suricata.yaml -r "${PCAP:-lab.pcap}" -S "$rules" -l "$out" -k none \
  --set vars.address-groups.HOME_NET="[198.51.100.0/24,192.0.2.0/24]" "$@"
```

Make it executable with `chmod +x run.sh`. PowerShell (**est.**), save as `run.ps1`; it needs Podman for Windows (or Docker, see the runtime note), whose path mapping for the `-v` flag may differ from the Linux one:

```powershell
# run.ps1 RULES_FILE OUT_DIR [extra suricata args...] - offline run over lab.pcap (or $env:PCAP) in a container with NO network.
param([string]$Rules, [string]$Out)
$pcap = if ($env:PCAP) { $env:PCAP } else { 'lab.pcap' }
New-Item -ItemType Directory -Force $Out | Out-Null
$runtime = if ($env:RUNTIME) { $env:RUNTIME } else { 'podman' }
$image = if ($env:IMAGE) { $env:IMAGE } else { 'docker.io/jasonish/suricata:8.0.7' }
& $runtime run --rm --network none --cap-drop all --cap-add dac_override --entrypoint suricata `
  -v "${PWD}:/work:Z" -w /work $image `
  -c /etc/suricata/suricata.yaml -r $pcap -S $Rules -l $Out -k none `
  --set 'vars.address-groups.HOME_NET=[198.51.100.0/24,192.0.2.0/24]' @args
exit $LASTEXITCODE
```

**`summarize.py`** reads a run's output folder and prints what you need: how many rules loaded and how many failed, the alerts by rule and by source, and a few counters. With `--expect` it is a canary check: it exits 1 if a rule you listed did not alert.

```python
#!/usr/bin/env python3
# summarize.py OUT_DIR - count the alerts in OUT_DIR/eve.json by rule and by source, say how many rules loaded
# and how many failed, then print a few counters from OUT_DIR/stats.log. It reads JSON lines only; a line it
# cannot parse is counted and skipped, never run.
# With "--expect SID [SID ...]" it also exits 1 and says MISSING for any listed rule that did not alert: a canary check.
import json, os, sys, collections

out = sys.argv[1]
expect = [int(x) for x in sys.argv[3:]] if len(sys.argv) > 3 and sys.argv[2] == "--expect" else []
by_rule, by_src, bad, engines = collections.Counter(), collections.Counter(), 0, []
with open(os.path.join(out, "eve.json")) as f:
    for line in f:
        try:
            ev = json.loads(line)
        except ValueError:
            bad += 1
            continue
        if ev.get("event_type") == "stats":
            engines = ev["stats"]["detect"].get("engines", [])
        if ev.get("event_type") == "alert":
            a = ev["alert"]
            by_rule[(a["signature_id"], a["signature"])] += 1
            by_src[ev["src_ip"]] += 1
for e in engines:
    print("rules loaded: %d   rules FAILED to load: %d" % (e["rules_loaded"], e["rules_failed"]))
print("alerts by rule:")
for (sid, msg), n in sorted(by_rule.items()):
    print("  sid %-8s %3d  %s" % (sid, n, msg))
if not by_rule:
    print("  (none)")
print("alerts by source:", dict(by_src) or "(none)")
if bad:
    print("unparseable lines skipped:", bad)
want = ("decoder.pkts", "flow.total", "app_layer.flow.http", "detect.alert", "detect.alerts_suppressed")
print("stats.log (the last block, each counter's Total):")
seen = {}
with open(os.path.join(out, "stats.log")) as f:
    for line in f:
        parts = [p.strip() for p in line.split("|")]
        if len(parts) == 3 and parts[0] in want:
            seen[parts[0]] = parts[2]
for k in want:
    print("  %-26s %s" % (k, seen.get(k, "(not present)")))
missing = [sid for sid in expect if not any(k[0] == sid for k in by_rule)]
for sid in missing:
    print("MISSING: rule %d did not alert" % sid)
if expect:
    print("canary:", "FAILED" if missing else "ok")
sys.exit(1 if missing else 0)
```

### Exercise 1: check your tools, pull the image, prove it is offline

**Predict.** Which of `suricata`, `snort`, `tcpdump`, `tshark`, `podman` and `docker` do you already have? Will a container started with `--network none` be able to look up `example.com`?

**Do (Bash).**

```bash
which suricata snort tcpdump tshark podman docker
podman pull docker.io/jasonish/suricata:8.0.7
podman image inspect docker.io/jasonish/suricata:8.0.7 --format '{{.Digest}}'
podman run --rm --network none --entrypoint suricata docker.io/jasonish/suricata:8.0.7 --build-info | head -1
podman run --rm --network none --entrypoint sh docker.io/jasonish/suricata:8.0.7 -c 'cut -d: -f1 /proc/net/dev | tail -n +3; getent hosts example.com || echo "no name resolution"'
```

**Do (PowerShell, est.).**

```powershell
Get-Command suricata, snort, tcpdump, tshark, podman, docker -ErrorAction SilentlyContinue | Select-Object Name, Source
podman pull docker.io/jasonish/suricata:8.0.7
podman image inspect docker.io/jasonish/suricata:8.0.7 --format '{{.Digest}}'
podman run --rm --network none --entrypoint suricata docker.io/jasonish/suricata:8.0.7 --build-info | Select-Object -First 1
podman run --rm --network none --entrypoint sh docker.io/jasonish/suricata:8.0.7 -c 'cut -d: -f1 /proc/net/dev | tail -n +3; getent hosts example.com || echo "no name resolution"'
```

**Check.** On the machine where this was run, `suricata` and `snort` were not installed, so the answer to "which do I have" was `tcpdump`, `tshark`, `podman` and `docker` (on that machine `docker` was Podman's Docker-compatible command, not Docker). Write down the `sha256:...` digest the `image inspect` line prints and, if you want identical bytes on every rerun, `export IMAGE=docker.io/jasonish/suricata@<that digest>` (PowerShell: `$env:IMAGE = ...`) before the later exercises. If you use Docker, replace `podman` with `docker` in this exercise's commands. The last two commands printed:

```text
sha256:(a 64-character hash; yours is whatever you pulled)
This is Suricata version 8.0.7 RELEASE
    lo
no name resolution
```

One network interface (`lo`, loopback) and no name lookup: the container has no route to the internet and nothing outside can reach it. If you see more than `lo`, stop and find out why before you go on.

**Undo.** Nothing to undo. `podman rmi docker.io/jasonish/suricata:8.0.7` removes the image when you finish the lesson.

### Exercise 2: build the capture, and read it before Suricata does

**Predict.** How many HTTP requests are in the capture, and who sends them?

**Do (Bash).**

```bash
python3 -I make_pcap.py
tcpdump -nr lab.pcap 2>&1 | sed -n 1,4p
tshark -r lab.pcap -Y http.request -T fields -e ip.src -e http.request.uri 2>/dev/null | sort | uniq -c
```

**Do (PowerShell, est.).**

```powershell
python -I make_pcap.py
tshark -r lab.pcap -Y http.request -T fields -e ip.src -e http.request.uri | Sort-Object | Group-Object | Select-Object Count, Name
```

**Check.** The script says `wrote lab.pcap with 140 packets`. `tcpdump` shows the start of a TCP handshake (`Flags [S]`, then `[S.]`, then `[.]`) between `192.0.2.10` and `198.51.100.20`, with the first packet's time shown in your local time zone. `tshark` shows three kinds of request:

```text
      1 192.0.2.10	/cah-lab/probe?id=1
      1 192.0.2.10	/index.html
     12 192.0.2.50	/healthcheck
```

You can now say what Suricata ought to find before it finds it. Make a habit of this: **know the expected answer before you run the engine.** If you skip `tshark` and `tcpdump`, you can still go on, but you lose the independent check.

**Undo.** `rm lab.pcap` (PowerShell: `Remove-Item lab.pcap`). The script rebuilds an identical file.

### Exercise 3: run the rules and read the alert

**Predict.** Two rules, thirteen interesting requests. How many alerts, and for which rule?

**Do (Bash).**

```bash
chmod +x run.sh
./run.sh local.rules out; echo "run exit=$?"
python3 -I summarize.py out
sort out/fast.log | sed -n 1,2p
```

**Do (PowerShell, est.).**

```powershell
.\run.ps1 local.rules out; "run exit=$LASTEXITCODE"
python -I summarize.py out
Get-Content out\fast.log | Sort-Object | Select-Object -First 2
```

**Check.** The run prints four status lines and exits 0 (Suricata reported well under a second of work; the first start of a container takes longer). `summarize.py` prints:

```text
rules loaded: 2   rules FAILED to load: 0
alerts by rule:
  sid 1000001    1  CAH LAB request for the probe path
  sid 1000002   12  CAH LAB any request for a health check
alerts by source: {'192.0.2.50': 12, '192.0.2.10': 1}
stats.log (the last block, each counter's Total):
  decoder.pkts               140
  flow.total                 14
  app_layer.flow.http        14
  detect.alert               13
  detect.alerts_suppressed   (not present)
```

The `fast.log` file is the old one-line-per-alert format. The first two lines, sorted:

```text
11/14/2023-22:13:25.016998  [**] [1:1000001:1] CAH LAB request for the probe path [**] [Classification: Misc activity] [Priority: 3] {TCP} 192.0.2.10:40002 -> 198.51.100.20:80
11/14/2023-22:13:30.026998  [**] [1:1000002:1] CAH LAB any request for a health check [**] [Classification: Misc activity] [Priority: 3] {TCP} 192.0.2.50:41000 -> 198.51.100.20:80
```

Read the bracket `[1:1000001:1]`: generator id, `sid`, `rev`. Notice the date: 2023. In offline mode Suricata stamps an alert with the **packet's** time, and our script wrote packet times from November 2023. (Why `sort`? Suricata ran 8 worker threads, and alerts can reach the file out of time order. That is normal for a multi-threaded engine and the reason a SIEM sorts on the timestamp.)

Now `eve.json`, the format a SIEM reads. This prints the one alert for `/cah-lab/probe`, trimmed to its parts:

```bash
grep '"signature_id":1000001' out/eve.json | python3 -I -c "
import sys, json
e = json.loads(sys.stdin.readline())
print(json.dumps({k: e[k] for k in ('timestamp', 'flow_id', 'event_type', 'src_ip', 'src_port', 'dest_ip', 'dest_port', 'proto', 'app_proto')}))
print(json.dumps(e['alert']))
print(json.dumps(e['http']))"
```

```text
{"timestamp": "2023-11-14T22:13:25.016998+0000", "flow_id": 1454619519188515, "event_type": "alert", "src_ip": "192.0.2.10", "src_port": 40002, "dest_ip": "198.51.100.20", "dest_port": 80, "proto": "TCP", "app_proto": "http"}
{"action": "allowed", "gid": 1, "signature_id": 1000001, "rev": 1, "signature": "CAH LAB request for the probe path", "category": "Misc activity", "severity": 3}
{"hostname": "example.com", "url": "/cah-lab/probe?id=1", "http_user_agent": "lab-client/1.0", "http_content_type": "text/plain", "http_method": "GET", "protocol": "HTTP/1.1", "status": 200, "length": 3}
```

(`flow_id` is a different number on every run. The PowerShell twin is the same script: `Select-String '"signature_id":1000001' out\eve.json` finds the line, and any JSON tool reads it.) Three things to see. `"action": "allowed"` is the IDS saying it let the packet through, because it is not in line. `category` came from the rule's `classtype`. And the `http` object is context the engine parsed for you: that is what makes an alert useful to the person who reads it at 3 a.m.

**Undo.** `rm -r out`.
