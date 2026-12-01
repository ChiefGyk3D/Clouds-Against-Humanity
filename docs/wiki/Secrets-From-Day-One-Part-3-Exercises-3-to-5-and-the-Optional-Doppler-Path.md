# Secrets from day one, part 3: exercises 3 to 5 and the optional Doppler path

<!-- BEGIN GENERATED PAGE CONTENTS: rewritten from the page's own headings by scripts/gen_wiki_nav.py; edit the headings, not this block -->
**On this page:**

- [Hands-on: exercises 3 to 5 and the optional path (from the Hands-on section of the original page)](#hands-on-exercises-3-to-5-and-the-optional-path-from-the-hands-on-section-of-the-original-page)
  - [Exercise 3: environment, file or injected? Who can read each](#exercise-3-environment-file-or-injected-who-can-read-each)
  - [Exercise 4: the leak drill (revoke, rotate, check, then clean)](#exercise-4-the-leak-drill-revoke-rotate-check-then-clean)
  - [Exercise 5: read an SSH auth log (the noise and the signal)](#exercise-5-read-an-ssh-auth-log-the-noise-and-the-signal)
  - [Clean up](#clean-up)
- [Optional: your own Doppler account (free plan)](#optional-your-own-doppler-account-free-plan)
  - [Cost and teardown (read first)](#cost-and-teardown-read-first)
  - [Steps](#steps)
<!-- END GENERATED PAGE CONTENTS -->

Part 3 of 4 of [Secrets from day one](Secrets-From-Day-One.md): Exercises 3 to 5 (who can read a secret, the leak drill, an SSH auth log), the clean-up and the optional Doppler account path.

Previous: [Free lab setup and exercises 1 and 2](Secrets-From-Day-One-Part-2-Free-Lab-Setup-and-Exercises-1-and-2.md) / Next: [Build, break, defend, the checkpoint and the claims](Secrets-From-Day-One-Part-4-Build-Break-Defend-the-Checkpoint-and-Claims.md)

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: the free local lab was run once on Linux; the PowerShell commands, macOS and the Doppler own-account path were not run.** On **2026-10-22** the author ran every Bash command in exercises 1 to 5 on a Debian-based Linux machine with git 2.47.3, Python 3.13.5, gitleaks 8.30.1 and the `git-filter-repo` script from that project's `main` branch, as an ordinary user, in a scratch folder, and pasted trimmed output from those runs. Four things were **not run** and are marked **est.** (estimate): every PowerShell command (no PowerShell was available), anything on macOS or Windows, the gitleaks download for platforms other than Linux x64, and the whole optional path with your own Doppler account. The Doppler commands in that path were checked only against the `--help` text of the Doppler CLI 3.77.0 and against Doppler's documentation; the output you will see there is not shown because it was never seen. Every vendor and standards claim was read on **2026-10-22** unless a row says otherwise, and sits in the [claims register](Secrets-From-Day-One-Part-4-Build-Break-Defend-the-Checkpoint-and-Claims.md#claims-register) at the end of part 4, with its URL. Parts of this page describe things that are **planned and not built** (the edge assets); those are labeled where they appear. Trust what your terminal prints over this page.

> **Prerequisites.** [Identity, secrets and zero trust basics](Identity-Secrets-and-Zero-Trust-Basics.md) and [Doppler and secrets](Doppler-and-Secrets.md) for the vocabulary, and [APIs and tokens from zero](APIs-and-Tokens-From-Zero.md) for what a token, a scope and a `401` are. [The terminal and your first script](Terminal-and-Your-First-Script.md) and [Git from zero](Git-From-Zero.md) for the shell and git commands. The free path needs `git` and Python 3.11 or newer (3.13 was used), on Linux, macOS (est.) or Windows with PowerShell 5.1 or later (est.). `gitleaks` and `git filter-repo` are optional; the page works without them. About four hours for the reading and the free exercises (est.); the optional Doppler path adds about an hour (est.).

> **Where this runs.** Everything in the free path happens in one scratch folder on your own computer. Nothing is sent anywhere and nothing is pushed. The only secrets are **dummy values built at the moment you run the exercise**, issued by a pretend service that is a short script; no secret-shaped text is stored in this repository. **Never push the scratch repository to GitHub or anywhere else**, even though the values are fake. The optional path uses **your own** Doppler account on its free plan and **your own** time; it starts with the [teardown](Secrets-From-Day-One-Part-3-Exercises-3-to-5-and-the-Optional-Doppler-Path.md#cost-and-teardown-read-first).

## Hands-on: exercises 3 to 5 and the optional path (from the Hands-on section of the original page)

### Exercise 3: environment, file or injected? Who can read each

**Predict.** If you `export` a value in your shell and then start two other programs, do they see it? If you start a long-running program, can you read its environment from outside it, as the same user?

**Do (Bash).**

```bash
export DEMO_VALUE="$(python3 -c 'import secrets; print(secrets.token_hex(8))')"     # a dummy; not printed
bash -c 'echo "child shell sees ${#DEMO_VALUE} characters"'
python3 -I -c 'import os; print("python child sees", len(os.environ.get("DEMO_VALUE", "")), "characters")'
sleep 30 & pid=$!; sleep 1                                  # a long-running program that inherited it
tr '\0' '\n' < /proc/$pid/environ | grep -c '^DEMO_VALUE='   # Linux: the same user can read another process's environment
ps -o args= -p $pid                                          # the command line shows the arguments only
ps eww -o args= -p $pid | grep -c DEMO_VALUE                 # but 'ps e' appends the environment (value hidden here)
ls -l /proc/$pid/environ
kill $pid; unset DEMO_VALUE
```

**Do (PowerShell, est.).** There is no `/proc` on Windows, so only the inheritance half applies.

```powershell
$env:DEMO_VALUE = python -c "import secrets; print(secrets.token_hex(8))"
powershell -NoProfile -Command "'child sees ' + $env:DEMO_VALUE.Length + ' characters'"
python -I -c "import os; print('python child sees', len(os.environ.get('DEMO_VALUE', '')), 'characters')"
Remove-Item Env:DEMO_VALUE
```

**Check.** Both children print `16 characters`. On Linux the `/proc` read printed `1`: the value was readable from outside the process, by the same user, and the `ps eww` line matched too. `ls -l` shows `-r--------` owned by you, which is why other **non-root** users cannot read it; root can (general knowledge; I did not test as root). The `ps` arguments line shows only `sleep 30`: the value is not in the arguments, but is in the environment. (The one-second `sleep` matters: read too early and the new process has no environment to read yet; I saw a `0` once for that reason.) The lesson is not that environment variables are bad; it is that **an environment variable is readable by anything running as you, and inherited by everything you start.** Put short-lived values there, for a short-lived process.

**Undo.** The `kill` and `unset` already did it.

### Exercise 4: the leak drill (revoke, rotate, check, then clean)

The drill, in the order the page argued for. You will use the repository from [exercise 1](Secrets-From-Day-One-Part-2-Free-Lab-Setup-and-Exercises-1-and-2.md#exercise-1-plant-a-dummy-secret-and-catch-it), where the token `deploy` was leaked into the history.

**Predict.** (a) If you revoke the token **first**, will the old copy in git still scan as a leak? (b) After you rewrite history, will a clone you made before the rewrite still hold the token? (c) In which step do you learn whether anyone used the token?

**Do (Bash).** Step 1, a copy of the repository as "someone else's clone", and the attacker's view:

```bash
cd "$LAB" && git clone -q repo oldclone                                  # a clone made BEFORE any cleanup
cd repo && git show HEAD~1:deploy.sh | cut -d'"' -f2 > ../stolen.token   # a stranger reads the old commit
python3 -I ../fake_issuer.py check ../stolen.token 203.0.113.50; echo "exit: $?"
python3 -I ../fake_issuer.py check ../tokens/deploy.token ci-runner; echo "exit: $?"
```

Step 2, **revoke first**, then prove the old value is dead:

```bash
python3 -I ../fake_issuer.py revoke deploy
python3 -I ../fake_issuer.py check ../stolen.token proof-of-death; echo "exit: $?"
```

Step 3, **rotate**: issue a replacement and test it:

```bash
python3 -I ../fake_issuer.py issue deploy-2
python3 -I ../fake_issuer.py check ../tokens/deploy-2.token ci-runner; echo "exit: $?"
```

Step 4, **check the logs** for the window between the leak and the revoke:

```bash
python3 -I ../fake_issuer.py log
```

Step 5, **clean history, last**. The preferred tool is `git filter-repo` (an add-on to git; install it from your package manager or from the [project's page](https://github.com/newren/git-filter-repo), and read what it does first). If you do not have it, the fallback below uses only git. **Do this only in the scratch repository.**

```bash
# with git filter-repo (preferred): remove the file from every commit on every branch
git filter-repo --invert-paths --path deploy.sh --force
```

```bash
# fallback with plain git (slower, with its own warnings): rewrite, then drop the backup refs and the reflog
git filter-branch --force --index-filter 'git rm --cached --ignore-unmatch deploy.sh' --prune-empty -- --all
rm -rf .git/refs/original && git reflog expire --expire=now --all && git gc -q --prune=now
```

Step 6, **rescan**, and look at the old clone:

```bash
git log --oneline
python3 -I ../scan_secrets.py history . ; echo "history exit: $?"
cd "$LAB" && python3 -I scan_secrets.py history oldclone ; echo "oldclone exit: $?"
```

**Do (PowerShell, est.).** The same steps; the only changes are the shell syntax around them.

```powershell
Set-Location $LAB; git clone -q repo oldclone; Set-Location repo
(git show HEAD~1:deploy.sh) -split '"' | Select-Object -Index 1 | Set-Content -Encoding ascii ..\stolen.token
python ..\fake_issuer.py check ..\stolen.token 203.0.113.50
python ..\fake_issuer.py check ..\tokens\deploy.token ci-runner
python ..\fake_issuer.py revoke deploy
python ..\fake_issuer.py check ..\stolen.token proof-of-death
python ..\fake_issuer.py issue deploy-2
python ..\fake_issuer.py check ..\tokens\deploy-2.token ci-runner
python ..\fake_issuer.py log
git filter-repo --invert-paths --path deploy.sh --force
# no git filter-repo? the plain-git fallback in PowerShell:
#   git filter-branch --force --index-filter 'git rm --cached --ignore-unmatch deploy.sh' --prune-empty -- --all
#   Remove-Item -Recurse -Force .git\refs\original; git reflog expire --expire=now --all; git gc -q --prune=now
git log --oneline
python ..\scan_secrets.py history .
Set-Location $LAB; python scan_secrets.py history oldclone
```

**Check.** From the 2026-10-22 run (times and hashes differ):

```text
ACCEPTED                                  # the stranger's copy worked: the value was live while it sat in history
ACCEPTED                                  # your own CI
revoked deploy
REJECTED (401)                            # proof the old value is dead
issued deploy-2 (the value is in tokens/deploy-2.token, not on screen)
ACCEPTED                                  # the replacement works

17:44:47 who=203.0.113.50 token=deploy result=ACCEPTED
17:44:47 who=ci-runner token=deploy result=ACCEPTED
17:44:48 who=proof-of-death token=deploy result=REJECTED
17:44:48 who=ci-runner token=deploy-2 result=ACCEPTED
```

The log is step 3 of the drill working: one line used the token from an address that is **not** yours (203.0.113.50, a documentation address standing for a stranger). In a real incident that line is the news, and it starts the part of the work this page cannot script. Then the rewrite: after `filter-repo` the log shows one commit (`start`), the history scan prints `0 finding(s)` with exit 0, and `gitleaks git` (if you installed it) reports no leaks. **The old clone still scans as a leak** (`2 finding(s)`, exit 1): the rewrite did not touch it, which is the whole reason revoke is first. With the plain-git fallback, skipping the `rm -rf .git/refs/original` and the `reflog expire` step left the history scan reporting 2 findings (the backup refs keep the old commits), and after them it reported none.

The answers to the predictions: (a) yes, the scan still finds the shape; a scanner knows nothing about whether a value is live, which is why you test the issuer; (b) yes; (c) step 4, in the issuer's own log, not in git.

If you were doing this on a real hosted repository, the force-push, the cached views, the pull requests and the fork owners are what [GitHub's guide](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) is about. None of that was run here.

**Undo.** Nothing outside `$LAB`. The cleanup is at the end.

### Exercise 5: read an SSH auth log (the noise and the signal)

You will build a synthetic day of SSH sign-in lines (every address is a documentation address, the host name is made up) and find the lines worth a human's time.

**Step A.** Save as `gen_authlog.py` in `$LAB`:

```python
#!/usr/bin/env python3
"""gen_authlog.py - write ./auth.log: one invented day of SSH sign-in lines. Every address is a documentation address
(RFC 5737), the host name is made up, and the random seed is fixed so your numbers match the page."""
import random

rnd = random.Random(2026)
USERS = ["root", "admin", "ubuntu", "test", "oracle", "postgres", "git", "pi", "user", "ftpuser", "guest", "deploy"]
BOTS = ["192.0.2.%d" % n for n in (14, 23, 77, 130, 201)] + ["198.51.100.%d" % n for n in (9, 66, 142)] + \
       ["203.0.113.%d" % n for n in (5, 66, 99, 180)]
OPERATOR = "198.51.100.7"          # the learner's own address, for this exercise
events = []                        # (seconds since midnight, text)

def line(sec, text):
    events.append((sec, "Oct 22 %02d:%02d:%02d demo-host sshd[%d]: %s" % (sec // 3600, sec % 3600 // 60, sec % 60,
                                                                           rnd.randint(1000, 60000), text)))

for ip in BOTS:                                   # constant background noise, all day
    for _ in range(rnd.randint(25, 70)):
        sec, user, port = rnd.randint(0, 86399), rnd.choice(USERS), rnd.randint(30000, 65000)
        if user == "root":
            line(sec, "Failed password for root from %s port %d ssh2" % (ip, port))
        else:
            line(sec, "Invalid user %s from %s port %d" % (user, ip, port))
            line(sec + 1, "Failed password for invalid user %s from %s port %d ssh2" % (user, ip, port))
        line(sec + 2, "Connection closed by authenticating user %s %s port %d [preauth]" % (user, ip, port))

for sec in (8 * 3600 + 120, 12 * 3600 + 905, 17 * 3600 + 2011):   # the operator, with a key
    line(sec, "Accepted publickey for opuser from %s port %d ssh2: ED25519 SHA256:EXAMPLEFINGERPRINT" % (OPERATOR, rnd.randint(30000, 65000)))

line(4 * 3600 + 1800, "Accepted password for root from 203.0.113.66 port 40022 ssh2")   # the line that matters

with open("auth.log", "w") as f:
    for _, text in sorted(events, key=lambda e: e[0]):
        f.write(text + "\n")
print("wrote auth.log with %d lines" % len(events))
```

**Step B.** Save as `read_auth.py` in `$LAB`:

```python
#!/usr/bin/env python3
"""read_auth.py FILE - split an SSH auth log into background noise and the lines worth a human's time."""
import collections, re, sys

fails, users, hours, seen_fail = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
accepted = []
for text in open(sys.argv[1]):
    ip = re.search(r" from (\d+\.\d+\.\d+\.\d+) ", text)
    if "Failed password" in text and ip:
        fails[ip.group(1)] += 1
        seen_fail[ip.group(1)] += 1
        hours[text[7:9]] += 1
        who = re.search(r"for (?:invalid user )?(\S+) from", text)
        users[who.group(1)] += 1
    elif "Accepted" in text and ip:
        accepted.append((text.split()[2], text.split("Accepted ")[1].split(" for ")[0], re.search(r"for (\S+) from", text).group(1),
                         ip.group(1), seen_fail[ip.group(1)]))

print("failed passwords: %d from %d addresses" % (sum(fails.values()), len(fails)))
print("most tried names:", ", ".join("%s (%d)" % kv for kv in users.most_common(5)))
print("busiest hours   :", ", ".join("%s:00 (%d)" % kv for kv in hours.most_common(3)))
print("accepted sign-ins, and how many failures that address had made before it:")
for when, how, user, ip, before in accepted:
    flag = "  <-- look at this one" if before or how != "publickey" else ""
    print("  %s  %-9s %-7s from %-14s prior failures: %d%s" % (when, how, user, ip, before, flag))
```

**Predict.** Of a day's lines, will most be failures or successes? Which one line would you want to be woken for?

**Do (Bash).**

```bash
cd "$LAB" && mkdir authlab && cd authlab
python3 -I ../gen_authlog.py
wc -l auth.log
grep -c 'Failed password' auth.log
grep 'Failed password' auth.log | sed -E 's/.* from ([0-9.]+) port.*/\1/' | sort | uniq -c | sort -rn | head -4   # loudest sources
grep -o 'Invalid user [^ ]*' auth.log | sort | uniq -c | sort -rn | head -4                                       # names tried
grep 'Accepted' auth.log                                                                                           # the rare lines
python3 -I ../read_auth.py auth.log
```

**Do (PowerShell, est.).**

```powershell
Set-Location $LAB; New-Item -ItemType Directory authlab | Out-Null; Set-Location authlab
python ..\gen_authlog.py
(Get-Content auth.log).Count
(Select-String 'Failed password' auth.log).Count
Select-String 'Failed password' auth.log | % { ($_.Line -split ' from ')[1].Split(' ')[0] } | Group-Object | Sort-Object Count -Descending | Select-Object -First 4 Count, Name
Select-String 'Accepted' auth.log | % Line
python ..\read_auth.py auth.log
```

**Check.** From the 2026-10-22 run (the seed is fixed, so yours should match; a different Python version could change it):

```text
wrote auth.log with 1650 lines
564                                            # failed passwords
     65 203.0.113.66 ... 63 198.51.100.9 ...   # the loudest sources, 56 to 65 attempts each
     54 Invalid user postgres ...              # names tried, about 50 each
Oct 22 04:30:00 ... Accepted password for root from 203.0.113.66 port 40022 ssh2
Oct 22 08:02:00 ... Accepted publickey for opuser from 198.51.100.7 ...   (and two more like it)
failed passwords: 564 from 12 addresses
accepted sign-ins, and how many failures that address had made before it:
  04:30:00  password  root    from 203.0.113.66   prior failures: 11  <-- look at this one
  08:02:00  publickey opuser  from 198.51.100.7   prior failures: 0
```

So: 1,650 lines, 564 failures from twelve addresses, about fifty tries each at the same dozen names. All of it is noise; nobody was being targeted. Four lines are not noise: three key sign-ins from the operator's own address, and one `Accepted password for root` at 04:30 from an address that had already failed eleven times. That line means a server **accepted a password for root**, which a server on this project's design would not, and it is the one to be woken for. In a real log you would not have the answer printed next to it; you would have a rule (alert on `Accepted` after prior failures from the same address, or on any `Accepted password`) and a person to read the alert, which is what [Logs, SIEM and detection basics](Logs-SIEM-and-Detection-Basics.md) and the [SIEM alert lesson](Deception-and-Honeypots-Alerts-in-the-SIEM.md) build. The answers to the predictions: most lines are failures; the one line is the accepted root password.

**Undo.** The cleanup below.

### Clean up

```bash
cd ~ && rm -rf -- "$LAB"
```

`$LAB` is the scratch folder from the setup. If you opened a new terminal, `$LAB` is empty: do not run the line; delete the folder by hand. In PowerShell: `Set-Location ~; Remove-Item -Recurse -Force $LAB` (est.). The folder holds only dummy values.

## Optional: your own Doppler account (free plan)

This path teaches the real thing the exercises imitated: a project, a config, a secret, a read-only token that expires, a program that reads the secret without a file, and the revoke that you prove. It uses **your own** Doppler account. It is optional; every idea above is in the free local exercises.

> **Status of this path: written from Doppler's documentation and the CLI's `--help` text, never run.** The output is not shown because it was never seen. Run it expecting to fix something. Do it in an account you made for learning, not one that holds real secrets.

### Cost and teardown (read first)

- **Cost.** Doppler's pricing page (read 2026-10-22) lists the Developer plan as "Free for 3 users" and shows "Start for Free"; its Team plan is listed at $21 a month per user with a 14-day trial. The exercise needs no more than the free plan, so **the cost is $0 as long as you do not start a trial or change plans**. Pricing and limits are Doppler's to change; read the page on the day. [`docs/cost.md`](https://github.com/ChiefGyk3D/Clouds-Against-Humanity/blob/main/docs/cost.md) does not price this and the project's cost gate does not see it, because it creates nothing at a cloud provider.
- **What it leaves behind.** A project, a config and a token in your Doppler workspace, and a local login on your machine. The teardown removes all of them.
- **Teardown (do this at the end; it is also listed here first so you know the way out).**

```bash
# 1. find the token's slug, then revoke it (this is irreversible and immediate, per Doppler's docs)
doppler configs tokens --project example-secrets-lab --config dev
doppler configs tokens revoke --slug TOKEN_SLUG --project example-secrets-lab --config dev
# 2. delete the project and everything in it
doppler projects delete example-secrets-lab --yes
# 3. remove the local token file and sign the CLI out
rm -f reader.token && doppler logout
```

### Steps

```bash
doppler login                                                    # opens your browser; signs the CLI in to your own account
doppler projects create example-secrets-lab                         # three default environments: dev, stg and prd (est.: slugs)
doppler secrets set DEMO_GREETING --project example-secrets-lab --config dev    # prompts for a value; type any harmless text
```

```bash
# a read-only token that deletes itself after one hour (read-only is the default; --max-age sets the expiry)
( umask 077; doppler configs tokens create lab-reader --project example-secrets-lab --config dev --max-age 1h --plain > reader.token )
ls -l reader.token                                               # mode -rw-------
# a program reads the secret from its environment, with no file and no value in the command line
DOPPLER_TOKEN="$(cat reader.token)" doppler run --no-fallback -- python3 -I -c 'import os; print("the secret has", len(os.environ["DEMO_GREETING"]), "characters")'
```

```bash
# revoke, then prove it is dead (--no-fallback so a cached copy cannot answer for the token)
doppler configs tokens --project example-secrets-lab --config dev
doppler configs tokens revoke --slug TOKEN_SLUG --project example-secrets-lab --config dev
DOPPLER_TOKEN="$(cat reader.token)" doppler run --no-fallback -- true; echo "exit: $?"
```

**Predict.** What will the last command do after the revoke: run `true`, or refuse? What would it have done **without** `--no-fallback` if you had run the secrets fetch earlier without that flag?

**Check (est.).** The first `doppler run` prints a character count and nothing else; the secret's value was never in your command line, a file or the output. After the revoke, the last command should fail with a non-zero exit and an error about an invalid token (est.; I did not see the wording). Without `--no-fallback`, Doppler's documentation says the CLI can keep serving the last fetched secrets from its encrypted fallback file even after a revoke, which is why the flag is in the test. Also look in the dashboard's activity log for the events (the free plan keeps three days, per the pricing page).

**PowerShell (est.).** Same commands; use `$env:DOPPLER_TOKEN = (Get-Content reader.token).Trim()` before `doppler run --no-fallback -- python -I -c "..."`, and `Remove-Item Env:DOPPLER_TOKEN` after. Create `reader.token` by redirecting the `--plain` output of the `tokens create` command to the file and then restricting it with `icacls` as in [exercise 2](Secrets-From-Day-One-Part-2-Free-Lab-Setup-and-Exercises-1-and-2.md#exercise-2-env-envexample-and-gitignore-that-work-together).

> **Screenshot to take yourself:** the Access tab of your demo config.
> Capture: the service-token list showing the name `lab-reader`, read-only access and the expiry.
> Look for: that the token is read-only and has an expiry, before you revoke it.
> Redact: the token value (it is shown once, at creation, so never capture that dialog), your email and workspace name.
