# OpenTofu plans, state, drift and recovery, part 1: Reading plans, state and drift

<!-- BEGIN GENERATED PAGE CONTENTS: rewritten from the page's own headings by scripts/gen_wiki_nav.py; edit the headings, not this block -->
**On this page:**

- [What you will be able to do](#what-you-will-be-able-to-do)
- [Where this project already touches these ideas (and the gaps)](#where-this-project-already-touches-these-ideas-and-the-gaps)
- [Two paths through this page](#two-paths-through-this-page)
- [Reading a plan like a reviewer](#reading-a-plan-like-a-reviewer)
- [State: the record, the map and the secret](#state-the-record-the-map-and-the-secret)
- [Drift](#drift)
- [Changing the map without changing the world](#changing-the-map-without-changing-the-world)
- [Four classic disasters (concept level)](#four-classic-disasters-concept-level)
- [Saved plans, and why CI applies the file](#saved-plans-and-why-ci-applies-the-file)
- [Hands-on: free exercises](#hands-on-free-exercises)
<!-- END GENERATED PAGE CONTENTS -->

Part 1 of 4 of [OpenTofu plans, state, drift and recovery](Plans-State-Drift-and-Recovery.md): the concepts, then Exercises 1 and 2.

Next: [State, locking and drift exercises](Plans-State-Drift-and-Recovery-Part-2-State-Locking-and-Drift-Exercises.md)

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: written from OpenTofu's documentation; every free exercise's Bash commands were run on 2026-10-22, and the PowerShell versions were not.** The behavior claims are cited to [opentofu.org/docs](https://opentofu.org/docs/) in the [claims register](Plans-State-Drift-and-Recovery-Part-4-The-Drill-and-the-Checkpoint.md#claims-register) at the end of part 4, with the date each page was read. The documentation site showed version 1.13 as current that day; the commands were run with OpenTofu **1.12.6** (the version this repository's CI pins) on Linux, with `hashicorp/local` 2.9.1 and `hashicorp/random` 3.9.1 (the newest releases on [registry.opentofu.org](https://registry.opentofu.org/) that day; the exercises ask for `~> 2.5` and `~> 3.6`). Output shown is trimmed and the generated names and ids will differ on your machine. The PowerShell commands are **est.** (estimates): there was no PowerShell on the machine that ran the exercises, so I wrote them to mirror the Bash ones and did not run them. Nothing on this page is applied to this repository's real stacks, and none of it asks you to run `tofu` against them.

> **Prerequisites.** [OpenTofu from zero: init, plan, apply, destroy](OpenTofu-From-Zero.md) (installing `tofu`, the init, plan, apply, destroy cycle and what a provider is), or the same ideas from [What is infrastructure as code](What-Is-Infrastructure-as-Code.md); a terminal ([The terminal and your first script](Terminal-and-Your-First-Script.md)); and, for the exercises, OpenTofu on your own computer (written for 1.8 or newer, est.; the exercises were run on 1.12.6). `jq` is used in the Bash exercises that read JSON (PowerShell users need nothing extra). About 3 hours for all the free exercises (est.); the reading alone is about 45 minutes (est.).

## What you will be able to do

- Read a plan the way a reviewer does: tell create, update in place, replace and destroy apart, say why a change "forces replacement", and recognize a plan that changes nothing.
- Apply the decision rule for discarding a run, and say who may approve what in this project and in a company.
- Say what state is, where it lives, why a team puts it somewhere shared, how locking protects it, and why it holds secrets.
- Create drift on purpose, see it in a plan, and choose between accepting it and reverting it.
- Use `import`, `moved` and `removed` blocks and `state list`, `state show` and `state rm`, and say why `-target` is a last resort.
- Use `prevent_destroy` and `create_before_destroy`, and say what each does not do.
- Reproduce four classic disasters (an index shift, a rename, lost state, a stale plan) safely with local files, and recover from each.
- Say why CI saves a plan and applies that exact file.

## Where this project already touches these ideas (and the gaps)

I searched the wiki before writing this page. What exists, and what was missing:

| Idea | Where it is covered today | The gap this page fills |
|---|---|---|
| Plan, apply, state, drift | [What is infrastructure as code](What-Is-Infrastructure-as-Code.md) defines each in a paragraph. | No exercise that makes you read a plan line by line, cause drift, or lose state and recover. |
| Plan as the human review | [Spacelift](Spacelift.md) shows the run lifecycle and why autodeploy is off. [How this project is planned](How-This-Project-Is-Planned.md) says a plan that replaces a droplet is discarded unless that was the point. | The rule is stated, not taught: nothing says how to decide. |
| Stop-and-read on create, replace or destroy | [Stage 1](https://github.com/ChiefGyk3D/Clouds-Against-Humanity/blob/main/docs/stages/01-access.md) and [OpenTofu, stacks and modules](OpenTofu-Stacks-and-Modules.md#known-follow-up) say any create, replace or destroy on the Twingate objects in the first tracked plan is a stop-and-read. | What each of those words looks like in a plan, and why replacing is not a small change. |
| Destroy order and the destroy guard | [Teardown checklist](Teardown-Checklist.md). | Why a plan can destroy something you did not touch (a rename, an index shift). |
| `moved` blocks | Used in `modules/twingate-connector/main.tf`, and the plan no-op check pins them. | What a `moved` block is for, and what the plan looks like without one. |
| Locking, remote state, secrets in state | Three bullets in [What is infrastructure as code](What-Is-Infrastructure-as-Code.md#state); Spacelift holds this project's state. | What locking looks like when it fires, and what "state contains secrets" means in a file you can open. |

## Two paths through this page

**Free path (reading only).** Read the sections below in order. Every behavior is cited, and every output you need to follow is shown in the page. You can skip the exercises and still finish [the checkpoint](Plans-State-Drift-and-Recovery-Part-4-The-Drill-and-the-Checkpoint.md#checkpoint) (in part 4), but you will have read about a plan instead of reading one.

**Free path (hands-on, local).** The exercises use two providers and one built-in resource, all of which touch only your own computer. The providers are [`hashicorp/local`](https://registry.opentofu.org/providers/hashicorp/local/latest) (writes files), [`hashicorp/random`](https://registry.opentofu.org/providers/hashicorp/random/latest) (makes names and ids). The built-in resource is `terraform_data`: it is not a provider and needs no download. Names read from the registry on 2026-10-22. Everything happens in a scratch folder under your home directory. No account, no API token and no money: the reading and the exercises are free and always will be. The one network use is `tofu init` downloading the two providers from the public registry.

**Optional own-account path (remote state).** After the local exercises you can move a scratch state to a bucket in your own cloud account. Read the cost and teardown notes first, in [Optional: put the scratch state in a bucket of your own](Plans-State-Drift-and-Recovery-Part-4-The-Drill-and-the-Checkpoint.md#optional-put-the-scratch-state-in-a-bucket-of-your-own).

## Reading a plan like a reviewer

A **plan** is OpenTofu's list of what it would do, computed by comparing three things: your configuration (the `.tf` files), the **state** (its record of what it built) and the real world (which it refreshes first). It changes nothing by itself ([plan command](https://opentofu.org/docs/cli/commands/plan/), retrieved 2026-10-22). An **apply** carries a plan out.

### The five outcomes and the symbols

Every resource in a plan lands in one of these. The symbols are from a real plan (OpenTofu 1.12.6); the JSON names are from [the JSON output format](https://opentofu.org/docs/internals/json-format/), retrieved 2026-10-22.

| Symbol and words | JSON `actions` | What happens | The reviewer's question |
|---|---|---|---|
| `+` will be created | `["create"]` | A new object is made. | Is this on the list of things the change was meant to add? |
| `~` will be updated in-place | `["update"]` | The same object keeps its identity and one or more settings change. | Does the changed setting matter (a firewall rule, a permission)? |
| `-/+` must be replaced (destroy and then create replacement) | `["delete","create"]` | The old object is destroyed, then a new one is made. | Is anything depending on the old one? Is losing it acceptable? |
| `+/-` must be replaced (create replacement and then destroy) | `["create","delete"]` | The new one is made first, then the old one goes. | Can the two exist at once (names, quotas, addresses)? |
| `-` will be destroyed | `["delete"]` | The object is removed. | Did I mean to? Is it recorded anywhere I can restore from? |
| (nothing listed) No changes | `["no-op"]` | Reality already matches. | None. This is what a healthy repeat plan looks like. |

Two more verbs you will meet later on this page: "has moved" (a `moved` block renamed the record, nothing in the real world changes) and "will be removed from the OpenTofu state but will not be destroyed" (a `removed` block told it to forget). The JSON format lists a `"forget"` action for the second.

### "Forces replacement": the part beginners miss

Some settings of some objects cannot be changed once the object exists. Change one of those and the only way to apply your edit is to destroy the old object and build a new one. The plan marks the setting that caused it with `# forces replacement`. Which settings behave like this depends on the provider and the resource, so the plan, not a guess, is the source of truth. The documentation puts it this way: when an argument cannot be updated in place "due to remote API limitations", OpenTofu destroys the existing object and creates a new one ([resource behavior, `create_before_destroy`](https://opentofu.org/docs/language/resources/behavior/), retrieved 2026-10-22).

Replacement is also contagious. If object B uses a value from object A and A is replaced, B may change too. You will see this in Exercise 2: changing one number on a name generator replaces the file that contains the name, even though you did not touch the file's configuration.

A small edit that replaces a live server is the plan a reviewer exists to catch. In this project's words: a plan that replaces a droplet "is discarded unless that was the point" ([How this project is planned](How-This-Project-Is-Planned.md)).

### What a no-op looks like

After a successful apply, planning again without changing anything ends with this (Exercise 1 shows it for real):

```text
No changes. Your infrastructure matches the configuration.
```

With `-detailed-exitcode`, `tofu plan` exits with 0 for "no changes", 1 for an error and 2 for "changes present" ([plan command](https://opentofu.org/docs/cli/commands/plan/), retrieved 2026-10-22). That exit code is how a scheduled job can detect drift without a person reading text. This repository's `scripts/plan_noop_check.py` applies the same idea to a saved plan of its own stacks: with default values the plan must change nothing. CI proves that checker against mocked plan JSON only; the real plan is read on Spacelift ([Variables, tfvars and secrets](Variables-Tfvars-and-Secrets.md)).

### The discard decision rule

On Spacelift (and in any pipeline that stops before the apply) someone sees a finished plan and a Confirm button next to a Discard button. **Discard** throws the plan away; nothing changes; a new run can plan again. Discarding costs one re-run. A wrong apply of a destroy can cost a rebuild, so when you are unsure, discard (est.: this is a judgment, not an OpenTofu rule). A way to decide, in order:

1. **Does the plan match the pull request that was merged?** Compare the list of resource addresses in the plan with the files the change touched. An address you cannot connect to the change is a reason to discard.
2. **Count the deletes.** Anything marked `-`, `-/+` or `+/-` needs a named reason in the pull request. Unnamed means discard.
3. **Is it a protected or identity piece?** In this project, a create, replace or destroy on a Twingate object in the first tracked plan after a provider change is a stop-and-read, not an apply ([stage 1 guide](https://github.com/ChiefGyk3D/Clouds-Against-Humanity/blob/main/docs/stages/01-access.md); [OpenTofu, stacks and modules](OpenTofu-Stacks-and-Modules.md#known-follow-up)). A network, firewall or access object deserves the same pause in any environment.
4. **Is the plan still fresh?** The documentation warns that other changes made to the target system in the meantime can make the final effect different from an earlier plan, so re-check the final plan before applying ([plan command](https://opentofu.org/docs/cli/commands/plan/), retrieved 2026-10-22). If the plan is old, or someone applied something since, discard and re-plan.
5. **Does something say "(known after apply)" where you need to know?** Unknown values cannot be judged. Ask whether the change can be split so the risky part is visible.

If a step fails, discard, say why in the pull request or ticket, and fix the cause.

### Who may approve what

| Where | Who reads the plan and presses Confirm | Why |
|---|---|---|
| This project | The maintainer. Agents (including the AI ones that help write it) open pull requests and do not decide what ships; a change that touches live infrastructure shows its plan and the maintainer reads it ([How this project is planned](How-This-Project-Is-Planned.md)). Autodeploy is off, so every apply waits for a person ([Spacelift](Spacelift.md#why-autodeploy-is-off)). | One writer, one approver, and no apply from a laptop. |
| A company (est.) | Usually someone other than the author, for anything touching production, with the pipeline (not a person) holding the apply credential. The change record says who approved what. | Separation of duties: the person who wrote the change is not the only one who checks it. See [Enterprise change management for beginners](Enterprise-Change-Management-for-Beginners.md). |
| A learner's scratch folder | You. `-auto-approve` is fine here because nothing in the folder matters. | Nothing to protect. |

Least privilege applies to the approving side too: the person who may press Confirm does not need the cloud token, and the pipeline that holds the token does not need to be able to log in as a person. A request for broader access than the job needs is worth challenging, including your own.

## State: the record, the map and the secret

### What state is

**State** is a file OpenTofu writes after an apply: for each resource in your configuration it records which real object it created and what that object looked like. The primary purpose is to store bindings between objects in a remote system and the resource instances declared in your configuration ([state](https://opentofu.org/docs/language/state/); [purpose of state](https://opentofu.org/docs/language/state/purpose/), retrieved 2026-10-22). Without that map, OpenTofu cannot tell "the droplet I made" from "some other droplet".

Before most operations OpenTofu **refreshes**: it asks the provider about each recorded object and updates the state with what is really there ([state](https://opentofu.org/docs/language/state/), retrieved 2026-10-22). That is how a plan notices changes made by hand.

### Where it lives

By default the state is a local file named `terraform.tfstate` in the folder you ran `tofu` from ([state](https://opentofu.org/docs/language/state/), retrieved 2026-10-22). It is plain JSON, but the documentation discourages editing it directly and offers `tofu state` commands instead. When a command changes the state it writes a backup file next to it; on 1.12.6 I saw `terraform.tfstate.backup` after an apply and `terraform.tfstate.<number>.backup` after `state rm`. The backup is the state from just before the latest write, so it can be one change behind what you want ([state commands, backups](https://opentofu.org/docs/cli/commands/state/); [local backend, `-backup`](https://opentofu.org/docs/language/settings/backends/local/), retrieved 2026-10-22).

### Why teams use remote state

With a local file, each person must have the latest copy before running anything and make sure nobody else runs at the same time. With **remote state** the file lives in a shared store (a bucket, a database, or a service that runs OpenTofu for you) that the whole team uses ([remote state](https://opentofu.org/docs/language/state/remote/), retrieved 2026-10-22). This project's state lives in Spacelift, which also queues runs one at a time ([Spacelift](Spacelift.md)). The other reasons are in the table.

| Reason | What it buys |
|---|---|
| One shared copy | Everyone and every pipeline plans against the same record. |
| Locking | Two runs cannot write at once. |
| Versioning and backups | A bad write can be rolled back. The S3 backend's documentation recommends turning on bucket versioning "to allow for state recovery in the case of accidental deletions and human error" ([S3 backend](https://opentofu.org/docs/language/settings/backends/s3/), retrieved 2026-10-22). |
| Access control | Who may read or write state is a permission, not a file you emailed. |
| No state on a laptop | Fewer copies of a file that holds secrets. |

### Locking

If the backend supports it, OpenTofu locks the state for every operation that could write it, so others cannot acquire the lock and corrupt it. If acquiring the lock fails, OpenTofu does not continue. You can turn locking off for most commands with `-lock=false`, but the documentation says that is not recommended ([state locking](https://opentofu.org/docs/language/state/locking/), retrieved 2026-10-22). `tofu force-unlock` removes a stuck lock; the documentation says to use it only to unlock your own lock after an automatic unlock failed, because unlocking someone else's active lock could allow multiple writers ([state locking](https://opentofu.org/docs/language/state/locking/); [`force-unlock`](https://opentofu.org/docs/cli/commands/force-unlock/), retrieved 2026-10-22). Not every backend supports locking.

### Why state holds secrets

State contains the resource IDs and all resource attributes. For a database that can include its initial password ([sensitive data in state](https://opentofu.org/docs/language/state/sensitive-data/), retrieved 2026-10-22). Marking a value `sensitive` hides it in terminal output; it does not remove it from the file. Exercise 4 shows a generated password sitting in `terraform.tfstate` as ordinary text while `tofu state show` prints `(sensitive value)`. Local state is plain text. Remote state is held only in memory while OpenTofu uses it and some backends encrypt it at rest, but that depends on the backend ([sensitive data in state](https://opentofu.org/docs/language/state/sensitive-data/), retrieved 2026-10-22). OpenTofu can also encrypt state and plan files itself; the documentation notes that encryption protects against reading, not against data loss or replay of an older file ([state encryption](https://opentofu.org/docs/language/state/encryption/), retrieved 2026-10-22). Treat state as a secret and keep it out of Git. This project's other secret rules are in [Doppler and secrets](Doppler-and-Secrets.md).

## Drift

**Drift** is reality no longer matching the code, because someone changed an object by hand (or another tool did). The next plan shows it, because refresh compares the record with the real object.

Two commands deal with it:

- **`tofu plan -refresh-only`** (and `tofu apply -refresh-only`) creates a plan whose goal is only to update the state and outputs to match changes made outside OpenTofu. The documentation describes it as useful when you changed objects on purpose, for example while responding to an incident, and now need to reconcile the record ([plan command](https://opentofu.org/docs/cli/commands/plan/), retrieved 2026-10-22). Applying it changes the **record**, not the real world.
- **A normal `tofu apply`** makes the real world match the code. Drift gets reverted.

So when a plan shows drift you have two choices. This table is a way to think, not an OpenTofu rule (est.).

| Choice | When | What you do |
|---|---|---|
| **Revert** (make reality match the code) | The hand change was a mistake, or an attacker's, or nobody can explain it. | Apply. Then find out who changed it and how, and close that door. |
| **Accept** (make the code match reality) | The hand change was right, for example a fix during an incident. | Edit the code to say what reality now says, in a pull request, so the next plan is a no-op. A refresh-only apply can bring the record up to date, but the code still has to agree. |
| **Neither yet** | You do not know who or why. | Do not apply. Capture the plan, ask, and discard the run. |

Detecting drift on a schedule is a pipeline job: run `tofu plan -detailed-exitcode` on a timer and alert when it exits 2. The exit code 2 exists only because of that flag; a plain plan, including `-refresh-only`, would not return it, so a job that omits the flag treats drift as success. To look at drift only, add `-refresh-only` to the same command (est.: I ran `-detailed-exitcode` alone, not combined with `-refresh-only`). Some hosted services offer this as a feature; that is out of scope for the local exercises and not something this project has switched on (est.).

## Changing the map without changing the world

Sometimes the code or the real world was reorganized and OpenTofu's record needs to follow. Four tools, from safest to sharpest.

| Tool | Use it when | What it changes |
|---|---|---|
| `moved` block | You renamed a resource, moved it into a module, or switched between `count` and `for_each`, and want the same real object kept. | The record's address only, shown in the plan as "has moved". It is a configuration block, so it is reviewed and repeatable ([refactoring](https://opentofu.org/docs/language/modules/develop/refactoring/), retrieved 2026-10-22). |
| `import` block | A real object exists that OpenTofu does not track. | Adds a binding to state. The block says it imported the object and did not create it, and a plan previews the import before anything is written ([import](https://opentofu.org/docs/language/import/), retrieved 2026-10-22). Not every resource type supports import. |
| `removed` block | You want OpenTofu to stop managing an object without destroying it. | With `lifecycle { destroy = false }` the plan says the object will be removed from state but not destroyed ([resource syntax, removing resources](https://opentofu.org/docs/language/resources/syntax/), retrieved 2026-10-22). Without that, it behaves like deleting the resource block. |
| `tofu state mv` and `tofu state rm` | An immediate, hand-run fix to the state. `mv` re-tracks an object under another address. `rm` makes OpenTofu forget an object while it keeps existing. | The state directly, with a backup file. After `rm`, the next plan includes a create for each forgotten object ([`state rm`](https://opentofu.org/docs/cli/commands/state/rm/); [`state mv`](https://opentofu.org/docs/cli/commands/state/mv/), retrieved 2026-10-22). |

Prefer the blocks to the commands where you can: a block is in a pull request, a command is in someone's shell history. The read-only commands are safe to learn first: `tofu state list` lists the addresses in the state and `tofu state show ADDRESS` prints one resource's attributes ([`state list`](https://opentofu.org/docs/cli/commands/state/list/); [`state show`](https://opentofu.org/docs/cli/commands/state/show/), retrieved 2026-10-22).

OpenTofu expects a one-to-one mapping between configured resource instances and remote objects. If you add or remove bindings by hand (import, `state rm`) you are responsible for keeping that rule true ([state](https://opentofu.org/docs/language/state/), retrieved 2026-10-22).

### `-target`: a last resort

`-target=ADDRESS` (and `-exclude`) makes a plan or apply look at only part of the configuration. OpenTofu prints a warning every time you use it. The documentation says the options are for exceptional circumstances, such as recovering from mistakes or working around OpenTofu limitations, and that routine use "can lead to undetected configuration drift and confusion about how the true state of resources relates to configuration". It suggests splitting large configurations into smaller ones that are applied independently ([plan command, resource targeting](https://opentofu.org/docs/cli/commands/plan/), retrieved 2026-10-22). This is part of why this project has one stack per layer. The documentation also advises using whole-resource addresses rather than individual instance addresses with these options. Exercise 10 shows the leftover change a targeted apply hides.

### Lifecycle settings that act as seat belts

A `lifecycle` block inside a resource customizes its plan and apply behavior ([resource behavior](https://opentofu.org/docs/language/resources/behavior/), retrieved 2026-10-22). Two matter here.

- **`prevent_destroy = true`** makes OpenTofu reject, with an error, any plan that would destroy the object while the argument stays in the configuration. The documentation says to use it sparingly because it also blocks `tofu destroy` and some legitimate changes. It does **not** protect the object if you delete the whole resource block, because the setting goes with it. It is a guard against accidents, not against a determined person.
- **`create_before_destroy = true`** reverses a replacement: the new object is built first and the old one removed after. It is opt-in because many remote objects have unique names or other limits that stop two from existing together. The documentation also notes that OpenTofu propagates the setting to the resources the protected one depends on.

Neither setting changes what you should decide at the Confirm button.

## Four classic disasters (concept level)

Each of these happens in real teams. Each is reproduced with local files in the exercises, and each has a recovery.

| Disaster | What goes wrong | Why | Recovery |
|---|---|---|---|
| **Index shift** | You remove the first item of a list that a `count` loop reads, and the plan replaces objects you did not touch. | With `count`, each instance is named by its position (`item[0]`, `item[1]`). Remove the first and everything slides down one place, so the item that was `[1]` is now compared with the configuration for `[0]` ([`count`](https://opentofu.org/docs/language/meta-arguments/count/), retrieved 2026-10-22). | Key instances by a stable name with `for_each`, and write `moved` blocks to carry over the existing objects. Exercise 7. |
| **Rename** | You rename a resource block and the plan wants to destroy the old object and create a new one. | The address is the identity. A new address is a new resource to OpenTofu. | Add a `moved` block from the old address to the new one. Exercise 8. |
| **Lost state** | The state file is deleted, overwritten or never shared. The plan wants to create everything that already exists. | The map is gone. | Restore the last good copy (a versioned bucket, a snapshot you took, or the `.backup` file if it is current enough). Import only works for resource types that support it. Exercises 8 and 11. |
| **Stale plan** | A saved plan is applied after the state changed. | The plan was computed against a state that no longer exists. | OpenTofu refuses ("Saved plan is stale"). Discard it and plan again. Exercise 3. |

## Saved plans, and why CI applies the file

`tofu plan -out=FILE` writes the plan to a file. `tofu apply FILE` carries out exactly that plan without prompting, because passing the plan file counts as the approval. The documentation says this two-step workflow is primarily intended for automation, and that `tofu show` inspects a saved plan before applying ([apply command](https://opentofu.org/docs/cli/commands/apply/); [plan command](https://opentofu.org/docs/cli/commands/plan/), retrieved 2026-10-22). Why a pipeline wants it:

- **What was reviewed is what runs.** A fresh `apply` would plan again, possibly against newer state, and could do something different from what a person approved.
- **It can be machine-checked.** `tofu show -json FILE` gives a structured plan that a script can test (Exercise 3 counts the deletes; this repository's `plan_noop_check.py` does a stricter version for its own stacks).
- **Stale protection.** If the state moved on, the apply is refused.

A saved plan holds your whole configuration and all planned values, and sensitive values may be saved in clear text unless plan encryption is on ([plan command, `-out`](https://opentofu.org/docs/cli/commands/plan/), retrieved 2026-10-22). Treat the plan file like the state: do not commit it, and delete it when done.

## Hands-on: free exercises

Every exercise follows four steps: **predict** (write down what you expect before you run anything), **do**, **check**, **undo**.

You need `tofu` (written for 1.8 or newer, est.; run on 1.12.6), `jq` for the Bash JSON steps, and about 100 MB of disk for the provider downloads (est.). Windows users: the PowerShell blocks need PowerShell 7 (`pwsh`), because they write files with `-Encoding utf8NoBOM` so that no byte-order mark confuses the parser (est.). Everything below happens under `~/tofu-scratch/plans` (Bash) or `$HOME\tofu-scratch\plans` (PowerShell), which you can delete at the end. **Never run these commands inside this repository or against its stacks.** The point of a scratch folder is that nothing in it matters.

> **Screenshot to take yourself:** your terminal after Exercise 2.
> Capture: the plan output with the `-/+` replacement block, the `# forces replacement` marker and the `Plan:` summary line in frame.
> Look for: the `must be replaced` line on a resource you did not edit, and the summary counting adds and destroys together.
> Redact: your username and the prompt path if they identify you. The generated pet names are random and safe to show.

### Exercise 1: read a create plan, and a no-op

**Predict.** The configuration below declares three resources. How many will the first plan say it will add? After applying, what will an identical second plan say, and what exit code will `-detailed-exitcode` return?

**Do.** Make the folder, write the configuration, and run the cycle.

```bash
mkdir -p ~/tofu-scratch/plans/read && cd ~/tofu-scratch/plans/read
cat > main.tf <<'EOF'
terraform {
  required_providers {
    local  = { source = "hashicorp/local", version = "~> 2.5" }
    random = { source = "hashicorp/random", version = "~> 3.6" }
  }
}

variable "pet_length" {
  type    = number
  default = 2
}

variable "label" {
  type    = string
  default = "v1"
}

resource "random_pet" "mascot" {
  length = var.pet_length
}

resource "local_file" "note" {
  filename             = "${path.module}/out/note.txt"
  content              = "hello ${random_pet.mascot.id}\n"
  file_permission      = "0644"
  directory_permission = "0755"
}

resource "terraform_data" "label" {
  input = var.label
}
EOF
tofu init
tofu plan
tofu apply -auto-approve
tofu plan -detailed-exitcode; echo "exit=$?"
```

```powershell
New-Item -ItemType Directory -Force "$HOME\tofu-scratch\plans\read" | Out-Null
Set-Location "$HOME\tofu-scratch\plans\read"
@'
terraform {
  required_providers {
    local  = { source = "hashicorp/local", version = "~> 2.5" }
    random = { source = "hashicorp/random", version = "~> 3.6" }
  }
}

variable "pet_length" {
  type    = number
  default = 2
}

variable "label" {
  type    = string
  default = "v1"
}

resource "random_pet" "mascot" {
  length = var.pet_length
}

resource "local_file" "note" {
  filename             = "${path.module}/out/note.txt"
  content              = "hello ${random_pet.mascot.id}\n"
  file_permission      = "0644"
  directory_permission = "0755"
}

resource "terraform_data" "label" {
  input = var.label
}
'@ | Set-Content -Encoding utf8NoBOM main.tf
tofu init
tofu plan
tofu apply -auto-approve
tofu plan -detailed-exitcode; "exit=$LASTEXITCODE"
```

**Check.** The first plan lists three `+` blocks and ends `Plan: 3 to add, 0 to change, 0 to destroy.` Notice `(known after apply)` on values that do not exist yet: the file's checksums and its `content` (which needs the pet's name) and the pet's id. After the apply, the second plan prints `No changes. Your infrastructure matches the configuration.` and the exit code is `0`. Also open `out/note.txt` to see the file the plan described.

**Undo.** Nothing yet; the next exercises build on this folder. To start over completely, delete the folder.

### Exercise 2: update in place versus replace

**Predict.** If you change `label` from `v1` to `v2`, will the plan update in place or replace? If you instead change `pet_length` from 2 to 3, how many resources will it touch, and will the file be one of them even though you did not edit the file's block?

**Do.** In the same folder. These only plan; nothing is applied.

```bash
cd ~/tofu-scratch/plans/read
tofu plan -var label=v2
tofu plan -var pet_length=3
tofu plan -replace=terraform_data.label
tofu plan -destroy
```

```powershell
Set-Location "$HOME\tofu-scratch\plans\read"
tofu plan -var label=v2
tofu plan -var pet_length=3
tofu plan -replace=terraform_data.label
tofu plan -destroy
```

**Check.** First plan: `terraform_data.label will be updated in-place`, with `~ input = "v1" -> "v2"` and the summary `0 to add, 1 to change, 0 to destroy`. Second plan, trimmed from the real output:

```text
  # local_file.note must be replaced
-/+ resource "local_file" "note" {
      ~ content              = <<-EOT # forces replacement
            hello gorgeous-ox
        EOT -> (known after apply) # forces replacement
  # random_pet.mascot must be replaced
-/+ resource "random_pet" "mascot" {
      ~ length    = 2 -> 3 # forces replacement
Plan: 2 to add, 0 to change, 2 to destroy.
```

You touched one number and two resources are replaced: the pet because `length` forces replacement, and the file because its content uses the pet's name. Third plan: `terraform_data.label will be replaced, as requested` (`-replace` forces a replacement that would otherwise be nothing). Fourth plan: `Plan: 0 to add, 0 to change, 3 to destroy.` That is what a destroy looks like before you do it; reading it is how you check that you are about to destroy what you think.

**Undo.** None of these changed anything.
