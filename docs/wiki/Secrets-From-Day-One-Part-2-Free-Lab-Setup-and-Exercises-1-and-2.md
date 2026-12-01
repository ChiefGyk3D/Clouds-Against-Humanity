# Secrets from day one, part 2: free lab setup and exercises 1 and 2

<!-- BEGIN GENERATED PAGE CONTENTS: rewritten from the page's own headings by scripts/gen_wiki_nav.py; edit the headings, not this block -->
**On this page:**

- [Hands-on: free and local](#hands-on-free-and-local)
  - [Setup](#setup)
  - [Exercise 1: plant a dummy secret and catch it](#exercise-1-plant-a-dummy-secret-and-catch-it)
  - [Exercise 2: .env, .env.example and .gitignore that work together](#exercise-2-env-envexample-and-gitignore-that-work-together)
<!-- END GENERATED PAGE CONTENTS -->

Part 2 of 4 of [Secrets from day one](Secrets-From-Day-One.md): The free local lab: setup, Exercise 1 (plant a dummy secret and catch it) and Exercise 2 (.env, .env.example and .gitignore).

Previous: [The rules, the tools and the threat model](Secrets-From-Day-One-Part-1-The-Rules-the-Tools-and-the-Threat-Model.md) / Next: [Exercises 3 to 5 and the optional Doppler path](Secrets-From-Day-One-Part-3-Exercises-3-to-5-and-the-Optional-Doppler-Path.md)

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: the free local lab was run once on Linux; the PowerShell commands, macOS and the Doppler own-account path were not run.** On **2026-10-22** the author ran every Bash command in exercises 1 to 5 on a Debian-based Linux machine with git 2.47.3, Python 3.13.5, gitleaks 8.30.1 and the `git-filter-repo` script from that project's `main` branch, as an ordinary user, in a scratch folder, and pasted trimmed output from those runs. Four things were **not run** and are marked **est.** (estimate): every PowerShell command (no PowerShell was available), anything on macOS or Windows, the gitleaks download for platforms other than Linux x64, and the whole optional path with your own Doppler account. The Doppler commands in that path were checked only against the `--help` text of the Doppler CLI 3.77.0 and against Doppler's documentation; the output you will see there is not shown because it was never seen. Every vendor and standards claim was read on **2026-10-22** unless a row says otherwise, and sits in the [claims register](Secrets-From-Day-One-Part-4-Build-Break-Defend-the-Checkpoint-and-Claims.md#claims-register) at the end of part 4, with its URL. Parts of this page describe things that are **planned and not built** (the edge assets); those are labeled where they appear. Trust what your terminal prints over this page.

> **Prerequisites.** [Identity, secrets and zero trust basics](Identity-Secrets-and-Zero-Trust-Basics.md) and [Doppler and secrets](Doppler-and-Secrets.md) for the vocabulary, and [APIs and tokens from zero](APIs-and-Tokens-From-Zero.md) for what a token, a scope and a `401` are. [The terminal and your first script](Terminal-and-Your-First-Script.md) and [Git from zero](Git-From-Zero.md) for the shell and git commands. The free path needs `git` and Python 3.11 or newer (3.13 was used), on Linux, macOS (est.) or Windows with PowerShell 5.1 or later (est.). `gitleaks` and `git filter-repo` are optional; the page works without them. About four hours for the reading and the free exercises (est.); the optional Doppler path adds about an hour (est.).

> **Where this runs.** Everything in the free path happens in one scratch folder on your own computer. Nothing is sent anywhere and nothing is pushed. The only secrets are **dummy values built at the moment you run the exercise**, issued by a pretend service that is a short script; no secret-shaped text is stored in this repository. **Never push the scratch repository to GitHub or anywhere else**, even though the values are fake. The optional path uses **your own** Doppler account on its free plan and **your own** time; it starts with the [teardown](Secrets-From-Day-One-Part-3-Exercises-3-to-5-and-the-Optional-Doppler-Path.md#cost-and-teardown-read-first).

## Hands-on: free and local

Everything in this section runs on your own computer and costs nothing; the lessons are free and will stay free. Each exercise has four steps: **predict** (write down what you expect first), **do**, **check**, **undo**. Exercises 1 and [4](Secrets-From-Day-One-Part-3-Exercises-3-to-5-and-the-Optional-Doppler-Path.md#exercise-4-the-leak-drill-revoke-rotate-check-then-clean) share one scratch repository, so do 1 first.

**Which track.** Bash and PowerShell are given for each step. All PowerShell here is **est.** (not run). Where the page says `python3`, Windows usually has `python` or the `py` launcher (est.). The Python files are identical on every system: in PowerShell, save the text from the Bash block into a file of the same name with any editor.

### Setup

```bash
LAB=$(mktemp -d)        # a scratch folder; everything below happens in it, and nothing is ever pushed
cd "$LAB" && echo "$LAB"
python3 -I -c 'import sys; print(sys.version.split()[0])'
git --version
```

```powershell
$LAB = New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ("secrets-lab-" + [guid]::NewGuid().ToString("N").Substring(0,8)))
Set-Location $LAB; $LAB.FullName
python -I -c "import sys; print(sys.version.split()[0])"
git --version
```

If you open a new terminal later, `$LAB` is empty: do not run a `rm -r` with it; `cd` into the folder by hand.

### Exercise 1: plant a dummy secret and catch it

You will plant a dummy secret in a scratch repository, remove it again, and see that a scan of the **files** says clean while a scan of the **history** does not.

**Step A: the pretend issuer.** It makes tokens shaped like a GitHub personal access token (so real scanners recognize the shape) but issued by nothing. It writes each token to a 0600 file, never to the screen. Save as `fake_issuer.py` in `$LAB`:

```python
#!/usr/bin/env python3
"""fake_issuer.py - a pretend token issuer, standing in for a real service. Local files only, no network.

  python3 fake_issuer.py issue NAME        make a token, save it to tokens/NAME.token next to this script (mode 0600)
  python3 fake_issuer.py check FILE [WHO]  is the token in FILE accepted right now? exit 0 yes, 1 no (logs WHO tried it)
  python3 fake_issuer.py revoke NAME       stop accepting NAME's token, now
  python3 fake_issuer.py log               print the access log (one line per check)
"""
import hashlib, json, os, secrets, string, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))  # state lives next to this script, wherever you run it from
DB, LOG, TOKENS = (os.path.join(HERE, n) for n in ("issuer.json", "issuer.log", "tokens"))


def load():
    return json.load(open(DB)) if os.path.exists(DB) else {}


def save(db):
    json.dump(db, open(DB, "w"), indent=2)


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    cmd, db = argv[1], load()
    if cmd == "issue" and len(argv) == 3:
        name = argv[2]
        token = "ghp_" + "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(36))
        os.makedirs(TOKENS, exist_ok=True)
        fd = os.open(os.path.join(TOKENS, name + ".token"), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(token + "\n")
        db[name] = {"sha256": digest(token), "active": True}
        save(db)
        print("issued %s (the value is in tokens/%s.token, not on screen)" % (name, name))
    elif cmd == "check" and len(argv) in (3, 4):
        token = open(argv[2]).read().strip()
        match = [n for n, e in db.items() if e["sha256"] == digest(token)]
        ok = bool(match) and db[match[0]]["active"]
        who = argv[3] if len(argv) == 4 else "unknown"
        with open(LOG, "a") as log:
            log.write("%s who=%s token=%s result=%s\n" % (time.strftime("%H:%M:%S"), who,
                                                         match[0] if match else "unknown", "ACCEPTED" if ok else "REJECTED"))
        print("ACCEPTED" if ok else "REJECTED (401)")
        sys.exit(0 if ok else 1)
    elif cmd == "revoke" and len(argv) == 3 and argv[2] in db:
        db[argv[2]]["active"] = False
        save(db)
        print("revoked %s" % argv[2])
    elif cmd == "log":
        print(open(LOG).read() if os.path.exists(LOG) else "(no checks yet)", end="")
    else:
        sys.exit(__doc__)


main(sys.argv)
```

**Step B: the teaching scanner.** Save as `scan_secrets.py` in `$LAB`. It is a small stand-in for gitleaks: three rules, an entropy floor, a placeholder filter, a tree mode and a history mode. It never prints a whole value.

```python
#!/usr/bin/env python3
"""scan_secrets.py - a small teaching secret finder. It is NOT a replacement for gitleaks.

  python3 scan_secrets.py tree PATH       scan the files under PATH (skips .git)
  python3 scan_secrets.py history REPO    scan every line ever ADDED on any branch of REPO
  python3 scan_secrets.py --self-test     build fixtures at run time and check the rules

Exit code: 0 nothing found, 1 something found. A finding never prints the whole value.
"""
import math, os, random, re, string, subprocess, sys

PLACEHOLDER = re.compile(r"(?i)example|changeme|change-me|dummy|your[-_]|placeholder|xxxx|<[^>]*>|\$\{")
RULES = [  # (name, pattern, minimum entropy of the matched value)
    ("github-token-shape", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36}\b"), 0.0),
    ("private-key-header", re.compile("-----BEGIN [A-Z ]*PRIV" + "ATE KEY-----"), 0.0),
    ("assigned-secret", re.compile(
        r"""(?i)[\w.-]*(?:secret|token|passw(?:or)?d|api[_-]?key)[\w.-]*\s*[:=]\s*['"]?([A-Za-z0-9_\-+/=]{16,})"""), 3.0),
]


def entropy(text):
    """Shannon entropy in bits per character: random text is high, English and repeats are low."""
    return -sum(text.count(c) / len(text) * math.log2(text.count(c) / len(text)) for c in set(text))


def check_line(line):
    """Return a list of (rule, redacted value) for one line of text."""
    found = []
    for name, rx, floor in RULES:
        for m in rx.finditer(line):
            value = m.group(1) if rx.groups else m.group(0)
            if PLACEHOLDER.search(value) or entropy(value) < floor:
                continue
            found.append((name, value[:4] + "..." + "(%d chars)" % len(value)))
    return found


def scan_tree(path):
    hits = []
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if d != ".git"]
        for f in files:
            full = os.path.join(root, f)
            try:
                lines = open(full, encoding="utf-8", errors="strict").read().splitlines()
            except (UnicodeDecodeError, OSError):
                continue  # binary or unreadable: a real scanner decodes more than this one does
            for n, line in enumerate(lines, 1):
                for rule, red in check_line(line):
                    hits.append((rule, "%s:%d" % (os.path.relpath(full, path), n), red))
    return hits


def scan_history(repo):
    out = subprocess.run(["git", "-C", repo, "log", "--all", "-p", "-U0", "--no-color", "--format=@@commit %H"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace", check=True).stdout
    hits, commit, path = [], "", ""
    for line in out.splitlines():
        if line.startswith("@@commit "):
            commit = line[9:17]
        elif line.startswith("+++ b/"):
            path = line[6:]
        elif line.startswith("+") and not line.startswith("+++"):
            for rule, red in check_line(line[1:]):
                hits.append((rule, "%s %s" % (commit, path), red))
    return hits


def self_test():
    rnd = random.SystemRandom()
    alnum = string.ascii_letters + string.digits
    token = "ghp_" + "".join(rnd.choice(alnum) for _ in range(36))
    password = "".join(rnd.choice(alnum + "-_") for _ in range(24))
    must_find = ["DEPLOY_TOKEN=" + token, 'x = "%s"' % token, 'db_password: "%s"' % password]
    must_skip = ["API_KEY=replace-with-your-api-key-value", "TOKEN=", "password = 'changeme-changeme-1234'",
                 "api_key = " + "a" * 24, "see the token documentation"]
    for text in must_find:
        assert check_line(text), "missed: " + text[:12] + "..."
    for text in must_skip:
        assert not check_line(text), "false positive on: " + text
    print("self-test passed: %d must-find lines found, %d must-skip lines skipped" % (len(must_find), len(must_skip)))


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test(); sys.exit(0)
    if len(sys.argv) != 3 or sys.argv[1] not in ("tree", "history"):
        sys.exit(__doc__)
    results = scan_tree(sys.argv[2]) if sys.argv[1] == "tree" else scan_history(sys.argv[2])
    for rule, where, red in results:
        print("FOUND %-24s %-28s %s" % (rule, where, red))
    print("%d finding(s)" % len(results))
    sys.exit(1 if results else 0)
```

**Predict.** Write down, before you run anything: (a) after you commit a file with a token and then delete it in the next commit, will `scan_secrets.py tree` find it? (b) will `scan_secrets.py history`? (c) which one would a CI job that checks only the newest files miss?

**Do (Bash).**

```bash
cd "$LAB"
python3 -I scan_secrets.py --self-test                 # the tiny test: three must-finds, five must-skips
python3 -I fake_issuer.py issue deploy                 # a dummy token, in tokens/deploy.token, mode 0600
mkdir repo && cd repo && git init -q -b main
git config user.email learner@example.invalid && git config user.name learner
echo "hello" > README.md && git add README.md && git commit -qm "start"
printf 'DEPLOY_API_KEY="%s"\n' "$(cat ../tokens/deploy.token)" > deploy.sh      # the mistake
git add deploy.sh && git commit -qm "add deploy script"
git rm -q deploy.sh && git commit -qm "remove the deploy script"                 # the "fix"
git log --oneline
python3 -I ../scan_secrets.py tree . ; echo "tree exit: $?"
python3 -I ../scan_secrets.py history . ; echo "history exit: $?"
```

**Do (PowerShell, est.).**

```powershell
Set-Location $LAB
python scan_secrets.py --self-test
python fake_issuer.py issue deploy
git init -q -b main repo; Set-Location repo
git config user.email learner@example.invalid; git config user.name learner
Set-Content -Encoding ascii README.md "hello"; git add README.md; git commit -qm "start"
$tok = (Get-Content ..\tokens\deploy.token).Trim()
Set-Content -Encoding ascii deploy.sh ('DEPLOY_API_KEY="' + $tok + '"'); Remove-Variable tok
git add deploy.sh; git commit -qm "add deploy script"
git rm -q deploy.sh; git commit -qm "remove the deploy script"
git log --oneline
python ..\scan_secrets.py tree .; "tree exit: $LASTEXITCODE"
python ..\scan_secrets.py history .; "history exit: $LASTEXITCODE"
```

**Check.** The self-test prints `self-test passed: 3 must-find lines found, 5 must-skip lines skipped`. The log lists three commits. The tree scan finds nothing and exits 0: the file is gone. The history scan finds the token in the middle commit and exits 1. From the 2026-10-22 run (your hashes will differ; the value is redacted):

```text
FOUND github-token-shape       4883c23b deploy.sh           ghp_...(40 chars)
FOUND assigned-secret          4883c23b deploy.sh           ghp_...(40 chars)
2 finding(s)
history exit: 1
```

Two rules matched the same line, which is normal. The answers to the predictions: (a) no, (b) yes, (c) a scan of files only. This is the whole reason secret scanners read history.

**Optional: the same check with gitleaks.** Download policy: only if you choose to, from the **official release** on the project's GitHub releases page, into a scratch folder, with the checksum checked before you run anything. Check the [releases page](https://github.com/gitleaks/gitleaks/releases) for the current version; 8.30.1 (published 2026-03-21) is what was run here.

```bash
cd "$LAB" && mkdir gitleaks-dl && cd gitleaks-dl
V=8.30.1; B=https://github.com/gitleaks/gitleaks/releases/download/v$V
curl -fsSL -O "$B/gitleaks_${V}_linux_x64.tar.gz" -O "$B/gitleaks_${V}_checksums.txt"
grep 'linux_x64.tar.gz' "gitleaks_${V}_checksums.txt" | sha256sum -c -     # must print: OK
mkdir bin && tar -xzf "gitleaks_${V}_linux_x64.tar.gz" -C bin gitleaks
export PATH="$PWD/bin:$PATH" && gitleaks version
cd "$LAB/repo" && gitleaks git -v --redact --no-banner . ; echo "gitleaks exit: $?"
```

On macOS, use the `darwin_arm64` or `darwin_x64` file name and `shasum -a 256 -c -` (est.). On Windows, download `windows_x64.zip`, compute `Get-FileHash -Algorithm SHA256` and compare it by eye to the line in the checksums file (est.). Be honest about what the checksum proves: the checksums file comes from the same release page as the program, so a match shows the download is intact, **not** that the release itself is trustworthy. I did not check whether the project signs its releases or publishes attestations; if that matters to you, look, or install through a package manager you already trust.

With gitleaks 8.30.1 the scan printed one finding, trimmed here (the commit, author and date lines are left out, and `--redact` hides the value):

```text
Finding:     DEPLOY_API_KEY="REDACTED
Secret:      REDACTED
RuleID:      github-pat
Entropy:     4.921928
File:        deploy.sh
Line:        1
Fingerprint: <commit>:deploy.sh:github-pat:1
INF 2 commits scanned.
WRN leaks found: 1
```

and exited 1. `Entropy` is the randomness score described in the limits section. Run `gitleaks dir . --redact --no-banner` too and see it report `no leaks found` for the current files, as the teaching scanner did.

**Undo.** Keep the folder: [exercise 4](Secrets-From-Day-One-Part-3-Exercises-3-to-5-and-the-Optional-Doppler-Path.md#exercise-4-the-leak-drill-revoke-rotate-check-then-clean) continues in `$LAB/repo`. The cleanup for everything is at the end of the exercises, in [Clean up](Secrets-From-Day-One-Part-3-Exercises-3-to-5-and-the-Optional-Doppler-Path.md#clean-up) in part 3.

### Exercise 2: .env, .env.example and .gitignore that work together

**Predict.** If `.gitignore` lists `.env`, can a `.env` file ever end up in a commit? And will `.env.example` be ignored by a rule that says `.env.*`?

**Do (Bash).**

```bash
cd "$LAB" && mkdir env-lab && cd env-lab && git init -q -b main
git config user.email learner@example.invalid && git config user.name learner
cat > .gitignore <<'EOF'
# local secrets files stay on this machine
.env
.env.*
!.env.example
EOF
cat > .env.example <<'EOF'
# Copy this file to .env and fill in your own values. Never put a real value in THIS file.
# Names of things (safe to share):
DOPPLER_PROJECT=example-project
DOPPLER_CONFIG=dev
API_BASE_URL=https://api.example.com
# Values you must supply yourself (dummy here):
API_TOKEN=replace-with-your-token
EOF
cp .env.example .env
sed -i.bak "s|^API_TOKEN=.*|API_TOKEN=$(python3 -c 'import secrets; print(secrets.token_urlsafe(24))')|" .env && rm .env.bak
chmod 600 .env
stat -c '%a %U %n' .env .env.example          # GNU stat; on macOS: stat -f '%Lp %Su %N' .env .env.example
git check-ignore .env .env.local .env.example # prints only the paths git WILL ignore
git add -A && git status --short
git commit -qm "add the example, not the real file"
git ls-files
```

```bash
# the names in .env.example and .env must match (no output from diff means they do)
diff <(sed -n 's/^\([A-Z_][A-Z0-9_]*\)=.*/\1/p' .env.example | sort -u) <(sed -n 's/^\([A-Z_][A-Z0-9_]*\)=.*/\1/p' .env | sort -u) && echo "same names"
# break it two ways
git add -f .env && git status --short         # -f overrides the ignore rule
git rm -q --cached .env && git status --short # take it back out of the index (the file stays on disk)
python3 -I ../scan_secrets.py tree . ; echo "exit: $?"
```

**Do (PowerShell, est.).**

```powershell
Set-Location $LAB; New-Item -ItemType Directory env-lab | Out-Null; Set-Location env-lab; git init -q -b main
git config user.email learner@example.invalid; git config user.name learner
Set-Content -Encoding ascii .gitignore @("# local secrets files stay on this machine", ".env", ".env.*", "!.env.example")
Set-Content -Encoding ascii .env.example @("# Copy this file to .env and fill in your own values. Never put a real value in THIS file.",
  "DOPPLER_PROJECT=example-project", "DOPPLER_CONFIG=dev", "API_BASE_URL=https://api.example.com", "API_TOKEN=replace-with-your-token")
$v = python -c "import secrets; print(secrets.token_urlsafe(24))"
(Get-Content .env.example) -replace '^API_TOKEN=.*', "API_TOKEN=$v" | Set-Content -Encoding ascii .env; Remove-Variable v
icacls .env /inheritance:r /grant:r "$($env:USERNAME):(R,W)" | Out-Null; icacls .env       # only you can read it
git check-ignore .env .env.local .env.example
git add -A; git status --short; git commit -qm "add the example, not the real file"; git ls-files
Compare-Object (Select-String '^[A-Z_][A-Z0-9_]*=' .env.example | % { ($_.Line -split '=')[0] }) (Select-String '^[A-Z_][A-Z0-9_]*=' .env | % { ($_.Line -split '=')[0] })
git add -f .env; git status --short; git rm -q --cached .env; git status --short
python ..\scan_secrets.py tree .
```

**Check.** `stat` shows `600` for `.env`. `git check-ignore` prints `.env` and `.env.local` and **not** `.env.example`, because of the `!` rule. `git status` shows `.env.example` and `.gitignore` added and no `.env`; `git ls-files` lists the same two. The `diff` prints `same names` (a name added to `.env` but missing from the example would show up as a diff line; try it). After `git add -f .env` the status shows `A  .env`: the ignore file did not stop a forced add. After `git rm --cached` it is untracked again. The tree scan flags the line `API_TOKEN=...` in `.env` (the random value) and does **not** flag `.env.example` (the placeholder filter skips `replace-with-your-token`):

```text
FOUND assigned-secret          .env:7                       51iQ...(32 chars)
1 finding(s)
```

Two lessons. A local `.env` **will** look like a secret to a scanner, which is right: that is why it is ignored and never pushed. And the placeholder filter is itself a hole: a real secret that contains the word `example` would be skipped. Real scanners have the same trade-off, which is why their allow-lists need review. The answer to the prediction: `.gitignore` stops an **accidental** `git add`, not a forced one and not a file that is already tracked.

**Undo.** `cd "$LAB" && rm -rf env-lab` (PowerShell: `Set-Location $LAB; Remove-Item -Recurse env-lab`).
