# Secrets from day one, part 1: the rules, the tools and the threat model

<!-- BEGIN GENERATED PAGE CONTENTS: rewritten from the page's own headings by scripts/gen_wiki_nav.py; edit the headings, not this block -->
**On this page:**

- [The maintainer's rule, in his words](#the-maintainers-rule-in-his-words)
- [What you will be able to do](#what-you-will-be-able-to-do)
- [What the wiki already says (and the gap)](#what-the-wiki-already-says-and-the-gap)
- [Why never hardcode](#why-never-hardcode)
- [The order: people first, then machines](#the-order-people-first-then-machines)
- [Step 1: a password manager, from the first day](#step-1-a-password-manager-from-the-first-day)
- [Step 2: a secrets manager for machines](#step-2-a-secrets-manager-for-machines)
- [Step 3: the .env rules](#step-3-the-env-rules)
- [Secret scanning: three layers and their limits](#secret-scanning-three-layers-and-their-limits)
- [Rotation, expiry and proving a value is dead](#rotation-expiry-and-proving-a-value-is-dead)
- [Least-privilege tokens](#least-privilege-tokens)
- [After a leak: revoke, rotate, look, then clean](#after-a-leak-revoke-rotate-look-then-clean)
- [Solo lab versus enterprise IAM](#solo-lab-versus-enterprise-iam)
- [The honest limits](#the-honest-limits)
- [Threat model of the secrets path](#threat-model-of-the-secrets-path)
<!-- END GENERATED PAGE CONTENTS -->

Part 1 of 4 of [Secrets from day one](Secrets-From-Day-One.md): The maintainer's rule, why never hardcode, the password manager, Doppler, the .env rules, scanning, rotation, leaks and the threat model.

Next: [Free lab setup and exercises 1 and 2](Secrets-From-Day-One-Part-2-Free-Lab-Setup-and-Exercises-1-and-2.md)

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: the free local lab was run once on Linux; the PowerShell commands, macOS and the Doppler own-account path were not run.** On **2026-10-22** the author ran every Bash command in exercises 1 to 5 on a Debian-based Linux machine with git 2.47.3, Python 3.13.5, gitleaks 8.30.1 and the `git-filter-repo` script from that project's `main` branch, as an ordinary user, in a scratch folder, and pasted trimmed output from those runs. Four things were **not run** and are marked **est.** (estimate): every PowerShell command (no PowerShell was available), anything on macOS or Windows, the gitleaks download for platforms other than Linux x64, and the whole optional path with your own Doppler account. The Doppler commands in that path were checked only against the `--help` text of the Doppler CLI 3.77.0 and against Doppler's documentation; the output you will see there is not shown because it was never seen. Every vendor and standards claim was read on **2026-10-22** unless a row says otherwise, and sits in the [claims register](Secrets-From-Day-One-Part-4-Build-Break-Defend-the-Checkpoint-and-Claims.md#claims-register) at the end of part 4, with its URL. Parts of this page describe things that are **planned and not built** (the edge assets); those are labeled where they appear. Trust what your terminal prints over this page.

> **Prerequisites.** [Identity, secrets and zero trust basics](Identity-Secrets-and-Zero-Trust-Basics.md) and [Doppler and secrets](Doppler-and-Secrets.md) for the vocabulary, and [APIs and tokens from zero](APIs-and-Tokens-From-Zero.md) for what a token, a scope and a `401` are. [The terminal and your first script](Terminal-and-Your-First-Script.md) and [Git from zero](Git-From-Zero.md) for the shell and git commands. The free path needs `git` and Python 3.11 or newer (3.13 was used), on Linux, macOS (est.) or Windows with PowerShell 5.1 or later (est.). `gitleaks` and `git filter-repo` are optional; the page works without them. About four hours for the reading and the free exercises (est.); the optional Doppler path adds about an hour (est.).

> **Where this runs.** Everything in the free path happens in one scratch folder on your own computer. Nothing is sent anywhere and nothing is pushed. The only secrets are **dummy values built at the moment you run the exercise**, issued by a pretend service that is a short script; no secret-shaped text is stored in this repository. **Never push the scratch repository to GitHub or anywhere else**, even though the values are fake. The optional path uses **your own** Doppler account on its free plan and **your own** time; it starts with the [teardown](Secrets-From-Day-One-Part-3-Exercises-3-to-5-and-the-Optional-Doppler-Path.md#cost-and-teardown-read-first).

## The maintainer's rule, in his words

The maintainer (ChiefGyk3D) gave the brief for this page on 2026-10-22. His words, kept as he wrote them:

> we setup doppler to work with these assets too and showcase how that works and why secrets management is the way, and you should slap the hands on any keyboard hardcoding credentials, and .env at most should stay on a local machine and if on a server reference non sensitive things. You should ideally be building with password management from the initial ground. Eventually in enterprise you have very robust IAM policies, but most likely you are making this lab for yourself and at most maybe you and a handful of other humans may touch it, not counting the dozens of bots you will see in your logs with this server running even for a relatively short period.

That is four rules and one fact of life, and the page is built on them:

1. Never put a credential in code, a script or a commit.
2. A `.env` file stays on a local machine. On a server it holds only non-sensitive references.
3. Machines get their secrets from a secrets manager (here Doppler), one per asset.
4. Build with a password manager from the first day, not after the first scare.
5. In a lab, few humans touch it and many bots probe it. Plan for both.

## What you will be able to do

- Say why a hardcoded secret is a problem that outlives the file it was in, and name six places one value gets copied to.
- Set up a password manager sensibly: unique passwords, MFA, recovery codes stored offline, and a way back in if you lose access.
- Explain what a secrets manager adds for machines, and say how this project uses Doppler for Spacelift, for hosts and (planned) for each edge service, with one config and one short-lived token per asset.
- Write a `.env`, a `.env.example` and a `.gitignore` that work together, set file permissions, and say what may and may not be in a `.env` on a server.
- Choose between an environment variable, a file and run-time injection for a secret, and say who can read each.
- Run a secret scanner (a small one from this page, and gitleaks if you choose), and say what it will miss.
- Rotate a secret, and prove the old value is dead.
- Run the leak drill in order: revoke, rotate, check the logs, then clean history, and say why deleting the file is not enough.
- Read an SSH auth log and separate the constant bot noise from the lines that need a human.
- Say how a solo lab differs from enterprise IAM, and what honest limits a secrets manager has.

## What the wiki already says (and the gap)

I read these pages before writing this one:

| Idea | Where it is today | The gap this page fills |
|---|---|---|
| What a secret is, how secrets leak, why a secrets manager | [Identity, secrets and zero trust basics](Identity-Secrets-and-Zero-Trust-Basics.md) | What to set up first, in what order, and the habits around it. |
| Where each project secret lives, the Spacelift hook, 90-day rotation | [Doppler and secrets](Doppler-and-Secrets.md), [the secrets runbook](https://github.com/ChiefGyk3D/Clouds-Against-Humanity/blob/main/docs/spacelift-secrets.md) | The same idea for hosts and edge assets, and how to build the habit for your own projects. |
| Which value belongs in which file | [Variables, tfvars and secrets](Variables-Tfvars-and-Secrets.md) | The `.env` file, which that page does not cover, and its server-side rules. |
| Token words: scope, expiry, revoke; a short "when a secret leaks" list | [APIs and tokens from zero](APIs-and-Tokens-From-Zero.md#when-a-secret-leaks-revoke-then-rotate-then-clean-up) | A drill you can run, scanning, and proving a value is dead. |
| A secret in git history survives deletion | [Hashing, encryption and keys, exercise 7](Hashing-Encryption-and-Keys.md#exercise-7-what-leaks-in-a-git-repository) | Finding it with a scanner, and cleaning history. |
| SSO, PAM, break-glass, secrets at scale | [Enterprise identity and secrets at scale](Enterprise-Identity-and-Secrets-at-Scale.md) | The solo-lab side of the same table. |
| Backups and restore | [Backups, recovery and patching](Backups-Recovery-and-Patching.md) | What to back up so losing the password manager is not the end. |

None of the pages above has a password manager section, a `.env` section, a scanner, or a leak drill. That is the gap.

## Why never hardcode

To **hardcode** a secret is to type its value into a file that is meant to be shared, copied or committed: a script, a config, a notebook, a README. It feels harmless because the file is on your laptop. The trouble is how many other places the file, and so the value, ends up.

### How far one pasted value travels

| Place | Why the value is still there after you delete it | What limits the damage |
|---|---|---|
| **Git history** | Every commit keeps the lines it added. A later commit that removes the file adds a new snapshot; the old one stays in the history, and in every copy of the history. [Exercise 4](Secrets-From-Day-One-Part-3-Exercises-3-to-5-and-the-Optional-Doppler-Path.md#exercise-4-the-leak-drill-revoke-rotate-check-then-clean) shows it. | Revoking the value. Rewriting history comes after, and even then it only helps the copies you control. |
| **Forks and clones** | A fork or a clone is a full copy of the history at that moment. GitHub's own removal guide says rewriting your repository does not touch other people's clones, and that a fork containing the commit keeps it ([GitHub Docs](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository), read 2026-10-22). | Revoking the value. |
| **CI logs** | A build that prints its environment, or a failing command that echoes its arguments, writes the value into a log many people can read and a platform keeps for months (est.; retention varies). | Masking in the CI tool, and not printing. Revoke if it ever shows. |
| **Screenshots and recordings** | The token in the corner of the terminal, in the Slack screenshot, in the video. See the redaction rules in the [Screenshots policy](Screenshots-Policy.md). | Redact before you share; better, never display it. |
| **Chat, tickets and email** | Searchable, forwarded, backed up, and read by whoever joins the channel next year. | Share a pointer to where it lives, not the value. |
| **Backups and snapshots** | A backup of the laptop or the server contains the file as it was then. Deleting the file now does not reach the backup. See [Backups, recovery and patching](Backups-Recovery-and-Patching.md). | Revoking the value. Backups that are encrypted and access-controlled. |

The table is the case for one rule: **after a value has been pasted anywhere shared, assume it has been copied, and treat revoking it as the cure.** Cleaning up is tidiness. The [APIs and tokens page](APIs-and-Tokens-From-Zero.md#where-a-secret-must-never-live) has the longer "where a secret must never live" table; this one adds the backups and the forks.

## The order: people first, then machines

A common mistake is to start with the clever tool. The order that works, and the reason for each step:

1. **A password manager for you** (step 1 below). Every other secret is protected by a login you control. If that login is weak, reused or lost, nothing above it holds.
2. **A secrets manager for your machines** (step 2). Programs get their values at run time, by name, with a token that can only read. Nothing is written into code.
3. **`.env` rules** (step 3). The small file that still exists on your laptop, kept small and kept local.
4. **Scanning** (a section below). A safety net for the mistakes the first three do not prevent.
5. **Rotation and a leak drill** (two sections below). Because the net will eventually miss one.

A password manager is the first step because it solves a different problem from the others: the secrets **you** type. A secrets manager solves the secrets **programs** use. A lab needs both, and people who set up only the second still reuse a password on the account that holds the first.

## Step 1: a password manager, from the first day

A **password manager** is a program that stores your logins in an encrypted vault, generates a long random password for each account, and fills it in for you. You remember one strong secret (the **master password**); it remembers the rest.

Why it comes first: NIST's current guidance for services that check passwords says the service must allow password managers and autofill, should permit pasting, and gives the reason: "Password managers have been shown to increase the likelihood that subscribers will choose stronger passwords, particularly if the password managers include password generators" ([NIST SP 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b.html), read 2026-10-22). The same document says the value of distinct passwords is to avoid "password stuffing", where an attacker takes a password leaked from one site and tries it on others.

### What goes in it, and what does not

**In the vault:** the logins for your email, your GitHub account, your cloud and DNS accounts, Doppler, Spacelift; the recovery codes for each (with the caution below); your own notes of **token expiry dates**, which is where [Doppler and secrets](Doppler-and-Secrets.md#rotation-in-short) already says this project keeps them; the SSH key passphrase.

**Not in the vault:** the runtime secrets a machine needs. A program should not read your password manager; it should read a secrets manager with a token of its own (step 2). The reason is accountability and [blast radius](Plan-for-Failure-Blast-Radius-and-Assuming-Breach.md#three-ideas-defined-once): a human vault shared with a script means that script's compromise is a compromise of everything you own.

### Several tools, no recommendation

This page names several and recommends none, and the maintainer has not named a pick for it. Three that publish their own security design, read on 2026-10-22:

- **Bitwarden** describes zero-knowledge end-to-end encryption with key derivation by PBKDF2-SHA256 or Argon2id, and says it "has no way to access, retrieve, or reset your master password" ([security white paper](https://bitwarden.com/help/bitwarden-security-white-paper/), [forgot master password](https://bitwarden.com/help/forgot-master-password/)).
- **1Password** combines your account password with a 128-bit Secret Key and encrypts with AES-GCM-256 ([security overview](https://support.1password.com/1password-security/)); it gives you an Emergency Kit PDF for the sign-in details ([Emergency Kit](https://support.1password.com/emergency-kit/)).
- **KeePassXC** keeps your database as a file you store and back up yourself, and its guide recommends the Argon2 key derivation of the KDBX 4 format ([user guide](https://keepassxc.org/docs/KeePassXC_UserGuide)).

Choose by what you will actually keep using: where it runs, how it syncs, whether you want a hosted service or a local file, what happens if the company changes its terms, what it costs. I have not audited any of them, and a vendor's own white paper describes the design, not the proof. If you already use your browser's built-in manager, that is a start; the steps below apply to it as well.

### The loop: protecting the thing that protects everything

A password manager is one more thing to protect, and it is the best target on your side of the table. The habits that make it safe:

1. **A long, unique master password** that you do not use anywhere else. A passphrase of several random words is easier to remember than symbols. NIST says verifiers must not impose composition rules (such as "one symbol and one capital") and should accept passwords of at least 64 characters, which tells you length is the lever.
2. **MFA on the vault itself and on every account that can reset it.** MFA (multi-factor authentication) is a second proof beyond the password. [CISA's "More than a Password"](https://www.cisa.gov/MFA) (read 2026-10-22) says any MFA beats none and that FIDO/WebAuthn security keys are the phishing-resistant kind; an SMS code is better than nothing and weaker than a key. The [Identity page](Identity-Secrets-and-Zero-Trust-Basics.md#mfa-and-identity-providers) says the same in this project's terms. Your email is the account that resets all the others, so it comes first.
3. **Recovery codes, stored offline.** Most services give you a set of one-time **recovery codes** when you turn on MFA, for the day you lose your phone. GitHub's guidance is to "download and store these codes securely" and "saving them with a secure password manager" ([GitHub Docs](https://docs.github.com/en/authentication/securing-your-account-with-two-factor-authentication-2fa/configuring-two-factor-authentication-recovery-methods), read 2026-10-22). Follow that, and add the part that is easy to miss: **the recovery codes for the password manager itself, and for the email account you use to recover it, cannot live only inside the password manager.** That is a circle: you lose the vault, you need the codes, the codes are in the vault. Print them or write them down and keep the paper somewhere safe and separate from the computer, and keep a second copy somewhere a different failure cannot reach (the [3-2-1 idea](Backups-Recovery-and-Patching.md#the-3-2-1-rule-and-what-it-leaves-open) applies to a sheet of paper too).
4. **A way back in if you lose access.** Know before you need it what yours is. Bitwarden says it cannot reset your master password; 1Password's Emergency Kit holds the Secret Key you cannot get from anywhere else; a KeePassXC database you lose with no backup is gone. Decide who, if anyone, could open it for you (a trusted person with a sealed copy, a written instruction) and test that you can sign in on a second device before you need to.
5. **Two or more MFA methods.** GitHub itself recommends configuring "two or more authentication methods" so one lost phone is not a lockout.

Nothing on this page makes a password manager safe to use on a computer that already has malware on it. If the machine is compromised, the vault is read when you unlock it. That is a limit, not a reason to skip the step. [Password managers and passkeys](Password-Managers-and-Passkeys-What-Each-Protects-and-Where-They-Fail.md) covers what each kind of manager protects and where it fails, and [disk and file encryption](Disk-and-File-Encryption-VeraCrypt-TrueCrypt-History-BitLocker-FileVault-and-LUKS.md) covers what keeps a vault file unreadable when a laptop is stolen or lost.

## Step 2: a secrets manager for machines

A **secrets manager** is a service whose only job is to hold secrets and hand them to programs at run time, by name, to callers it has authenticated, and to keep a record of who asked. The general idea is on the [Identity page](Identity-Secrets-and-Zero-Trust-Basics.md#the-fix-a-secrets-manager-and-the-discipline-around-it); the OWASP Secrets Management Cheat Sheet (read 2026-10-22) says organizations need to "centralize the storage, provisioning, auditing, rotation and management of secrets" to "prevent them from leaking and compromising the organization".

This project uses **Doppler**. The disclosure about that choice is on [Why I picked these tools](Why-I-Picked-These-Tools.md#disclosure-first): Doppler sponsored content the author made years ago, and that is how he found it; they did not sponsor this project or this page. Read it, then weigh anything on this page about Doppler with that in mind. The same page lists open-source and cloud-native alternatives, and every habit below transfers to them.

### The vocabulary

Taken from Doppler's documentation (read 2026-10-22):

- A **project** is "where you define the app config and secrets for a single service or application."
- Each project has three default **environments**: Development, Staging and Production.
- A **config** vaults the secrets of one environment: "Configs are responsible for vaulting and managing app config and secrets such as API keys, database urls, certs".
- A **service token** "provides read-only secrets access to a specific config within a project" and, per Doppler's wording, adheres to least privilege "by ensuring an application only has access to a single config". You can optionally give a token write access or an expiration when you create it.
- A **personal or CLI token** has "write access with the same permissions as the account it was created by", and Doppler's page says not to use one in live environments.

So the unit of isolation is the config, and the unit of access is a token for exactly one config.

### One config and one short-lived token per asset

The pattern, from the maintainer's ruling on 2026-10-22 (issue 236): **each asset gets its own Doppler config and its own short-lived, read-only token**, where you decide what an asset is (a service, a host or a site) and write the choice down. Not one shared config for the whole project, and not one shared token. The reasons are the least-privilege reasons from [APIs and tokens](APIs-and-Tokens-From-Zero.md#scopes-and-least-privilege): a compromised service reads only its own config, a leaked token reads only one asset's values, and a revoked token stops one asset, not all of them. Here is where each asset stands:

| Asset | Doppler config | Token | Status |
|---|---|---|---|
| **Spacelift runs** | `clouds-against-humanity` / `prd` | One read-only service token, scoped to that config, 90-day expiry, held as a write-only variable in a Spacelift context ([Doppler and secrets](Doppler-and-Secrets.md#who-holds-what)). | Built and in use. |
| **Telemetry droplets** (stage 2). The asset is the **site**, not the host: both connectors of a site share one config and the same bootstrap token (the stack passes one `log_shipping_bootstrap_token` to both connector modules). Revoking it affects both, and a compromised connector can read the sibling's boot secret. Splitting per host would be tighter and is not built | `cah-<resource_key>-hostboot`, holding only that site's host secrets | One read-only token, created out of band, handed to the first boot, written to a root-only file, **deleted after the first pull** ([stage 2 guide](https://github.com/ChiefGyk3D/Clouds-Against-Humanity/blob/main/docs/stages/02-telemetry.md#secrets-one-mechanism-design-section-28)). | Written and tested as text and with fake binaries; opt-in, off by default, not applied anywhere yet. |
| **Edge services** (the public edge, planned) | One config per edge service. The config names are not decided; `cah-edge-<service>` is an illustration (est.). | One short-lived, read-only token per service. | **Ruled, not built.** There is an open design question below. |
| **CI** | not decided on this page | This repository's `security` job runs a full-history gitleaks scan through a reusable workflow ([CI, tests and the cost gate](CI-Tests-and-Cost-Gate.md)). I did not read whether it gives that job any Doppler access; Doppler and secrets says the author's other repositories fetch over OIDC and store no Actions secrets. | Not checked. |

The open question for the edge, written down rather than hidden: the [edge design](https://github.com/ChiefGyk3D/Clouds-Against-Humanity/blob/main/docs/superpowers/specs/2026-10-19-edge-dmz-design.md) puts several daemons on one small droplet and lets the droplet's `user_data` carry **exactly one** secret-shaped field, the bootstrap token (risk 6). One token per service on one droplet would mean several tokens there, or one droplet per service, or a different hand-off. Which of those the project picks is not decided, and this page does not pick it.

Two limits to know about the free Doppler plan if you copy the pattern. Doppler's pricing page (read 2026-10-22) lists the free Developer plan as "Free for 3 users" with service tokens included, and a comparison table that reads 50 service tokens, 10 projects, 4 environments and 10 configs per environment, plus three days of activity logs. I read those numbers from flattened page text, so check the live page; the prices and limits are Doppler's to change. The ten-config limit is the one an asset-per-config habit meets first (est.).

### How a host gets its secret: the first-boot pattern

A new server has to start trusting someone with no secret on it. Writing the real secret into its startup script (cloud-init `user_data`) would put it in the tool's state, in the provider's API, and on the server's metadata endpoint. The pattern this project's stage 2 uses instead:

1. The maintainer creates, **out of band**, a read-only Doppler service token for that site's `-hostboot` config, with an expiry. Doppler documents this: "an ephemeral Service Token can be created by setting an expiration time. Once the duration is reached, the token is automatically deleted", from the CLI with `--max-age` (its example uses `--max-age 1m`) ([service tokens](https://docs.doppler.com/docs/service-tokens)).
2. cloud-init writes that one token to a root-only file (mode 0600). The first-boot script reads it, **deletes the file**, and sends it to the Doppler API over TLS on standard input, so it never appears in a command line.
3. The script takes only the secret it needs, writes it to a root-only file for the one program that needs it, uses it, and removes it. If anything fails, it stops and **fails closed**: it never falls back to a literal value.
4. The token is revoked right after the first boot regardless of its expiry.

Written down honestly in the stage 2 guide: copies of the token remain in the OpenTofu state, the provider's API, the server's metadata endpoint and cloud-init's own retained copy of `user_data` until the token expires or is revoked. That is why the token must be short-lived and why the revoke step exists. The smallest lifetime Doppler accepts, and whether a token can be single-use, are **UNVERIFIED**: the page documents neither.

### Injected at run time with doppler run

For a program that runs on your own machine or a server, `doppler run -- your-command` fetches the secrets of one config and starts the command with them in its environment. Nothing is written to a file in the repository, and the program never contains a value. Three things Doppler's own documentation and the CLI help tell you that beginners miss (read 2026-10-22, CLI 3.77.0 `--help`):

- The CLI writes an **encrypted fallback file** after each successful fetch, so a program can still start when Doppler is unreachable. The same page warns that revoking a token stops access to the latest secrets but "the CLI will continue to provide the last accessed version of the secrets" from that file. After a revoke, test with `--no-fallback` ([exercise 4](Secrets-From-Day-One-Part-3-Exercises-3-to-5-and-the-Optional-Doppler-Path.md#exercise-4-the-leak-drill-revoke-rotate-check-then-clean) uses the same idea).
- `doppler secrets download` can write a plain `.env` file, and Doppler's own example carries the comment "Avoid storing secrets unencrypted whenever possible". The point of the tool is the opposite of writing the file.
- `--preserve-env` lets values already in the environment win over Doppler's, and Doppler's help says that setting it to `true` "has potential security implications". Know what is in your environment before you run.

## Step 3: the .env rules

A **`.env` file** is a plain text file of `NAME=value` lines that a tool or a library reads into the environment at start-up. It is convenient and it is where a great many leaks start, because it is a file of secrets that sits next to the code.

### Local development only

The rule from the maintainer: **a `.env` stays on a local machine at most.** Concretely:

1. **It is in `.gitignore`** before the first commit. Not after the first scare.
2. **It has a twin, `.env.example`**, which is committed. It lists every name the program reads, with comments and **dummy values**, so a new person (or you in a year) knows what to supply. The example is documentation; a test can check that it and the real file have the same names ([exercise 2](Secrets-From-Day-One-Part-2-Free-Lab-Setup-and-Exercises-1-and-2.md#exercise-2-env-envexample-and-gitignore-that-work-together)).
3. **The values in your local `.env` are for local use**: a throwaway database in a container on your laptop, a sandbox API key, a Doppler project and config *name*. Real production credentials do not belong in it. If your program needs a real secret to run locally, use `doppler run` and keep the file out of it.
4. **Its permissions are yours alone** (mode 0600 on Linux and macOS), because a world-readable file of tokens is one shared-machine away from a leak.

`.gitignore` is not a vault. It only stops git from **adding an untracked file** by accident; a file that is already tracked stays tracked, and `git add -f` overrides it ([exercise 2](Secrets-From-Day-One-Part-2-Free-Lab-Setup-and-Exercises-1-and-2.md#exercise-2-env-envexample-and-gitignore-that-work-together) shows both). The scanner is for the cases the ignore file misses.

### What a server's file may hold

On a server the maintainer's rule is: **if there is a `.env` there at all, it references non-sensitive things.** A file like this is fine to be readable:

```text
# /etc/example-service/service.env  - references only, nothing here is a secret
DOPPLER_PROJECT=example-project
DOPPLER_CONFIG=example-service-prd
LOG_LEVEL=info
```

That names the project and the config the service reads from. The names are not credentials: knowing them does not let anyone read the secrets without a token. The token itself is another matter:

- **The token's value is never in a committed file and never in a world-readable one.** Where it lives instead: a root-owned file with mode 0600 that only the process manager reads (as in the first-boot pattern above), or a mechanism your init system provides for credentials (systemd has one; check your version's documentation, est.), or the Doppler CLI's own stored configuration (check where your version keeps it, est.).
- **The secret values pulled with it are never written to the repository, and are written to disk only when a program cannot take them any other way**, in a root-owned 0600 file that is removed when no longer needed.

### Environment variables, files, or injected at run time

| Way | Who can read it | Leaks through | Use when |
|---|---|---|---|
| **An environment variable** | Every program the process starts inherits it. On Linux, the same user and root can read a process's environment from `/proc` ([exercise 3](Secrets-From-Day-One-Part-3-Exercises-3-to-5-and-the-Optional-Doppler-Path.md#exercise-3-environment-file-or-injected-who-can-read-each)). | Child processes, crash reports and debug pages that print the environment, `docker inspect` and similar tools, a shell history line that set it. | A short-lived process that gets the value injected for its own run. |
| **A file** | Whoever the file mode and the folder allow. | Permissions set wrong, backups of the disk, a copy committed or uploaded by mistake, a container image layer that contains it. | A program that can only read a file, or a value too large for the environment (a certificate). Keep it 0600 and remove it when done. |
| **Injected at run time** (`doppler run`, a sidecar, a cloud secret API) | The program, for the life of the run. | The environment, once injected (above); the token that does the fetching. | The default for anything a machine needs. Still needs one **bootstrap secret** to authenticate, which is why that token is read-only, scoped and expires. |

OWASP's cheat sheet makes the same point for containers: never bake a secret in with `ENV` or `ARG` in an image, because those "can easily leak with the container definitions"; have the orchestrator supply it at run time.

## Secret scanning: three layers and their limits

**Secret scanning** is a program that reads text (a working folder, or every commit in a repository) and flags strings that look like credentials. It is a safety net, not a gate: it catches the slip after the habits above have failed.

### Pre-commit, CI, and push protection

| Layer | What it does | The weak point |
|---|---|---|
| **A pre-commit hook** ([gitleaks](https://github.com/gitleaks/gitleaks) with the `pre-commit` tool) | Scans your staged change **before the commit exists**, on your own machine. The cheapest place to catch it, because nothing has been shared. | It runs on your machine only if you installed it, and you can skip it: the gitleaks README shows `SKIP=gitleaks git commit` for exactly that. |
| **A CI scan** | Scans the whole repository history on every change, on a machine you do not control the keyboard of. This project's `security` job calls a reusable workflow that runs gitleaks over the full history ([ci.yml](https://github.com/ChiefGyk3D/Clouds-Against-Humanity/blob/main/.github/workflows/ci.yml), [git-your-ship-together security workflow](https://github.com/ChiefGyk3D/git-your-ship-together)). | It finds a secret **after** it has been pushed, so by then it exists on a server. A red check says revoke it; it does not undo the push. |
| **Push protection** (GitHub) | GitHub blocks the push itself when it detects a supported secret. Per GitHub's documentation (read 2026-10-22): "push protection for users" is on by default and "stops you from pushing secrets to public repositories on GitHub"; "push protection for repositories" needs GitHub Secret Protection and is "disabled by default". | By default anyone with write access can bypass it by giving a reason. It recognizes the secret formats GitHub knows, not your home-made token. |

GitHub's **secret scanning** (the alerting half) "scans your entire Git history on all branches" of a repository and, for public repositories, runs automatically and free; for organization-owned private repositories it needs GitHub Secret Protection. When it finds a partner's credential it can tell that provider, who can revoke it. I did not check which of those switches are on for this repository, and I did not test any of this on a real repository (est.).

Run all three. They fail in different places, and the pre-commit hook is the only one that stops a secret before it is anywhere.

### What scanners miss

Scanners are pattern matchers. They will miss things, and they will cry wolf. Observed or documented:

- **They match shapes, so a home-made token with no known shape may slip.** In the exercises the planted value is shaped like a GitHub personal access token, so gitleaks' built-in `github-pat` rule found it in 40 of 40 random trials (my run, 2026-10-22). A bare random 40-character value assigned to `DEPLOY_API_KEY` was found by the generic rule in 39 of 40 trials: one random value of the same shape was missed. A hexadecimal token with a made-up prefix was not reported in the one run I tried. The likely reason is the entropy floor below (est.).
- **Entropy rules.** **Entropy** here is Shannon entropy: a measure, in bits per character, of how random a string looks. Random strings score high; English and repeated characters score low. gitleaks' rule format has a minimum `entropy` setting, and its example uses 3.5 ([README](https://github.com/gitleaks/gitleaks)). Raise the floor and you miss weaker secrets; lower it and you flag ordinary words. A human-chosen password such as `Summer2026!` scores low and no entropy rule will love it.
- **False positives.** A placeholder, a test fixture and a hash all look like secrets. Scanners give you escape hatches: a `gitleaks:allow` comment on a line, a `.gitleaksignore` file of fingerprints, a baseline of old findings. Each is a place a real secret can be hidden by a tired person, so review them like code.
- **Encoding and splitting.** In my run, gitleaks 8.30.1 caught a base64-encoded copy of the token (its `--help` showed `--max-decode-depth` defaulting to 5, although the README I read said the default is 0), and missed a token split across two lines. The small scanner on this page misses both. Neither check is a promise about your version.
- **History is the target, not the tip.** A scan of only the files in your folder can say "clean" while an old commit holds the secret. The gitleaks `git` command reads the history; `dir` reads files. [Exercise 1](Secrets-From-Day-One-Part-2-Free-Lab-Setup-and-Exercises-1-and-2.md#exercise-1-plant-a-dummy-secret-and-catch-it) shows the two disagreeing. Its README says "gitleaks only looks at additions in the git history", so it reads the lines each commit **adds**.
- **Places no scanner reads:** a screenshot, a chat message, a voice call, a shared screen. Habits, not tools, cover those.
- **A scanner can only tell you a value looks like a secret.** It cannot tell you whether it is live, who copied it, or whether it was used. Only the issuer's records answer that.

## Rotation, expiry and proving a value is dead

**Rotation** is replacing a secret with a new one on purpose, then retiring the old one. **Expiry** is a date after which the secret stops working by itself. Both exist for the same reason: a stolen value should be useful for a short time only. What to rotate, and how often, depends on the kind:

| Secret | When to rotate | Source and note |
|---|---|---|
| **A human's password** (including your master password) | When there is evidence or suspicion of compromise. Not on a calendar. | NIST SP 800-63B-4 says verifiers "SHALL NOT require subscribers to change passwords periodically" but "SHALL force a change if there is evidence that the authenticator has been compromised". OWASP's cheat sheet says user credentials are excluded from regular rotation for the same reason. This is guidance for services that check passwords. |
| **A machine's token or key** (API token, service token) | On a schedule you can keep, **and** on any exposure, **and** when a person who knew it leaves. | OWASP: "You should regularly rotate secrets so that any stolen credentials will only work for a short time." This project uses 90 days for its long-lived tokens ([Doppler and secrets](Doppler-and-Secrets.md#rotation-in-short)). A first-boot token should live hours to a day (the design's need, est.). |
| **A service token with an expiry** | You do not have to remember: it deletes itself. You do have to replace it before it does, or the next run fails. | Doppler's ephemeral tokens delete themselves at expiry. |
| **Recovery codes** | After you use one (each is single-use, per GitHub), and after any suspected exposure. | GitHub: generating new codes replaces the old set. |
| **An SSH key** | When a device is lost or a person leaves. There is no clock rule that I verified (est.). | The [Identity page](Identity-Secrets-and-Zero-Trust-Basics.md#how-keys-work-without-the-math) has the practical rules. |

The most common rotation failure is not the schedule, it is **nobody owning the date**. Write each expiry in the password manager's notes with the name of the person who renews it, as [Doppler and secrets](Doppler-and-Secrets.md#rotation-in-short) does, and remember that an expired token warns nobody; the next run just fails.

### Proving the old value is dead

"I rotated it" is a belief until you test it. The proof is to **present the old value to the real service and read the answer**:

1. Keep the old value long enough to test it (in a local file with mode 0600, not in chat).
2. Send it to the service. A dead token should be refused: a `401` (the service does not know this credential), as in the [APIs page](APIs-and-Tokens-From-Zero.md#optional-make-test-and-revoke-a-real-scoped-token-your-own-account). A `403` instead means the credential still identifies someone and the service is refusing the action, which is not the same as dead.
3. Look in the issuer's **audit or access log** for your test attempt, shown as refused. If your service does not log refused attempts, you have learned something about it.
4. Check the **copies**: the old value may still sit in CI variables, a `.env` file, a container's environment, a backup, an old laptop. Rotating the master copy does not rotate those; revoking the value at the issuer does.
5. For Doppler specifically, test with `doppler run --no-fallback` so the cached fallback file cannot answer for the dead token.

[Exercise 4](Secrets-From-Day-One-Part-3-Exercises-3-to-5-and-the-Optional-Doppler-Path.md#exercise-4-the-leak-drill-revoke-rotate-check-then-clean) does steps 2 to 4 against a pretend issuer on your computer.

## Least-privilege tokens

**Least privilege** means giving a token the smallest set of permissions that does the job, so a leaked one can do little. For machine tokens, three dials:

| Dial | The question | This project's example |
|---|---|---|
| **Scope** | What may this token do? | The DigitalOcean token has a custom list of scopes, not full access ([Doppler and secrets](Doppler-and-Secrets.md#who-holds-what)). |
| **Reach** | Which assets can it touch? | A Doppler service token reads one config of one project, read-only by default. |
| **Time** | For how long? | 90 days for Spacelift's token; hours to a day for a first-boot token. |

Read-only is a real dial, with a caution from the [Enterprise page](Enterprise-Identity-and-Secrets-at-Scale.md#predict-then-check): a read-only token that can read a **write-capable** token has write power in effect. So the dials apply to what the token **reads**, too. Choose the shortest time you can live with, and the narrowest config. If a service gives you only "full access", that is a reason to ask what you are trading for the convenience.

## After a leak: revoke, rotate, look, then clean

When a secret is seen where it should not be, the order matters, and it is the same order everywhere. GitHub's removal guide (read 2026-10-22) says it as a first step: "you need to revoke and/or rotate that secret", and that once that is done it "may be sufficient to solve your problem". GitHub's secret scanning page says rewriting history is "time-intensive and often unnecessary if you've already revoked the credential". The OWASP cheat sheet's incident-response section lists the containment steps as revocation, rotation, deletion and logging, in that order.

1. **Revoke.** At the issuer, now. Do not wait to learn whether anyone used it. Do not start by deleting the file.
2. **Rotate.** Issue a replacement with the narrowest scope and a short expiry, put it in the secrets manager, and update what needed it. Test that the thing works with the new value.
3. **Check the logs.** Look at the issuer's audit log for the window between the leak and the revoke: what used it that was not you? OWASP lists the questions: who had access, when did they use it, when was it last rotated. If something unfamiliar used it, this is now an incident (see [Working in a company](Working-in-a-Company-Tickets-Change-On-Call-and-Documentation.md) for how companies run one).
4. **Clean history, last.** Rewrite the repository to remove the value, force-push, and ask the other copy-holders to discard theirs. This is tidiness and hygiene. It does not make the value safe, because the revoke already did, and it cannot reach other people's clones or forks.
5. **Learn.** Write down how it got there and which check would have caught it. [Lessons learned](Lessons-Learned.md) is the project's example.

### Why deleting the file is not enough

Three reasons, all shown in [exercise 4](Secrets-From-Day-One-Part-3-Exercises-3-to-5-and-the-Optional-Doppler-Path.md#exercise-4-the-leak-drill-revoke-rotate-check-then-clean):

- A delete is a new commit. The old commit, with the secret, is still there. A scan of your folder says "clean"; a scan of your history does not.
- A rewrite changes **your** repository. A clone made before the rewrite still has the old commit. GitHub's guide lists the places the old commits may live on after a force-push: other clones and forks, cached views on GitHub that are reachable by commit hash, and pull requests that reference them. Removing the cached views and pull-request references means contacting GitHub Support with specific details, and Support says it will only help where rotating the credential cannot mitigate the risk.
- A rewrite has side effects: changed commit hashes, broken signatures, damaged pull-request diffs and a risk that a collaborator's next push puts the secret back. GitHub's guide lists these and says to coordinate with everyone who cloned.

## Solo lab versus enterprise IAM

**IAM** (identity and access management) is the set of tools and rules that decide who may do what. Enterprises have a lot of it. The [Enterprise page](Enterprise-Identity-and-Secrets-at-Scale.md) covers it properly. The maintainer's point is that **a lab is a different job:** you build it for yourself, with at most a handful of other humans touching it, and a very small number of identities means the enterprise table does not fit until the lab grows.

| Concern | Enterprise | A solo or few-person lab |
|---|---|---|
| People signing in | Single sign-on through an identity provider, MFA by policy, joiner-mover-leaver automation. | Your own accounts, MFA on each, a password manager. SSO appears when you add a second person and an identity provider you already have. |
| Roles | Role-based or attribute-based access, groups sourced from the directory. | You are the admin. A second human gets the narrowest role you can find, not admin by default. |
| Privileged access | PAM vaults admin credentials, grants just-in-time access, records sessions. | A separate admin account from your daily one, if the service allows. A physical [security key](Hardware-Security-Keys-YubiKey-Nitrokey-Smart-Cards-and-PIV.md). |
| **Break-glass** | A sealed emergency admin account, alarmed on use, tested on a schedule. | The offline copy of your recovery codes and the master-password recovery path from step 1. It is your break-glass. Test it once. |
| Machine identity | Workload identity (OIDC) so no stored token exists. | One read-only token per asset, short-lived, rotated by hand, as this page shows. OIDC arrives when the vendor plans allow it ([the runbook](https://github.com/ChiefGyk3D/Clouds-Against-Humanity/blob/main/docs/spacelift-secrets.md) section 5a has what each option needs, as read on 2026-10-21). |
| Audit | Immutable logs reviewed by a team, access reviews. | Read the issuer's log after any event, and once a month anyway. |

### Who can actually touch your lab

Make a list, on paper, before you add a second person: every human who can sign in to your cloud account, your Spacelift workspace, your Doppler workspace and your GitHub repository, and every **machine** that can (a CI robot, an app installed on your repository). The [Enterprise page](Enterprise-Identity-and-Secrets-at-Scale.md#privileged-access-pam-just-in-time-and-break-glass) says the [Threat model](Threat-Model.md) accepts that one person holds standing access to everything here. Each person you add is another laptop, another password manager, another phone, and another place for a token to land. Add them on purpose, with the least access that works, and write down what you gave them.

### Bots in the logs

The maintainer's experience is that a server with a public address collects probes from automated programs that try common usernames and passwords, dozens of them showing up in the logs even from a server that has been up a short time. This page has no measured figure for how fast or how many (that depends on the address and the day), so I make no claim about rates; [exercise 5](Secrets-From-Day-One-Part-3-Exercises-3-to-5-and-the-Optional-Doppler-Path.md#exercise-5-read-an-ssh-auth-log-the-noise-and-the-signal) builds a synthetic log so you can practice reading the pattern. What the pattern teaches:

- **Most lines are noise, and the noise is harmless if nothing on the server accepts a password.** This project's droplets accept SSH keys only ([Identity page](Identity-Secrets-and-Zero-Trust-Basics.md#how-keys-work-without-the-math)), so the guessing has nothing to work with.
- **The line that matters is rare:** an `Accepted` line from an address you do not recognize, especially after many failures from that same address, or an `Accepted password` on a machine that should not allow passwords.
- **Do not chase the noise.** Blocking every address is a hobby with no end. Reduce what is exposed, turn off password sign-in, and alert on the rare lines. The [Logs, SIEM and detection basics](Logs-SIEM-and-Detection-Basics.md) page and the [honeypot lessons](Deception-and-Honeypots-Start-Here.md) go further.

## The honest limits

A secrets manager is not magic. Say these out loud before you adopt one:

- **It is another thing to protect.** The first secret problem never goes away: something must authenticate to the secrets manager. OWASP's cheat sheet says so: you "will often have to secure the primary secret of that secrets management solution in a secondary secrets management solution". Here that first secret is the Doppler token, and the first-boot token. They are small, scoped and expire; they are still secrets.
- **It is a dependency.** If Doppler is down, a run that needs a secret fails. Doppler's CLI keeps the encrypted fallback file so a program can start from the last fetch; know whether yours does. OWASP's section on downtime asks you to plan for the service being unavailable, to back up and **test the restore**, and to keep emergency break-glass credentials in a second place that is tested. Write the plan before the outage: who can start the service with a cached value, who can reach the vendor's dashboard, and what you do with no secrets manager at all for an hour.
- **Doppler cannot see what it does not hold.** A secret you still paste into a script is as exposed as it ever was.
- **Whoever can read a config can read everything in it.** A shared "prd" config means everyone and everything with a token for it sees all of it, which is why the per-asset pattern exists.
- **Your recovery path is yours to have.** I did not read Doppler's account recovery documentation, so I cannot tell you what it does if you lose your sign-in and your MFA (est.; find out for the account you use, today). For the password manager, step 1 has the recovery path; for Doppler, the same discipline applies: recovery codes offline, two MFA methods, and a note of who else could regain access.
- **It does not clean up after you.** A value that was in a log last year is still in last year's log.

## Threat model of the secrets path

A threat model here is a short, ranked list of what you are protecting, from whom, and what stops them. The path a secret takes runs from a person to a laptop to a repository to CI to a host, with Doppler beside it. This is a lab-scale model, not a complete audit; no one probed any real system for it. The [Threat model](Threat-Model.md) is the project's own, and the page on [threat frameworks](Threat-Frameworks-STRIDE-ATTACK-ATLAS.md) names the formal methods.

**Assets:** your password manager vault and its recovery material; the sign-ins to your cloud, Doppler and GitHub accounts; Doppler service tokens; cloud API tokens; SSH private keys; the values inside every Doppler config.
**Actors:** automated bots scanning for exposed secrets and weak logins (constant); an opportunistic thief of a laptop or phone; a malicious or careless collaborator; a compromised dependency or CI action; you, tired; the vendor (a breach on their side).
**Trust boundaries:** laptop to repository; repository to CI; CI or Spacelift to Doppler; Doppler to a host; you to your own accounts.

| Where | Abuse case | Mitigation | How to check it works | Residual risk |
|---|---|---|---|---|
| **The person** | Weak or reused password; phishing; losing the phone and the recovery codes together. | Password manager, MFA (security key where possible), recovery codes offline, two MFA methods. | Sign in from a second device. Open the offline codes sheet and confirm each code is readable (do not use one). | A phished or malware-hit session beats most MFA types except FIDO; a lost vault with no recovery path is gone. |
| **The laptop** | A stolen or malware-hit machine reads `.env` files, the vault when unlocked, the shell history and the SSH agent. | [Full-disk encryption](Disk-and-File-Encryption-VeraCrypt-TrueCrypt-History-BitLocker-FileVault-and-LUKS.md), a screen lock, `.env` mode 0600 and local-only, keys with passphrases, `read -rs` to enter secrets. | `stat` on each `.env`; `git status` shows no secrets file; `history` has no token. | Malware running as you can read anything you can. Keep few secrets on the laptop, and short-lived ones. |
| **The repository** | A secret committed once lives in history, forks and clones. | `.gitignore` plus a pre-commit hook plus push protection; `.env.example` with dummies. | [Exercise 1](Secrets-From-Day-One-Part-2-Free-Lab-Setup-and-Exercises-1-and-2.md#exercise-1-plant-a-dummy-secret-and-catch-it) and [2](Secrets-From-Day-One-Part-2-Free-Lab-Setup-and-Exercises-1-and-2.md#exercise-2-env-envexample-and-gitignore-that-work-together): plant a dummy, see it caught; the CI scan reads full history. | Home-made token shapes, encodings and splits (see the limits above). A secret already pushed is exposed until revoked. |
| **CI** | A log that prints a secret; a pull request that tries to read the token; a compromised third-party action. | Mask secrets, no secrets on pull-request runs, pin actions by commit, a token that is read-only and scoped. [Doppler and secrets](Doppler-and-Secrets.md#how-the-hook-works) and [From commit to pipeline](From-Commit-to-Pipeline.md) go deeper. | Search a run log for the token's prefix; the hook's tests prove proposed runs get nothing. | Code that can get into a run can read what the run can read; this project's own page says so. |
| **The host** | Another process or user reads the environment or a file; the token in `user_data` is read from the metadata endpoint. | Root-only 0600 files that are deleted after use, fail-closed first boot, short-lived tokens, a revoke after first boot. | The stage 2 guide's tests; `stat` on any file holding a token ([exercise 3](Secrets-From-Day-One-Part-3-Exercises-3-to-5-and-the-Optional-Doppler-Path.md#exercise-3-environment-file-or-injected-who-can-read-each) shows reading an environment). | Copies of the bootstrap token persist in state, the provider API and cloud-init's retained copy until it expires (documented in the stage 2 guide). |
| **Doppler** | A leaked service token reads one config; a stolen account reads all of them; the vendor is breached or unavailable. | One config and one short-lived read-only token per asset; MFA and recovery codes on the account; an outage plan; rotation on a schedule. | Revoke a token and confirm refusal with `--no-fallback`; read the activity log. | You trust Doppler's design and operations. The free plan keeps three days of activity logs (est., per the pricing page), so the evidence of use is short. |

**Ranking.** By impact times how easy the first step is: (1) a reused or phished personal password, because it opens the password manager's neighbors; (2) a secret in history on a public repository, because automated scanners read new public commits (est.); (3) a long-lived token with broad scope, because one leak is a large one; (4) a host file left world-readable; (5) a Doppler outage or lost recovery path, because it stops work or the lab rather than leaking. The mitigations above are in that order for a reason.
