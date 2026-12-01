# OpenTofu from zero, part 1: Concepts, install and exercises 1 and 2

<!-- BEGIN GENERATED PAGE CONTENTS: rewritten from the page's own headings by scripts/gen_wiki_nav.py; edit the headings, not this block -->
**On this page:**

- [What you will be able to do](#what-you-will-be-able-to-do)
- [The free path and the optional own-account path](#the-free-path-and-the-optional-own-account-path)
- [What infrastructure as code is, and why](#what-infrastructure-as-code-is-and-why)
- [Install OpenTofu](#install-opentofu)
- [The parts of a configuration](#the-parts-of-a-configuration)
- [The lifecycle: init, fmt, validate, plan, apply, destroy](#the-lifecycle-init-fmt-validate-plan-apply-destroy)
- [How to read a plan](#how-to-read-a-plan)
- [The state file in plain words](#the-state-file-in-plain-words)
- [Many copies: count and for_each](#many-copies-count-and-for_each)
- [Modules at beginner level](#modules-at-beginner-level)
- [Tests without building anything: tofu test and mock providers](#tests-without-building-anything-tofu-test-and-mock-providers)
- [OpenTofu and Terraform](#opentofu-and-terraform)
- [Hands-on: free exercises](#hands-on-free-exercises)
<!-- END GENERATED PAGE CONTENTS -->

Part 1 of 4 of [OpenTofu from zero: init, plan, apply, destroy](OpenTofu-From-Zero.md): What infrastructure as code is, installing OpenTofu, the lifecycle, reading a plan, state, count and for_each, modules, tests, OpenTofu and Terraform, then Exercises 1 and 2.

## What you will be able to do

- Say what infrastructure as code is and why a team wants it, in two sentences.
- Install OpenTofu and check which version you have.
- Read a small configuration: provider, resource, data source, variable, local value and output.
- Run the whole lifecycle by hand: `init`, `fmt`, `validate`, `plan`, `apply`, `destroy`.
- Read a plan, symbol by symbol (`+`, `-`, `~`, `-/+`), and tell an in-place update from a replacement before you apply anything.
- Say what the state file is, why it stays out of git and why it can hold secrets.
- Use `count` and `for_each`, and explain why the second is safer when a list changes.
- Split code into a module and test it with `tofu test` and a mock provider, with nothing created.
- Build and destroy a set of resources ten times in a loop, previewing every destroy and proving the state is empty each time.
- State the OpenTofu and Terraform relationship in neutral terms.

Everything in this lesson is free. Every exercise uses providers that cost nothing and touch nothing except one scratch folder on your own computer. The reading and the exercises are free and always will be; the only optional part that uses your own cloud account is a pointer at the end, and its cost is explained in the lesson that does it, not here.

## The free path and the optional own-account path

| Path | What it uses | Cost | Where |
|---|---|---|---|
| **Free (this page)** | OpenTofu and three providers (`local`, `random` and the built-in `terraform_data`) that only write files and make random names in one folder | $0 | Exercises 1 to 7 |
| **Optional own-account** | A real cloud provider in your own account, one stack per service | Your own provider bill; the figures and the teardown steps live in the I4 lesson, [Build and destroy: a stack per service](Build-and-Destroy-Stack-Per-Service.md), and in [docs/cost.md](../cost.md) for this project's own ceiling | Not on this page |

Do the free path first. You lose nothing by stopping there: the lifecycle, the plan symbols, the state file and the destroy habit are the same for a file on your disk and for a server in a data center. Only the bill differs.

## What infrastructure as code is, and why

**Infrastructure** is the things your software runs on: servers, networks, firewalls, storage, user accounts. **Infrastructure as code (IaC)** means you write those things down in text files, and a tool reads the files and makes the real thing match. The alternative, building it by clicking in a web console, is nicknamed **ClickOps** (see [What is infrastructure as code](What-Is-Infrastructure-as-Code.md) for the long version).

Why a team wants the text files:

- **Repeatable.** Run it twice, get the same result. A new environment is the same files with different inputs.
- **Reviewable.** A change is a diff in a pull request that a colleague reads before anything happens, which a click cannot offer.
- **Recoverable.** If a server is lost, the description of it is not.
- **Removable.** The tool knows what it built, so it can remove exactly that, which is the thing this lesson practices the most. Forgotten, still-running machines are where surprise bills come from (see [How money works in the cloud](How-Money-Works-in-the-Cloud.md)).

The honest limit: text files do not make a design good. IaC faithfully builds a bad firewall rule every time. It makes mistakes repeatable and reviewable, and that is a win only if someone reviews.

## Install OpenTofu

**OpenTofu** is the tool; its command is `tofu`. The documentation lists many install methods; these are the ones that need the fewest steps. Read the page for your system before you copy anything: [Installing OpenTofu](https://opentofu.org/docs/intro/install/) (read 2026-10-22).

| System | Command from opentofu.org (read 2026-10-22) |
|---|---|
| macOS, or Linux with Homebrew | `brew update` then `brew install opentofu` |
| Windows, with winget | `winget install --exact --id=OpenTofu.Tofu` (open a new terminal afterwards so `PATH` updates) |
| Windows, with Scoop | `scoop bucket add main` then `scoop install main/opentofu` |
| Debian or Ubuntu | A package repository you add with a signing key; the page has the exact steps, so follow them there rather than from a copy here |
| Any Linux, macOS or Windows | A standalone installer script. The page tells you to download it, **inspect it**, then run it; do that |

The page also covers Fedora, RHEL-family, Alpine, Snap, FreeBSD and a container image. Whatever you pick, the check is the same:

```bash
tofu version
```

On 2026-10-22 the OpenTofu website's banner announced **1.13.0**, while this repository pins **1.12.6** in CI and the output in this lesson comes from 1.12.6. Everything here should work on both; if your version is older than 1.8, upgrade (the repository's tests need 1.8 or newer, see [OpenTofu, stacks and modules](OpenTofu-Stacks-and-Modules.md)).

## The parts of a configuration

OpenTofu reads every file ending in `.tf` in a folder as one configuration, written in **HCL** (a small configuration language, see [Data formats and config files](Data-Formats-JSON-YAML-HCL.md)). Six kinds of block cover most of what you will read.

| Block | In plain words | Example from this lesson |
|---|---|---|
| **`terraform` / `required_providers`** | Which plugins this code needs, and which versions are acceptable | `local = { source = "hashicorp/local", version = "~> 2.5" }` |
| **Provider** | A plugin that knows how to talk to one service. Here the service is your own disk or a random-number generator | `hashicorp/local`, `hashicorp/random` |
| **Resource** | One thing to create and keep track of | `resource "local_file" "note" { ... }` |
| **Data source** | One thing that already exists, which you look up instead of creating | `data "local_file" "readback" { ... }` |
| **Variable** | An input. Callers can change it without editing the code | `variable "greeting" { ... }` |
| **Local value** | A named value used inside the code, like a variable nobody can set from outside | `locals { prefix = "lab" }` |
| **Output** | A value printed at the end and available to other code | `output "pet" { ... }` |

A **provider** is downloaded from a **registry** (a public catalog) when you run `init`. The registry OpenTofu uses is [registry.opentofu.org](https://registry.opentofu.org/). On 2026-10-22 its API listed `hashicorp/local` (newest 2.9.1), `hashicorp/random` (newest 3.9.1) and `hashicorp/null` (newest 3.3.2). The built-in `terraform_data` resource needs no download at all; `init` prints "terraform.io/builtin/terraform is built in to OpenTofu".

Resource names have two parts: `local_file.note` is the type (`local_file`, set by the provider) and your name for it (`note`). That pair is the resource's **address**, and you will see addresses in every plan and in the state.

## The lifecycle: init, fmt, validate, plan, apply, destroy

| Command | What it does | Changes anything real? |
|---|---|---|
| `tofu init` | Downloads the providers and modules the code names, writes the lock file | Only your folder (a `.terraform` directory and a `.terraform.lock.hcl` file) |
| `tofu fmt` | Rewrites your files to the standard layout (spacing, alignment) | Only your source files' whitespace |
| `tofu validate` | Checks the code is well-formed and consistent. Does not read real infrastructure | No |
| `tofu plan` | Compares the code, the state and reality, and prints what it would do | No |
| `tofu apply` | Shows a plan, asks you to type `yes`, then does it | **Yes** |
| `tofu destroy` | Removes everything the state says this configuration created | **Yes** |

Two details worth knowing now:

- `plan` changes nothing, so run it as often as you like. `plan -destroy` shows what `destroy` would remove without removing anything. The [plan command page](https://opentofu.org/docs/cli/commands/plan/) (read 2026-10-22) describes both.
- `.terraform.lock.hcl` records the exact provider versions and checksums `init` chose, so a colleague (or a CI job) gets the same ones. Commit it. This repository does too.

`apply` and `destroy` ask for a typed `yes` unless you pass `-auto-approve`. In your scratch folder `-auto-approve` is fine, and the scripts in [Exercise 7](OpenTofu-From-Zero-Part-3-Exercise-7-Build-and-Destroy-a-Bunch.md#exercise-7-centerpiece-build-and-destroy-a-bunch) use it. On anything real, a human reads the plan and approves; that is the point of [Spacelift](Spacelift.md) waiting for confirmation on every run.

## How to read a plan

A plan lists each resource with a symbol at the left. Learn these five and you can read most plans.

| Symbol | Word in the plan | Meaning | Danger |
|---|---|---|---|
| `+` | will be created | A new thing appears | Low, but check cost |
| `-` | will be destroyed | A thing is deleted | High if it holds data |
| `~` | will be updated in-place | The thing stays; one setting changes | Usually low |
| `-/+` | must be replaced | **Destroy the old, create a new one.** The ids change and anything stored in it is gone | High: this is a delete wearing a small coat |
| `<=` | will be read during apply | A data source is looked up when the plan cannot know the answer yet | None |

The summary line at the bottom, `Plan: 3 to add, 1 to change, 2 to destroy.`, counts a replacement as one add **and** one destroy. A line that says `0 to change` and `2 to destroy` can still be hiding a replacement of something important, so read the addresses and the `forces replacement` comments, not only the totals. (A variant `+/-`, which creates the replacement before destroying the old one, appears when the code asks for that order; est., not exercised here.)

Some changes are in-place for one setting and a replacement for another: renaming a server's label may be a `~`, while changing its image may be a `-/+`. The plan tells you which, and it marks the setting responsible with `# forces replacement`. [Exercise 3](OpenTofu-From-Zero-Part-2-Exercises-3-to-6-Plan-Symbols-State-Count-and-Modules.md#exercise-3-read-the-plan-symbols) makes you cause each of them on purpose.

## The state file in plain words

When `apply` creates something, OpenTofu writes down what it made and the real id the provider returned. That record is the **state**, by default a JSON file named `terraform.tfstate` in the folder (the file name keeps the old tool's name). Next time, `plan` compares three things: your code (what you want), the state (what OpenTofu believes it made) and reality (what is really there, refreshed from the provider). Without the state, the tool would not know that the server named `web` in your code is the machine with a particular id.

Three rules follow, and each has a reason:

1. **Never edit it by hand.** The [state page](https://opentofu.org/docs/language/state/) (read 2026-10-22) says direct editing is discouraged and points to the `tofu state` commands, which keep the file consistent.
2. **Never commit it to git.** It is working data, not source, and it changes on every apply. This repository's `.gitignore` lists `*.tfstate` and `*.tfstate.*`. Git also keeps history forever, which leads to rule 3.
3. **Treat it as secret.** The [sensitive data page](https://opentofu.org/docs/language/state/sensitive-data/) (read 2026-10-22) says the state contains resource ids and **all resource attributes**, and that for some resources that includes initial passwords. Marking a value `sensitive` hides it from the screen, not from the file. [Exercise 4](OpenTofu-From-Zero-Part-2-Exercises-3-to-6-Plan-Symbols-State-Count-and-Modules.md#exercise-4-the-state-file-and-why-it-can-hold-secrets) shows it.

For real work the state does not stay on one laptop; a team keeps it in a shared **backend** (remote storage with locking and, where offered, encryption) so two people cannot apply at once. Spacelift is that place for this project, and lesson I2 goes deeper ([Plans, state, drift and recovery](Plans-State-Drift-and-Recovery.md)).

## Many copies: count and for_each

Both make several copies of one resource block.

- **`count = 3`** numbers the copies `0, 1, 2`. Addresses look like `local_file.by_count[1]`.
- **`for_each = toset(["alpha", "bravo"])`** (or a map) names the copies by key. Addresses look like `local_file.by_key["alpha"]`.

The difference bites when the list changes. With `count`, the copies are tied to their position, so removing the first item makes everything after it shift down one place, and the plan wants to change or replace things you did not touch. With `for_each`, each copy is tied to its key, so removing `alpha` removes only `alpha`. [Exercise 5](OpenTofu-From-Zero-Part-2-Exercises-3-to-6-Plan-Symbols-State-Count-and-Modules.md#exercise-5-count-against-for_each) shows the plan for both side by side. A good default is `for_each` for anything you might later add to or remove from in the middle, and `count` for "zero or one of these" switches.

## Modules at beginner level

A **module** is a folder of `.tf` files that you call like a function: it takes inputs (variables), builds resources, and gives back outputs. Your main folder is itself a module (the "root" module); it can call others with a `module` block and a `source` path. Why bother: the same module can build two similar things without copying code. This repository's `firewall` module builds both the baseline firewall and the connector firewall with different inputs ([OpenTofu, stacks and modules](OpenTofu-Stacks-and-Modules.md)). [Exercise 6](OpenTofu-From-Zero-Part-2-Exercises-3-to-6-Plan-Symbols-State-Count-and-Modules.md#exercise-6-a-module-and-a-test-with-a-mock-provider) builds a tiny one and calls it twice.

## Tests without building anything: tofu test and mock providers

`tofu test` runs files ending in `.tftest.hcl` (also `.tofutest.hcl` and the `.json` variants) from the current folder or a `tests` folder; each `run` block makes a plan or an apply and checks **assertions** you wrote ([test command page](https://opentofu.org/docs/cli/commands/test/), read 2026-10-22). A **mock provider** (`mock_provider "local" {}`) replaces the real plugin with a fake one that returns made-up values, so a test with `command = plan` and a mock builds nothing, needs no credentials and costs nothing. This is how every module and stack in this repository is tested in CI. `expect_failures` turns the test around: it passes only if the named validation rejects the input, which proves your guard rails fire.

## OpenTofu and Terraform

**Terraform** was created by HashiCorp. HashiCorp moved Terraform from an open-source license to the Business Source License (BUSL). **OpenTofu** is a fork of Terraform created in response, now hosted by the Linux Foundation; its [FAQ](https://opentofu.org/faq/) (read 2026-10-22) says it was started "as an initiative of Gruntwork, Spacelift, Harness, Env0, Scalr, and others". The two tools share a language and a lot of history, and they are developed separately now, so features can differ and the project's own FAQ says OpenTofu's aim is feature parity "for future releases", which is a goal and not a promise about any particular version.

What the FAQ says that matters to a beginner:

- Providers: "OpenTofu will not have its own providers"; it works with the existing Terraform providers but "uses a separate registry".
- State files: OpenTofu "will work with existing state files up to those created with Terraform versions 1.5.x". Mixing the two tools on one state is a decision to make deliberately, not by accident.
- The FAQ's own advice for personal use is that either tool works at the start, because the BUSL has no restriction for non-commercial use.

This is the maintainer's choice, not a verdict: this project uses OpenTofu so a public teaching repository sits on a tool with an open-source license a vendor cannot change; you can learn it and carry the skills to Terraform jobs, because the commands and the language are close. Read the license terms yourself before using either tool in a company; this page is not legal advice. Where the project's files say "Terraform" (the lock file name, Spacelift's workflow setting), that is the ecosystem's naming, as [What is infrastructure as code](What-Is-Infrastructure-as-Code.md) explains.

## Hands-on: free exercises

All exercises use one scratch folder, `cah-tofu-lab`, in your home directory, and nothing outside it. Nothing here connects to a cloud account, reads a credential or opens a port. The only network traffic is the one-time provider download in `init`. The files the exercises make are tiny text files.

Every exercise has four parts: **Predict** (write your guess before running anything; guessing first is what makes the output teach you), **Do**, **Check** and **Undo**. The PowerShell versions are **est.**: they are the same steps in PowerShell 7 syntax and were not run. Use PowerShell 7 (`pwsh`); older Windows PowerShell 5.1 can write a byte-order mark into files, which HCL tools may not like (est.).

### Exercise 1: check the install

**Predict.** What will `tofu version` print besides the number?

**Do.**

```bash
tofu version
mkdir -p "$HOME/cah-tofu-lab" && cd "$HOME/cah-tofu-lab" && pwd
```

PowerShell (est.):

```powershell
tofu version
New-Item -ItemType Directory -Force -Path "$HOME\cah-tofu-lab" | Out-Null
Set-Location "$HOME\cah-tofu-lab"; (Get-Location).Path
```

**Check.** A line like `OpenTofu v1.12.6` and `on linux_amd64` (your version and platform will differ), then the full path of the scratch folder. If `tofu` is "not found", the install did not reach your `PATH`; open a new terminal and try again.

**Undo.** Nothing to undo; the folder is empty and is removed at the end of the lesson.

### Exercise 2: your first init, fmt, validate, plan, apply, destroy

**Predict.** The code below describes four resources and one data source. How many will the plan say it will add? Will the data source be counted?

**Do.** Create a folder for this exercise and write the configuration. The `locals` block is deliberately crammed onto one line so `fmt` has something to fix.

```bash
mkdir -p "$HOME/cah-tofu-lab/first" && cd "$HOME/cah-tofu-lab/first"
cat > main.tf <<'HCL'
terraform {
  required_providers {
    local  = { source = "hashicorp/local", version = "~> 2.5" }
    random = { source = "hashicorp/random", version = "~> 3.6" }
  }
}

variable "greeting" {
  type    = string
  default = "hello"
  validation {
    condition     = length(var.greeting) > 0
    error_message = "greeting must not be empty."
  }
}

variable "label" {
  type    = string
  default = "a"
}

variable "release" {
  type    = number
  default = 1
}

variable "copies" {
  type    = number
  default = 2
}

locals { prefix="lab" }

resource "random_pet" "name" {
  length = 2
}

resource "local_file" "note" {
  count    = var.copies
  filename = "${path.module}/out/${local.prefix}-${count.index}.txt"
  content  = "${var.greeting} from ${random_pet.name.id}\n"
}

resource "terraform_data" "tag" {
  input            = var.label
  triggers_replace = [var.release]
}

data "local_file" "readback" {
  filename = local_file.note[0].filename
}

output "first_note" {
  value = data.local_file.readback.content
}

output "pet" {
  value = random_pet.name.id
}
HCL

tofu init
tofu fmt
tofu validate
tofu plan
tofu apply          # type yes when asked
tofu plan           # again, straight after
```

PowerShell (est.):

```powershell
New-Item -ItemType Directory -Force -Path "$HOME\cah-tofu-lab\first" | Out-Null
Set-Location "$HOME\cah-tofu-lab\first"
@'
terraform {
  required_providers {
    local  = { source = "hashicorp/local", version = "~> 2.5" }
    random = { source = "hashicorp/random", version = "~> 3.6" }
  }
}

variable "greeting" {
  type    = string
  default = "hello"
  validation {
    condition     = length(var.greeting) > 0
    error_message = "greeting must not be empty."
  }
}

variable "label" {
  type    = string
  default = "a"
}

variable "release" {
  type    = number
  default = 1
}

variable "copies" {
  type    = number
  default = 2
}

locals { prefix="lab" }

resource "random_pet" "name" {
  length = 2
}

resource "local_file" "note" {
  count    = var.copies
  filename = "${path.module}/out/${local.prefix}-${count.index}.txt"
  content  = "${var.greeting} from ${random_pet.name.id}\n"
}

resource "terraform_data" "tag" {
  input            = var.label
  triggers_replace = [var.release]
}

data "local_file" "readback" {
  filename = local_file.note[0].filename
}

output "first_note" {
  value = data.local_file.readback.content
}

output "pet" {
  value = random_pet.name.id
}
'@ | Set-Content -Path main.tf -Encoding utf8NoBOM

tofu init
tofu fmt
tofu validate
tofu plan
tofu apply          # type yes when asked
tofu plan           # again, straight after
```

**Check.**

- `init` prints "Installing hashicorp/local" and "hashicorp/random" with a version each, then "OpenTofu has been successfully initialized!". The folder now has `.terraform` and `.terraform.lock.hcl`.
- `fmt` prints `main.tf`, the name of the file it rewrote. Open it: the `locals` block is now three lines.
- `validate` prints `Success! The configuration is valid.`
- The first `plan` ends `Plan: 4 to add, 0 to change, 0 to destroy.` The data source is not counted: it adds nothing, and the plan marks it `<=`. The outputs show `(known after apply)` because the random name does not exist yet.
- `apply` shows the plan again and asks for `yes`; it ends `Apply complete! Resources: 4 added, 0 changed, 0 destroyed.` and prints `pet = "..."` with two random words.
- The second `plan` should say `No changes. Your infrastructure matches the configuration.` That is **idempotence**: running the same code again changes nothing.
- Look at what exists: `ls out` (or `Get-ChildItem out`) lists `lab-0.txt` and `lab-1.txt`.

**Undo.** Preview, then destroy:

```bash
tofu plan -destroy
tofu destroy        # type yes when asked
tofu state list | wc -l
```

PowerShell (est.):

```powershell
tofu plan -destroy
tofu destroy        # type yes when asked
@(tofu state list).Count
```

The preview ends `Plan: 0 to add, 0 to change, 4 to destroy.`, the destroy ends `Destroy complete! Resources: 4 destroyed.` and the count is `0`. Keep this folder for the next exercises.
