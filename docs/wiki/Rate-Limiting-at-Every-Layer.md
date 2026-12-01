# Rate limiting at every layer: deciding what to count, and where

Lesson D4, the last of four lessons on network and host defense. Read it after [Subnets, NAT and firewalls by hand](Subnets-NAT-and-Firewalls-By-Hand.md) and [APIs and tokens from zero](APIs-and-Tokens-From-Zero.md), because it uses their words (NAT, firewall, `429`, token, scope). It is written to be read after [How a web request works](How-a-Web-Request-Works.md) too, since that page names the CDN, the proxy and the load balancer that this page tells apart. The other three lessons in the track are [Packet filters compared: iptables, nftables, UFW and pf](Packet-Filters-Compared-iptables-nftables-ufw-pf.md), [IDS and IPS: Snort and Suricata](IDS-and-IPS-Snort-and-Suricata.md) and [File integrity and alerting: Tripwire, AIDE and Wazuh](File-Integrity-and-Alerting-Tripwire-AIDE-Wazuh.md). This page does not depend on them.

Next: [Detection, Wazuh and the landscape](Detection-and-Monitoring-Wazuh-and-the-Landscape.md).

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: the algorithm demos, the Nginx container lab, the namespace firewall lab and the per-key quota demo were run on Linux; the PowerShell, Docker, macOS and Windows versions, the Cloudflare rule and the DNS, HAProxy and fail2ban snippets were not run.** On **2026-10-22** the author ran every Bash and Python command in the free path on a Debian-based Linux machine with Python 3.13, curl 8.21.0, Podman 5.4.2 (rootless), the `nginx:1.30.6-alpine` image and nftables 1.1.3, and pasted trimmed output from those runs. **Not run:** every PowerShell script (there was no PowerShell on the machine; they are written from Microsoft's documentation and marked **est.**), anything on Docker, Docker Desktop, macOS or Windows, the optional own-account path, and the configuration snippets for HAProxy, BIND, Unbound and fail2ban (they are read from each project's manual and are examples of shape, not tested setups). Vendor and standards claims were read on **2026-10-22**; the [claims register](Rate-Limiting-at-Every-Layer-Part-4-Quota-Threat-Model-and-Claims.md#claims-register) says what was read and what was run. Anything not in that register is general knowledge and marked **est.** where it matters. Rate limiting is a place where products change plan limits and defaults often, so treat every number taken from a vendor page as a snapshot.

> **Prerequisites.** A terminal and `curl` ([The terminal and your first script](Terminal-and-Your-First-Script.md)); Python 3 for the demos. For the Nginx lab, Podman or Docker on a machine you own. For the namespace lab, Linux. You do not need an account, a domain or any money. About 2 hours for the reading and the free exercises (est.).

## The parts

This page is split into four parts so each stays readable. Read them in order; the text is unchanged from the single page.

1. [Words, algorithms and what to count by](Rate-Limiting-at-Every-Layer-Part-1-Words-Algorithms-and-What-to-Count-By.md): The words, the algorithms with Exercise 1, and what to count by with Exercise 2.
2. [Each layer, and the lab setup](Rate-Limiting-at-Every-Layer-Part-2-Each-Layer-and-the-Lab-Setup.md): What to do at each level, the cost and the observability, then the free lab setup.
3. [Lab exercises 3 to 7](Rate-Limiting-at-Every-Layer-Part-3-Lab-Exercises-3-to-7.md): Exercises 3 to 7 on the lab: 429 and Retry-After, connections, spoofing, the evidence and the firewall layer.
4. [Quota, threat model and claims](Rate-Limiting-at-Every-Layer-Part-4-Quota-Threat-Model-and-Claims.md): Exercise 8, your own accounts, build, break and defend, the threat model, the checkpoint, the mistakes and the claims register.

## Exercise index

Every exercise follows predict, do, check, undo. All are free and local.

- [Exercise 1: run all four and watch the burst](Rate-Limiting-at-Every-Layer-Part-1-Words-Algorithms-and-What-to-Count-By.md#exercise-1-run-all-four-and-watch-the-burst)
- [Exercise 2: count by the wrong key and see who gets hurt](Rate-Limiting-at-Every-Layer-Part-1-Words-Algorithms-and-What-to-Count-By.md#exercise-2-count-by-the-wrong-key-and-see-who-gets-hurt)
- [Exercise 3: a client that sees 429 and Retry-After](Rate-Limiting-at-Every-Layer-Part-3-Lab-Exercises-3-to-7.md#exercise-3-a-client-that-sees-429-and-retry-after)
- [Exercise 4: connections, not requests](Rate-Limiting-at-Every-Layer-Part-3-Lab-Exercises-3-to-7.md#exercise-4-connections-not-requests)
- [Exercise 5: spoof `X-Forwarded-For`, then fix it](Rate-Limiting-at-Every-Layer-Part-3-Lab-Exercises-3-to-7.md#exercise-5-spoof-x-forwarded-for-then-fix-it)
- [Exercise 6: read the evidence, then try the limit safely](Rate-Limiting-at-Every-Layer-Part-3-Lab-Exercises-3-to-7.md#exercise-6-read-the-evidence-then-try-the-limit-safely)
- [Exercise 7: the firewall layer, in a private namespace](Rate-Limiting-at-Every-Layer-Part-3-Lab-Exercises-3-to-7.md#exercise-7-the-firewall-layer-in-a-private-namespace)
- [Exercise 8: a token bucket per API key, with a quota](Rate-Limiting-at-Every-Layer-Part-4-Quota-Threat-Model-and-Claims.md#exercise-8-a-token-bucket-per-api-key-with-a-quota)
