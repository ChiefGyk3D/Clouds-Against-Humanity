# IDS and IPS: Snort and Suricata, part 4: The live sensor, threat model, the loop and the claims register

Part 4 of 4 of [IDS and IPS: Snort and Suricata](IDS-and-IPS-Snort-and-Suricata.md): the optional live sensor, how an attacker gets past a sensor, the threat model of the IDS itself, the build, break, detect loop, the checkpoint, common mistakes and the claims register.

Previous: [Exercises 4 to 8: breaking, tuning and evading](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md)

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: the Suricata exercises were run once on Linux, offline, in a container; everything else was not.** On **2026-10-22** the author ran every Bash command and Python script in Exercises 1 to 8 ([Exercises 1 to 3](IDS-and-IPS-Snort-and-Suricata-Part-2-The-Free-Lab-Setup-and-Exercises-1-to-3.md#free-path-a-sensor-on-your-own-computer-offline), then [Exercises 4 to 8](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#free-path-continued-exercises-4-to-8-from-the-free-path-section-of-the-original-page)) on a Debian-based Linux machine as an ordinary user, with no `sudo`, using Suricata **8.0.7** from a container image under rootless Podman (the container had no network), Python 3, `tcpdump` and `tshark`. The output pasted in those exercises is trimmed from those runs. **Not run:** every PowerShell command (written from the Podman and PowerShell documentation, marked **est.**), anything on Windows or macOS, Docker (the commands are the same shape, but I did not run them), **Snort** in any version (the Snort rule shown is **est.**), a live capture on a network interface, an in-line (IPS) setup on any machine, the Emerging Threats Open ruleset (I read its pages and license; I did not download the rules), Wazuh, pfSense, OPNsense, any cloud traffic mirror, and TLS inspection. Those parts are written from each project's own pages, listed in the [claims register](IDS-and-IPS-Snort-and-Suricata-Part-4-Live-Sensor-Threat-Model-the-Loop-and-Claims.md#claims-register), and say so where it matters. Versions change; trust your terminal over this page.

> **Prerequisites.** You can open a terminal and run a command ([The terminal and your first script](Terminal-and-Your-First-Script.md)), you know what a port, TCP and a firewall rule are ([Networking basics](Networking-Basics-for-This-Project.md)), and you have read what a log, a rule and a false positive are ([Logs, SIEM and detection basics](Logs-SIEM-and-Detection-Basics.md#rules-baselines-and-the-two-ways-to-be-wrong)). For the hands-on part: Python 3, `tcpdump` or `tshark` (to look at the capture), and Podman or rootless Docker (to run Suricata without installing it). About four hours for the reading and the free exercises (est.).

## Optional: a live sensor in a disposable virtual machine (shown, not run)

**Cost and teardown first.** This is the one part that needs more than your laptop's spare cycles: a second machine, ideally a virtual machine you create for this and delete afterward. On your own computer that costs nothing extra. On a cloud account it is the provider's bill; this page reads no price and gives none, so check your provider's price page and set a budget alert first ([How money works in the cloud](How-Money-Works-in-the-Cloud.md)). Teardown: remove any NFQUEUE rule from the firewall **before** you stop Suricata, stop the service, and delete the virtual machine and its disk. Do this only on a virtual machine on a host-only or internal virtual network that you own, and never on a bridged network next to your real devices ([Red and blue as yin and yang](Red-and-Blue-Yin-and-Yang-and-Your-Lab-OS.md#a-safe-network-for-the-lab)).

What the live version looks like, from the Suricata documentation (read 2026-10-22; **none of this was run**):

- **Passive (IDS)** on one interface: `suricata -c /etc/suricata/suricata.yaml --af-packet=eth0` (the `--af-packet[=<device>]` option "Enable[s] capture of packet using AF_PACKET on Linux"). Alerts land in `eve.json` exactly as in [Exercise 3](IDS-and-IPS-Snort-and-Suricata-Part-2-The-Free-Lab-Setup-and-Exercises-1-to-3.md#exercise-3-run-the-rules-and-read-the-alert).
- **In line at layer 3 (IPS) with NFQUEUE**: Linux's Netfilter can hand packets to a program in user space. The documented sequence is to start Suricata on queue 0 (`sudo suricata -c /etc/suricata/suricata.yaml -q 0`) and then, for a gateway, send forwarded traffic to it with `sudo iptables -I FORWARD -j NFQUEUE`. The order matters, and the documentation says why: "By default, if no userspace program is listening on an Netfilter queue, then all packets that are to be queued are dropped." If the engine is not running, traffic stops. The `bypass` queue option makes the rule behave like ACCEPT when nothing is listening: a fail-open choice, which is a design decision (see the threat model).
- **In line at layer 2 (IPS) with AF_PACKET**: two interfaces and `copy-mode: ips` in the `af-packet` section of the YAML file; traffic is bridged through Suricata.

In IPS mode the documentation says the default exception policies "are set to block (drop)" so that rules are not bypassed when the engine hits an error state, which means the same overload that makes an IDS blind makes an IPS drop traffic. Test with rules set to `alert` and move them to `drop` one at a time ([IPS Concept](https://docs.suricata.io/en/suricata-8.0.7/ips/ips-concept.html), [Setting up IPS/inline for Linux](https://docs.suricata.io/en/suricata-8.0.7/ips/setting-up-ipsinline-for-linux.html), [Command Line Options](https://docs.suricata.io/en/suricata-8.0.7/command-line-options.html), read 2026-10-22).

Screenshot to take yourself: your own EVE log in your SIEM, with the address redacted (see [Screenshots policy](Screenshots-Policy.md)). This page includes no console screenshots.

## Tamper and evade: how an attacker gets past a sensor (concept level)

A defender who has not thought like the attacker has not finished the job. This section describes the families of evasion so that you recognize them in a design review. It gives no tooling and no recipes, and [Exercise 8](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#exercise-8-evade-your-own-rule-then-fix-it) is the only one that touches one, against your own lab.

**Fragmentation and segmentation.** A sender can split a message across several IP fragments or TCP segments, send them out of order, or send overlapping pieces. The destination machine puts them back together by its own operating system's rules. The sensor must put them back together the same way, or it inspects something the destination never saw (an **insertion**: the sensor takes data the host throws away) or misses something the host accepts (an **evasion**). This is the subject of the classic paper by Ptacek and Newsham, "Insertion, Evasion, and Denial of Service: Eluding Network Intrusion Detection" (January 1998), which argues that a sensor that does not model the end hosts can be fooled however good its signatures are ([text at insecure.org](https://insecure.org/stf/secnet_ids/secnet_ids.html), read 2026-10-22). What defenders do: reassemble and defragment in the sensor, tell the sensor which operating system each address range runs (Suricata's `host-os-policy` setting exists for this: "Operating systems differ in the way they process fragmented packets and streams"), and in IPS mode rely on the way it works in line, where the first data it receives is accepted and "the traffic on the wire is rewritten to match the first data" ([IPS Concept](https://docs.suricata.io/en/suricata-8.0.7/ips/ips-concept.html)). The cost is memory and CPU, and the `defrag` and `stream` memory caps are where an overloaded sensor starts making choices.

**Encryption.** Covered in [part 1](IDS-and-IPS-Snort-and-Suricata-Part-1-Concepts-Engines-Rules-and-Tuning.md#what-encryption-hides): TLS hides the content, TLS 1.3 hides the certificate, Encrypted Client Hello hides the site name. The evasion here needs no skill, only the same protocol everyone else uses. What defenders do: inspect where TLS ends (with the design cost described in part 1), detect on the host, and use the metadata that remains (destination, fingerprint, volume, timing).

**Slow, small and spread.** A sensor counts over windows. A patient visitor stays under the count: the same idea as the slow guesser in the [logs lesson](Logs-SIEM-and-Detection-Basics.md#build-break-detect-evade-defend-the-local-loop). Sensors also have limits per flow: with `stream.bypass` on, Suricata's tuning page says inspection of a flow is skipped once `stream.reassembly.depth` (1 megabyte in its example) is reached, which is a performance choice and also a place where an attack can sit if it arrives late in a long flow. What defenders do: choose depths and windows on purpose and write down the reason, count over several time scales and by destination as well as by source, and keep host-side detection for what the wire cannot show.

**Rule-matching gaps.** A signature is a literal description of one known form. Change the form and the match fails: the capital letters in [Exercise 8](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#exercise-8-evade-your-own-rule-then-fix-it); a different encoding of the same text that the target still accepts; the same attack carried on a port the rule did not expect. Suricata's documentation says its "protocol detection is port agnostic (in most cases)", which closes one gap (the Snort 2.9 behavior it is compared with needed a configured port for its HTTP handling), and Snort's rule categories include one named `indicator-obfuscation` for obfuscated content. What defenders do: write rules on the behavior and not on a tool's signature string, use normalized buffers and case-insensitive matches where the protocol allows it, test each important rule against variants in a capture you built, and layer a second detection that fails differently.

**Blinding.** Rather than hide one attack, make the sensor useless: flood it with traffic that is cheap to send and expensive to inspect, so that it drops packets or falls behind, or trigger so many alerts that a human stops reading. What defenders do: watch the drop counters and the alert rate as health signals, size with headroom, and decide in advance whether an overloaded in-line sensor fails open or closed.

## Threat model of the IDS itself

The sensor is software that reads hostile input, runs with high privilege and is trusted to tell the truth. The same shape as [Threat model](Threat-Model.md):

| Asset | Threat | Likelier cause | Control | Residual risk |
|---|---|---|---|---|
| The sensor host | Compromise through a bug in a protocol parser: it reads untrusted data with elevated privilege | Unpatched version; sensor on the same network it protects | Keep the engine current (the download page marks 7.0.17 as end of life); run it as a non-root user after startup, as the Suricata security page describes; isolate the management interface | A zero-day parser bug; assume the sensor can be taken |
| The rule set | Rule poisoning or a bad update: a feed or your own repository is changed so rules are removed, weakened or harmful in IPS mode | Compromised feed or mirror; unreviewed automatic update; a copied rule nobody read | Pull through one updater; keep rules in version control; review diffs; local rules in their own file with local sids; run alert-only first; canary captures after every update | A trusted feed that is itself compromised |
| Detection coverage | Resource exhaustion: overload makes the sensor drop packets, fall behind, or (in line) drop traffic | Undersized hardware; traffic spike; deliberate flood; a very expensive rule | Size with headroom; watch `decoder.pkts` against expected and the kernel drop counter; decide fail-open or fail-closed on purpose (`bypass` option for NFQUEUE) | A fail-open sensor is blind under attack; a fail-closed one is an outage |
| The alert record | Log tampering: an attacker with the sensor deletes or rewrites `eve.json` | Sensor compromise; permissive file permissions | Ship alerts off the box as they happen (syslog or an agent to the SIEM); restrict who can read and write the log folder; time-sync the sensor | The window between an event and its shipment |
| Alert quality | Silent failure: a rule that does not load, a typo that never matches, a feed that stops updating | [Exercise 4](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#exercise-4-break-the-rule-and-see-which-breaks-are-loud)'s second and third breaks; an updater that fails quietly | Canary replay; alert on `rules_failed` > 0; alert when the rule set is older than expected | A canary that covers few rules |
| The feed of packets | A mirror or tap that is misconfigured or full: the sensor is healthy and sees half the traffic | Wrong source port; mirror port slower than the sources; a switch that cannot mirror everything | Check against a known flow after every network change; compare sensor packet counts with interface counters | A change nobody tells the sensor team about |
| Analysts' attention | Alert fatigue: the one that matters is buried under noise | No tuning; no owner for suppressions; everything set to the same severity | Tune with an owner and a reason; review suppressions on a schedule; tiers of severity | Attackers who hide in a suppressed source |
| The privacy of the people on the network | The sensor keeps payload and URLs and becomes a store of private data | Full packet capture with no retention limit; TLS inspection that stores plaintext | Collect the least that answers the question; retention limits; access control; say so in your policy | A breach of the sensor's store |

## Build, break, detect, evade, defend (the local loop)

The same loop the rest of the project uses ([Why this exists](Why-This-Exists.md)), on the two rules and the capture from the exercises. Nothing here leaves your computer.

**Build.** Two rules and a capture whose answer you know: thirteen alerts, one for `1000001` and twelve for `1000002` ([Exercises 2 and 3](IDS-and-IPS-Snort-and-Suricata-Part-2-The-Free-Lab-Setup-and-Exercises-1-to-3.md#free-path-a-sensor-on-your-own-computer-offline)).

**Break.** Introduce the typo that is valid: drop the slash from the pattern ([Exercise 4](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#exercise-4-break-the-rule-and-see-which-breaks-are-loud), third break). The run still exits 0, both rules load, and the first rule never fires.

**Detect.** The canary: `summarize.py ... --expect 1000001 1000002` says `MISSING` and exits 1. Two other signals catch the other two breaks: `rules FAILED to load` (and `-T` in CI) for a rule that does not parse, and a `stats` check on `rules_failed`.

**Evade.** Ask for `/CAH-LAB/PROBE` ([Exercise 8](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#exercise-8-evade-your-own-rule-then-fix-it)). The rule loads and the canary on the normal capture passes, and the upper-case request goes by with no alert. A canary built from one fixed capture does not see this class of gap; it needs a test set with variants.

**Defend.** Add `nocase`, raise `rev` to 2, and put the upper-case capture in the canary set. Make a loading failure fatal where you can (`--set engine.init-failure-fatal=yes`) and alert on `rules_failed`. Tune the noisy rule with an owner and a reason, as in [Exercise 5](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#exercise-5-tune-the-false-positive). Ship `eve.json` off the box, so that a sensor taken over still leaves a record. Then pair it with something that fails differently, such as a host agent ([the next lessons in this track](File-Integrity-and-Alerting-Tripwire-AIDE-Wazuh.md)).

**Undo.** Delete the output folders and the captures. `podman rmi docker.io/jasonish/suricata:8.0.7` removes the image.

### Flip the board

**The attacker.** You have written permission to test a lab whose edge sensor runs a popular open ruleset with the monitoring system tuned out, as in [Exercise 5](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#exercise-5-tune-the-false-positive). Name three things you would try that the sensor will probably miss, and for each the extra signal that would catch it. Answers below.

<details>
<summary>What to find</summary>

1. **Use the tuned-out address.** A source that is suppressed for a rule is silent for that rule. Anything running on, or relayed through, the monitoring system's address gets a free pass on it. The signal: a review of every suppression on a schedule, narrower suppressions (one rule, one source, one destination), and a limit instead of a suppression where a first-time-in-a-while alert matters.
2. **Hide in TLS.** Run the command channel inside a protocol the sensor cannot read. The signal: metadata (destination, SNI while visible, JA3 or JA4 fingerprint, flow sizes and timing), DNS logs, and host-side telemetry.
3. **Change a byte.** Re-case, re-encode or re-route the request so that a literal match fails. The signal: rules written on behavior, variants in your canary set, and an anomaly layer such as a spike in HTTP errors from one source.
4. **Be patient.** Spread the activity over days so that no window sees enough. The signal: counts over longer windows, per destination as well as per source.

</details>

**The reviewer.** A teammate proposes: "Put an IPS on the edge tomorrow with the full open ruleset, every rule set to drop, updating itself every night. Done by Friday." Find at least five problems.

<details>
<summary>What to find</summary>

1. **No alert-only period.** Nobody has seen the false positives, and in line each one is an outage.
2. **Fail-open or fail-closed is undecided.** If the engine stops, the link either stops or the protection goes. Someone must choose, in writing.
3. **Self-updating rules into drop mode.** A bad or malicious update then changes what is blocked with no review. Updates belong in version control, with a diff and a canary run.
4. **Behind NAT, the addresses are wrong.** On a WAN interface the sensor sees translated addresses; OPNsense's own documentation warns about it. `$HOME_NET` has to be right.
5. **Most of it is TLS.** The sensor will see little inside the traffic; what does the team expect it to catch?
6. **Sizing is a guess.** No one measured the busiest hour or the drop counters.
7. **No canary tests, no health alert.** If a rule stops loading, no one finds out.
8. **No owner and no runbook.** Who is paged when it fires, and who can turn a rule off at 2 a.m.?
9. **Licensing and terms were not read** for the rule feed and the engine in the way the team will use them.

</details>

## Checkpoint

- What is the difference between an IDS and an IPS, and why is an IPS rule more expensive to get wrong?
- Name three of the four ways a passive sensor gets its copy of the traffic, and one limit of each.
- What can a network sensor still see when the traffic is TLS 1.3, and what does Encrypted Client Hello take away?
- Where would you put one sensor on the small network you drew, and what would you miss by putting it there?
- Which of Snort 2, Snort 3 and Suricata is at end of life, according to the vendor's own post, and what follows from it?
- Read this rule aloud: `alert http any any -> any any (msg:"x"; flow:established,to_server; http.uri; content:"/a"; sid:1000005; rev:1;)`. What are the action, the protocol, the direction and the `sid`, and is the `sid` in the local range?
- In [Exercise 4](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#exercise-4-break-the-rule-and-see-which-breaks-are-loud), which of the three breaks printed an error? Which one did not? How would you catch the one that did not?
- In [Exercise 5](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#exercise-5-tune-the-false-positive), what did the suppression give up that the limit kept?
- Why is `detect.alerts_suppressed` worth graphing?
- Name two rule-feed license questions you would settle before using a feed in a business.
- Give two controls on the sensor itself that keep its own logs trustworthy.

## Common mistakes

| Symptom | Most likely cause | What to check |
|---|---|---|
| `Permission denied` on `/etc/suricata/suricata.yaml` | The container dropped the capability that lets root read other users' files | Keep `--cap-add dac_override` in `run.sh` |
| `rules loaded: 0` and no alerts | `-S` pointed at a file that does not exist in `/work`, or the rule file is empty | `ls`, then read `out/suricata.log` for `rule files processed` |
| The run exits 0 but a rule is missing | A rule failed to load and Suricata ran without it | `summarize.py` (FAILED count), `-T`, and `engine.init-failure-fatal` |
| Alerts appear out of time order | Eight worker threads write independently | Sort on `timestamp`; this is normal |
| No alert from `loop.pcap` | The capture is empty (no capture permission), or the request never reached the server | `tshark -r loop.pcap -Y http.request`; start the server before the capture |
| `suppress` seems to do nothing | The `sig_id` does not match, the file is not loaded, or `track`/`ip` do not match the source | `threshold-config: Threshold config parsed: 1 rule(s) found` in `suricata.log`, and the counter `detect.alerts_suppressed` |
| Your fix to a rule has no effect | `rev` was not raised, or the old file was loaded | Raise `rev` on every change; confirm which file `-S` loaded |
| Output files owned by root | Ordinary (rootful) Docker | Use Podman or rootless Docker |
| `podman: command not found` on Windows | Podman for Windows is not installed | Install it from Podman's site, or use WSL 2 (**est.**) with the Bash commands |

## What this page does not prove

- **Throughput and sizing.** I measured nothing on a busy link. The exercises process 140 packets.
- **Snort.** I did not run any version of it. The Snort rule on this page is a translation written from its manual.
- **Live capture and in-line mode.** Never run here. The NFQUEUE and AF_PACKET material is from the documentation.
- **The Emerging Threats Open ruleset.** I read its license and download instructions and did not download or run the rules. How noisy it is on your network is yours to find out.
- **Appliance packages.** pfSense and OPNsense are described from their documentation pages; I installed neither.
- **The SIEM leg.** Wazuh reading `eve.json` is from Wazuh's guide, which tested Suricata 6.0.8; I did not run it.
- **TLS inspection and encrypted traffic.** Described from the RFCs and Suricata's docs. No decryption was tried.
- **Detection quality.** Two rules and a capture I made teach the mechanics. They say nothing about how well any rule set catches real attacks.

## Where this shows up in this project

- [T-Pot at home](Deception-and-Honeypots-T-Pot-at-Home.md) bundles Suricata as one of its network watchers.
- [Detection, Wazuh and the landscape](Detection-and-Monitoring-Wazuh-and-the-Landscape.md) is the host-side half of the story, and where an `eve.json` feed would land.
- [Logs, SIEM and detection basics](Logs-SIEM-and-Detection-Basics.md) is the rule-writing and tuning vocabulary used here, on log lines instead of packets.
- [Subnets, NAT and firewalls by hand](Subnets-NAT-and-Firewalls-By-Hand.md) is the filter layer in front of the content-inspection layer.
- [Security tools basics](Security-Tools-Basics-Nmap-OpenVAS-Burp-Metasploit.md) is the traffic a sensor like this would flag: a scan, a web scanner.
- The track's other lessons: [Packet filters compared](Packet-Filters-Compared-iptables-nftables-ufw-pf.md), [File integrity and alerting](File-Integrity-and-Alerting-Tripwire-AIDE-Wazuh.md) and [Rate limiting at every layer](Rate-Limiting-at-Every-Layer.md).

## Claims register

All read-only requests; retrieved **2026-10-22**. "Observed" means I ran it that day. Documentation URLs for Suricata name release 8.0.7, because the `latest` pages describe an unreleased 9.0 development version.

| Claim | Source | Status |
|---|---|---|
| Suricata is "a high performance Network IDS, IPS and Network Security Monitoring engine", owned by the community-run non-profit OISF, source under GPL version 2 | [What is Suricata](https://docs.suricata.io/en/suricata-8.0.7/what-is-suricata.html) (the `latest` page, same text) | Read |
| Stable 8.0.7 released September 15, 2026; 7.0.17 listed End-of-Life | [suricata.io/download](https://suricata.io/download/) (fetched as `suricata.io/download/`) | Read |
| IPS mode allows all traffic by default and uses drop/reject rules; inline at layer 2 (AF_PACKET, DPDK) or layer 3 (NFQueue, IPFW); sliding-window inspection and rescanning cost; first data accepted and wire rewritten; exception policies block by default in IPS mode | [IPS Concept](https://docs.suricata.io/en/suricata-8.0.7/ips/ips-concept.html) | Read |
| NFQUEUE use (`-q 0`, `iptables -I FORWARD -j NFQUEUE`); with no listener queued packets are dropped; `bypass` option | [Setting up IPS/inline for Linux](https://docs.suricata.io/en/suricata-8.0.7/ips/setting-up-ipsinline-for-linux.html) | Read; **not run** |
| Rule format, actions, protocol list, variables, sticky buffers, `sid`, `rev`, `classtype`, `metadata`; the reserved-range sentence | [Rules Format](https://docs.suricata.io/en/suricata-8.0.7/rules/intro.html), [Meta Keywords](https://docs.suricata.io/en/suricata-8.0.7/rules/meta.html) | Read; rules parsed and fired by Suricata 8.0.7 (observed) |
| `1000000-1999999` is reserved for local use | [sidallocation.org](https://sidallocation.org/) | Read |
| Thresholds (`threshold`, `limit`, `both`, `backoff`), `detection_filter`, `rate_filter`, `suppress` syntax and meaning, global threshold file | [Thresholding Keywords](https://docs.suricata.io/en/suricata-8.0.7/rules/thresholding.html), [Global thresholds](https://docs.suricata.io/en/suricata-8.0.7/configuration/global-thresholds.html) | Read; the `suppress` and `threshold` lines in [Exercise 5](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#exercise-5-tune-the-false-positive) observed to give 1 and 2 alerts with 12 and 11 held back. The in-rule `threshold:` keyword is **est.**, not run |
| Differences between Suricata and Snort 2.9 rules (urilen, http_header, port-agnostic protocol detection) | [Differences From Snort](https://docs.suricata.io/en/suricata-8.0.7/rules/differences-from-snort.html) | Read |
| Command-line flags `-r`, `-S`, `-l`, `-T`, `-k`, `-q`, `--af-packet`, `--set` | [Command Line Options](https://docs.suricata.io/en/suricata-8.0.7/command-line-options.html) | Read; `-r -S -l -T -k --set` observed |
| `engine.init-failure-fatal=yes` makes a failed rule load fatal | Observed (exit 1 in place of 0) | Observed in 8.0.7; **not found in the docs pages I read** |
| EVE JSON outputs alerts, anomalies, metadata, file info and protocol records; file, syslog and Redis outputs; TLS fields including SNI, JA3, JA4; a stats record | [EVE JSON Output](https://docs.suricata.io/en/suricata-8.0.7/output/eve/eve-json-output.html) | Read; `alert`, `http`, `flow`, `stats` records observed |
| Runmodes: Suricata is multi-threaded; `workers` runs the full pipeline per thread | [Runmodes](https://docs.suricata.io/en/suricata-8.0.7/performance/runmodes.html) | Read; eight worker threads observed |
| `ring-size` and packet drop counters; `mpm-algo` and Hyperscan; `stream.bypass` and `reassembly.depth` | [Tuning considerations](https://docs.suricata.io/en/suricata-8.0.7/performance/tuning-considerations.html) | Read |
| `host-os-policy`; `defrag` and `stream` memcaps | [Configuration: suricata.yaml](https://docs.suricata.io/en/suricata-8.0.7/configuration/suricata-yaml.html) | Read |
| Suricata processes untrusted data with elevated privilege; supply chain attacks on rule distribution; can drop to a non-root user; will not work with rootless Podman (live capture) | [Security Considerations](https://docs.suricata.io/en/suricata-8.0.7/security.html) | Read |
| Lua rules sandboxed and enabled by default as of Suricata 8.0 | [Lua Scripting for Detection](https://docs.suricata.io/en/suricata-8.0.7/rules/lua-detection.html) | Read; not run |
| Suricata-Update is the preferred rule manager; `disable.conf` | [Rule Management with Suricata-Update](https://docs.suricata.io/en/suricata-8.0.7/rule-management/suricata-update.html), [ET Open instructions](https://rules.emergingthreats.net/OPEN_download_instructions.html) | Read; not run |
| The container image `docker.io/jasonish/suricata:8.0.7` contains Suricata 8.0.7 with NFQ, AF_PACKET and Lua; offline pcap runs work under rootless Podman 5.4.2 | [Docker Hub repository API](https://hub.docker.com/v2/repositories/jasonish/suricata/), [README](https://github.com/jasonish/docker-suricata), `--build-info` output | Observed. It is a third-party image by a core contributor and not linked from the project's docs: its being "official" is **not verified** |
| Snort 2 end of life (all versions), no Talos rule support for Snort2; Snort 3.12.4.0 released | [Snort blog, 2026-10-21](https://blog.snort.org/) | Read; the post is one day old and the page will change |
| Snort 3 is a redesign (threads, Lua configuration, 200+ plugins, syntax tweaks); feature table vs Snort 2 | [Snort 3](https://www.snort.org/snort3), [Snort 3 user manual](https://www.snort.org/downloads/snortplus/snort_user.html), [reference manual](https://www.snort.org/downloads/snortplus/snort_reference.html) | Read; not run |
| Snort engine and Community rules are GPL v2; Proprietary Snort Rules need registration or a subscription and a Non-Commercial Use License | [Snort license](https://www.snort.org/license) | Read. The subscriber terms were not read in full |
| Snort downloads list Community and Registered rule packages; Snort 3.12.4.0, Snort 2.9.20 | [Snort downloads](https://www.snort.org/downloads) | Read |
| ET Open rules: BSD license for sids 2000000 to 2799999; some GPLv2; ET Pro range separate; per-engine download URLs; update once daily on weekdays, MD5 validation | [ET Open folder](https://rules.emergingthreats.net/open/suricata-8.0.7/) (the `LICENSE` file), [instructions](https://rules.emergingthreats.net/OPEN_download_instructions.html) | Read; rules not downloaded |
| pfSense IDS/IPS through Snort and Suricata packages | [pfSense IDS / IPS](https://docs.netgate.com/pfsense/en/latest/packages/snort/index.html), [package list](https://docs.netgate.com/pfsense/en/latest/packages/list.html) | Read; the IDS page was last updated June 30, 2022 per its footer; the packages' settings pages not read |
| OPNsense IPS is based on Suricata with Netmap; IDS, Netmap IPS and Divert IPS modes; NAT warning on WAN; EVE to syslog; rulesets download tab | [OPNsense IDS and IPS](https://docs.opnsense.org/manual/ips.html) | Read; not run |
| Wazuh reads `eve.json` through a `localfile` block with `json` format; tested with Suricata 6.0.8 | [Wazuh network IDS integration](https://documentation.wazuh.com/current/proof-of-concept-guide/integrate-network-ids-suricata.html) | Read; not run |
| SPAN/port mirroring and tap descriptions, the speed caution | [Wireshark: Ethernet capture setup](https://wiki.wireshark.org/CaptureSetup/Ethernet) | Read |
| AWS Traffic Mirroring copies traffic from an elastic network interface to out-of-band appliances | [What is Traffic Mirroring](https://docs.aws.amazon.com/vpc/latest/mirroring/what-is-traffic-mirroring.html) | Read; other clouds' pages not read |
| TLS 1.3 encrypts all handshake messages after the ServerHello | [RFC 8446 section 1.2](https://www.rfc-editor.org/rfc/rfc8446.txt) | Read |
| TLS Encrypted Client Hello is RFC 9849 (March 2026) | [RFC 9849](https://www.rfc-editor.org/rfc/rfc9849.txt) | Read the first page; the mechanism not studied |
| Insertion and evasion against network IDS (Ptacek and Newsham, January 1998) | [insecure.org mirror](https://insecure.org/stf/secnet_ids/secnet_ids.html) | Read the abstract and the definitions |
| Snort rule categories include `indicator-obfuscation` | [Explanation of rules](https://www.snort.org/rules_explanation) | Read |
| The capture, its checksums and its counts (140 packets, 14 connections, 13 alerts), the three breaks, the 12 and 11 held-back alerts, the canary results, the loopback capture (25 packets, one alert) | Run on Linux with Suricata 8.0.7, Python 3.13.5, tcpdump 4.99.5, tshark 4.4.19, Podman 5.4.2 | Observed once; counts of alerts are stable, `flow_id` and timestamps vary |
| Every PowerShell command, Docker, Windows, macOS, Snort in any version, live capture, in-line mode | | **Not run (est.)** |
