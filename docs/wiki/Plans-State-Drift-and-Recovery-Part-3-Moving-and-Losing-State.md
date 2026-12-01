# OpenTofu plans, state, drift and recovery, part 3: Moving and losing state

<!-- BEGIN GENERATED PAGE CONTENTS: rewritten from the page's own headings by scripts/gen_wiki_nav.py; edit the headings, not this block -->
**On this page:**

- [Hands-on: exercises 8 to 10 (from the Hands-on section of the original page)](#hands-on-exercises-8-to-10-from-the-hands-on-section-of-the-original-page)
  - [Exercise 8: rename, and lost state](#exercise-8-rename-and-lost-state)
  - [Exercise 9: import, `state rm` and `removed`](#exercise-9-import-state-rm-and-removed)
  - [Exercise 10: lifecycle seat belts, and `-target`](#exercise-10-lifecycle-seat-belts-and--target)
<!-- END GENERATED PAGE CONTENTS -->

Part 3 of 4 of [OpenTofu plans, state, drift and recovery](Plans-State-Drift-and-Recovery.md): Exercises 8 to 10.

Previous: [State, locking and drift exercises](Plans-State-Drift-and-Recovery-Part-2-State-Locking-and-Drift-Exercises.md) / Next: [The drill and the checkpoint](Plans-State-Drift-and-Recovery-Part-4-The-Drill-and-the-Checkpoint.md)

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: written from OpenTofu's documentation; every free exercise's Bash commands were run on 2026-10-22, and the PowerShell versions were not.** The behavior claims are cited to [opentofu.org/docs](https://opentofu.org/docs/) in the [claims register](Plans-State-Drift-and-Recovery-Part-4-The-Drill-and-the-Checkpoint.md#claims-register) at the end of part 4, with the date each page was read. The documentation site showed version 1.13 as current that day; the commands were run with OpenTofu **1.12.6** (the version this repository's CI pins) on Linux, with `hashicorp/local` 2.9.1 and `hashicorp/random` 3.9.1 (the newest releases on [registry.opentofu.org](https://registry.opentofu.org/) that day; the exercises ask for `~> 2.5` and `~> 3.6`). Output shown is trimmed and the generated names and ids will differ on your machine. The PowerShell commands are **est.** (estimates): there was no PowerShell on the machine that ran the exercises, so I wrote them to mirror the Bash ones and did not run them. Nothing on this page is applied to this repository's real stacks, and none of it asks you to run `tofu` against them.

> **Prerequisites.** [OpenTofu from zero: init, plan, apply, destroy](OpenTofu-From-Zero.md) (installing `tofu`, the init, plan, apply, destroy cycle and what a provider is), or the same ideas from [What is infrastructure as code](What-Is-Infrastructure-as-Code.md); a terminal ([The terminal and your first script](Terminal-and-Your-First-Script.md)); and, for the exercises, OpenTofu on your own computer (written for 1.8 or newer, est.; the exercises were run on 1.12.6). `jq` is used in the Bash exercises that read JSON (PowerShell users need nothing extra). About 3 hours for all the free exercises (est.); the reading alone is about 45 minutes (est.).

## Hands-on: exercises 8 to 10 (from the Hands-on section of the original page)

### Exercise 8: rename, and lost state

**Predict.** If you only rename a resource block (same settings, new label), will the plan be a no-op? And if you delete `terraform.tfstate` while the files it describes still exist, what will the next plan say?

**Do.** Start with a name generator and a file that uses it.

```bash
mkdir -p ~/tofu-scratch/plans/rename && cd ~/tofu-scratch/plans/rename
cat > main.tf <<'EOF'
terraform {
  required_providers {
    local  = { source = "hashicorp/local", version = "~> 2.5" }
    random = { source = "hashicorp/random", version = "~> 3.6" }
  }
}

resource "random_pet" "server" {
  length = 2
}

resource "local_file" "greeting" {
  filename             = "${path.module}/out/greeting.txt"
  content              = "server is ${random_pet.server.id}\n"
  file_permission      = "0644"
  directory_permission = "0755"
}
EOF
tofu init
tofu apply -auto-approve
cat out/greeting.txt
```

Now the rename: change `server` to `web` in both places.

```bash
cat > main.tf <<'EOF'
terraform {
  required_providers {
    local  = { source = "hashicorp/local", version = "~> 2.5" }
    random = { source = "hashicorp/random", version = "~> 3.6" }
  }
}

resource "random_pet" "web" {
  length = 2
}

resource "local_file" "greeting" {
  filename             = "${path.module}/out/greeting.txt"
  content              = "server is ${random_pet.web.id}\n"
  file_permission      = "0644"
  directory_permission = "0755"
}
EOF
tofu plan
```

Then the fix: add a `moved` block, plan, and apply.

```bash
cat >> main.tf <<'EOF'

moved {
  from = random_pet.server
  to   = random_pet.web
}
EOF
tofu plan
tofu apply -auto-approve
```

Now lose the state. Keep a copy first (the habit), delete the state, and look at the plan.

```bash
cp terraform.tfstate ../rename-known-good.tfstate
rm -f terraform.tfstate terraform.tfstate.backup
tofu plan
cat out/greeting.txt
```

Recover by putting the copy back:

```bash
cp ../rename-known-good.tfstate terraform.tfstate
tofu plan
```

```powershell
New-Item -ItemType Directory -Force "$HOME\tofu-scratch\plans\rename" | Out-Null
Set-Location "$HOME\tofu-scratch\plans\rename"
@'
terraform {
  required_providers {
    local  = { source = "hashicorp/local", version = "~> 2.5" }
    random = { source = "hashicorp/random", version = "~> 3.6" }
  }
}

resource "random_pet" "server" {
  length = 2
}

resource "local_file" "greeting" {
  filename             = "${path.module}/out/greeting.txt"
  content              = "server is ${random_pet.server.id}\n"
  file_permission      = "0644"
  directory_permission = "0755"
}
'@ | Set-Content -Encoding utf8NoBOM main.tf
tofu init
tofu apply -auto-approve
Get-Content out\greeting.txt

# The rename: server -> web, in both places.
@'
terraform {
  required_providers {
    local  = { source = "hashicorp/local", version = "~> 2.5" }
    random = { source = "hashicorp/random", version = "~> 3.6" }
  }
}

resource "random_pet" "web" {
  length = 2
}

resource "local_file" "greeting" {
  filename             = "${path.module}/out/greeting.txt"
  content              = "server is ${random_pet.web.id}\n"
  file_permission      = "0644"
  directory_permission = "0755"
}
'@ | Set-Content -Encoding utf8NoBOM main.tf
tofu plan

# The fix: a moved block.
@'

moved {
  from = random_pet.server
  to   = random_pet.web
}
'@ | Add-Content -Encoding utf8NoBOM main.tf
tofu plan
tofu apply -auto-approve

# Lose the state, with a copy kept first.
Copy-Item terraform.tfstate ..\rename-known-good.tfstate
Remove-Item terraform.tfstate, terraform.tfstate.backup -ErrorAction SilentlyContinue
tofu plan
Get-Content out\greeting.txt

# Recover.
Copy-Item ..\rename-known-good.tfstate terraform.tfstate
tofu plan
```

**Check.** The rename plan is not a no-op: `random_pet.server will be destroyed (because random_pet.server is not in configuration)`, `random_pet.web will be created`, and `local_file.greeting must be replaced` because the new pet has a different name. `Plan: 2 to add, 0 to change, 2 to destroy.` For a server that would be a destroy and rebuild caused by a tidy-up. With the `moved` block the plan reads `random_pet.server has moved to random_pet.web` and `Plan: 0 to add, 0 to change, 0 to destroy.` After you delete the state the plan says `local_file.greeting will be created` and `random_pet.web will be created`, `Plan: 2 to add`, although both already exist: with the map gone, OpenTofu believes nothing exists, and an apply would write a new pet name over the file. Restoring the copy makes the next plan report no changes again. Importing is not an option here: I tried `tofu import` on both resource types and both answered `Resource Import Not Implemented`; whether a type supports import is up to its provider. The `.backup` file written by an apply is the state from before that apply, so after a single apply it can be missing or one change behind; a copy you took on purpose is better.

**Undo.** `tofu destroy -auto-approve` removes the files; then delete the folder and `rename-known-good.tfstate`.

### Exercise 9: import, `state rm` and `removed`

**Predict.** If you tell OpenTofu to forget a resource with `state rm`, what will the next plan want to do? Which command previews an import before it changes anything?

**Do.** `random_id` is one of the few local resource types that supports import, so it can stand in for a real object you want to adopt. The files are split so you can add and remove pieces by file.

```bash
mkdir -p ~/tofu-scratch/plans/import && cd ~/tofu-scratch/plans/import
cat > main.tf <<'EOF'
terraform {
  required_providers {
    random = { source = "hashicorp/random", version = "~> 3.6" }
  }
}

resource "terraform_data" "anchor" {
  input = "x"
}
EOF
cat > ticket.tf <<'EOF'
resource "random_id" "ticket" {
  byte_length = 4
}
EOF
tofu init
tofu apply -auto-approve
ID=$(tofu state show -no-color random_id.ticket | awk '/b64_url/ {gsub(/"/,"",$3); print $3}')
echo "the object's id is: $ID"
```

The id is what a real adoption needs (for a cloud object, its id from the console or the provider's documentation). Now make OpenTofu forget the object and see what a plan thinks:

```bash
tofu state rm random_id.ticket
ls
tofu plan
```

Now adopt it again with an `import` block:

```bash
cat > import.tf <<EOF
import {
  to = random_id.ticket
  id = "$ID"
}
EOF
cat import.tf
tofu plan
tofu apply -auto-approve
tofu plan -detailed-exitcode; echo "exit=$?"
```

Last, stop managing it without destroying it, using a `removed` block:

```bash
rm import.tf ticket.tf
cat > removed.tf <<'EOF'
removed {
  from = random_id.ticket

  lifecycle {
    destroy = false
  }
}
EOF
tofu plan
tofu apply -auto-approve
tofu state list
```

```powershell
New-Item -ItemType Directory -Force "$HOME\tofu-scratch\plans\import" | Out-Null
Set-Location "$HOME\tofu-scratch\plans\import"
@'
terraform {
  required_providers {
    random = { source = "hashicorp/random", version = "~> 3.6" }
  }
}

resource "terraform_data" "anchor" {
  input = "x"
}
'@ | Set-Content -Encoding utf8NoBOM main.tf
@'
resource "random_id" "ticket" {
  byte_length = 4
}
'@ | Set-Content -Encoding utf8NoBOM ticket.tf
tofu init
tofu apply -auto-approve
$id = (tofu state show -no-color random_id.ticket | Select-String 'b64_url\s+=\s+"([^"]+)"').Matches[0].Groups[1].Value
"the object's id is: $id"
tofu state rm random_id.ticket
Get-ChildItem
tofu plan
@"
import {
  to = random_id.ticket
  id = "$id"
}
"@ | Set-Content -Encoding utf8NoBOM import.tf
tofu plan
tofu apply -auto-approve
tofu plan -detailed-exitcode; "exit=$LASTEXITCODE"
Remove-Item import.tf, ticket.tf
@'
removed {
  from = random_id.ticket

  lifecycle {
    destroy = false
  }
}
'@ | Set-Content -Encoding utf8NoBOM removed.tf
tofu plan
tofu apply -auto-approve
tofu state list
```

**Check.** `state rm` prints `Removed random_id.ticket` and writes a timestamped backup file next to the state (the `ls` shows it). The plan now says `random_id.ticket will be created`: the object still "exists" (random ids exist only as values) but OpenTofu forgot it, so it wants to make another, different one. With the import block the plan says `random_id.ticket will be imported`, shows the attributes, and ends `Plan: 1 to import, 0 to add, 0 to change, 0 to destroy.` After the apply, `Apply complete! Resources: 1 imported` and the next plan exits `0`. With the `removed` block the plan says the resource "will be removed from the OpenTofu state but will not be destroyed", and the apply says `1 forgotten`; `state list` shows only `terraform_data.anchor`. In a real cloud account the forgotten object keeps running and billing, and nothing tracks it any more, so a `removed` block with `destroy = false` is a deliberate hand-off, not a clean-up.

**Undo.** `tofu destroy -auto-approve`, then delete the folder.

### Exercise 10: lifecycle seat belts, and `-target`

**Predict.** What will OpenTofu do with a plan that would destroy a resource marked `prevent_destroy`? And after an apply restricted with `-target`, will a normal plan afterward be a no-op?

**Do.**

```bash
mkdir -p ~/tofu-scratch/plans/life && cd ~/tofu-scratch/plans/life
cat > main.tf <<'EOF'
terraform {
  required_providers {
    local = { source = "hashicorp/local", version = "~> 2.5" }
  }
}

variable "precious_text" {
  type    = string
  default = "do not lose me"
}

variable "release" {
  type    = string
  default = "r1"
}

variable "other_input" {
  type    = string
  default = "unrelated"
}

resource "local_file" "precious" {
  filename             = "${path.module}/out/precious.txt"
  content              = "${var.precious_text}\n"
  file_permission      = "0644"
  directory_permission = "0755"

  lifecycle {
    prevent_destroy = true
  }
}

resource "terraform_data" "svc" {
  triggers_replace = [var.release]

  lifecycle {
    create_before_destroy = true
  }
}

resource "terraform_data" "other" {
  input = var.other_input
}
EOF
tofu init
tofu apply -auto-approve
printf 'precious_text = "changed"\n' > terraform.tfvars
tofu plan; echo "exit=$?"
printf 'release = "r2"\n' > terraform.tfvars
tofu plan
tofu apply -auto-approve
printf 'release = "r3"\nother_input = "edited"\n' > terraform.tfvars
tofu plan -target=terraform_data.other
tofu apply -target=terraform_data.other -auto-approve
tofu plan
```

```powershell
New-Item -ItemType Directory -Force "$HOME\tofu-scratch\plans\life" | Out-Null
Set-Location "$HOME\tofu-scratch\plans\life"
@'
terraform {
  required_providers {
    local = { source = "hashicorp/local", version = "~> 2.5" }
  }
}

variable "precious_text" {
  type    = string
  default = "do not lose me"
}

variable "release" {
  type    = string
  default = "r1"
}

variable "other_input" {
  type    = string
  default = "unrelated"
}

resource "local_file" "precious" {
  filename             = "${path.module}/out/precious.txt"
  content              = "${var.precious_text}\n"
  file_permission      = "0644"
  directory_permission = "0755"

  lifecycle {
    prevent_destroy = true
  }
}

resource "terraform_data" "svc" {
  triggers_replace = [var.release]

  lifecycle {
    create_before_destroy = true
  }
}

resource "terraform_data" "other" {
  input = var.other_input
}
'@ | Set-Content -Encoding utf8NoBOM main.tf
tofu init
tofu apply -auto-approve
'precious_text = "changed"' | Set-Content -Encoding utf8NoBOM terraform.tfvars
tofu plan; "exit=$LASTEXITCODE"
'release = "r2"' | Set-Content -Encoding utf8NoBOM terraform.tfvars
tofu plan
tofu apply -auto-approve
"release = `"r3`"`nother_input = `"edited`"" | Set-Content -Encoding utf8NoBOM terraform.tfvars
tofu plan '-target=terraform_data.other'
tofu apply '-target=terraform_data.other' -auto-approve
tofu plan
```

**Check.** First plan: a replacement is needed for `local_file.precious` (the file's content forces it), and the plan ends with `Error: Resource instance cannot be destroyed`, naming `prevent_destroy`; exit `1`. The error is the guard working. Second plan (`release = "r2"`): the replacement symbol is `+/-` and the legend says `create replacement and then destroy`; the apply log shows `terraform_data.svc: Creating...` and `Creation complete` *before* `terraform_data.svc (deposed object ...): Destroying...`. The old object is called "deposed" while it waits to be removed. Third: with `-target`, OpenTofu prints `Warning: Resource targeting is in effect` and says the options "are not for routine use". After the targeted apply, the plain `tofu plan` is **not** empty: it still wants to replace `terraform_data.svc` (the `r3` change that the targeted apply skipped). That unapplied change was easy to miss, which is the documented risk of routine targeting.

**Undo.** Remove the guard so the folder can be destroyed: edit `main.tf`, delete the `lifecycle { prevent_destroy = true }` block from `local_file.precious`, then `tofu destroy -auto-approve`. (With the guard in place the destroy fails, which is the point of it.) Delete the folder.
