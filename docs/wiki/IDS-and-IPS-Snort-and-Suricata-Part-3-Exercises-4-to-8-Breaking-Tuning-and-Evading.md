# IDS and IPS: Snort and Suricata, part 3: Exercises 4 to 8: breaking, tuning and evading

Part 3 of 4 of [IDS and IPS: Snort and Suricata](IDS-and-IPS-Snort-and-Suricata.md): Exercises 4 to 8: breaking the rule, tuning the false positive, reading the stats, a loopback capture and evading your own rule.

Previous: [The free lab setup and exercises 1 to 3](IDS-and-IPS-Snort-and-Suricata-Part-2-The-Free-Lab-Setup-and-Exercises-1-to-3.md) / Next: [The live sensor, threat model, the loop and the claims register](IDS-and-IPS-Snort-and-Suricata-Part-4-Live-Sensor-Threat-Model-the-Loop-and-Claims.md)

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: the Suricata exercises were run once on Linux, offline, in a container; everything else was not.** On **2026-10-22** the author ran every Bash command and Python script in Exercises 1 to 8 ([Exercises 1 to 3](IDS-and-IPS-Snort-and-Suricata-Part-2-The-Free-Lab-Setup-and-Exercises-1-to-3.md#free-path-a-sensor-on-your-own-computer-offline), then [Exercises 4 to 8](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#free-path-continued-exercises-4-to-8-from-the-free-path-section-of-the-original-page)) on a Debian-based Linux machine as an ordinary user, with no `sudo`, using Suricata **8.0.7** from a container image under rootless Podman (the container had no network), Python 3, `tcpdump` and `tshark`. The output pasted in those exercises is trimmed from those runs. **Not run:** every PowerShell command (written from the Podman and PowerShell documentation, marked **est.**), anything on Windows or macOS, Docker (the commands are the same shape, but I did not run them), **Snort** in any version (the Snort rule shown is **est.**), a live capture on a network interface, an in-line (IPS) setup on any machine, the Emerging Threats Open ruleset (I read its pages and license; I did not download the rules), Wazuh, pfSense, OPNsense, any cloud traffic mirror, and TLS inspection. Those parts are written from each project's own pages, listed in the [claims register](IDS-and-IPS-Snort-and-Suricata-Part-4-Live-Sensor-Threat-Model-the-Loop-and-Claims.md#claims-register), and say so where it matters. Versions change; trust your terminal over this page.

> **Prerequisites.** You can open a terminal and run a command ([The terminal and your first script](Terminal-and-Your-First-Script.md)), you know what a port, TCP and a firewall rule are ([Networking basics](Networking-Basics-for-This-Project.md)), and you have read what a log, a rule and a false positive are ([Logs, SIEM and detection basics](Logs-SIEM-and-Detection-Basics.md#rules-baselines-and-the-two-ways-to-be-wrong)). For the hands-on part: Python 3, `tcpdump` or `tshark` (to look at the capture), and Podman or rootless Docker (to run Suricata without installing it). About four hours for the reading and the free exercises (est.).

## Free path, continued: exercises 4 to 8 (from the Free path section of the original page)

### Exercise 4: break the rule, and see which breaks are loud

**Predict.** You will break the first rule three ways. For each, will Suricata complain, and will the run fail?

**Do (Bash).** First, a typo that makes the rule invalid: a missing semicolon after `classtype`.

```bash
sed 's/classtype:misc-activity; sid:1000001/classtype:misc-activity sid:1000001/' local.rules > broken1.rules
./run.sh broken1.rules out_t -T; echo "test exit=$?"
./run.sh broken1.rules out_b1; echo "run exit=$?"
python3 -I summarize.py out_b1 | sed -n 1,5p
./run.sh broken1.rules out_b1f --set engine.init-failure-fatal=yes; echo "run exit=$?"
```

Second, a rule that contradicts itself (a request path in a message that goes to the client):

```bash
sed '2s/to_server/to_client/' local.rules > broken2.rules
./run.sh broken2.rules out_b2 >/dev/null; echo "run exit=$?"
python3 -I summarize.py out_b2 | sed -n 1,2p
```

Third, a typo that is valid: the leading slash is missing from the pattern, so the rule can never match a path that starts with one.

```bash
sed 's#content:"/cah-lab/probe"; startswith#content:"cah-lab/probe"; startswith#' local.rules > broken3.rules
./run.sh broken3.rules out_b3 >/dev/null; echo "run exit=$?"
python3 -I summarize.py out_b3 --expect 1000001 1000002 | tail -3; echo "canary exit=${PIPESTATUS[0]}"
```

**Do (PowerShell, est.).**

```powershell
(Get-Content local.rules) -replace 'classtype:misc-activity; sid:1000001','classtype:misc-activity sid:1000001' | Set-Content broken1.rules -Encoding ascii
.\run.ps1 broken1.rules out_t -T; "test exit=$LASTEXITCODE"
.\run.ps1 broken1.rules out_b1; "run exit=$LASTEXITCODE"
python -I summarize.py out_b1
.\run.ps1 broken1.rules out_b1f --set engine.init-failure-fatal=yes; "run exit=$LASTEXITCODE"
$r = Get-Content local.rules; $r[1] = $r[1] -replace 'to_server','to_client'; $r | Set-Content broken2.rules -Encoding ascii
.\run.ps1 broken2.rules out_b2 | Out-Null; "run exit=$LASTEXITCODE"
(Get-Content local.rules) -replace 'content:"/cah-lab/probe"; startswith','content:"cah-lab/probe"; startswith' | Set-Content broken3.rules -Encoding ascii
.\run.ps1 broken3.rules out_b3 | Out-Null; python -I summarize.py out_b3 --expect 1000001 1000002; "canary exit=$LASTEXITCODE"
```

**Check.** The first typo, with `-T` (test the configuration and rules, then stop), fails loudly:

```text
E: detect-parse: Signature missing required value "sid".
E: detect: error parsing signature "alert http any any -> any any (msg:"CAH LAB request for the probe path"; ...) from file broken1.rules at line 2
E: suricata: Loading signatures failed.
test exit=1
```

The same file in a **normal run** prints the first two error lines and then goes on: `run exit=0`, and `summarize.py` says `rules loaded: 1   rules FAILED to load: 1` with only the twelve alerts for the second rule. A sensor started with one bad rule runs without it, and only the log and the exit code of `-T` say so. The setting `--set engine.init-failure-fatal=yes` turns it into `Loading signatures failed.` and `run exit=1`. (I observed this setting work in 8.0.7; I did not find it documented in the pages I read, so check your version before you depend on it.)

The second break also ends `run exit=0` with `rules loaded: 1   rules FAILED to load: 1`, and the log line `rule 1000001 mixes keywords with conflicting directions`.

The third break is the dangerous one:

```text
rules loaded: 2   rules FAILED to load: 0
alerts by rule:
  sid 1000002   12  CAH LAB any request for a health check
MISSING: rule 1000001 did not alert
canary: FAILED
canary exit=1
```

Two rules loaded, nothing failed, exit 0, no error anywhere, and the rule for the thing you care about never fires. There is no message to find because nothing is wrong, as far as the engine can tell. **The canary check is the defense**: replay a capture that should alert and assert that it does, after every rule, version and configuration change. A real deployment keeps a small set of such captures, one per important rule, and runs them in CI before a rule file is promoted.

**Undo.** `rm -r out_t out_b1 out_b1f out_b2 out_b3 broken1.rules broken2.rules broken3.rules`.

### Exercise 5: tune the false positive

**Predict.** The twelve `/healthcheck` alerts all come from one made-up monitoring system, `192.0.2.50`. You are asked to quiet them without losing the first rule. Which of a suppression and a threshold will leave the monitoring system completely silent, and which will let one alert through?

**Do.** Save two small files. `suppress.config`:

```text
# suppress.config - hide sid 1000002 alerts from the monitoring system only.
suppress gen_id 1, sig_id 1000002, track by_src, ip 192.0.2.50
```

`limit.config`:

```text
# limit.config - at most one alert per source per 10 minutes for sid 1000002.
threshold gen_id 1, sig_id 1000002, type limit, track by_src, count 1, seconds 600
```

Bash:

```bash
./run.sh local.rules out_s --set threshold-file=/work/suppress.config >/dev/null
python3 -I summarize.py out_s | sed -n 1,3p
grep -E "detect.alert |detect.alerts_suppressed" out_s/stats.log
./run.sh local.rules out_l --set threshold-file=/work/limit.config >/dev/null
python3 -I summarize.py out_l | sed -n 1,5p
grep -E "detect.alert |detect.alerts_suppressed" out_l/stats.log
```

PowerShell (**est.**):

```powershell
.\run.ps1 local.rules out_s --set threshold-file=/work/suppress.config | Out-Null
python -I summarize.py out_s
Select-String -Path out_s\stats.log -Pattern 'detect.alert '
.\run.ps1 local.rules out_l --set threshold-file=/work/limit.config | Out-Null
python -I summarize.py out_l
Select-String -Path out_l\stats.log -Pattern 'detect.alert '
```

**Check.** With the suppression, only the first rule alerts, and the counters show where the twelve went:

```text
rules loaded: 2   rules FAILED to load: 0
alerts by rule:
  sid 1000001    1  CAH LAB request for the probe path
detect.alert                                                 | Total                     | 1
detect.alerts_suppressed                                     | Total                     | 12
```

With the limit (at most one alert per source per ten minutes), the monitoring system gets one alert and eleven are held back:

```text
alerts by rule:
  sid 1000001    1  CAH LAB request for the probe path
  sid 1000002    1  CAH LAB any request for a health check
detect.alert                                                 | Total                     | 2
detect.alerts_suppressed                                     | Total                     | 11
```

Which is right? Neither, in general. The suppression is exact and permanent: for as long as that line stays, a rule for `/healthcheck` tells you nothing more about `192.0.2.50`, including the day someone on that address uses the path for something else. The limit keeps one signal per window, so a change from "never" to "now" is visible, and the cost is that you must read a count of alerts as a lower bound on events. Write down, next to the tuning line, who asked for it and why; tuning with no owner turns into blindness. Note too that `detect.alerts_suppressed` counts what the limit held back, not only what a `suppress` line hid: the counter is "alerts not shown", and your count of real events is `detect.alert` plus it.

Keyword form of the same limit, **est.** (shown from the thresholding page, not run): add `threshold: type limit, track by_src, count 1, seconds 600;` to the options of rule `1000002`. The rule carries its own tuning that way, which travels with the rule file.

**Undo.** `rm -r out_s out_l`; keep the two config files for [the loop in part 4](IDS-and-IPS-Snort-and-Suricata-Part-4-Live-Sensor-Threat-Model-the-Loop-and-Claims.md#build-break-detect-evade-defend-the-local-loop).

### Exercise 6: read the stats

**Predict.** If Suricata dropped packets, where would you see it? What number tells you it saw all 140 packets?

**Do (Bash).**

```bash
sed -n 1,12p out/stats.log
grep -E "^(decoder.pkts|decoder.bytes|flow.total|tcp.sessions|app_layer.flow.http|detect.alert)" out/stats.log
python3 -I -c "
import json
for line in open('out/eve.json'):
    e = json.loads(line)
    if e['event_type'] == 'stats':
        print(e['stats']['detect']['engines'][0])
        print('alerts', e['stats']['detect']['alert'], '  suppressed', e['stats']['detect']['alerts_suppressed'])"
```

**Do (PowerShell, est.).**

```powershell
Get-Content out\stats.log -TotalCount 12
Select-String -Path out\stats.log -Pattern '^(decoder.pkts|decoder.bytes|flow.total|tcp.sessions|app_layer.flow.http|detect.alert)'
```

**Check.** `stats.log` is a table of counters (`Counter | TM Name | Value`). The ones to know:

```text
decoder.pkts          140   packets the sensor received (140 packets were in the file)
decoder.bytes         10221
flow.total            14    connections it tracked (the 14 TCP connections in the file)
tcp.sessions          14
app_layer.flow.http   14    connections recognized as HTTP
detect.alert          13
```

`decoder.pkts` equal to the packet count of the capture is your evidence that nothing was lost on the way in. On a live capture the equivalent worry is the kernel's drop counter, which the Suricata tuning page ties to full ring buffers; a sensor that drops packets has blind spots, and those do not show as an alert. The same numbers are also a JSON `stats` event in `eve.json`, which is how a SIEM can graph them. The `detect.engines` entry there is the machine-readable version of "rules loaded, rules failed": alert on `rules_failed` greater than zero and Exercise 4's first break stops being silent.

**Undo.** Nothing to undo; the files are only read.

### Exercise 7 (optional): capture your own loopback traffic

This replaces our hand-built file with traffic your own computer actually made, so you see the same rule fire on a real capture. It needs permission to capture on the loopback interface, which on many Linux systems means membership in a group the packaging created for it (the `wireshark` group on Debian-family systems; read your distribution's page). **If your account cannot capture without `sudo`, skip this exercise.** Do not run capture tools as root on a machine you share.

**Predict.** A tiny web server on `127.0.0.1` port `18090`, two requests to it from `curl`. What will a rule that looks only at the path say?

**Do (Bash).** Everything on loopback; the server listens on `127.0.0.1` only, and you stop it at the end.

```bash
mkdir -p srv && echo hello > srv/index.html
python3 -I -m http.server 18090 --bind 127.0.0.1 --directory srv >/dev/null 2>&1 &
SERVER=$!
sleep 1; ss -ltn | grep ':18090 '
tshark -i lo -f "tcp port 18090" -w loop.pcapng -a duration:8 2>&1 | tail -1 &
CAPTURE=$!
sleep 2
curl -s -o /dev/null http://127.0.0.1:18090/index.html
curl -s -o /dev/null "http://127.0.0.1:18090/cah-lab/probe?id=9"
wait $CAPTURE
kill $SERVER
tshark -r loop.pcapng -F pcap -w loop.pcap 2>&1 | tail -1
PCAP=loop.pcap ./run.sh local.rules out_loop | tail -1
python3 -I summarize.py out_loop | sed -n 1,4p
```

**Do (PowerShell, est.).** On Windows the loopback interface needs Npcap's loopback adapter and its name varies; list interfaces with `tshark -D` and replace `lo` below.

```powershell
New-Item -ItemType Directory -Force srv | Out-Null; 'hello' | Set-Content srv\index.html
$server = Start-Process python -ArgumentList '-I','-m','http.server','18090','--bind','127.0.0.1','--directory','srv' -PassThru -WindowStyle Hidden
Start-Sleep 1
$cap = Start-Process tshark -ArgumentList '-i','lo','-f','"tcp port 18090"','-w','loop.pcapng','-a','duration:8' -PassThru -WindowStyle Hidden
Start-Sleep 2
curl.exe -s -o NUL http://127.0.0.1:18090/index.html
curl.exe -s -o NUL "http://127.0.0.1:18090/cah-lab/probe?id=9"
$cap.WaitForExit()
Stop-Process -Id $server.Id
tshark -r loop.pcapng -F pcap -w loop.pcap
$env:PCAP = 'loop.pcap'; .\run.ps1 local.rules out_loop | Out-Null; Remove-Item Env:PCAP
python -I summarize.py out_loop
```

**Check.** `ss` shows the server on `127.0.0.1:18090` and nowhere else. The capture holds a few dozen packets (25 in the run recorded here). The summary:

```text
rules loaded: 2   rules FAILED to load: 0
alerts by rule:
  sid 1000001    1  CAH LAB request for the probe path
alerts by source: {'127.0.0.1': 1}
```

One alert, for the `/cah-lab/probe` request. The `/healthcheck` rule is quiet because nobody asked for that path. Same rule, real packets, and the engine did not care that the addresses were `127.0.0.1` (the rule says `any`).

**Undo.** The server is stopped by the `kill`; confirm with `ss -ltn | grep -c ':18090 '` (prints `0`). Delete the captures: `rm -r srv loop.pcapng loop.pcap out_loop`.

### Exercise 8: evade your own rule, then fix it

**Predict.** An attacker (you, against your own lab) asks for `/CAH-LAB/PROBE?id=1`. Does rule `1000001` fire? Does the web server in the capture care about the case? (In the capture it answers `200 OK` to everything; real servers differ.)

**Do (Bash).**

```bash
python3 -I make_pcap.py case
PCAP=lab-case.pcap ./run.sh local.rules out_c >/dev/null
python3 -I summarize.py out_c --expect 1000001 | sed -n '1,3p;$p'
sed '2s/startswith;/startswith; nocase;/;2s/rev:1/rev:2/' local.rules > nocase.rules
sed -n 2p nocase.rules
PCAP=lab-case.pcap ./run.sh nocase.rules out_c2 >/dev/null
python3 -I summarize.py out_c2 --expect 1000001 | sed -n '1,3p;$p'
PCAP=lab.pcap ./run.sh nocase.rules out_c3 >/dev/null
python3 -I summarize.py out_c3 --expect 1000001 1000002 | sed -n '1,4p;$p'
```

**Do (PowerShell, est.).**

```powershell
python -I make_pcap.py case
$env:PCAP = 'lab-case.pcap'; .\run.ps1 local.rules out_c | Out-Null; python -I summarize.py out_c --expect 1000001
$r = Get-Content local.rules; $r[1] = ($r[1] -replace 'startswith;','startswith; nocase;') -replace 'rev:1','rev:2'; $r | Set-Content nocase.rules -Encoding ascii
.\run.ps1 nocase.rules out_c2 | Out-Null; python -I summarize.py out_c2 --expect 1000001
$env:PCAP = 'lab.pcap'; .\run.ps1 nocase.rules out_c3 | Out-Null; python -I summarize.py out_c3 --expect 1000001 1000002
Remove-Item Env:PCAP
```

**Check.** The original rule is blind to the upper-case request:

```text
rules loaded: 2   rules FAILED to load: 0
alerts by rule:
  (none)
canary: FAILED
```

The fixed rule (`rev:2`, with `nocase;` after `startswith;`) fires on it, and still fires on the normal capture without breaking the other rule:

```text
rules loaded: 2   rules FAILED to load: 0
alerts by rule:
  sid 1000001    1  CAH LAB request for the probe path
canary: ok
```

The lesson is the one rule writers learn early: a `content` match is a literal comparison, and the attacker controls the bytes. `nocase` fixes this one. It does not fix the general problem; see the next section.

**Undo.** `rm -r out_c out_c2 out_c3 lab-case.pcap nocase.rules`.
