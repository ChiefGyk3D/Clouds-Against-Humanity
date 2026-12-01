# OpenTofu plans, state, drift and recovery, part 4: The drill and the checkpoint

Part 4 of 4 of [OpenTofu plans, state, drift and recovery](Plans-State-Drift-and-Recovery.md): Exercise 11, the optional bucket, the checkpoint and the claims register.

Previous: [Moving and losing state](Plans-State-Drift-and-Recovery-Part-3-Moving-and-Losing-State.md)

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: written from OpenTofu's documentation; every free exercise's Bash commands were run on 2026-10-22, and the PowerShell versions were not.** The behavior claims are cited to [opentofu.org/docs](https://opentofu.org/docs/) in the [claims register](Plans-State-Drift-and-Recovery-Part-4-The-Drill-and-the-Checkpoint.md#claims-register) at the end of part 4, with the date each page was read. The documentation site showed version 1.13 as current that day; the commands were run with OpenTofu **1.12.6** (the version this repository's CI pins) on Linux, with `hashicorp/local` 2.9.1 and `hashicorp/random` 3.9.1 (the newest releases on [registry.opentofu.org](https://registry.opentofu.org/) that day; the exercises ask for `~> 2.5` and `~> 3.6`). Output shown is trimmed and the generated names and ids will differ on your machine. The PowerShell commands are **est.** (estimates): there was no PowerShell on the machine that ran the exercises, so I wrote them to mirror the Bash ones and did not run them. Nothing on this page is applied to this repository's real stacks, and none of it asks you to run `tofu` against them.

> **Prerequisites.** [OpenTofu from zero: init, plan, apply, destroy](OpenTofu-From-Zero.md) (installing `tofu`, the init, plan, apply, destroy cycle and what a provider is), or the same ideas from [What is infrastructure as code](What-Is-Infrastructure-as-Code.md); a terminal ([The terminal and your first script](Terminal-and-Your-First-Script.md)); and, for the exercises, OpenTofu on your own computer (written for 1.8 or newer, est.; the exercises were run on 1.12.6). `jq` is used in the Bash exercises that read JSON (PowerShell users need nothing extra). About 3 hours for all the free exercises (est.); the reading alone is about 45 minutes (est.).

## Hands-on: exercise 11, the drill (from the Hands-on section of the original page)

### Exercise 11: the drill (break it on purpose, recover from a state copy)

This one is a small version of an incident. A script damages a practice lab in three ways at once; you recover using only the safety copy of the state that the script leaves in a `backups` folder. Read the whole script before you run it: it deletes and overwrites files, but only inside the lab folder, and it refuses to run if the lab marker file is missing.

**Predict.** After the damage, the plan will say what? How many things will it want to create, and will the files it creates have the same pet name as before, if you apply without restoring the state?

**Do.** Set up the lab and the break script.

```bash
mkdir -p ~/tofu-scratch/plans/drillroot/drill && cd ~/tofu-scratch/plans/drillroot/drill
touch .tofu-lab
cat > main.tf <<'EOF'
terraform {
  required_providers {
    local  = { source = "hashicorp/local", version = "~> 2.5" }
    random = { source = "hashicorp/random", version = "~> 3.6" }
  }
}

resource "random_pet" "owner" {
  length = 2
}

resource "local_file" "page" {
  for_each             = toset(["a", "b", "c"])
  filename             = "${path.module}/out/${each.key}.txt"
  content              = "page ${each.key} owned by ${random_pet.owner.id}\n"
  file_permission      = "0644"
  directory_permission = "0755"
}
EOF
tofu init
tofu apply -auto-approve
cat out/*.txt
cd ..
cat > break-it.sh <<'EOF'
#!/usr/bin/env bash
# break-it.sh: deliberately damages the practice lab in ./drill. Nothing else.
set -eu
cd "$(dirname "$0")/drill"
[ -f .tofu-lab ] || { echo "refusing: this is not the practice lab"; exit 1; }
mkdir -p backups
cp terraform.tfstate backups/state-known-good.json   # the safety copy you recover from
rm -f terraform.tfstate terraform.tfstate.backup     # damage 1: the state is gone
echo "tampered by hand" > out/b.txt                   # damage 2: drift
rm -f out/c.txt                                       # damage 3: a managed file vanishes
echo "Damage done. Recover using only the copy in drill/backups."
EOF
chmod +x break-it.sh
./break-it.sh
```

Now recover. Work out the order yourself before you read the next block: look at the plan first, restore the state before you apply, then check the plan again.

```bash
cd drill
tofu plan
cp backups/state-known-good.json terraform.tfstate
tofu plan
tofu apply -auto-approve
cat out/*.txt
tofu plan -detailed-exitcode; echo "exit=$?"
```

```powershell
New-Item -ItemType Directory -Force "$HOME\tofu-scratch\plans\drillroot\drill" | Out-Null
Set-Location "$HOME\tofu-scratch\plans\drillroot\drill"
New-Item -ItemType File .tofu-lab -Force | Out-Null
@'
terraform {
  required_providers {
    local  = { source = "hashicorp/local", version = "~> 2.5" }
    random = { source = "hashicorp/random", version = "~> 3.6" }
  }
}

resource "random_pet" "owner" {
  length = 2
}

resource "local_file" "page" {
  for_each             = toset(["a", "b", "c"])
  filename             = "${path.module}/out/${each.key}.txt"
  content              = "page ${each.key} owned by ${random_pet.owner.id}\n"
  file_permission      = "0644"
  directory_permission = "0755"
}
'@ | Set-Content -Encoding utf8NoBOM main.tf
tofu init
tofu apply -auto-approve
Get-Content out\*.txt
Set-Location ..
@'
# break-it.ps1: deliberately damages the practice lab in .\drill. Nothing else.
Set-Location (Join-Path $PSScriptRoot 'drill')
if (-not (Test-Path .tofu-lab)) { Write-Error 'refusing: this is not the practice lab'; exit 1 }
New-Item -ItemType Directory -Force backups | Out-Null
Copy-Item terraform.tfstate backups\state-known-good.json
Remove-Item terraform.tfstate, terraform.tfstate.backup -ErrorAction SilentlyContinue
'tampered by hand' | Set-Content out\b.txt
Remove-Item out\c.txt -ErrorAction SilentlyContinue
'Damage done. Recover using only the copy in drill\backups.'
'@ | Set-Content -Encoding utf8NoBOM break-it.ps1
.\break-it.ps1

# Recover.
Set-Location drill
tofu plan
Copy-Item backups\state-known-good.json terraform.tfstate
tofu plan
tofu apply -auto-approve
Get-Content out\*.txt
tofu plan -detailed-exitcode; "exit=$LASTEXITCODE"
```

**Check.** Before restoring, the plan says `Plan: 4 to add, 0 to change, 0 to destroy.` (the pet and all three files) even though `a.txt` exists and `b.txt` holds the hand-written line: the state is gone, so OpenTofu thinks nothing exists. Applying then would have written a **new** pet name into every file. After the restore the plan shrinks to `Plan: 2 to add` (`page["b"]` and `page["c"]`: one edited by hand, one deleted), which is the real remaining damage. The apply repairs both, all three files show the original pet name, and the last plan exits `0`. The order is the lesson: restore the map first, read what is actually wrong, then apply. If you had applied before restoring, the original name would be gone for good.

**Undo.** `tofu destroy -auto-approve` inside `drill`, then delete `~/tofu-scratch/plans` (PowerShell: `Remove-Item -Recurse -Force $HOME\tofu-scratch\plans`).

## Optional: put the scratch state in a bucket of your own

This is the one part of the page that uses your own cloud account. It is **optional** and I did not run it, so every detail here is **est.** and taken from the [S3 backend page](https://opentofu.org/docs/language/settings/backends/s3/) and the [`init` command page](https://opentofu.org/docs/cli/commands/init/) (retrieved 2026-10-22).

**Cost, first.** A bucket for a few kilobytes of state costs what your provider charges you for storage and requests, on your own bill. I give no figure: I did not read your provider's current price page, so check it, and set a billing alert before you start. This repository's [cost](https://github.com/ChiefGyk3D/Clouds-Against-Humanity/blob/main/docs/cost.md) page covers only the figures it approved for its own stages, not yours. Read [How money works in the cloud](How-Money-Works-in-the-Cloud.md) first if "billing alert" is new.

**Teardown, first.** Know how you will finish before you begin: (1) in the scratch folder run `tofu destroy`; (2) delete every object and every version in the bucket, then the bucket; (3) delete or deactivate the access key you made for this; (4) confirm in your provider's billing view that nothing is left. [Teardown checklist](Teardown-Checklist.md) has the same proof-it-is-zero habit for this project's stacks.

**Steps (est.).**

1. Make a private bucket with versioning turned on, using your provider's console or command line, in a throwaway account or a throwaway project of your own. Create a credential that can only read and write that bucket, and give it to OpenTofu through the standard environment variables of your provider, never in the `.tf` file.
2. In the `lock` folder from Exercise 5, add a backend block (placeholders shown: use your own bucket name and region):

```hcl
terraform {
  backend "s3" {
    bucket       = "example-your-bucket-name"
    key          = "plans-lesson/terraform.tfstate"
    region       = "us-east-1"
    use_lockfile = true
    encrypt      = true
  }
}
```

3. Run `tofu init -migrate-state`. The documentation says `-migrate-state` is required to update the backend configuration and copies the existing state to the new backend.
4. Repeat Exercise 5 from two terminals. The lock now lives in the bucket, so two computers would be blocked too.
5. Tear down as above.

An S3-compatible service from another provider may need extra settings; check its documentation (est.).

## Build it, break it, detect it, evade it, defend it

The same loop the [labs](Labs-Break-It-on-Purpose.md) use, applied to drift. The cloud steps are described, not run; the local version is Exercise 6.

- **Build.** A firewall is declared in code with zero inbound rules, applied, and the next plan is a no-op. That is the state you want to be able to prove.
- **Break.** Someone with console access opens a port on that firewall by hand, "just for a minute" (or an attacker who stole a console login does). Reality now differs from the code. Exercise 6 is the same event on a file.
- **Detect.** The next plan shows the extra rule as a change to revert. A plan run on a schedule with `-detailed-exitcode` exits 2 and can raise an alert without a person reading text. The cloud's own audit log shows who made the change. This project's plan policy also denies a plan that would open a port ([Spacelift](Spacelift.md#the-plan-policy-no-open-ports-in-a-plan); written and tested, not yet attached).
- **Evade.** A plan only compares what the code declares and what the state records. A change the code does not own does not show up: a rule added on an object that was never imported, a brand-new resource created by hand and never added to state, a setting hidden by an `ignore_changes` entry, or a change made and undone between two scheduled checks. Detection by plan is blind to all four. Each is a reason not to treat a clean plan as proof of a clean account.
- **Defend.** Run the drift check on a schedule and alert on it. Keep write credentials in the pipeline and give people read-only console roles, so a hand change is hard to make and easy to attribute. Keep `ignore_changes` narrow and written down (this repository ignores one attribute on one AWS resource and says why). Add an inventory that compares what exists with what is declared, so unmanaged objects surface. Turn on the cloud's audit log and watch it.

**Flip the board.** Look at the state backend as an attacker would. It holds a map of everything, often secrets, and whoever can write it can make OpenTofu forget a resource (`state rm` does exactly that in Exercise 9) so a later plan no longer shows it. Whoever can only read it gets passwords and keys (Exercise 4). The defender's version of the same fact: the state bucket and the pipeline's credentials are as sensitive as the infrastructure itself. Version the bucket, restrict who reads and writes it, log access, encrypt it, and treat a change to the state or to the plan policy as a security event. If you were the person defending this project, which single permission on the state would you remove first, and what would break?

## Checkpoint

You are done when you can say, without looking:

- The five outcomes of a plan, which two words make a replacement, and what `# forces replacement` points at.
- Why changing one setting can replace a resource you did not touch.
- The first three questions you ask before pressing Confirm, and when you press Discard instead.
- What the state is, why it can hold a password even when the screen says `(sensitive value)`, and what locking prevents.
- The difference between reverting drift and accepting it, and why a refresh-only apply alone does not finish the job.
- What a `moved` block fixes and why `count` can turn a small edit into many replacements.
- Why `-target` leaves unfinished work behind, and what `prevent_destroy` does not protect.
- Why CI saves a plan and applies the file, and what "stale" means.
- In the drill: which single step must come before the apply.

## Claims register

Each behavior claim above rests on one of these sources or on a run. Retrieved means the page was read with a read-only `curl` on that date.

| Claim | Source | Retrieved or run |
|---|---|---|
| `tofu plan` changes nothing; `-out` saves a plan; `-detailed-exitcode` gives 0, 1 or 2; `-refresh-only`, `-replace`, `-target`, `-exclude`, `-lock-timeout`; targeting is for exceptional circumstances; re-check a speculative plan before applying; saved plans can hold sensitive values | [Plan command](https://opentofu.org/docs/cli/commands/plan/) | 2026-10-22 |
| Applying a saved plan runs without a prompt; `-auto-approve`; `tofu show` inspects a plan | [Apply command](https://opentofu.org/docs/cli/commands/apply/) | 2026-10-22 |
| The `actions` values (`no-op`, `create`, `update`, `delete`+`create`, `create`+`delete`, `delete`, `forget`) | [JSON output format](https://opentofu.org/docs/internals/json-format/) | 2026-10-22 |
| State maps configuration to real objects; default local file `terraform.tfstate`; refresh before operations; hand-editing discouraged; one-to-one mapping | [State](https://opentofu.org/docs/language/state/) and [Purpose of state](https://opentofu.org/docs/language/state/purpose/) | 2026-10-22 |
| Locking on write operations; `-lock=false` not recommended; `force-unlock` only for your own stuck lock; not all backends lock | [State locking](https://opentofu.org/docs/language/state/locking/) and [`force-unlock`](https://opentofu.org/docs/cli/commands/force-unlock/) | 2026-10-22 |
| Remote state shares state across a team and supports locking where the backend does | [Remote state](https://opentofu.org/docs/language/state/remote/) | 2026-10-22 |
| State holds all attributes including secrets; local state is plain text; remote state may be encrypted at rest depending on the backend | [Sensitive data in state](https://opentofu.org/docs/language/state/sensitive-data/) | 2026-10-22 |
| Encryption protects at rest, not against data loss or replay | [State encryption](https://opentofu.org/docs/language/state/encryption/) | 2026-10-22 |
| `tofu state` subcommands that modify state write backups; `-backup` option | [State commands](https://opentofu.org/docs/cli/commands/state/) and [Local backend](https://opentofu.org/docs/language/settings/backends/local/) | 2026-10-22 |
| `state list`, `state show`, `state rm` (forgets an object, the next plan creates a new one), `state mv` | [`state list`](https://opentofu.org/docs/cli/commands/state/list/), [`state show`](https://opentofu.org/docs/cli/commands/state/show/), [`state rm`](https://opentofu.org/docs/cli/commands/state/rm/), [`state mv`](https://opentofu.org/docs/cli/commands/state/mv/) | 2026-10-22 |
| `moved` blocks (rename, `count` to `for_each`) | [Refactoring](https://opentofu.org/docs/language/modules/develop/refactoring/) | 2026-10-22 |
| `import` blocks preview an import and record that it was imported, not created | [Import](https://opentofu.org/docs/language/import/) | 2026-10-22 |
| `removed` block with `lifecycle { destroy = false }` | [Resource syntax](https://opentofu.org/docs/language/resources/syntax/) | 2026-10-22 |
| `create_before_destroy`, `prevent_destroy` and what each does and does not do | [Resource behavior](https://opentofu.org/docs/language/resources/behavior/) | 2026-10-22 |
| `count` instances are identified by an index starting at 0 | [`count`](https://opentofu.org/docs/language/meta-arguments/count/) | 2026-10-22 |
| `terraform_data` is built in and needs no provider | [`terraform_data`](https://opentofu.org/docs/language/resources/tf-data/) | 2026-10-22 |
| S3 backend: `use_lockfile`, versioning recommended; `init -migrate-state` | [S3 backend](https://opentofu.org/docs/language/settings/backends/s3/) and [`init`](https://opentofu.org/docs/cli/commands/init/) | 2026-10-22 |
| `local-exec` provisioners are a last resort | [Provisioners](https://opentofu.org/docs/language/resources/provisioners/syntax/) | 2026-10-22 |
| Provider names and newest versions (`hashicorp/local` 2.9.1, `hashicorp/random` 3.9.1) | [registry.opentofu.org](https://registry.opentofu.org/) | 2026-10-22 |
| All plan outputs, error messages, exit codes and file names quoted in the exercises | Observed: OpenTofu 1.12.6, Linux, Bash. The Windows and PowerShell versions were not run (est.). | 2026-10-22 |
| `local_file` reports a hand-edited file as gone; `import` is not implemented for `random_pet` and `local_file`; `random_id` supports import by its `b64_url` value | Observed in the same run; provider behavior can change between versions. | 2026-10-22 |
| The project's stop-and-read, discard and approval rules, destroy guard, and `moved` blocks | This repository: [stage 1](https://github.com/ChiefGyk3D/Clouds-Against-Humanity/blob/main/docs/stages/01-access.md), [Spacelift](Spacelift.md), [How this project is planned](How-This-Project-Is-Planned.md), [Teardown checklist](Teardown-Checklist.md) | Read in the repository, 2026-10-22 |

Not verified: the PowerShell commands; macOS and Windows behavior (the `sed`-free Bash commands should work on macOS, est.); any OpenTofu 1.13 difference from 1.12.6; the optional remote-state path; how drift detection is offered on any hosted service.

## Where to next

Next: [Spacelift](Spacelift.md), step 16 of the core path on the [Reading order](Reading-Order.md) page, where this project runs plans and holds its state.

The later lessons in this infrastructure-as-code track: lesson 3, [Spacelift from zero](Spacelift-From-Zero.md), and lesson 4, [Build and destroy a stack per service](Build-and-Destroy-Stack-Per-Service.md).
