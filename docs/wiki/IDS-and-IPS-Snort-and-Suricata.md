# IDS and IPS: Snort and Suricata

Second of four lessons in the network and host defense track. Read it after [Subnets, NAT and firewalls by hand](Subnets-NAT-and-Firewalls-By-Hand.md) (what a firewall rule is) and [Logs, SIEM and detection basics](Logs-SIEM-and-Detection-Basics.md) (what a log line, a rule and a false positive are), and alongside [Threats in plain words](Threats-in-Plain-Words.md) and [Security tools basics](Security-Tools-Basics-Nmap-OpenVAS-Burp-Metasploit.md), the page about the tools that make the traffic this page watches for.

The other three lessons in the track are [Packet filters compared: iptables, nftables, UFW and pf](Packet-Filters-Compared-iptables-nftables-ufw-pf.md), [File integrity and alerting: Tripwire, AIDE and Wazuh](File-Integrity-and-Alerting-Tripwire-AIDE-Wazuh.md) and [Rate limiting at every layer](Rate-Limiting-at-Every-Layer.md). Nothing on this page depends on them.

Next: [Detection, Wazuh and the landscape](Detection-and-Monitoring-Wazuh-and-the-Landscape.md).

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: the Suricata exercises were run once on Linux, offline, in a container; everything else was not.** On **2026-10-22** the author ran every Bash command and Python script in Exercises 1 to 8 ([Exercises 1 to 3](IDS-and-IPS-Snort-and-Suricata-Part-2-The-Free-Lab-Setup-and-Exercises-1-to-3.md#free-path-a-sensor-on-your-own-computer-offline), then [Exercises 4 to 8](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#free-path-continued-exercises-4-to-8-from-the-free-path-section-of-the-original-page)) on a Debian-based Linux machine as an ordinary user, with no `sudo`, using Suricata **8.0.7** from a container image under rootless Podman (the container had no network), Python 3, `tcpdump` and `tshark`. The output pasted in those exercises is trimmed from those runs. **Not run:** every PowerShell command (written from the Podman and PowerShell documentation, marked **est.**), anything on Windows or macOS, Docker (the commands are the same shape, but I did not run them), **Snort** in any version (the Snort rule shown is **est.**), a live capture on a network interface, an in-line (IPS) setup on any machine, the Emerging Threats Open ruleset (I read its pages and license; I did not download the rules), Wazuh, pfSense, OPNsense, any cloud traffic mirror, and TLS inspection. Those parts are written from each project's own pages, listed in the [claims register](IDS-and-IPS-Snort-and-Suricata-Part-4-Live-Sensor-Threat-Model-the-Loop-and-Claims.md#claims-register), and say so where it matters. Versions change; trust your terminal over this page.

> **Prerequisites.** You can open a terminal and run a command ([The terminal and your first script](Terminal-and-Your-First-Script.md)), you know what a port, TCP and a firewall rule are ([Networking basics](Networking-Basics-for-This-Project.md)), and you have read what a log, a rule and a false positive are ([Logs, SIEM and detection basics](Logs-SIEM-and-Detection-Basics.md#rules-baselines-and-the-two-ways-to-be-wrong)). For the hands-on part: Python 3, `tcpdump` or `tshark` (to look at the capture), and Podman or rootless Docker (to run Suricata without installing it). About four hours for the reading and the free exercises (est.).

## The parts

This page is split into four parts so each stays readable. Read them in order; the text is unchanged from the single page.

1. [Concepts, engines, rules and tuning](IDS-and-IPS-Snort-and-Suricata-Part-1-Concepts-Engines-Rules-and-Tuning.md): What an IDS and an IPS are, where a sensor goes, Snort 2, Snort 3 and Suricata, reading a rule, rule feeds, tuning, sizing, appliances and the SIEM.
2. [The free lab setup and exercises 1 to 3](IDS-and-IPS-Snort-and-Suricata-Part-2-The-Free-Lab-Setup-and-Exercises-1-to-3.md): The free path: ground rules, the lab files, then Exercises 1 to 3, checking your tools, building the capture and running the rules.
3. [Exercises 4 to 8: breaking, tuning and evading](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md): Exercises 4 to 8: breaking the rule, tuning the false positive, reading the stats, a loopback capture and evading your own rule.
4. [The live sensor, threat model, the loop and the claims register](IDS-and-IPS-Snort-and-Suricata-Part-4-Live-Sensor-Threat-Model-the-Loop-and-Claims.md): The optional live sensor, how an attacker gets past a sensor, the threat model of the IDS itself, the build, break, detect loop, the checkpoint, common mistakes and the claims register.

## Exercise index

Every exercise follows predict, do, check, undo. All are free and local; Exercise 7 is optional.

- [Exercise 1: check your tools, pull the image, prove it is offline](IDS-and-IPS-Snort-and-Suricata-Part-2-The-Free-Lab-Setup-and-Exercises-1-to-3.md#exercise-1-check-your-tools-pull-the-image-prove-it-is-offline)
- [Exercise 2: build the capture, and read it before Suricata does](IDS-and-IPS-Snort-and-Suricata-Part-2-The-Free-Lab-Setup-and-Exercises-1-to-3.md#exercise-2-build-the-capture-and-read-it-before-suricata-does)
- [Exercise 3: run the rules and read the alert](IDS-and-IPS-Snort-and-Suricata-Part-2-The-Free-Lab-Setup-and-Exercises-1-to-3.md#exercise-3-run-the-rules-and-read-the-alert)
- [Exercise 4: break the rule, and see which breaks are loud](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#exercise-4-break-the-rule-and-see-which-breaks-are-loud)
- [Exercise 5: tune the false positive](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#exercise-5-tune-the-false-positive)
- [Exercise 6: read the stats](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#exercise-6-read-the-stats)
- [Exercise 7 (optional): capture your own loopback traffic](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#exercise-7-optional-capture-your-own-loopback-traffic)
- [Exercise 8: evade your own rule, then fix it](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#exercise-8-evade-your-own-rule-then-fix-it)
