# IDS and IPS: Snort and Suricata, part 1: Concepts, engines, rules and tuning

Part 1 of 4 of [IDS and IPS: Snort and Suricata](IDS-and-IPS-Snort-and-Suricata.md): what an IDS and an IPS are, where a sensor goes, Snort 2, Snort 3 and Suricata, reading a rule, rule feeds, tuning, sizing, appliances and the SIEM.

Next: [The free lab setup and exercises 1 to 3](IDS-and-IPS-Snort-and-Suricata-Part-2-The-Free-Lab-Setup-and-Exercises-1-to-3.md)

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: the Suricata exercises were run once on Linux, offline, in a container; everything else was not.** On **2026-10-22** the author ran every Bash command and Python script in Exercises 1 to 8 ([Exercises 1 to 3](IDS-and-IPS-Snort-and-Suricata-Part-2-The-Free-Lab-Setup-and-Exercises-1-to-3.md#free-path-a-sensor-on-your-own-computer-offline), then [Exercises 4 to 8](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#free-path-continued-exercises-4-to-8-from-the-free-path-section-of-the-original-page)) on a Debian-based Linux machine as an ordinary user, with no `sudo`, using Suricata **8.0.7** from a container image under rootless Podman (the container had no network), Python 3, `tcpdump` and `tshark`. The output pasted in those exercises is trimmed from those runs. **Not run:** every PowerShell command (written from the Podman and PowerShell documentation, marked **est.**), anything on Windows or macOS, Docker (the commands are the same shape, but I did not run them), **Snort** in any version (the Snort rule shown is **est.**), a live capture on a network interface, an in-line (IPS) setup on any machine, the Emerging Threats Open ruleset (I read its pages and license; I did not download the rules), Wazuh, pfSense, OPNsense, any cloud traffic mirror, and TLS inspection. Those parts are written from each project's own pages, listed in the [claims register](IDS-and-IPS-Snort-and-Suricata-Part-4-Live-Sensor-Threat-Model-the-Loop-and-Claims.md#claims-register), and say so where it matters. Versions change; trust your terminal over this page.

> **Prerequisites.** You can open a terminal and run a command ([The terminal and your first script](Terminal-and-Your-First-Script.md)), you know what a port, TCP and a firewall rule are ([Networking basics](Networking-Basics-for-This-Project.md)), and you have read what a log, a rule and a false positive are ([Logs, SIEM and detection basics](Logs-SIEM-and-Detection-Basics.md#rules-baselines-and-the-two-ways-to-be-wrong)). For the hands-on part: Python 3, `tcpdump` or `tshark` (to look at the capture), and Podman or rootless Docker (to run Suricata without installing it). About four hours for the reading and the free exercises (est.).

## What you will be able to do

- Say what an IDS and an IPS are, how they differ from a firewall, and why an IPS is the riskier of the two to run.
- Say where a sensor can watch traffic (in line, on a tap, on a SPAN port, on a cloud mirror), and what each choice costs you.
- Say what a network sensor and a host sensor each see, and what encrypted traffic hides from the first.
- Tell a signature from an anomaly rule, and say what each is good and bad at.
- Place a sensor on a small network diagram (edge, DMZ, east-west, cloud mirror) and defend the choice.
- Say how Snort 2, Snort 3 and Suricata relate: who makes each, what state each is in, and where their rules do and do not carry over.
- Read a rule field by field: action, protocol, addresses, ports, direction and the options `msg`, `flow`, `content`, `classtype`, `sid`, `rev`, `metadata`.
- Say where rules come from, who owns them and what their licenses allow, and why a rule feed is a supply chain.
- Run Suricata offline on a capture you build yourself, write a rule from the local `sid` range, see its alert in `eve.json`, break the rule, and notice when a broken rule says nothing.
- Tune a noisy rule with a `suppress` entry and a `threshold` entry, and read the counters that show what the tuning did.
- Describe, at concept level, how an attacker evades an IDS (fragmentation, encryption, patience, rule-matching gaps) and what a defender does about each.
- Threat-model the IDS itself: sensor compromise, rule poisoning, resource exhaustion and log tampering.

## The words, in plain language

An **intrusion detection system (IDS)** watches traffic or activity and raises an alert when something matches what it was told to look for. It does not stop anything. An **intrusion prevention system (IPS)** does the same and then acts: it drops the packet or resets the connection. The Suricata project describes its engine as a "high performance Network IDS, IPS and Network Security Monitoring engine" ([What is Suricata](https://docs.suricata.io/en/suricata-8.0.7/what-is-suricata.html), read 2026-10-22). One program, three jobs; which job it does is a matter of how you connect it and what the rules say.

| Question | Firewall (packet filter) | IDS | IPS |
|---|---|---|---|
| Decides on | Addresses, ports, protocol, connection state | The contents of the traffic too (the bytes, the protocol messages) | The same as an IDS |
| Default | Often deny ([default deny](Subnets-NAT-and-Firewalls-By-Hand.md#firewalls)) | Allows everything; it only watches | Suricata's docs say IPS mode "will allow all traffic, and will use drop or reject rules to block unwanted traffic" |
| Where it sits | In the path | Beside the path (a copy of the traffic) or in the path, set to alert only | In the path |
| If it is wrong | A wrong rule blocks or admits | A wrong rule is a wrong alert or a missed one | A wrong rule **breaks something real**, or lets it through |
| If it fails | Depends on the design | You lose visibility | You lose the link, or you lose the protection, depending on how you set the failure behavior |

Two lines to keep. A firewall answers "may these two machines talk on this port?". An IDS answers "is what they are saying on that port what we expect?". And an IPS is an IDS with a hand on the plug, which is why many teams run the same rules in alert-only mode first and promote only the rules they trust ([Logs, SIEM and detection basics: the family of tools](Logs-SIEM-and-Detection-Basics.md#the-family-of-tools-in-one-table)).

### Passive and in line

A **passive** sensor receives a copy of the traffic and normally does not change it. An **in-line** sensor sits in the path: every packet goes through it, so it can drop packets, and it can also be the reason the network stops. Suricata's documentation puts it this way: IPS mode "is generally used inline", either at layer 2 (a bridge, "for example using AF_PACKET or DPDK") or at layer 3 ("routing, for example in NFQueue or IPFW") ([IPS Concept](https://docs.suricata.io/en/suricata-8.0.7/ips/ips-concept.html), read 2026-10-22).

How a passive sensor gets its copy:

- **A network tap**: a small device spliced into a cable that copies each direction of the traffic to a monitoring port. A breakout tap, for example, has two connectors for the existing line and two outputs, one per direction ([Wireshark: Ethernet capture setup](https://wiki.wireshark.org/CaptureSetup/Ethernet), read 2026-10-22). It sees everything on that link and can be tested and trusted; it costs a device per link.
- **A SPAN port** (also called port mirroring or port monitoring): a feature of a managed switch that copies the traffic of chosen ports to another port. "SPAN" is Cisco's name; the same page lists others ("Roving Analysis" from 3Com among them). It warns that the monitoring port must be at least as fast as the monitored one "or you will certainly lose packets", and that some switches cannot mirror everything. A SPAN port is cheap and easy and can silently drop packets under load.
- **A cloud mirror**: a cloud provider feature that copies a network interface's traffic to a collector. Amazon describes Traffic Mirroring as a feature "that you can use to copy network traffic from an elastic network interface" to "out-of-band security and monitoring appliances", with a source, a filter, a target and a session as its parts ([What is Traffic Mirroring](https://docs.aws.amazon.com/vpc/latest/mirroring/what-is-traffic-mirroring.html), read 2026-10-22). Other clouds have their own versions; read your provider's page and price list before you count on one. This page gives no price because I did not read one.
- **The sensor is the router or the host**: the engine runs on the machine that forwards or receives the traffic. That is how the pfSense and OPNsense packages work (below).

### Network-based and host-based

A **network IDS (NIDS)** watches traffic on the wire: Suricata and Snort are the examples on this page. It sees the traffic of every machine whose packets reach it, with no agent to install, but only what crosses that wire, and not what is encrypted. A **host IDS (HIDS)** runs on the machine and watches its files, processes, logins and logs: Wazuh is the example in this project ([Detection, Wazuh and the landscape](Detection-and-Monitoring-Wazuh-and-the-Landscape.md)). It sees what happened inside the machine after decryption, but only on machines that run the agent, and an attacker who takes over the machine can try to blind or rewrite it. You want both; each covers the other's blind spot. File-integrity checking, a HIDS technique, is the next lesson in this track ([File integrity and alerting](File-Integrity-and-Alerting-Tripwire-AIDE-Wazuh.md)).

### Signature and anomaly

A **signature** (also "rule") describes one known-bad thing: "a request whose path starts with `/cah-lab/probe`", "a TLS handshake naming this domain". It is precise and explainable (you can read why it fired), and it only finds what someone wrote it for. An **anomaly** detector learns or is told what normal looks like and flags the difference: "this host never talks to port 445, and now it does". It can find what nobody wrote a rule for, and it is noisy, because normal changes and unusual is not the same as hostile. Most production setups are mostly signatures with some anomaly flavor. Snort 3's page lists a machine-learning component, SnortML, and Suricata has its own anomaly and protocol-violation events; I did not read enough about either to say how well they work, so this page teaches signatures and counting rules, which you can build and check yourself.

### Where to put a sensor

A sensor is only as good as what it can see. Draw the network first, then ask of each candidate spot: what traffic crosses here, in which form (before or after NAT, encrypted or not), and what do I lose if the sensor fails?

| Spot | What it sees | Good for | Limits |
|---|---|---|---|
| **Edge** (just inside the internet link) | All traffic in and out of the site | Known-bad destinations, scans and exploit attempts from outside, command-and-control calls from inside | Behind NAT you see translated addresses: OPNsense's documentation warns that on a WAN interface "all the traffic is originating from your firewall and not from the actual machine behind it that is likely triggering the alert" ([OPNsense IDS and IPS](https://docs.opnsense.org/manual/ips.html), read 2026-10-22). A large share of the traffic is TLS (est.). |
| **DMZ** (the zone with the public servers) | Traffic to and from the exposed servers, after the edge filter | Attacks on your public services, a compromised server calling out | If TLS ends on the load balancer, you see plaintext only after that point. |
| **East-west** (between internal segments) | Machine-to-machine traffic that never reaches the edge | Lateral movement ([Threats in plain words](Threats-in-Plain-Words.md#lateral-movement)), a compromised host probing its neighbors | Needs a tap or mirror per segment, and a lot of internal traffic is noisy and encrypted. This is the placement most small sites skip. |
| **Cloud mirror** | A copy of chosen interfaces' traffic, delivered to a collector | Sites with no switch to mirror | Provider limits, cost, and the collector is one more machine to protect. |
| **On the host** | Traffic to and from that one machine, decrypted at the application if you use a host agent | The one machine you care most about | Per-machine work. |

The question "edge or inside?" has a common answer: both, with different jobs. The edge sensor tells you what is being thrown at you; the internal sensor tells you what got in. If you can only afford one, put it where you can both see the real addresses and be sure the feed is complete.

### What encryption hides

Most web traffic is **TLS**. A network sensor on a TLS flow can read the addresses, ports, sizes, timing, and some of the handshake, and not the request inside. How much of the handshake depends on the version: TLS 1.3 says "All handshake messages after the ServerHello are now encrypted" ([RFC 8446, section 1.2](https://www.rfc-editor.org/rfc/rfc8446.txt), read 2026-10-22), so the server certificate that a TLS 1.2 sensor could read is hidden in 1.3. The client's first message still names the site it wants (the **SNI**, server name indication) unless the client uses **Encrypted Client Hello**, which hides that message as well and is specified in [RFC 9849](https://www.rfc-editor.org/rfc/rfc9849.txt) (March 2026, read 2026-10-22). Suricata can log TLS fields including `sni`, `ja3` and `ja4` fingerprints (a hash of how a client builds its handshake) when they are visible ([EVE JSON output](https://docs.suricata.io/en/suricata-8.0.7/output/eve/eve-json-output.html), read 2026-10-22).

So with TLS in the way a network sensor can still do three useful things: match on the visible metadata (destination, SNI while it is visible, fingerprints), notice patterns in size and timing, and tell you a flow exists. Without the keys, it cannot read an attack inside the encrypted request. Your choices are to end TLS somewhere you control and inspect after that (a reverse proxy, a load balancer, a WAF; this puts a key and a copy of all your plaintext in one more place, so it is a design decision with its own threat model), or to detect on the host, where the traffic has been decrypted anyway. This is the main reason a modern setup is network sensor plus host agent plus logs, not any one of them.

## Snort 2, Snort 3 and Suricata

Two engines and three generations come up in every conversation about this. Facts below are from each project's own pages, read 2026-10-22; the first four are the ones people get wrong.

| Property | Snort 2 | Snort 3 | Suricata |
|---|---|---|---|
| Who makes it | Cisco (snort.org shows "© Cisco"; its license page says "Cisco uses a dual license strategy") | Cisco, developed "in close collaboration with the Snort community" | The Open Information Security Foundation (OISF), "a community-run non-profit foundation" |
| State today | **End of life.** Cisco Talos's blog post of **2026-10-21** says all open-source Snort2 versions "have now formally reached its end-of-life (EOL) and end-of-support (EOS)" and that Talos "will no longer provide rule support" for any of them | Current release on the downloads page: **3.12.4.0** | Stable **8.0.7**, released September 15, 2026; **7.0.17** is listed as End-of-Life |
| Engine license | GPL version 2 | GPL version 2 | GPL version 2 |
| Threads | "One per process" packet thread | "Any number per process", shared configuration | Multi-threaded: "multiple threads are active at once" |
| Configuration | `snort.conf` | Lua (`snort.lua`); "backwards compatibility with Snort 2 was sacrificed" | One YAML file (`suricata.yaml`) |
| Rule syntax | The original | Text rules "with syntax tweaks, so your 2.X rules must be fixed up"; `snort2lua` converts them | Similar header and options with documented differences from Snort 2.9 |
| Alert output | Not read | Loggers include `alert_fast`, `alert_csv` and `alert_json` | **EVE JSON** (`eve.json`), one JSON object per line |
| Inline capture | Through its DAQ library (version 2.x) | DAQ modules including AFPacket, NFQ, Divert and Netmap | AF_PACKET (layer 2), NFQUEUE (layer 3), also DPDK and netmap |
| Lua | Not used (`snort.conf`) | Configuration and "LuaJIT scriptable rule options and loggers" | Lua scripting in rules (the `lua` keyword); since Suricata 8.0 "Lua rules are enabled by default and run in a sandboxed environment" |

Sources: [Snort blog, 2026-10-21](https://blog.snort.org/), [Snort 3 page](https://www.snort.org/snort3), [Snort license](https://www.snort.org/license), [Snort downloads](https://www.snort.org/downloads), [Snort 3 user manual](https://www.snort.org/downloads/snortplus/snort_user.html), [Snort 3 reference manual](https://www.snort.org/downloads/snortplus/snort_reference.html), [Suricata download page](https://suricata.io/download/), [Suricata runmodes](https://docs.suricata.io/en/suricata-8.0.7/performance/runmodes.html), [Suricata Lua detection](https://docs.suricata.io/en/suricata-8.0.7/rules/lua-detection.html).

Some things this table does not say, on purpose. **Which is faster** depends on the rules, the traffic, the hardware and the tuning; I ran neither on a busy link and give no ranking. **Which has better rules** depends on which feed you license; see below. **Snort 3 is not Snort 2 with a new number**: its own manual calls it a redesign in which your old configuration "won't work as is". If you inherit a Snort 2 sensor, the vendor's lifecycle post above is your reason to plan a move; whether the move goes to Snort 3 or to Suricata is a question for your rules, your staff and your platform, not for this table.

### What about "compatible rules"?

The rule languages share a shape (an action, a header, and options in parentheses) and the rules in this lesson read like Snort rules to anyone who has seen one. They are not interchangeable files. Suricata's own page [Differences From Snort](https://docs.suricata.io/en/suricata-8.0.7/rules/differences-from-snort.html) lists behavior that differs even for a rule that parses in both: how `urilen` ranges are counted, what the `http_header` buffer contains, how protocol detection ignores ports. Snort 3 changed its syntax again. The Emerging Threats Open downloads are published per engine and version ("`suricata-$version`" and "`snort-$version`" in the download instructions), which is the project telling you they are different files. Treat a copied rule as untested until it has fired on a capture you control.

### Why this lesson uses Suricata

It runs offline in a container image with one command, reads a capture file, and writes JSON a script can count. That is a reason about a classroom, not a verdict: Snort 3 teaches the same ideas with a Lua configuration file and a `-r some.pcap` flag, and I did not run it.

## Reading a rule

The example rule below is the one in Suricata's documentation. Read it left to right.

```text
alert http $HOME_NET any -> $EXTERNAL_NET any (msg:"HTTP GET Request Containing Rule in URI"; flow:established,to_server; http.method; content:"GET"; http.uri; content:"rule"; fast_pattern; classtype:bad-unknown; sid:123; rev:1;)
```

| Part | In the example | What it does |
|---|---|---|
| **Action** | `alert` | What happens on a match. Suricata's list: `alert`, `pass` (stop inspecting this packet), `drop`, and the `reject` family (send a reset or an ICMP error). In IDS mode a `drop` rule only alerts (observed: the alert says `"action":"allowed"`); it takes IPS mode to drop. |
| **Protocol** | `http` | Limits the rule to that protocol. Suricata detects the application protocol itself, so `http` here means "this stream is HTTP", on any port. |
| **Source address and port** | `$HOME_NET any` | Where the traffic comes from. `$HOME_NET` is a variable you set in the YAML file to your own address ranges; `any` means every port. |
| **Direction** | `->` | From source to destination. `<>` means either way. |
| **Destination** | `$EXTERNAL_NET any` | Where it goes. `$EXTERNAL_NET` defaults to "not `$HOME_NET`". |
| **`msg`** | the quoted text | What a human reads in the alert. Make it say what was matched. |
| **`flow`** | `established,to_server` | Only on an established TCP connection, and only in the direction toward the server. This makes a rule faster and less noisy than one that looks at every packet. |
| **`http.method`, `content`, `http.uri`** | `content:"GET"` and so on | A **sticky buffer** names which part of the message the next `content` match looks in: first the method, then the URI. `content` is a literal byte pattern. |
| **`fast_pattern`** | | Tells the engine which `content` to use as the quick pre-filter. A performance hint. |
| **`classtype`** | `bad-unknown` | The rule's category, from the `classification.config` file. It sets the "Classification" and a default priority in the alert. |
| **`sid`** | `123` | The **signature ID**, a number that names the rule. |
| **`rev`** | `1` | The revision; bump it every time you change the rule. |
| **`metadata`** | (not in this example) | Free `key value` pairs for your tooling: who wrote it, when, which product it applies to. Emerging Threats rules carry `created_at`/`updated_at` fields here. |

The list of actions, protocols and the sentence about the `sid` come from [Rules Format](https://docs.suricata.io/en/suricata-8.0.7/rules/intro.html) and [Meta Keywords](https://docs.suricata.io/en/suricata-8.0.7/rules/meta.html), read 2026-10-22. The `metadata` keyword is "additional, non-functional, information" in the same Meta Keywords page; the ET `created_at` and `updated_at` fields are visible in the sample rule on the thresholding page.

**Which `sid`s are yours.** Suricata's page says "There are reserved ranges of sids" and points at [sidallocation.org](https://sidallocation.org/), which lists `1000000-1999999` as "Reserved for Local Use - Put your custom rules in this range to avoid conflicts" (read 2026-10-22). The same page lists `2000000` and up for Emerging Threats and other feeds. A sid is how a threshold, a suppression, a dashboard and an alert-handling runbook all find a rule, so two rules with one sid is a bug that shows up as the wrong rule being quieted. This lesson uses `1000001` and `1000002`.

The same rule in Snort 3's style, **est.** (written from its manual's `alert http ( ... http_uri:"attack"; ...)` example; I did not run Snort):

```text
alert http
(
    msg:"CAH LAB request for the probe path";
    flow:established, to_server;
    http_uri;
    content:"/cah-lab/probe";
    sid:1000001;
    rev:1;
)
```

## Where rules come from

Almost nobody writes a whole rule set. You subscribe to one, tune it, and add a few local rules for what only you know. The feeds differ in who writes them, what they cost, and what the license lets you do.

| Feed | Made by | License terms, as I read them | Notes |
|---|---|---|---|
| **Emerging Threats Open (ET Open)** | Proofpoint's Emerging Threats team | The `LICENSE` file in the download folder says rules with sids 2000000 to 2799999 are "covered under the BSD License"; some others are GPLv2; sids 2800000 to 2900000 are Emerging Threats Pro and covered by a separate license | Per-engine download URLs. The instructions suggest "once daily" updates on weekdays, a `version.txt` check, and MD5 files for validating downloads. Suricata's docs call it "free and a good reference that has a wide range of signature examples". |
| **Emerging Threats Pro** | The same team | A separate commercial license (not read) | The "Pro" in the sid ranges above. |
| **Snort Community rules** | Cisco Talos | GPLv2, per the Snort license page: "The source-code license governing your use of the Snort Engine and the Community Snort Rules is the GNU General Public License Version 2" | A smaller set, downloadable by anyone from snort.org. |
| **Snort Registered / Subscriber rules** (Talos) | Cisco Talos | "Proprietary Snort Rules": you "must enroll either as a registered user or as a subscriber", and the Non-Commercial Use License allows personal use only, not use "for commercial profit or gain" | Read the license page and the Talos pricing before using them in a business. I did not read the subscriber terms in full. |
| **Your own local rules** | You | Yours | Small, specific, and the only ones that know your environment. This lesson writes two. |
| **Other feeds** (OPNsense lists several, for example abuse.ch lists) | Various | Each its own | Read each license; "free to download" does not mean "free to use in a product". |

Sources: [ET Open download folder and LICENSE](https://rules.emergingthreats.net/open/suricata-8.0.7/), [ET Open instructions](https://rules.emergingthreats.net/OPEN_download_instructions.html), [Snort license](https://www.snort.org/license), [Snort downloads](https://www.snort.org/downloads), [OPNsense IDS and IPS](https://docs.opnsense.org/manual/ips.html), read 2026-10-22.

**A rule feed is a supply chain.** You pull text from the internet on a schedule, and your sensor treats it as instructions. Suricata's security page names it: "supply chain attacks, particularly around rule distribution, could potentially target Suricata installations" ([Security Considerations](https://docs.suricata.io/en/suricata-8.0.7/security.html), read 2026-10-22). The ET instructions give MD5 hashes; a hash published at the same place as the file shows the download was not corrupted, and says little about whether the publisher was compromised. Practical habits: pull through one updater (the ET page calls Suricata-Update "the preferred method" for Suricata), keep the rule files in version control, read the diff before a big update goes live, and keep your local rules in a separate file so an update never overwrites them.

## Tuning

A new sensor with a full rule set is loud. Tuning is the work of making the alerts mean something: keeping what you can act on and quieting what you cannot. The tools, from narrowest to broadest:

- **Fix the rule or the variable.** Most noise comes from `$HOME_NET` being wrong (see the OPNsense NAT warning above) or a rule watching a port or service you do not run. This is the first thing to check and the cheapest fix.
- **Suppress.** Suricata's `threshold.config` file takes lines like `suppress gen_id 1, sig_id 2002087, track by_src, ip 203.0.113.67` (the documentation's example uses a different address), which makes sure that signature "will never match for src host" that address. The documentation notes that "Actions performed when a rule matches, such as setting a flowbit, are still performed". Use it for a known-good source: the monitoring system that checks `/healthcheck` every five seconds. The cost: an attacker on that address is also silent for that rule.
- **Threshold.** A `threshold` line, in the file or in the rule, limits how often a rule alerts: `type limit` allows at most `count` alerts per `seconds`; `type threshold` alerts only after `count` matches; `type both` combines them; `backoff` alerts at growing intervals. Use it for a rule that is right about each event and wrong to tell you about all of them. The cost: you see fewer events, so a count is a count of alerts, not of events.
- **Disable the rule.** Suricata-Update, the rule updater, reads a `disable.conf` file for rules to turn off ([Rule Management with Suricata-Update](https://docs.suricata.io/en/suricata-8.0.7/rule-management/suricata-update.html)). Use it when a rule is wrong for your environment as a whole and no narrower fix helps. Write down why, because the next person will wonder.
- **Rate-filter and action change.** `rate_filter` can change a rule's action when it fires too often, for example from `alert` to `drop` for an address that trips a rule ten times in a minute. It is an IPS tool; test it as alert-only first.

Source: [Global thresholds](https://docs.suricata.io/en/suricata-8.0.7/configuration/global-thresholds.html) and [Thresholding Keywords](https://docs.suricata.io/en/suricata-8.0.7/rules/thresholding.html), read 2026-10-22. [Exercise 5](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#exercise-5-tune-the-false-positive) runs a suppression and a threshold on the capture you build.

### False positives and false negatives

A **false positive** is an alert for something that is not a problem. A **false negative** is a problem with no alert. You will not drive both to zero; tuning trades one for the other, and the trade has a cost each way ([Logs, SIEM and detection basics: alert fatigue](Logs-SIEM-and-Detection-Basics.md#alert-fatigue)). Two things about an IDS make the trade harder than for a log rule.

First, a false negative is silent. A quiet sensor looks exactly like a healthy network. The only way to know a rule still works is to test it: replay a known capture that should alert, and check that it does, on a schedule and after every rule or version change. [Exercise 4](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md#exercise-4-break-the-rule-and-see-which-breaks-are-loud) shows two ways a rule can stop working with no alarm.

Second, an IPS turns a false positive into an outage. That is why the order of work is: run alert-only, read the alerts for a few weeks, tune, and only then promote rules to drop.

## Performance and sizing, at a concept level

I measured nothing here about throughput, and this page gives no numbers for it. What the documentation says about what matters:

- **Traffic volume and packet size.** The sensor has to keep up with every packet or it drops some, and a dropped packet is a blind spot. With AF_PACKET, Suricata's tuning page describes a per-thread ring buffer: "If any of the buffers gets filled (for example packet processing can not keep up) that will result in packet drop counters increasing in the stats logs."
- **Number of rules and what they inspect.** More rules and more application-layer buffers mean more work per packet. The `fast_pattern` hint, `flow` conditions and a good pattern-matching algorithm (`mpm-algo`; the tuning page says "On supported platforms, Hyperscan is the best option") reduce it.
- **Threads and memory.** Suricata runs "workers" threads that each carry the whole pipeline; Snort 3 shares configuration among packet threads so memory does not multiply per process. Memory caps (`memcap`) for flows, streams and reassembly decide what happens at overload.
- **In-line adds risk.** An in-line sensor that cannot keep up adds delay or drops traffic that nobody meant to drop. The IPS documentation notes that new data in IPS mode "is inspected immediately, together with previous data where possible", in a sliding window, so there "can be significant rescanning of data, which has a performance impact".
- **Sizing is an experiment.** Start from your link speed and your busiest hour, capture an hour of real (permitted) traffic, replay it through a test sensor with your rule set, and watch the drop counters and the CPU. Add headroom. Do not size from a vendor's number you did not reproduce.

Sources: [Tuning considerations](https://docs.suricata.io/en/suricata-8.0.7/performance/tuning-considerations.html), [Runmodes](https://docs.suricata.io/en/suricata-8.0.7/performance/runmodes.html), [IPS Concept](https://docs.suricata.io/en/suricata-8.0.7/ips/ips-concept.html), read 2026-10-22.

## IDS and IPS on a firewall appliance: pfSense and OPNsense

Many small sites meet an IDS first as a package on the firewall, not as a server in a rack. What I read:

- **pfSense**: Netgate's documentation says pfSense "can act in an Intrusion Detection System (IDS) / Intrusion Prevention System (IPS) role with add-on packages like Snort and Suricata", and that the two packages "share many design similarities" ([pfSense IDS / IPS](https://docs.netgate.com/pfsense/en/latest/packages/snort/index.html), page last updated June 30, 2022, read 2026-10-22). The [package list](https://docs.netgate.com/pfsense/en/latest/packages/list.html) describes Suricata as "A high performance network IDS/IPS and security monitoring engine by OISF". I did not read the package's own settings pages, so I say nothing here about its modes or defaults.
- **OPNsense**: The manual says its IPS "is based on Suricata and utilizes Netmap to enhance performance". Its settings page offers a packet-capture mode for IDS (alerts only), a Netmap mode for IPS (alerts and discards), and a Divert mode for IPS that works through firewall rules. It warns that with no rulesets downloaded "the system is active without any rules", that IPS mode wants hardware offloading features disabled, and that "it usually does not improve security to use the WAN interface when in IPS mode because it would drop the packet that would have also been dropped by the firewall". It can ship the EVE log to syslog ([OPNsense IDS and IPS](https://docs.opnsense.org/manual/ips.html), read 2026-10-22).

How this ties to the rest of the track: the appliance's packet filter is the firewall layer ([Packet filters compared](Packet-Filters-Compared-iptables-nftables-ufw-pf.md)), and the IDS package is the content-inspection layer on the same box. They share a CPU, so a busy rule set competes with routing. They also share a failure domain: if the box is compromised, so are both.

## How alerts reach a SIEM

Suricata writes **EVE JSON**: "The EVE output facility outputs alerts, anomalies, metadata, file info and protocol specific records through JSON", normally into one file, `eve.json`, one JSON object per line ([EVE JSON Output](https://docs.suricata.io/en/suricata-8.0.7/output/eve/eve-json-output.html), read 2026-10-22). Each line has an `event_type` (`alert`, `http`, `flow`, `tls`, `dns`, `stats` and more), a timestamp, the addresses and ports, and a `flow_id` that ties events from one connection together. [Exercise 3](IDS-and-IPS-Snort-and-Suricata-Part-2-The-Free-Lab-Setup-and-Exercises-1-to-3.md#exercise-3-run-the-rules-and-read-the-alert) shows one.

To get those lines to a SIEM ([Logs, SIEM and detection basics](Logs-SIEM-and-Detection-Basics.md)), something has to read the file or receive the lines. Options the docs describe: the EVE file read by an agent, EVE sent to syslog, or sent to Redis. Wazuh's proof-of-concept guide for Suricata uses the first: the Wazuh agent on the Suricata machine gets a `localfile` block with `log_format` set to `json` and `location` set to `/var/log/suricata/eve.json`, after which "Wazuh automatically parses data from /var/log/suricata/eve.json and generates related alerts", findable by the `suricata` rule group ([Wazuh: Network IDS integration](https://documentation.wazuh.com/current/proof-of-concept-guide/integrate-network-ids-suricata.html), read 2026-10-22; I did not run it). That guide tested Suricata 6.0.8, so check the current EVE field names for your version.

Three decisions when you wire it:

- **Which event types to ship.** Alerts are small and precious. `flow`, `http` and `dns` records are large and useful for investigations. Ship alerts as a rule and the rest as storage and the SIEM's price allow.
- **Keep the sensor's clock right.** Alerts from a sensor with a wrong clock land in the wrong place in the timeline ([Logs lesson: time](Logs-SIEM-and-Detection-Basics.md#time-why-clocks-have-to-agree)).
- **Ship it off the box.** A sensor that has been taken over can rewrite its own file. The copy that already left is the one you can trust ([threat model in part 4](IDS-and-IPS-Snort-and-Suricata-Part-4-Live-Sensor-Threat-Model-the-Loop-and-Claims.md#threat-model-of-the-ids-itself)).

Wazuh's own detection lives on the hosts; see [Detection, Wazuh and the landscape](Detection-and-Monitoring-Wazuh-and-the-Landscape.md) for how this project uses it, and [Deception alerts in the SIEM](Deception-and-Honeypots-Alerts-in-the-SIEM.md) for another source of JSON events. T-Pot ships a Suricata engine as one of its network watchers ([T-Pot at home](Deception-and-Honeypots-T-Pot-at-Home.md)).
