# Clouds Against Humanity

A small, cheap, locked-down DigitalOcean environment built with OpenTofu, applied by Spacelift, fed secrets by Doppler, and reached only through Twingate. Nothing in it listens on the public internet. It is a real extension of a homelab and, just as much, a teaching repository: every decision is written down along with the reason for it, including the ones that turned out wrong the first time.

## Pick a path

Wondering why this exists, who it is for and where I am coming from? Read [Why this exists](Why-This-Exists.md) first; it is a short side page, not part of the core path.

The full tables, with page order, time estimates and checkpoints, are on **[Reading order](Reading-Order.md)**. Every page of the wiki, grouped by theme with a line on what it is for, is on **[Contents](Contents.md)**. The short version:

| You are... | Start with | Then |
|---|---|---|
| New to cloud, Terraform or zero trust | [Start here if you are new](Start-Here-If-You-Are-New.md) | The eight primers, then the [core path](Reading-Order.md#the-core-path) from the Architecture overview |
| An engineer who knows Terraform and wants the design | [Architecture overview](Architecture-Overview.md) | [Understand the design](Reading-Order.md#understand-the-design): OpenTofu, Terraform reference, Spacelift, Doppler, CI, then [Trace one change](Trace-One-Change-End-to-End.md) |
| Building your own copy | The core path through [CI and the cost gate](CI-Tests-and-Cost-Gate.md) | [Build it yourself](Reading-Order.md#build-it-yourself): [Fork and private stacks](Fork-Private-Stacks-and-the-Pipeline.md), [Labs](Labs-Break-It-on-Purpose.md), [Build it](Build-It-From-Zero-Accounts-to-Stage-1.md), [Settings reference](Settings-Reference.md) |
| Security-minded | [Threat model exercise](Threat-Model-Exercise.md) | [Security and threat modeling](Reading-Order.md#security-and-threat-modeling): [Threat model](Threat-Model.md), [Threat Dragon exercise](Threat-Dragon-Exercise.md), [Threat frameworks](Threat-Frameworks-STRIDE-ATTACK-ATLAS.md) |
| Hearing "change ticket", "CAB" or "freeze" at work | [Enterprise change management for beginners](Enterprise-Change-Management-for-Beginners.md) | What those words mean, and why this project uses none of them |
| Wondering how a company would do this, or how it would be watched | [A small example: the enterprise landscape](Small-Example-Enterprise-Landscape.md) | [Detection, Wazuh and the landscape](Detection-and-Monitoring-Wazuh-and-the-Landscape.md) |
| Wanting the enterprise side: corporate networks, infrastructure, identity, and the careers around them | [Enterprise networks](Enterprise-Networks-Campus-Branch-Datacenter-Cloud.md) | [Enterprise infrastructure](Enterprise-Infrastructure-Differences.md), [identity and secrets at scale](Enterprise-Identity-and-Secrets-at-Scale.md), [careers and what to learn next](Careers-Roles-and-What-to-Learn-Next.md) |
| Wanting to understand cloud telemetry, run more than one site, or build a small cloud SOC (unverified drafts) | [Cloud telemetry: what and why](Cloud-Telemetry-What-and-Why.md) | [Multiple sites](Multiple-Sites-and-Identity.md), [the trust boundary](Telemetry-Crosses-the-Trust-Boundary.md), [reading a dashboard](Reading-a-Dashboard-as-an-Operator.md), the [synthetic monitoring lab](Lab-Demo-Monitoring-Stack.md), then [build your own mini SOC](Build-Your-Own-Mini-SOC.md) |
| Curious how AWS, Azure and GCP differ (unverified drafts) | [Why the clouds differ](Why-the-Clouds-Differ.md) | [Other clouds](Reading-Order.md#other-clouds-unverified-drafts): AWS, then Azure, then GCP |
| Looking something up | [Glossary](Glossary.md), [Troubleshooting index](Troubleshooting-Index.md) | [Settings reference](Settings-Reference.md), [Terraform reference](Terraform-Reference.md), [Project status](Project-Status.md) (where the work stands now), [Repository growth](Repository-Growth.md) (stars, forks and weekly work) |

If you only read one page, read [Why ZTNA and not a VPN](Why-ZTNA-Not-a-VPN.md): it is the reason the whole thing is shaped the way it is. It is step 11 of the [core path](Reading-Order.md#the-core-path), long and opinionated, so newcomers are better off after the primers and the [Architecture overview](Architecture-Overview.md), which come first there.

<!-- BEGIN GENERATED PAGE MAP: rewritten from docs/wiki/_nav.yaml by scripts/gen_wiki_nav.py; edit the manifest, not this block -->

## More ways in

### Start here, by kind of reader

- **Just looking around**: [Reading order](Reading-Order.md)
- **New to cloud, Terraform or zero trust**: [Start here if you are new](Start-Here-If-You-Are-New.md)
- **Learning a skill from zero (terminal, networking, git, security)**: [The terminal and your first script](Terminal-and-Your-First-Script.md)
- **Building your own copy**: [Fork, private stacks, the pipeline](Fork-Private-Stacks-and-the-Pipeline.md)
- **An engineer who wants the design**: [Architecture overview](Architecture-Overview.md)
- **Running it or watching it**: [Reading a dashboard as an operator](Reading-a-Dashboard-as-an-Operator.md)
- **Security-minded**: [Threat model exercise](Threat-Model-Exercise.md)

### Start here, by topic track and by goal

- **Track 1, Foundations: OS, networking, identity, code and web hosting**: [Git from zero](Git-From-Zero.md) (39 pages: 24 verified, 13 draft, 1 est. steps, 1 unbuilt)
- **Track 2, Defend and detect: defense, honeypots and monitoring**: [Packet filters compared](Packet-Filters-Compared-iptables-nftables-ufw-pf.md) (38 pages: 15 verified, 14 draft, 7 est. steps, 2 unbuilt)
- **Track 3, Privacy, anonymity and cryptocurrency**: [Cryptography fundamentals](Cryptography-Fundamentals-Symmetric-Asymmetric-Hashing-Certificates-and-Keys.md) (20 pages: 20 draft)
- **Track 4, GRC and law: risk, privacy law, continuity and backups**: [The CIA triad](The-CIA-Triad-Confidentiality-Integrity-Availability.md) (9 pages: 2 verified, 7 draft)
- **Track 5, Other clouds and enterprise practice: AWS, Azure, GCP, company IT**: [Why the clouds differ](Why-the-Clouds-Differ.md) (16 pages: 6 verified, 10 draft)
- **Privacy and anonymity**: [Privacy, security and anonymity](Privacy-Security-and-Anonymity-Three-Different-Things-and-Why-There-Is-No-Silver-Bullet.md)
- **Cryptocurrency, for people in IT**: [Blockchain fundamentals](Blockchain-Fundamentals-Hashes-Blocks-Nodes-Consensus-and-Forks.md)
- **How this project runs: stage guides, design and process**: [Fork, private stacks, the pipeline](Fork-Private-Stacks-and-the-Pipeline.md)
- **Compliance and privacy law**: [GRC in plain terms](GRC-Governance-Risk-and-Compliance-in-Plain-Terms-Laws-Frameworks-and-Attestations.md)

All 176 pages of this wiki, grouped by theme with one line on what each is for, are on [Contents](Contents.md). Pages marked draft, est. steps or unbuilt say so in their own banner; Contents explains the markers.

<!-- END GENERATED PAGE MAP -->

## New to cloud, Terraform or zero trust? Start from zero

If words like "VPC", "Terraform", "CI" or "secrets manager" are new to you, take **[Start here if you are new](Start-Here-If-You-Are-New.md)**. It maps homelab ideas to cloud ideas and then walks through eight short primers, each ending with where that idea lives in this repository, and it lists them with what each explains. The capstone is the first page of the build track, [Fork, private stacks and the pipeline](Fork-Private-Stacks-and-the-Pipeline.md). After the primers, continue with step 10 of the core path.

> **This is a small example.** Two machines, one person, one cloud account. A company answers the same questions with different and often several products (other ZTNA and SSE platforms, tunnels, next-generation firewalls, identity providers, privileged access management, other secrets managers). [A small example: the enterprise landscape](Small-Example-Enterprise-Landscape.md) maps this project's choices to what you may meet at work.

## What you get out of this wiki

- How each component works, what it is responsible for, and why it was picked over the obvious alternative.
- Flowcharts for the network path, the deploy pipeline, the secrets path and the trust boundaries.
- The threat model, written out, including the risks that were accepted on purpose.
- The things that broke during the build and what fixed them, so you do not have to rediscover them.
- Springboards: pointers to other things worth trying, because I want you thinking outside the box instead of only following steps. Suggestions for more are welcome anywhere in the project.

## The core path

Twelve pages, steps 10 to 21, in order, from [Architecture overview](Architecture-Overview.md) to the [Roadmap](Roadmap.md). Each page ends with a **Next** line that names the following step, and the [core path on Reading order](Reading-Order.md#the-core-path) has the list with what each page answers, time estimates and checkpoints, plus every other track. Steps 1 to 9 are the start-from-zero pages above.

Then pick a track on [Reading order](Reading-Order.md): [build it yourself](Reading-Order.md#build-it-yourself) (fork, labs, build, settings), [understand the design](Reading-Order.md#understand-the-design) ([Terraform reference](Terraform-Reference.md), [trace one change](Trace-One-Change-End-to-End.md)), [security and threat modeling](Reading-Order.md#security-and-threat-modeling), [detection and monitoring](Reading-Order.md#detection-and-monitoring), or [other clouds](Reading-Order.md#other-clouds-unverified-drafts) (unverified drafts). For lookups: [Glossary](Glossary.md), [Troubleshooting index](Troubleshooting-Index.md), [Settings reference](Settings-Reference.md), [Project status](Project-Status.md). How the work itself is organized (board, sprints, sizes, definition of done) is on [How this project is planned](How-This-Project-Is-Planned.md).

## The short version

![Diagram, The short version: You, with the Twingate client; Public internet; Twingate control plane + relays; and more in the source below](images/home-diagram-1.png)

<details>
<summary>Diagram source (Mermaid)</summary>

```mermaid
flowchart LR
    you["You, with the<br/>Twingate client"]:::you
    net["Public internet"]:::ext
    tg["Twingate<br/>control plane + relays"]:::ctrl
    subgraph do["DigitalOcean VPC"]
        ca["connector a"]:::cloud
        cb["connector b"]:::cloud
        host["private hosts<br/>(stage 3)"]:::cloud
    end
    you -- "authenticated,<br/>per-resource" --> tg
    ca -- "outbound only" --> tg
    cb -- "outbound only" --> tg
    ca --> host
    cb --> host
    net -. "every inbound port:<br/>filtered" .-x do

    classDef you fill:#132a1f,stroke:#4ade80,color:#dcfce7
    classDef ext fill:#3b1d1d,stroke:#f87171,color:#fde2e2
    classDef ctrl fill:#1e1b3a,stroke:#a78bfa,color:#ede9fe
    classDef cloud fill:#0f2a3d,stroke:#38bdf8,color:#e0f2fe
```

</details>

The droplets dial out. You dial out. Twingate introduces the two of you, checks that you are allowed to reach that exact host and port, and the encrypted session runs end to end between your client and the connector. There is nothing for a scanner to find.

## Current state

| Stage | Status | Monthly cost |
|---|---|---|
| 0: foundation (project, VPC, baseline firewall) | Built | $0 |
| 1: access (two Twingate connectors) | Built | $12 |
| 2: logging back to the on-prem SIEM | Design merged, cloud side in progress, not applied (the settings layer, the cost gate's stack instances, the telemetry stack, the opt-in node exporter and metrics firewall rules, the opt-in Wazuh agent with auditd and the Grafana dashboards are merged, all off by default and never applied; the home side is not done; see the [home-side runbook](Stage-2-Home-Side-Runbook.md)) | $0 for the reference environment, not yet approved |
| 3: workload host (Portainer, five daemons), Spaces bucket, Functions | Planned | est. $17, not yet approved |
| 4: Grafana (home Grafana in the reference environment) | Planned | $0 in the reference environment; a cloud copy is a learner option, see [Build your own mini SOC](Build-Your-Own-Mini-SOC.md) |
| Public edge (DMZ) and hardening | Planned, design first, no number yet | lands past the ceiling, so it needs a decision before any approval |
| AWS twin of stages 0 and 1 | Written and tested with mocked providers, never applied; Azure and GCP have no code | $0 and $20.84, marked inactive in the cost gate because the ceiling cannot hold both clouds |

Working ceiling: $30 per month in the current phase; every phase has its own ceiling that can be raised on purpose (the [Roadmap](Roadmap.md) has the per-phase table and says why the edge does not fit). The [cost gate](CI-Tests-and-Cost-Gate.md) fails any pull request that would push the planned bill above what was approved.

### Growth

![Hand-drawn style chart: cumulative stars and forks since the repository was created, and weekly merged pull requests and closed issues](https://raw.githubusercontent.com/ChiefGyk3D/Clouds-Against-Humanity/metrics/repo-growth.png)

*Redrawn every day from GitHub data, which drifts; the as-of date is printed in the picture. Stars measure attention, not use. The numbers and how to reproduce them are on [Repository growth](Repository-Growth.md).*

## Where this wiki comes from

These pages live in the main repository under `docs/wiki/` and are published to the GitHub wiki by the Wiki workflow (`.github/workflows/wiki.yml`, which calls git-your-ship-together's `wiki-publish.yml`) on every merge to `main`. That is deliberate: edits go through a pull request, so the same secret scanning and review that guard the code also guard the documentation. Edits made directly in the GitHub wiki editor are overwritten on the next publish, so send a pull request instead.

## Why this is free and not for sale

I grew up in a divorced home, and my whole career was built on second hand machines. My first brand new computer, a System76 Pangolin I still have, came roughly ten years in. If knowledge is power and getting to it costs money, then the power is only available to people who can afford it, and I refuse to be selfish and enrich myself by gatekeeping what everyone has a right to know. No bullshit, no "90K in 90 days" lies, no "you need this cert or degree." Just knowledge.

You can tip or donate, but you are under no obligation. The biggest way to support this project is to share it with everyone who needs it. The full version, including what I think of college and certs, is in [Why this exists](Why-This-Exists.md#why-this-is-free-and-not-for-sale).

## Support this project

If Clouds Against Humanity is useful to you, consider supporting continued development. Everything is also collected at **[support.chiefgyk3d.com](https://support.chiefgyk3d.com)**.

<div align="center">

Support me on [Ko-fi](https://ko-fi.com/A0A4E59UP)

</div>

**Recurring support**

| [![Patreon logo icon](images/support-icon-patreon.png)](https://patreon.com/chiefgyk3d) | [![StreamElements logo icon](images/support-icon-streamelements.png)](https://streamelements.com/chiefgyk3d/tip) | [![Merch store logo icon](images/support-icon-merch.png)](https://shop.chiefgyk3d.com/) |
|:---:|:---:|:---:|
| [**Patreon**](https://patreon.com/chiefgyk3d) | [**StreamElements**](https://streamelements.com/chiefgyk3d/tip) | [**Merch store**](https://shop.chiefgyk3d.com/) |

**Cryptocurrency tips**

| Logo | Coin | Address |
|:---:|---|---|
| ![Bitcoin logo icon](images/support-icon-bitcoin.png) | Bitcoin | `bc1qztdzcy2wyavj2tsuandu4p0tcklzttvdnzalla` |
| ![Monero logo icon](images/support-icon-monero.png) | Monero | `84Y34QubRwQYK2HNviezeH9r6aRcPvgWmKtDkN3EwiuVbp6sNLhm9ffRgs6BA9X1n9jY7wEN16ZEpiEngZbecXseUrW8SeQ` |
| ![Ethereum logo icon](images/support-icon-ethereum.png) | Ethereum | `0x554f18cfB684889c3A60219BDBE7b050C39335ED` |
| ![Solana logo icon](images/support-icon-solana.png) | Solana | `5T8h3HbyvHgLxwXgchRYbHSqRjZyAr8J7uwjLN9Fh8Jh` |

---

## Author and socials

| [![Mastodon logo icon](images/support-icon-mastodon.png)](https://social.chiefgyk3d.com/@chiefgyk3d) | [![Bluesky logo icon](images/support-icon-bluesky.png)](https://bsky.app/profile/chiefgyk3d.com) | [![Twitch logo icon](images/support-icon-twitch.png)](https://twitch.tv/chiefgyk3d) | [![YouTube logo icon](images/support-icon-youtube.png)](https://www.youtube.com/channel/UCvFY4KyqVBuYd7JAl3NRyiQ) | [![Kick logo icon](images/support-icon-kick.png)](https://kick.com/chiefgyk3d) | [![TikTok logo icon](images/support-icon-tiktok.png)](https://www.tiktok.com/@chiefgyk3d) | [![Instagram logo icon](images/support-icon-instagram.png)](https://www.instagram.com/chiefgyk3d) | [![Threads logo icon](images/support-icon-threads.png)](https://www.threads.net/@chiefgyk3d) | [![Discord logo icon](images/support-icon-discord.png)](https://discord.chiefgyk3d.com) | [![Matrix logo icon](images/support-icon-matrix.png)](https://matrix-invite.chiefgyk3d.com) |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| [**Mastodon**](https://social.chiefgyk3d.com/@chiefgyk3d) | [**Bluesky**](https://bsky.app/profile/chiefgyk3d.com) | [**Twitch**](https://twitch.tv/chiefgyk3d) | [**YouTube**](https://www.youtube.com/channel/UCvFY4KyqVBuYd7JAl3NRyiQ) | [**Kick**](https://kick.com/chiefgyk3d) | [**TikTok**](https://www.tiktok.com/@chiefgyk3d) | [**Instagram**](https://www.instagram.com/chiefgyk3d) | [**Threads**](https://www.threads.net/@chiefgyk3d) | [**Discord**](https://discord.chiefgyk3d.com) | [**Matrix**](https://matrix-invite.chiefgyk3d.com) |

<sub>Made with ❤️ by [ChiefGyk3D](https://github.com/ChiefGyk3D)</sub>
