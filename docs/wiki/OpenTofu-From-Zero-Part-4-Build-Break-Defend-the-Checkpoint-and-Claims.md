# OpenTofu from zero, part 4: Build, break, defend, checkpoint and claims

Part 4 of 4 of [OpenTofu from zero: init, plan, apply, destroy](OpenTofu-From-Zero.md): Build it, break it, detect it, defend it, how this repository uses it, the checkpoint, the claims register and where to next.

## Build it, break it, detect it, defend it

The same loop the [labs](Labs-Break-It-on-Purpose.md) use, applied to infrastructure code. Use the `first` folder from [Exercise 2](OpenTofu-From-Zero-Part-1-Concepts-Install-and-Exercises-1-and-2.md#exercise-2-your-first-init-fmt-validate-plan-apply-destroy).

- **Build.** The configuration and the ten-cycle script: a reviewable description, an empty-state proof, and a destroy you previewed. Rebuild the `first` folder so there is something to protect:

  ```bash
  cd "$HOME/cah-tofu-lab/first" && tofu apply -auto-approve -no-color | grep 'Apply complete'
  ```

  PowerShell (est.): `Set-Location "$HOME\cah-tofu-lab\first"; tofu apply -auto-approve -no-color | Select-String 'Apply complete'`
- **Break.** Make a mistake that a person could make in a pull request. A typo in an argument name:

  ```bash
  cd "$HOME/cah-tofu-lab/first"
  cp main.tf main.bak
  sed -i 's/content  = /contents = /' main.tf
  ```

  PowerShell (est.): `Copy-Item main.tf main.bak; (Get-Content main.tf) -replace 'content  = ', 'contents = ' | Set-Content main.tf -Encoding utf8NoBOM`

  Then a second, quieter break: a change that looks small and is not ([Exercise 3](OpenTofu-From-Zero-Part-2-Exercises-3-to-6-Plan-Symbols-State-Count-and-Modules.md#exercise-3-read-the-plan-symbols), case (b): `-var greeting=bye` replaces files).
- **Detect.** Run the checks. `validate` catches the typo before anything is read from the world:

  ```bash
  tofu validate -no-color
  cp main.bak main.tf
  tofu plan -no-color -detailed-exitcode > /dev/null; echo "no change: exit $?"
  tofu plan -no-color -detailed-exitcode -var label=z > /dev/null; echo "one change: exit $?"
  ```

  PowerShell (est.): `tofu validate -no-color; Copy-Item main.bak main.tf; tofu plan -no-color -detailed-exitcode | Out-Null; $LASTEXITCODE; tofu plan -no-color -detailed-exitcode -var label=z | Out-Null; $LASTEXITCODE`

  The first command ends `Error: Unsupported argument` and `An argument named "contents" is not expected here. Did you mean "content"?` (observed 2026-10-22). After the file is restored, `-detailed-exitcode` turns "would anything change?" into a number a script or CI job can test: `0` for no changes, `2` for changes, and `1` for an error (observed on 1.12.6, 2026-10-22). The quiet break, `-var greeting=bye`, is caught by reading the plan: `-/+` and `# forces replacement`, as in [Exercise 3](OpenTofu-From-Zero-Part-2-Exercises-3-to-6-Plan-Symbols-State-Count-and-Modules.md#exercise-3-read-the-plan-symbols).
- **Evade.** The way a careless run hides a change is `-target`. Plan only the tag while two files are also pending:

  ```bash
  tofu plan -no-color -var release=2 -var greeting=bye -target=terraform_data.tag | grep -E '^(Plan:|  # |Warning)'
  ```

  You see `Plan: 1 to add, 0 to change, 1 to destroy.`, one replacement, and a `Warning: Resource targeting is in effect`. The two `local_file` replacements the full plan would show are simply not there. A plan that looks small because it was narrowed is not a clean bill of health. The [plan command page](https://opentofu.org/docs/cli/commands/plan/) (read 2026-10-22) says to use `-target` "in exceptional circumstances only, such as recovering from mistakes or working around OpenTofu limitations".
- **Defend.** Defenses are layers, and the first two are yours to do now:

  1. Run `fmt`, `validate` and a plan on every change, and read the addresses and the replacement markers, not only the totals.
  2. Keep `-target` for recovery, not for making a plan look smaller, and treat a plan that carries the targeting warning as incomplete.
  3. Put the same checks in CI on every pull request so a person cannot skip them. This repository runs `tofu test` with mock providers (no credentials) and the plan itself runs in Spacelift only after merge, where a human confirms.
  4. Put a cost gate in front of the merge so a plan that adds a costly resource cannot slip through. This repository's gate is `scripts/cost_check.py`, described in [CI, tests and the cost gate](CI-Tests-and-Cost-Gate.md).

**Clean up the break and the whole lab.** Restore the file, destroy, then delete the scratch folder:

```bash
cd "$HOME/cah-tofu-lab/first" && cp main.bak main.tf
tofu destroy -auto-approve -no-color | tail -1
cd "$HOME" && rm -rf "$HOME/cah-tofu-lab"
ls "$HOME/cah-tofu-lab" 2>&1
```

PowerShell (est.):

```powershell
Set-Location "$HOME\cah-tofu-lab\first"; Copy-Item main.bak main.tf
tofu destroy -auto-approve -no-color | Select-Object -Last 1
Set-Location $HOME; Remove-Item -Recurse -Force "$HOME\cah-tofu-lab"
Test-Path "$HOME\cah-tofu-lab"
```

The last line should report that the folder does not exist (`False` in PowerShell).

### Flip the board

Now read the same pages as the attacker, and as a defender who has to catch one.

- **Where would an attacker look?** In the state file (it holds every attribute, secrets included) and in whatever stores it; in the CI job that runs plan and apply (it holds the cloud credentials); and in a pull request that adds a module from a remote source (code that runs with those credentials). The defender's questions are the mirror: who can read the state, which job holds which credential, and does anything run code from a place nobody reviewed? This repository answers the last one in the cost gate (it refuses remote module sources it cannot read) and the first two by giving a pull-request plan no credentials at all ([Spacelift](Spacelift.md)).
- **What would an attacker like a reviewer to miss?** A small-looking plan. A targeted plan, a `-/+` hidden in the summary counts, a destroy of the one resource that holds data. If you review infrastructure changes, make "list every address and its symbol" your first read.
- **What does a destroy habit buy a defender?** Fast, complete removal: the lab you can tear down in seconds is also the lab an incident responder can rebuild clean. The same habit helps a defender who builds a disposable test lab, attacks it, and throws it away.

## How this repository uses it

Read-only; nothing here asks you to run `tofu` against this repository's stacks. The stacks describe the maintainer's real environment, and applying them is a Spacelift run a human confirms, not something a lesson does.

- **Layout.** `stacks/` holds one folder per layer (`00-foundation`, `10-access`, `20-telemetry`, and an `aws` folder for a second provider); `modules/` holds reusable pieces. Each stack has the same small set of files you made in [Exercise 2](OpenTofu-From-Zero-Part-1-Concepts-Install-and-Exercises-1-and-2.md#exercise-2-your-first-init-fmt-validate-plan-apply-destroy): `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf` (the `required_providers` block), a `terraform.tfvars.example` with the settings a learner fills in, a `tests/` folder and a `cost.json`. Your real `.tfvars` files are git-ignored. Look with `ls stacks/00-foundation` from a checkout.
- **Tests.** Every module and stack has `tests/*.tftest.hcl` files using mock providers, exactly as in [Exercise 6](OpenTofu-From-Zero-Part-2-Exercises-3-to-6-Plan-Symbols-State-Count-and-Modules.md#exercise-6-a-module-and-a-test-with-a-mock-provider). CI runs them on each pull request through the shared reusable workflow described in [CI, tests and the cost gate](CI-Tests-and-Cost-Gate.md).
- **Golden-address tests.** `docs/golden-addresses/` holds one JSON file per stack listing every resource address the stack has today and the settings that force a replacement. `scripts/plan_noop_check.py` reads a saved plan and fails if a change that should be a no-op touches anything: an update counts as a failure, as do a create, a delete, a replacement and a moved address. It is the [Exercise 3](OpenTofu-From-Zero-Part-2-Exercises-3-to-6-Plan-Symbols-State-Count-and-Modules.md#exercise-3-read-the-plan-symbols) skill (spot the `~` and `-/+` in a plan) turned into a rule. CI cannot run it, because a real plan needs the live state; CI tests the checker against fake plans, and the real gate is the plan a human reads in Spacelift.
- **The cost gate.** `scripts/cost_check.py` reads each stack's `cost.json`, prices what is declared from the repository's price table, and fails the build when a total exceeds the phase ceiling in [docs/cost.md](../cost.md). That is the "defend" layer 4 above, applied to money.
- **No state in the repo.** `.gitignore` excludes `*.tfstate`, `*.tfstate.*`, `*.tfvars` and saved plans. The state lives in Spacelift.

## Checkpoint

You are done when you can say, without looking:

- What `init`, `plan`, `apply` and `destroy` each do, and which of them change anything real.
- What `+`, `-`, `~` and `-/+` mean, and why "2 to add, 2 to destroy" can be two replacements.
- Why the state file is kept out of git and why `sensitive = true` does not remove a value from it.
- Why `for_each` is safer than `count` when a list changes.
- What a mock provider is for, and why a passing `tofu test` created no files.
- How you proved, ten times, that a destroy left nothing behind.
- How OpenTofu and Terraform are related, without taking a side you cannot back with the FAQ.

## Claims register

What on this page came from outside, read on **2026-10-22** unless noted. Everything marked "observed" was run by me on OpenTofu 1.12.6.

| Claim | Source | Status |
|---|---|---|
| Install commands for Homebrew (`brew update`, `brew install opentofu`), winget (`winget install --exact --id=OpenTofu.Tofu`), Scoop (`scoop bucket add main`, `scoop install main/opentofu`); the standalone installer must be inspected before running; Debian repository steps live on the page | [Install overview](https://opentofu.org/docs/intro/install/), [Homebrew](https://opentofu.org/docs/intro/install/homebrew/), [Windows](https://opentofu.org/docs/intro/install/windows/), [Standalone](https://opentofu.org/docs/intro/install/standalone/), [Debian](https://opentofu.org/docs/intro/install/deb/) | Read; not run on macOS or Windows |
| The site banner announced OpenTofu 1.13.0; docs offered v1.13.x and v1.12.x | Banner on opentofu.org pages | Read; this lesson run on 1.12.6, the repository CI pin |
| Registry has `hashicorp/local` 2.9.1, `hashicorp/random` 3.9.1, `hashicorp/null` 3.3.2 as newest | `https://registry.opentofu.org/v1/providers/hashicorp/<name>/versions` | Read |
| `terraform_data` is built in | Output of `tofu init` ("terraform.io/builtin/terraform is built in") | Observed |
| State holds resource ids and all attributes; may contain passwords; treat as sensitive | [Sensitive data in state](https://opentofu.org/docs/language/state/sensitive-data/) | Read |
| Hand-editing state is discouraged; `tofu state` commands exist | [State](https://opentofu.org/docs/language/state/) | Read |
| `-target` is for exceptional circumstances; `-destroy` plans a destroy; `-out` saves a plan | [plan command](https://opentofu.org/docs/cli/commands/plan/) | Read |
| `tofu test` file extensions, `tests` folder, mock providers | [test command](https://opentofu.org/docs/cli/commands/test/) | Read; mock behavior observed |
| OpenTofu is a Terraform fork started in response to the BUSL; compatibility statements; separate registry; state compatibility to 1.5.x | [OpenTofu FAQ](https://opentofu.org/faq/) | Read; quoted as written, not endorsed |
| `plan -detailed-exitcode` exits 0 with no changes, 2 with changes | Ran it | Observed (docs page not read for this flag) |
| `+/-` create-before-destroy marker | General knowledge | **est.**, not exercised |
| PowerShell commands, PowerShell 5.1 byte-order-mark behavior | Written from the Bash steps | **est.**, not run |

## Where to next

[OpenTofu, stacks and modules](OpenTofu-Stacks-and-Modules.md) shows how this project lays out stacks and why. The rest of the track:

- I2, [Plans, state, drift and recovery](Plans-State-Drift-and-Recovery.md): what happens when the state and the world disagree, and how to recover.
- I3, [Spacelift from zero](Spacelift-From-Zero.md): the hosted place where plan and apply run.
- I4, [Build and destroy: a stack per service](Build-and-Destroy-Stack-Per-Service.md): the build-and-destroy habit, against your own account.

For the line-by-line lookup of this repository's variables and resources, see the [Terraform reference](Terraform-Reference.md).
