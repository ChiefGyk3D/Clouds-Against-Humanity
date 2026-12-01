<!-- GENERATED from docs/wiki/_nav.yaml by scripts/gen_wiki_nav.py. Do not edit this
page by hand: add the page to the manifest and re-run the script. CI fails when this
page does not match the manifest. -->

# Contents

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

Every page of this wiki appears here once (210 pages), grouped by theme, with a line on what it is for and who it is for. If you do not know where to begin, take the numbered core path; [Reading order](Reading-Order.md) has the same pages with time estimates and checkpoints, and [Start here if you are new](Start-Here-If-You-Are-New.md) is the gentlest first page.

Some pages carry a status marker, copied from the page's own banner:

- **draft**: the page calls itself an unverified draft.
- **est. steps**: the page was written from reading, and its steps were not run.
- **unbuilt**: the page describes something that is not built or not applied yet.

A page with no marker has no such banner. It may still say what was and was not run, so read its status note.

## Groups

- [Start here](#start-here) (5)
- [Core path: read in this order](#core-path-read-in-this-order) (21)
- [Track 1: Foundations](#track-1-foundations) (55)
- [Security tools and threat modeling](#security-tools-and-threat-modeling) (8)
- [Track 2: Defend and detect](#track-2-defend-and-detect) (46)
- [Track 3: Privacy, anonymity and cryptocurrency](#track-3-privacy-anonymity-and-cryptocurrency) (20)
- [Track 4: GRC and law](#track-4-grc-and-law) (9)
- [Track 5: Other clouds and enterprise practice](#track-5-other-clouds-and-enterprise-practice) (16)
- [How this project runs](#how-this-project-runs) (16)
- [Reference](#reference) (18)

## Start here

5 pages: 5 verified

| Page | What it is for and who it is for | Audience | Status |
| --- | --- | --- | --- |
| [Home](Home.md) | The front door: what the project is, which path fits you, and a short diagram of how it fits together. | everyone |  |
| [Contents](Contents.md) | Every wiki page once, grouped by theme, with what it is for and who it is for. | everyone |  |
| [Reading order](Reading-Order.md) | The core path and every other track as numbered tables with time estimates and checkpoints, for anyone choosing what to read next. | everyone |  |
| [Why this exists](Why-This-Exists.md) | The author's reasons for building open zero trust education, for anyone who wants to know where it comes from. | everyone |  |
| [Give feedback](Give-Feedback-and-Open-an-Issue.md) | How to report a mistake, an outdated claim or a command that failed, for any reader who spots one. | everyone |  |

## Core path: read in this order

21 pages: 21 verified

| Step | Page | What it is for and who it is for | Audience | Status |
| --- | --- | --- | --- | --- |
| 1 | [Start here if you are new](Start-Here-If-You-Are-New.md) | Maps homelab ideas to cloud ideas and sets where zero is, for readers new to cloud, Terraform and zero trust. | newcomer |  |
| 2 | [What is the cloud](What-Is-the-Cloud.md) | What you rent in the cloud, why it has a public address and who is responsible for what, for newcomers. | newcomer |  |
| 3 | [Networking basics](Networking-Basics-for-This-Project.md) | Addresses, ports, firewalls and why a machine can have a public address and still be unreachable, for newcomers. | newcomer |  |
| 4 | [Identity, secrets, zero trust](Identity-Secrets-and-Zero-Trust-Basics.md) | What passwords, tokens and keys are, why they leak and the habits that stop it, for newcomers. | newcomer |  |
| 5 | [Infrastructure as code](What-Is-Infrastructure-as-Code.md) | Why infrastructure is written as code, with plan, apply, state and drift, for anyone who has rebuilt a machine by hand. | newcomer |  |
| 6 | [Git and pull requests](Git-GitHub-and-Pull-Requests.md) | How a change is proposed, checked by automated tests, reviewed and merged, for newcomers to git. | newcomer |  |
| 7 | [Containers and Docker (optional)](Containers-and-Docker-Basics.md) | The ideas under Docker and why moving Pi-style containers to the cloud exposes hidden assumptions; optional, for stage 3 readers. | newcomer |  |
| 8 | [How money works](How-Money-Works-in-the-Cloud.md) | What costs money, how bills get out of hand and how the cost gate prevents it, for anyone about to rent cloud resources. | newcomer |  |
| 9 | [Enterprise habits](Enterprise-Engineering-Habits.md) | Why a tiny lab does things the hard way and which habits to take home, for readers finishing the primers. | newcomer |  |
| 10 | [Architecture overview](Architecture-Overview.md) | The data plane and the control plane and which arrows carry secrets, for anyone starting the core path proper. | everyone |  |
| 11 | [Why ZTNA and not a VPN](Why-ZTNA-Not-a-VPN.md) | Why this project has no VPN, bastion or open port, and where that reasoning stops holding, for anyone weighing the choice. | everyone |  |
| 12 | [Twingate](Twingate.md) | The connectors, resources and groups that are the only way into a droplet here, and why there are two connectors. | everyone |  |
| 13 | [DigitalOcean network and firewalls](DigitalOcean-Network-and-Firewalls.md) | Why a droplet's public address cannot be removed and how a tag-attached cloud firewall makes it silent from first boot. | everyone |  |
| 14 | [Droplet hardening](Droplet-Hardening.md) | What cloud-init does to a connector on first boot, before any human could log in, so the firewall is never the only control. | everyone |  |
| 15 | [OpenTofu, stacks and modules](OpenTofu-Stacks-and-Modules.md) | Why every resource is declared in OpenTofu and why the code is split into layered stacks and modules. | everyone |  |
| 16 | [Spacelift](Spacelift.md) | Where plan and apply actually run, who approves them, and why nothing applies from a laptop or from GitHub Actions. | everyone |  |
| 17 | [Doppler and secrets](Doppler-and-Secrets.md) | Where every real value lives, how it reaches a run and how to rotate it, because nothing in the repository is a credential. | everyone |  |
| 18 | [CI, tests and the cost gate](CI-Tests-and-Cost-Gate.md) | The checks every pull request runs, the single CI green gate that guards merging, and the cost gate that stops surprise bills. | everyone |  |
| 19 | [Threat model](Threat-Model.md) | The assets, adversaries, trust boundaries and deliberately accepted risks, sized to a one-operator lab. | everyone |  |
| 20 | [Lessons learned](Lessons-Learned.md) | What broke during the build, what was really going on and what fixed it, for anyone who wants to skip the lost evenings. | everyone |  |
| 21 | [Roadmap](Roadmap.md) | The stages from 0 onward, what is built and applied, what is built but unapplied and what is deliberately not planned. | everyone |  |

## Track 1: Foundations

55 pages: 40 verified, 13 draft, 1 est. steps, 1 unbuilt

| Step | Page | What it is for and who it is for | Audience | Status |
| --- | --- | --- | --- | --- |
| 1 | [Git from zero](Git-From-Zero.md) | Make an account with a second factor, then clone, branch, commit, push and open your first pull request; for people who have never used git. | learner |  |
| 2 | [The terminal and your first script](Terminal-and-Your-First-Script.md) | What a terminal, shell and command are, moving around files safely and chaining commands into a first script, for beginners on any operating system. | learner |  |
| 3 | [Linux for enterprise beginners](Linux-for-Enterprise-Beginners.md) | The Linux families, package managers, services, permissions and logs you meet at work, for beginners; commands were not run by the author. | learner | est. steps |
| 4 | [First hour on a new system](First-Hour-on-a-New-System-Updates-and-Baseline.md) | The order of a new machine's first hour: updates, automatic updates, a baseline, then everything else, for anyone setting up a system. | learner |  |
| 5 | [Patch management and automatic security updates](Patch-Management-and-Automatic-Security-Updates.md) | What unattended-upgrades does, how to configure it, where updates are logged, which four events deserve an alert, reboots, testing and rollback, for anyone running a Debian or Ubuntu host. | learner |  |
| 6 | [Red and blue, and choosing your lab OS](Red-and-Blue-Yin-and-Yang-and-Your-Lab-OS.md) | Red, blue and purple teams, the written permission you need before any test, and setting up a lab computer you can safely break. | learner |  |
| 7 | [Virtual machines and hypervisors: desktop to datacenter](Virtual-Machines-Hypervisors-Desktop-and-Datacenter-Options.md) | What a virtual machine is, type 1 and type 2 hypervisors, the desktop and server options, a dated account of the VMware licensing changes, and a first VM with QEMU, for learners who need a lab. | learner | draft |
| 8 | [Device firmware security: Intel ME, AMD PSP, MINIX and kernel design](Device-Firmware-Security-Intel-ME-AMD-PSP-MINIX-and-Kernel-Design.md) | What the Intel Management Engine and AMD Platform Security Processor are, the MINIX and kernel-design background, the backdoor claim sorted into evidence and argument, and a read-only check of your own machine. | learner | draft |
| 9 | [Virtual machines, containers and cloud service models](Virtual-Machines-Containers-and-Cloud-Service-Models.md) | What a virtual machine and a container each isolate, and who patches what under IaaS, PaaS and SaaS, for readers whose terms blur. | learner |  |
| 10 | [Kubernetes for beginners](Kubernetes-for-Beginners-What-It-Adds-Over-Docker-and-Compose.md) | What Kubernetes adds over Docker and Compose: pods, deployments, services, the control plane, managed versus self-run, Helm, secrets, RBAC, the cost, and when Compose on one droplet is enough. Free kind exercise. | learner | draft |
| 11 | [Choosing a container engine: Docker, Podman, Kubernetes, Portainer and Cockpit](Choosing-a-Container-Engine-Docker-Podman-Kubernetes-Portainer-Cockpit.md) | Docker Engine versus Podman versus Kubernetes: daemon or daemonless, root or rootless, Compose, Quadlet, pods and GPU access, plus what Portainer and Cockpit manage and how each is exposed. Free two-engine exercise. | learner | draft |
| 12 | [Self-hosting AI: Ollama, vLLM and the GPU stack](Self-Hosting-AI-Ollama-FrankenLLM-vLLM-and-the-GPU-Stack-PyTorch-CUDA-ROCm-and-Intel.md) | When to self-host a model, VRAM math, Ollama, FrankenLLM, vLLM, the PyTorch, CUDA, ROCm and Intel stack, securing a model API and using an assistant safely. Free one-model exercise. | learner | draft |
| 13 | [Windows, Active Directory and macOS](Windows-Active-Directory-and-macOS-in-the-Enterprise.md) | Domains, Active Directory, Group Policy, Kerberos and managed Macs, for readers heading to help desk or systems administration. | learner |  |
| 14 | [Cron, systemd timers and init scripts versus systemd](Cron-Systemd-Timers-and-Init-Scripts-vs-Systemd.md) | How to read a crontab line, write a systemd timer, translate one to the other, which distributions still install cron, and why systemd replaced init scripts, for learners who schedule jobs on Linux. | learner | draft |
| 15 | [How a web request works](How-a-Web-Request-Works.md) | One HTTPS request from DNS to TLS to the page, and how to read a certificate, for readers after networking basics. | learner |  |
| 16 | [DNS, Cloudflare and hosting your own website](DNS-Cloudflare-and-Hosting-Your-Own-Website.md) | Who owns what in DNS, the common record types, TTL and putting a site behind Cloudflare, for learners hosting their own website. | learner |  |
| 17 | [Subnets, NAT and firewalls by hand](Subnets-NAT-and-Firewalls-By-Hand.md) | Working out subnets by hand, public versus private addresses, NAT and a default-deny firewall in a local lab, for learners after networking basics. | learner |  |
| 18 | [Behind a CDN: real client IPs and OSI basics](Behind-a-CDN-Real-Client-IPs-and-OSI-Basics.md) | Why a server behind a CDN sees the proxy's address, how the real client address is passed on, and the OSI layers, for people running sites behind one. | learner |  |
| 19 | [IPv6 adoption and handling it safely](IPv6-Adoption-and-Handling-It-Safely.md) | IPv6 addressing, why adoption is slow, why this project is IPv4-only and how to handle IPv6 safely in a lab. | learner |  |
| 20 | [APIs and tokens from zero](APIs-and-Tokens-From-Zero.md) | What an API is, how to read a request, a response and JSON, and what a token is, for readers new to all three. | learner |  |
| 21 | [Hashing, encryption and keys](Hashing-Encryption-and-Keys.md) | What encoding, hashing, encryption and signing each give you and what they do not, for readers who lump them together. | learner |  |
| 22 | [Secrets from day one](Secrets-From-Day-One.md) | A password manager, Doppler for every asset and the .env rules, as personal habits for anyone about to start writing code. | learner |  |
| 23 | [Secrets from day one, part 1: the rules, the tools, the threat model](Secrets-From-Day-One-Part-1-The-Rules-the-Tools-and-the-Threat-Model.md) | Part 1 of 4: the maintainer's rule, why never hardcode, the password manager, Doppler, the .env rules, scanning, rotation, leaks and the threat model. | learner |  |
| 24 | [Secrets from day one, part 2: free lab setup, exercises 1 and 2](Secrets-From-Day-One-Part-2-Free-Lab-Setup-and-Exercises-1-and-2.md) | Part 2 of 4: the free local lab setup, planting a dummy secret and catching it, and the .env, .env.example and .gitignore exercise. | learner |  |
| 25 | [Secrets from day one, part 3: exercises 3 to 5, optional Doppler path](Secrets-From-Day-One-Part-3-Exercises-3-to-5-and-the-Optional-Doppler-Path.md) | Part 3 of 4: who can read a secret, the leak drill, reading an SSH auth log, the clean-up and the optional Doppler account path. | learner |  |
| 26 | [Secrets from day one, part 4: build, break, defend, checkpoint, claims](Secrets-From-Day-One-Part-4-Build-Break-Defend-the-Checkpoint-and-Claims.md) | Part 4 of 4: the build, break, detect, evade, defend loop, the checkpoint, common mistakes and the claims register. | learner |  |
| 27 | [Password managers and passkeys](Password-Managers-and-Passkeys-What-Each-Protects-and-Where-They-Fail.md) | How a vault works, hosted versus self-hosted versus offline, passkeys, TOTP, recovery and what a manager does not protect, with a free KeePassXC build-break-restore exercise. | learner | draft |
| 28 | [Disk and file encryption: VeraCrypt, TrueCrypt, BitLocker, FileVault, LUKS](Disk-and-File-Encryption-VeraCrypt-TrueCrypt-History-BitLocker-FileVault-and-LUKS.md) | What encryption at rest stops and does not, BitLocker, FileVault and LUKS, VeraCrypt in depth, the TrueCrypt shutdown, audit and fork, and a free VM exercise, for learners protecting laptops and portable files. | learner | draft |
| 29 | [Enterprise identity: SSO, SAML and OIDC](Enterprise-Identity-SSO-SAML-OIDC.md) | Directories, identity providers, SSO, SAML, OAuth and OIDC in plain words, for readers heading into enterprise identity. | learner |  |
| 30 | [Hardware security keys: YubiKey, Nitrokey, PIV](Hardware-Security-Keys-YubiKey-Nitrokey-Smart-Cards-and-PIV.md) | FIDO2, U2F, OTP, OpenPGP card and PIV in plain words, what YubiKey and Nitrokey do, two-key habits, and the YubiKey 5 side-channel flaw and the firmware that cannot be updated. | learner | draft |
| 31 | [Data formats: JSON, YAML, HCL](Data-Formats-JSON-YAML-HCL.md) | How to recognize, read and write JSON, YAML and HCL and spot the classic mistakes, for readers before the code starts to look like noise. | learner |  |
| 32 | [OpenTofu from zero](OpenTofu-From-Zero.md) | Lesson 1 of the infrastructure as code track: init, plan, apply and destroy on your own machine, for first-time users. | learner |  |
| 33 | [OpenTofu from zero, part 1: concepts, install, exercises 1 and 2](OpenTofu-From-Zero-Part-1-Concepts-Install-and-Exercises-1-and-2.md) | Part 1 of 4: what infrastructure as code is, installing OpenTofu, the lifecycle, reading a plan, state, count and for_each, modules, tests, OpenTofu and Terraform, and the first two exercises. | learner |  |
| 34 | [OpenTofu from zero, part 2: exercises 3 to 6](OpenTofu-From-Zero-Part-2-Exercises-3-to-6-Plan-Symbols-State-Count-and-Modules.md) | Part 2 of 4: the plan symbols, the state file and its secrets, count against for_each, and a module with a mock-provider test. | learner |  |
| 35 | [OpenTofu from zero, part 3: exercise 7, build and destroy a bunch](OpenTofu-From-Zero-Part-3-Exercise-7-Build-and-Destroy-a-Bunch.md) | Part 3 of 4: the centerpiece, ten build and destroy cycles with an empty state proven each time, and the optional own-account pointer. | learner |  |
| 36 | [OpenTofu from zero, part 4: build, break, defend, checkpoint, claims](OpenTofu-From-Zero-Part-4-Build-Break-Defend-the-Checkpoint-and-Claims.md) | Part 4 of 4: the build, break, detect, evade, defend loop, how this repository uses OpenTofu, the checkpoint and the claims register. | learner |  |
| 37 | [OpenTofu plans, state, drift and recovery](Plans-State-Drift-and-Recovery.md) | Reading a plan like a reviewer, what state is, how drift happens and how to recover, for learners after OpenTofu from zero. | learner |  |
| 38 | [Plans, state, drift and recovery, part 1: reading plans and state](Plans-State-Drift-and-Recovery-Part-1-Reading-Plans-and-State.md) | Part 1 of 4: reading a plan like a reviewer, what state is, drift, saved plans and the first two free exercises. | learner |  |
| 39 | [Plans, state, drift and recovery, part 2: state, locking and drift exercises](Plans-State-Drift-and-Recovery-Part-2-State-Locking-and-Drift-Exercises.md) | Part 2 of 4: Exercises 3 to 7, a saved plan, the state file, locking, drift and the index shift. | learner |  |
| 40 | [Plans, state, drift and recovery, part 3: moving and losing state](Plans-State-Drift-and-Recovery-Part-3-Moving-and-Losing-State.md) | Part 3 of 4: Exercises 8 to 10, rename and lost state, import, state rm and removed, lifecycle seat belts and -target. | learner |  |
| 41 | [Plans, state, drift and recovery, part 4: the drill and the checkpoint](Plans-State-Drift-and-Recovery-Part-4-The-Drill-and-the-Checkpoint.md) | Part 4 of 4: the break-it drill, the optional bucket, the checkpoint and the claims register. | learner |  |
| 42 | [Ansible: configuration management versus provisioning](Ansible-Configuration-Management-Versus-Provisioning.md) | What Ansible does that OpenTofu and cloud-init do not: agentless push over SSH, inventory, playbooks, idempotence, check mode, roles, Vault and ansible-pull, with a free playbook-run-twice exercise. | learner | draft |
| 43 | [Native IaC versus open standards](Native-IaC-vs-Open-Standards-CloudFormation-ARM-Bicep-and-OpenTofu.md) | CloudFormation (AWS only), ARM and Bicep (Azure only), Google's Deployment Manager ending, against OpenTofu, Pulumi and Crossplane: the lock-in tradeoff, the limit of portable, and a free lint-only exercise. | learner | draft |
| 44 | [Spacelift from zero](Spacelift-From-Zero.md) | What a hosted infrastructure runner adds to plan and apply, its plan limits and a first stack run and teardown, for learners. | learner |  |
| 45 | [Build and destroy: one stack per service](Build-and-Destroy-Stack-Per-Service.md) | Why a bigger environment is split into one stack per service, with its costs and benefits, for learners finishing the infrastructure as code track. | learner |  |
| 46 | [Build and destroy, part 1: why and how to split, the lab script](Build-and-Destroy-Stack-Per-Service-Part-1-Why-and-How-Stacks-Are-Split-and-the-Lab-Script.md) | Part 1 of 4: why one stack per service, layout, passing values, build and destroy order, tags, costs, lessons and the lab's Bash script. | learner |  |
| 47 | [Build and destroy, part 2: the PowerShell lab and exercises 1 to 4](Build-and-Destroy-Stack-Per-Service-Part-2-The-PowerShell-Lab-and-Exercises-1-to-4.md) | Part 2 of 4: the PowerShell version of the lab and Exercises 1 to 4, predicting, building, destroying and five full cycles. | learner |  |
| 48 | [Build and destroy, part 3: exercises 5 to 8 and the cloud lab](Build-and-Destroy-Stack-Per-Service-Part-3-Exercises-5-to-8-and-the-Cloud-Lab.md) | Part 3 of 4: Exercises 5 to 7 (wrong order, a forgotten resource, golden addresses) and the optional cloud lab with Exercise 8. | learner |  |
| 49 | [Build and destroy, part 4: Spacelift, defend, claims register](Build-and-Destroy-Stack-Per-Service-Part-4-Spacelift-Break-Detect-Defend-and-Claims.md) | Part 4 of 4: the Spacelift option, build, break, detect, evade, defend, common mistakes and the claims register. | learner |  |
| 50 | [Environments and promotion](Environments-and-Promotion-Dev-Staging-Production.md) | What local dev, staging and production are for, why each gets its own stack, secrets and cost ceiling, and how a change is promoted; staging is planned and not built. | engineer | unbuilt |
| 51 | [LAMP and LEMP from zero](LAMP-and-LEMP-From-Zero.md) | What a web server, an application runtime and a database each do in a LAMP or LEMP stack, for readers who are new to web hosting. | learner |  |
| 52 | [WordPress and PHP security, WAFs and static sites](WordPress-and-PHP-Security-WAF-and-Static-Sites.md) | Why plugins carry most of a WordPress site's risk, what to harden and what a web application firewall does; also why static sites often win. | learner |  |
| 53 | [Static against dynamic: Hugo, WordPress and recon](Static-vs-Dynamic-Sites-Hugo-and-WordPress-and-Recon.md) | A static and a dynamic site that look the same, how to tell them apart from outside with curl, page source and WhatWeb, what each leaks, and a career note on public work. | learner | draft |
| 54 | [WordPress at scale: CDN, WAF, caching and CI](WordPress-at-Scale-CDN-WAF-and-CI.md) | The path from one web server to a scaled design, with caches, a CDN, a WAF and a pipeline, for engineers who run web fleets. | engineer |  |
| 55 | [Autoscaling and elasticity](Autoscaling-and-Elasticity-Scale-Out-Targets-Cooldowns-and-Cost-Caps.md) | Horizontal and vertical scaling, target tracking, step and scheduled policies, cooldowns, flapping, stateless design, health checks, scale to zero, Kubernetes HPA, cost caps and a free local load test. | learner | draft |

## Security tools and threat modeling

8 pages: 6 verified, 2 draft

| Page | What it is for and who it is for | Audience | Status |
| --- | --- | --- | --- |
| [Threats in plain words](Threats-in-Plain-Words.md) | Vulnerabilities, exploits, phishing, malware and compliance told apart with real dated cases, for readers who meet these words as noise. | learner |  |
| [Security tools: Nmap, OpenVAS, Burp, Metasploit](Security-Tools-Basics-Nmap-OpenVAS-Burp-Metasploit.md) | The rules for using Nmap, OpenVAS, Wireshark, Burp, ZAP and Metasploit, and what each one is for, for learners in an isolated lab. | learner |  |
| [Memory forensics with Volatility 3](Memory-Forensics-Acquiring-RAM-and-Analyzing-It-with-Volatility-3.md) | Why RAM matters, getting an image from a lab VM, symbol tables, Volatility 3 plugins and their limits, and a free exercise that finds a process you started, for a learner with a VM. | learner | draft |
| [Email security](Email-Security-DNS-Gateways-and-API-Driven-Protection.md) | How a message travels, the DNS records and gateways that protect it and whether to run your own mail server, for learners. | learner |  |
| [Threat model exercise](Threat-Model-Exercise.md) | Build your own threat model of this repository before you open the worked one, for security-minded readers. | security reader |  |
| [Threat Dragon exercise](Threat-Dragon-Exercise.md) | Draw this pipeline's trust boundaries in OWASP Threat Dragon and attach threats to them, for security-minded readers. | security reader |  |
| [Threat frameworks: STRIDE, ATT&CK, ATLAS](Threat-Frameworks-STRIDE-ATTACK-ATLAS.md) | The same pipeline viewed through STRIDE, MITRE ATT&CK and MITRE ATLAS, with files to open them, for security-minded readers. | security reader |  |
| [Disk forensics with Autopsy and The Sleuth Kit](Disk-Forensics-with-Autopsy-and-The-Sleuth-Kit.md) | What The Sleuth Kit and Autopsy are, disk images and hashing first, file systems, deleted files and carving, hash sets, keyword search, timeline, reports, limits, and a free exercise on an image you build. | learner | draft |

## Track 2: Defend and detect

46 pages: 23 verified, 14 draft, 7 est. steps, 2 unbuilt

| Step | Page | What it is for and who it is for | Audience | Status |
| --- | --- | --- | --- | --- |
| 1 | [Packet filters compared](Packet-Filters-Compared-iptables-nftables-ufw-pf.md) | Lesson D1: stateless versus stateful filtering, then iptables, nftables, UFW and BSD pf compared, for learners with a basic firewall idea. | learner |  |
| 2 | [IDS and IPS: Snort and Suricata](IDS-and-IPS-Snort-and-Suricata.md) | Lesson D2: what an IDS and an IPS are, where a sensor can watch and why an IPS is riskier, for learners. | learner |  |
| 3 | [IDS and IPS, part 1: concepts, engines, rules and tuning](IDS-and-IPS-Snort-and-Suricata-Part-1-Concepts-Engines-Rules-and-Tuning.md) | Part 1 of 4: what an IDS and an IPS are, where a sensor goes, Snort and Suricata compared, reading a rule, feeds, tuning and the SIEM. | learner |  |
| 4 | [IDS and IPS, part 2: the free lab setup and exercises 1 to 3](IDS-and-IPS-Snort-and-Suricata-Part-2-The-Free-Lab-Setup-and-Exercises-1-to-3.md) | Part 2 of 4: the offline lab on your own computer and Exercises 1 to 3, checking tools, building a capture and running the rules. | learner |  |
| 5 | [IDS and IPS, part 3: exercises 4 to 8, break, tune, evade](IDS-and-IPS-Snort-and-Suricata-Part-3-Exercises-4-to-8-Breaking-Tuning-and-Evading.md) | Part 3 of 4: Exercises 4 to 8, breaking the rule, tuning the false positive, the stats, a loopback capture and evading your own rule. | learner |  |
| 6 | [IDS and IPS, part 4: threat model, the loop, claims register](IDS-and-IPS-Snort-and-Suricata-Part-4-Live-Sensor-Threat-Model-the-Loop-and-Claims.md) | Part 4 of 4: the optional live sensor, evasion, the threat model of the IDS itself, the loop, the checkpoint and the claims register. | learner |  |
| 7 | [File integrity and alerting](File-Integrity-and-Alerting-Tripwire-AIDE-Wazuh.md) | Lesson D3: file integrity monitoring, baselines and what to watch, with Tripwire, AIDE, Wazuh, auditd and fail2ban, for learners. | learner |  |
| 8 | [Rate limiting at every layer](Rate-Limiting-at-Every-Layer.md) | Lesson D4: the main limiting algorithms, what to count by and what each layer can see, for learners who run a service. | learner |  |
| 9 | [Rate limiting at every layer, part 1: words, algorithms and what to count by](Rate-Limiting-at-Every-Layer-Part-1-Words-Algorithms-and-What-to-Count-By.md) | Part 1 of 4: the words, why rate limit, the four algorithms with Exercise 1, and what to count by with Exercise 2. | learner |  |
| 10 | [Rate limiting at every layer, part 2: each layer and the lab setup](Rate-Limiting-at-Every-Layer-Part-2-Each-Layer-and-the-Lab-Setup.md) | Part 2 of 4: what to do at each level from DNS to the kernel, the cost to real people, observability and the free lab setup. | learner |  |
| 11 | [Rate limiting at every layer, part 3: lab exercises 3 to 7](Rate-Limiting-at-Every-Layer-Part-3-Lab-Exercises-3-to-7.md) | Part 3 of 4: Exercises 3 to 7, 429 and Retry-After, connections, spoofed X-Forwarded-For, the evidence and the firewall layer. | learner |  |
| 12 | [Rate limiting at every layer, part 4: quota, threat model and claims](Rate-Limiting-at-Every-Layer-Part-4-Quota-Threat-Model-and-Claims.md) | Part 4 of 4: the per-key quota exercise, build and break, the threat model, the checkpoint, common mistakes and the claims register. | learner |  |
| 13 | [Plan for failure: blast radius and assuming breach](Plan-for-Failure-Blast-Radius-and-Assuming-Breach.md) | Blast radius, assume breach and defense in depth as one mindset question to ask of any system. | learner |  |
| 14 | [Attack surface: list, shrink, measure](Attack-Surface-List-Shrink-Measure.md) | How to list every inbound port, address, account, token, dependency and person, how this project shrinks each, how to measure from outside, and what to log and alert on. | learner | draft |
| 15 | [Attack surface map: layer by layer](Attack-Surface-Map-Layer-by-Layer.md) | The cloud account, Spacelift and CI, Doppler, Twingate, droplets, telemetry, edge and web tier: what to aim at, the control, the test, and what to log. | learner | draft |
| 16 | [The DMZ and hardening an internet-facing host](The-DMZ-and-Hardening-a-Host-That-Faces-the-Internet.md) | What a DMZ is, what may talk to what in this project's unbuilt edge design, how to harden a public host, and what to log and alert on. | learner | draft |
| 17 | [DMZ hardening checklist](DMZ-Hardening-Checklist.md) | A one-page printable checklist for hardening an internet-facing host, each line naming the repository check that covers it, plus what to log and what should alert. | learner | draft |
| 18 | [Deception and honeypots: start here](Deception-and-Honeypots-Start-Here.md) | The hub for the deception track: what it covers, the three tracks of lessons and the safety rules that come first. | learner |  |
| 19 | [What deception is](Deception-and-Honeypots-What-Deception-Is.md) | Lessons 1 and 2: decoys, lures, honeytokens and honeypots, and low versus high interaction; reading and paper exercises only. | learner | est. steps |
| 20 | [Deception safety and law](Deception-and-Honeypots-Safety-and-Law.md) | Lesson 6: the eight minimums for running a decoy that attracts real attackers; read it before any hands-on lesson. Not legal advice. | learner | est. steps |
| 21 | [Plant a canary token](Deception-and-Honeypots-Plant-a-Canary.md) | Lesson 3: build a local tripwire with a bait document, a link and a fake login and trip it yourself. | learner |  |
| 22 | [Honeyfiles on a host you own](Deception-and-Honeypots-Honeyfiles-on-Your-Host.md) | Lesson 4: build a decoy file and a watcher that alerts when it is touched, on a host you own. | learner |  |
| 23 | [Deception alerts in the SIEM](Deception-and-Honeypots-Alerts-in-the-SIEM.md) | Lesson 5: write detection logic over synthetic honeypot events and map it to ATT&CK, for learners wiring decoys into a SIEM. | learner |  |
| 24 | [Design a honeynet](Deception-and-Honeypots-Design-a-Honeynet.md) | Lesson 10: design an isolated honeynet segment on paper and in a checker before installing anything, for home lab owners. | learner |  |
| 25 | [T-Pot at home](Deception-and-Honeypots-T-Pot-at-Home.md) | Lesson 11: what the T-Pot honeypot bundle contains and how to keep it internal-only on your own hardware; nothing here was run. | learner | est. steps |
| 26 | [Anatomy of a cloud honeypot](Deception-and-Honeypots-Cloud-Sensor-Anatomy.md) | Lesson 7: what a small internet-facing honeypot in your own cloud account needs to be safe; written from reading, nothing built. | learner | est. steps |
| 27 | [Cloud Cowrie for a weekend](Deception-and-Honeypots-Cloud-Cowrie-Weekend.md) | Lesson 8: build, run and tear down a small Cowrie honeypot in your own cloud account for a fixed window; cloud steps were never run. | learner | est. steps |
| 28 | [Read what arrived: Cowrie logs](Deception-and-Honeypots-Read-the-Sensor-Logs.md) | Lesson 9: read Cowrie logs with jq or PowerShell, count what visitors tried and spot a visitor who touched your decoy. | learner |  |
| 29 | [A small example: the enterprise landscape](Small-Example-Enterprise-Landscape.md) | What this two-machine example leaves out and how a company would answer the same questions, for readers asking how it would be watched. | everyone |  |
| 30 | [Logs, SIEM and detection basics](Logs-SIEM-and-Detection-Basics.md) | What a log, a metric, a trace and an alert are, and how a log line becomes a rule, for learners new to detection. | learner |  |
| 31 | [Detection, Wazuh and the landscape](Detection-and-Monitoring-Wazuh-and-the-Landscape.md) | Detection after prevention fails, with Wazuh and the wider tool landscape; shipping logs is stage 2 and not built. | engineer | unbuilt |
| 32 | [Wazuh SIEM and data pipelines](Wazuh-SIEM-and-Data-Pipelines.md) | What the Wazuh agent, server, indexer and dashboard each do and how a log line becomes an alert, with a free toy pipeline; the Wazuh parts were written from reading. | learner | est. steps |
| 33 | [Detecting Tor, I2P and VPN on a network](Detecting-and-Managing-Tor-I2P-and-VPN-on-a-Network-the-Defenders-View.md) | Page 7 of the VPN, Tor and I2P series: where a network can watch, the public signals and their limits, list matching, blocking as a policy choice and a detection as a lead, with five diagrams and a free script. | learner | draft |
| 34 | [Cloud telemetry: what and why](Cloud-Telemetry-What-and-Why.md) | Logs, metrics and traces, and why telemetry crosses a trust boundary; an unverified draft for engineers planning stage 2. | engineer | draft |
| 35 | [Multiple sites and identity](Multiple-Sites-and-Identity.md) | What a site is, what breaks at two, and why a new site should be a settings file and not new code; an unverified draft for engineers. | engineer | draft |
| 36 | [Telemetry crosses the trust boundary](Telemetry-Crosses-the-Trust-Boundary.md) | How telemetry moves between the cloud and the home SIEM without breaking the no-listener promise; an unverified draft for engineers. | engineer | draft |
| 37 | [Reading a dashboard as an operator](Reading-a-Dashboard-as-an-Operator.md) | Ask what question each panel answers and what it would look like if the answer were bad; an unverified draft for operators. | operator | draft |
| 38 | [Grafana basics from a blank page](Grafana-Basics-From-a-Blank-Page.md) | What a data source is, connecting Grafana to Prometheus, SQL and OpenSearch with a read-only account, then one panel and one alert; written from reading, not run. | builder | est. steps |
| 39 | [Grafana dashboards](Grafana-Dashboards.md) | The three dashboards this repository ships and which question each answers; only tried with synthetic data. | operator |  |
| 40 | [Lab: synthetic multi-site monitoring stack](Lab-Demo-Monitoring-Stack.md) | A hands-on synthetic multi-site monitoring stack where you predict what a silent site does, for builders. | builder |  |
| 41 | [Build your own mini SOC](Build-Your-Own-Mini-SOC.md) | A springboard for building a small cloud security monitoring stack with a cost ceiling you set; an unverified draft for builders. | builder | draft |
| 42 | [DFIR toolkits and live triage](DFIR-Toolkits-and-Live-Triage-SIFT-Velociraptor-KAPE-and-the-Incident-Response-Workflow.md) | SIFT, CAINE, Velociraptor, KAPE, FTK Imager and plaso from the owners' pages, live triage against dead-box imaging, an incident response workflow, and a free triage exercise on your own machine. | learner | draft |
| 43 | [Stage 2 home-side runbook](Stage-2-Home-Side-Runbook.md) | What must exist at home before the cloud sends anything, for operators; the design is merged and nothing is applied. | operator | unbuilt |
| 44 | [Open firmware and trustworthy hardware](Open-Firmware-and-Trustworthy-Hardware-coreboot-Heads-Nitrokey-and-Vendors-That-Ship-the-Intel-ME-Disabled.md) | What firmware is, coreboot, Heads with a Nitrokey, what a TPM and Secure Boot do not prove, and what Novacustom, System76, Purism and Tuxedo claim about the Intel ME, each dated, with a free read-only exercise. | learner | draft |
| 45 | [Digital forensics foundations](Digital-Forensics-Foundations-Evidence-Handling-Chain-of-Custody-and-Order-of-Volatility.md) | Evidence handling, chain of custody and the order of volatility from RFC 3227, NIST SP 800-86 and SWGDE, with a free hash, image and verify exercise on a file you make. | learner | draft |
| 46 | [Network, log and timeline forensics](Network-Log-and-Timeline-Forensics-Packet-Captures-Logs-and-Plaso.md) | Preserving a packet capture as evidence, what a pcap can and cannot prove, streams with tshark, log reliability and tampering, clock skew, time zones and a plaso super timeline, with a free container exercise. | learner | draft |

## Track 3: Privacy, anonymity and cryptocurrency

20 pages: 20 draft

| Step | Page | What it is for and who it is for | Audience | Status |
| --- | --- | --- | --- | --- |
| 1 | [Cryptography fundamentals](Cryptography-Fundamentals-Symmetric-Asymmetric-Hashing-Certificates-and-Keys.md) | Symmetric and asymmetric keys together, MACs, signatures, PKI, at rest versus in transit, key custody, NIST defaults and post-quantum planning, with a free drill. | learner | draft |
| 2 | [Privacy, security and anonymity](Privacy-Security-and-Anonymity-Three-Different-Things-and-Why-There-Is-No-Silver-Bullet.md) | Who can see in, who can get in, who can tell it is you: the data you hand out, correlation, a matrix of six tools, the same behavior over a different pipe, and three imaginary people, with six diagrams. | learner | draft |
| 3 | [Privacy versus security](Privacy-vs-Security-Blinds-and-Locks-Physical-Security-and-Monero.md) | Privacy as blinds and security as locks, Monero as a worked example, privacy law basics, physical security and why lockpicking is a hobby, with a free audit of your desk. | learner | draft |
| 4 | [Tor, I2P and the darknet without the myths](Tor-I2P-and-the-Darknet-Without-the-Myths.md) | How Tor and I2P work, who uses them, Tor Browser, Tails, Whonix and Qubes compared, and a Monero node as the privacy-versus-security example. | learner | draft |
| 5 | [How a VPN works](How-a-VPN-Works-Tunnels-What-It-Hides-What-It-Does-Not-and-What-an-Audit-Proves.md) | A packet with and without a VPN, WireGuard, OpenVPN and IPsec in plain terms, what a VPN moves and does not hide, DNS and IPv6 leaks, what no-logs claims and audits prove, with seven diagrams and two free exercises. | learner | draft |
| 6 | [How Tor works in depth](How-Tor-Works-in-Depth-Circuits-Relays-Directory-Authorities-and-Onion-Services.md) | Circuits, the three hops, guards, directory authorities and the consensus, bridges, onion services and the dated weaknesses, with six diagrams, for readers who want the machinery under Tor. | learner | draft |
| 7 | [How I2P works](How-I2P-Works-Tunnels-Garlic-Routing-and-the-Network-Database.md) | One-way tunnels, garlic routing and cloves, the network database and floodfills, reseeding, outproxies, the research on its weak points and an honest comparison with Tor. | learner | draft |
| 8 | [The browsing setups compared](The-Browsing-Setups-Compared-Tor-Browser-Brave-Whonix-Tails-and-Qubes-with-Whonix.md) | Tor Browser, Brave's Tor window, Whonix, Tails and Qubes with Whonix: trust boundaries, threat models, a matrix of nine threats, Kali and ParrotOS, and the maintainer's view, with six diagrams. | learner | draft |
| 9 | [OPSEC for Tor and I2P](OPSEC-for-Tor-and-I2P-That-Holds-Up-Identities-Layers-Metadata-and-Habits.md) | The four layers of an identity, the Tor Project's browsing rules with their reasons, compartments, logins, file metadata, three documented cases, two checklists and where at-risk people can get help, with four diagrams. | learner | draft |
| 10 | [Hands-on Whonix and Qubes OS](Hands-On-Whonix-and-Qubes-OS-Gateway-Split-Compartments-Disposables-and-Policy-Prompts.md) | Whonix in an isolated lab and Qubes OS compartments, disposables and policy prompts, each step marked run or not run, a reading path if Qubes will not run on your hardware, and a paper exercise joining the two. | builder | draft |
| 11 | [The darknet landscape: markets, OPSEC and layering](The-Darknet-Landscape-Markets-OPSEC-Clearnet-and-Layering-Tor-I2P-and-VPN.md) | Documented darknet market history and why most fail, the OPSEC trap, clearnet versus onion services, and layering Tor, I2P and a VPN, for learners; educational and defensive only. | learner | draft |
| 12 | [Lab: publish a web server as an onion service and an I2P site](Lab-Publish-a-Web-Server-as-a-Tor-Onion-Service-and-an-I2P-Site-Time-Boxed-and-Defensive.md) | A time-boxed lab: one static web server behind a Tor onion service and an I2P site on a VM or Pi, an audit for the mistakes that expose it, a tear-down, and a default-off OpenTofu flag; written from reading. | builder | draft |
| 13 | [Blockchain fundamentals](Blockchain-Fundamentals-Hashes-Blocks-Nodes-Consensus-and-Forks.md) | Page 1 of 5 on cryptocurrency: hashes, blocks, nodes, a transaction's life, proof of work and stake, forks, full nodes and what a blockchain is not, with a dated read of the first two Bitcoin blocks. | learner | draft |
| 14 | [How Bitcoin works](How-Bitcoin-Works-Keys-UTXOs-Mining-and-Why-It-Is-Pseudonymous-and-Traceable.md) | Page 2 of 5 on cryptocurrency: keys, UTXOs and change, fees, mining and confirmations, and why Bitcoin is pseudonymous and traceable, with documented tracing cases and a clustering exercise. | learner | draft |
| 15 | [How Monero works](How-Monero-Works-Compared-with-Bitcoin-and-Ethereum-DeFi-Mixers-Swaps-and-Ransomware.md) | Page 3 of 5 on cryptocurrency: Monero's ring signatures, stealth addresses and hidden amounts, Ethereum, DeFi, mixers, Bitcoin-Monero atomic swaps and ransomware, with dated public cases. | learner | draft |
| 16 | [Wallets and key custody](Wallets-and-Key-Custody-Hot-and-Cold-Hardware-Wallets-Recovery-Shamir-and-Multisig.md) | Page 4 of 5 on cryptocurrency: hot and cold wallets, the threat model, hardware wallets and a disclosed Trezor affiliate link, recovery phrases, Shamir, multisig, custody, and a no-funds exercise. | learner | draft |
| 17 | [Paper wallets and offline key generation](Paper-Wallets-Generators-and-Offline-Key-Generation-Tails-Electrum-and-Monero.md) | An addition to the cryptocurrency set: what a paper wallet is, why the advice changed, how to judge a generator, offline generation with Tails, Electrum and Monero, and a checklist exercise. | learner | draft |
| 18 | [Running Monero properly](Running-Monero-Properly-Hardware-Wallet-Qubes-and-Whonix-Offline-Wallet-and-PiNodeXMR.md) | Page 5 of 5 on cryptocurrency: a hardware wallet with Monero, the Qubes and Whonix offline-wallet design, PiNodeXMR as an always-on node and how to secure it, with a paper exercise. | learner | draft |
| 19 | [Radio and off-grid communication](Radio-Off-Grid-Communication-LoRa-Meshtastic-Reticulum-Ham-and-SIGINT.md) | What still works when the internet and power are down: LoRa mesh, amateur radio, GMRS, FRS and CB, a legal-first SIGINT overview, and what a radio fallback could do for this project. | learner | draft |
| 20 | [Hardware security modules and building your own with pico2hsm](Hardware-Security-Modules-What-They-Are-and-Building-Your-Own-with-pico2hsm.md) | What an HSM protects against, PKCS#11, key custody, cloud HSM and KMS against a device in your hand, TPM, smart card and security key, FIPS 140 and Common Criteria, then pico2hsm on a Pico 2 with an untested exercise. | learner | draft |

## Track 4: GRC and law

9 pages: 2 verified, 7 draft

| Step | Page | What it is for and who it is for | Audience | Status |
| --- | --- | --- | --- | --- |
| 1 | [The CIA triad](The-CIA-Triad-Confidentiality-Integrity-Availability.md) | Confidentiality, integrity and availability in plain words, how real failures map to each, and this project's controls checked against all three. | learner | draft |
| 2 | [GRC in plain terms](GRC-Governance-Risk-and-Compliance-in-Plain-Terms-Laws-Frameworks-and-Attestations.md) | Page 1 of 3 on GRC: the governance, risk and compliance loop, laws versus frameworks versus attestations, SOX, PCI DSS, HIPAA, GLBA and FISMA in brief, roles, evidence, and a CM-3 exercise. | learner | draft |
| 3 | [US privacy law and the patchwork](US-Privacy-Law-No-General-Right-the-Patchwork-Data-Brokers-Social-Security-Numbers-and-License-Plate-Readers.md) | Page 2 of 3 on GRC: what the Constitution says about privacy, the federal and state patchwork, data brokers, Social Security numbers and license plate readers, with dated sources and a labeled opinion section. | learner | draft |
| 4 | [Privacy law around the world](Privacy-Law-Around-the-World-GDPR-PIPEDA-POPIA-and-PIPL-Compared-With-the-United-States.md) | Page 3 of 3 on GRC: the GDPR, PIPEDA, POPIA and the PIPL compared with the United States, with breach clocks, transfers, dated cases and a four-region exercise. | learner | draft |
| 5 | [Cross-tenant data flows, governance, retention and DLP](Cross-Tenant-Data-Governance-Retention-and-DLP.md) | Tenants, governance, retention, purge and DLP when data crosses an account boundary, for engineers. | engineer |  |
| 6 | [Business continuity and disaster recovery](Business-Continuity-and-Disaster-Recovery-BCP-and-DR.md) | BCP versus DR, business impact analysis, RTO and RPO per system, recovery strategies, runbooks, tabletop exercises, postmortems and a worked plan for this project, for learners planning for the day something big breaks. | learner | draft |
| 7 | [Backups, recovery and patching](Backups-Recovery-and-Patching.md) | Snapshot versus backup, RPO and RTO, the 3-2-1 rule and patch cadence, for beginners deciding what to protect and how. | learner |  |
| 8 | [Backups deep dive](Backups-Deep-Dive-3-2-1-1-0-Immutability-and-Restore-Testing.md) | 3-2-1-1-0, immutable and offline copies, backup key custody, restore testing and what this project would have to back up, with a free restore drill. | learner | draft |
| 9 | [RAID: continuity, not a backup](RAID-Levels-Parity-Rebuilds-and-Why-RAID-Is-Continuity-Not-a-Backup.md) | RAID as a business continuity control and not a backup: levels, parity, the write penalty, rebuilds, the write hole and a computed six-drive exercise, with a free parity drill. | learner | draft |

## Track 5: Other clouds and enterprise practice

16 pages: 6 verified, 10 draft

| Step | Page | What it is for and who it is for | Audience | Status |
| --- | --- | --- | --- | --- |
| 1 | [Why the clouds differ](Why-the-Clouds-Differ.md) | The three differences between AWS, Azure and GCP that change the bill and the design; an unverified draft. | engineer | draft |
| 2 | [AWS: account preparation](Provider-AWS-Account-Preparation.md) | Finish with an AWS account that is protected, empty and watched, before any infrastructure; an unverified draft. | builder | draft |
| 3 | [AWS: the same four pieces](Provider-AWS-The-Same-Four-Pieces.md) | The network, firewall, machine and machine identity built on AWS; an unverified draft. | builder | draft |
| 4 | [AWS: where the money goes](Provider-AWS-Cost-Lesson.md) | The AWS charges that surprise learners, the arithmetic, and how to prove the bill is back to zero; an unverified draft. | builder | draft |
| 5 | [Azure: account preparation](Provider-Azure-Account-Preparation.md) | Finish with an Azure subscription that is protected, empty and watched, before any infrastructure; an unverified draft. | builder | draft |
| 6 | [Azure: the same four pieces](Provider-Azure-The-Same-Four-Pieces.md) | The network, firewall, machine and machine identity built on Azure; an unverified draft. | builder | draft |
| 7 | [Azure: where the money goes](Provider-Azure-Cost-Lesson.md) | The Azure charges that surprise learners, the arithmetic, and how to prove the bill is back to zero; an unverified draft. | builder | draft |
| 8 | [GCP: account preparation](Provider-GCP-Account-Preparation.md) | Finish with a Google Cloud project that is protected, empty and watched, before any infrastructure; an unverified draft. | builder | draft |
| 9 | [GCP: the same four pieces](Provider-GCP-The-Same-Four-Pieces.md) | The network, firewall, machine and machine identity built on GCP; an unverified draft. | builder | draft |
| 10 | [GCP: where the money goes](Provider-GCP-Cost-Lesson.md) | Why GCP's no-public-address design can be cheaper, where that stops being true and how to prove the bill is back to zero; an unverified draft. | builder | draft |
| 11 | [Enterprise networks: campus, branch, data center, cloud](Enterprise-Networks-Campus-Branch-Datacenter-Cloud.md) | How companies build campus, branch, data center and cloud networks compared with this one VPC, for engineers. | engineer |  |
| 12 | [Enterprise infrastructure differences](Enterprise-Infrastructure-Differences.md) | How large organizations run infrastructure differently from this one-account project, for engineers. | engineer |  |
| 13 | [Enterprise change management (not used here)](Enterprise-Change-Management-for-Beginners.md) | Change tickets, CABs and freezes explained for readers who hear them at work; this project uses none of it. | learner |  |
| 14 | [Enterprise identity and secrets at scale](Enterprise-Identity-and-Secrets-at-Scale.md) | Where this project's Doppler and Twingate choices sit next to enterprise identity and secrets practice, for engineers. | engineer |  |
| 15 | [Working in a company: tickets, change, on-call, documentation](Working-in-a-Company-Tickets-Change-On-Call-and-Documentation.md) | Write a ticket, a change request and a runbook for a real merged change, for learners preparing for company work. | learner |  |
| 16 | [Careers, roles and what to learn next](Careers-Roles-and-What-to-Learn-Next.md) | Roles that surround this work and what to learn next, for readers choosing a direction. | everyone |  |

## How this project runs

16 pages: 14 verified, 2 draft

| Page | What it is for and who it is for | Audience | Status |
| --- | --- | --- | --- |
| [Fork, private stacks, the pipeline](Fork-Private-Stacks-and-the-Pipeline.md) | Make your own private copy, learn which settings are demo values and where the pipeline starts; the starting point for building your own copy. | builder |  |
| [Labs: break it on purpose](Labs-Break-It-on-Purpose.md) | Five labs where you weaken a safety property on your computer and predict which check will object, for builders. | builder |  |
| [Build it: zero accounts to stage 1](Build-It-From-Zero-Accounts-to-Stage-1.md) | The stage guides put in order, with accounts named early and a check at each step, ending in teardown; for learners replicating the build. | builder |  |
| [Variables, tfvars and secrets](Variables-Tfvars-and-Secrets.md) | Where each value belongs: a variable, a tfvars file, Doppler or the cost file, for builders. | builder |  |
| [Teardown checklist](Teardown-Checklist.md) | The order of destruction, what survives it and the checks that prove the bill is zero, for builders. | builder |  |
| [Self-hosting: when and why, with SearXNG](Self-Hosting-When-and-Why-with-SearXNG-as-the-Worked-Example.md) | The honest trade of running a service yourself, who sees a search query on four paths, a ten-row checklist and a SearXNG lab on loopback, for builders deciding what to host. | builder | draft |
| [Twingate service accounts in CAH](Twingate-Service-Accounts-in-CAH.md) | Where this project uses a Twingate service account and which plan each use needs; nothing was run against an account. | builder |  |
| [Zero trust at home: two connectors and failover](Zero-Trust-at-Home-Two-Connectors-and-Failover.md) | A home lab with two outbound-only connectors that stays reachable when the internet fails over; nothing was tested for this page. | builder |  |
| [Why not private droplets (yet)](Why-Not-Private-Droplets-Yet.md) | The honest reason the connector droplets have public addresses and what going private would change; an unverified draft. | engineer | draft |
| [Why I picked these tools](Why-I-Picked-These-Tools.md) | Which tool choices are personal picks and where each would change at work, for engineers weighing alternatives. | engineer |  |
| [From commit to pipeline](From-Commit-to-Pipeline.md) | What CI, CD, DevOps and DevSecOps mean here and which gate stops what, for engineers. | engineer |  |
| [Trace one change end to end](Trace-One-Change-End-to-End.md) | One real pull request followed through every gate of the pipeline, for engineers. | engineer |  |
| [How this project is planned](How-This-Project-Is-Planned.md) | The written backlog, sprints and definition of done this project uses, for readers curious how the work is run. | everyone |  |
| [Project status](Project-Status.md) | Open issues and pull requests by state, generated from GitHub; a reference page, not a lesson. | everyone |  |
| [Repository growth](Repository-Growth.md) | Stars, forks and weekly merged work drawn from GitHub data, with the as-of date printed. | everyone |  |
| [Screenshots policy](Screenshots-Policy.md) | What may be pictured in the wiki and how to review a picture before it leaks something, for contributors. | builder |  |

## Reference

14 pages: 14 verified

| Page | What it is for and who it is for | Audience | Status |
| --- | --- | --- | --- |
| [Glossary](Glossary.md) | Every term the wiki uses in plain language with a pointer to the page that explains it, for all readers. | everyone |  |
| [Glossary: A-B](Glossary-A-B.md) | The glossary terms that start with A-B, each in plain language with a pointer to the page that explains it. | everyone |  |
| [Glossary: C](Glossary-C.md) | The glossary terms that start with C, each in plain language with a pointer to the page that explains it. | everyone |  |
| [Glossary: D-E](Glossary-D-E.md) | The glossary terms that start with D-E, each in plain language with a pointer to the page that explains it. | everyone |  |
| [Glossary: F-H](Glossary-F-H.md) | The glossary terms that start with F-H, each in plain language with a pointer to the page that explains it. | everyone |  |
| [Glossary: I-L](Glossary-I-L.md) | The glossary terms that start with I-L, each in plain language with a pointer to the page that explains it. | everyone |  |
| [Glossary: M-O](Glossary-M-O.md) | The glossary terms that start with M-O, each in plain language with a pointer to the page that explains it. | everyone |  |
| [Glossary: P-Q](Glossary-P-Q.md) | The glossary terms that start with P-Q, each in plain language with a pointer to the page that explains it. | everyone |  |
| [Glossary: R](Glossary-R.md) | The glossary terms that start with R, each in plain language with a pointer to the page that explains it. | everyone |  |
| [Glossary: S](Glossary-S.md) | The glossary terms that start with S, each in plain language with a pointer to the page that explains it. | everyone |  |
| [Glossary: T-Z](Glossary-T-Z.md) | The glossary terms that start with T-Z, each in plain language with a pointer to the page that explains it. | everyone |  |
| [Settings reference](Settings-Reference.md) | Every tunable setting, where it lives and what values it accepts; generated from docs/settings.json. | builder |  |
| [Terraform reference](Terraform-Reference.md) | Every variable, resource, data source, module call and output, file by file with the reason it exists, for engineers. | engineer |  |
| [Troubleshooting index](Troubleshooting-Index.md) | A lookup table from a symptom or error message to the page that has the fix, for anyone stuck. | everyone |  |
| [Cost](https://github.com/ChiefGyk3D/Clouds-Against-Humanity/blob/main/docs/cost.md) | The recorded prices and the monthly ceiling behind the cost gate; lives in the repository, not the wiki. | everyone |  |
| [Secrets runbook](https://github.com/ChiefGyk3D/Clouds-Against-Humanity/blob/main/docs/spacelift-secrets.md) | Where each secret is created and wired into Spacelift and Doppler; lives in the repository, not the wiki. | builder |  |
| [Stage 0 guide](https://github.com/ChiefGyk3D/Clouds-Against-Humanity/blob/main/docs/stages/00-foundation.md) | The author's operating record for stage 0 (project, network, firewall); lives in the repository, not the wiki. | builder |  |
| [Stage 1 guide](https://github.com/ChiefGyk3D/Clouds-Against-Humanity/blob/main/docs/stages/01-access.md) | The author's operating record for stage 1 (Twingate access and two connectors); lives in the repository, not the wiki. | builder |  |
