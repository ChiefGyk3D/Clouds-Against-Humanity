# OpenTofu from zero, part 2: Exercises 3 to 6

<!-- BEGIN GENERATED PAGE CONTENTS: rewritten from the page's own headings by scripts/gen_wiki_nav.py; edit the headings, not this block -->
**On this page:**

- [Hands-on: exercises 3 to 6 (from the Hands-on section of the original page)](#hands-on-exercises-3-to-6-from-the-hands-on-section-of-the-original-page)
  - [Exercise 3: read the plan symbols](#exercise-3-read-the-plan-symbols)
  - [Exercise 4: the state file, and why it can hold secrets](#exercise-4-the-state-file-and-why-it-can-hold-secrets)
  - [Exercise 5: count against for_each](#exercise-5-count-against-for_each)
  - [Exercise 6: a module, and a test with a mock provider](#exercise-6-a-module-and-a-test-with-a-mock-provider)
<!-- END GENERATED PAGE CONTENTS -->

Part 2 of 4 of [OpenTofu from zero: init, plan, apply, destroy](OpenTofu-From-Zero.md): Exercises 3 to 6: the plan symbols, the state file, count against for_each, and a module with a mock-provider test.

## Hands-on: exercises 3 to 6 (from the Hands-on section of the original page)

### Exercise 3: read the plan symbols

**Predict.** For each of the following, write down the symbol you expect and the summary line before you run it: (a) change `label` from `a` to `b`; (b) change `greeting` to `bye`; (c) change `release` from 1 to 2; (d) set `copies` to 1.

**Do.** The `first` folder is empty of resources after [Exercise 2](OpenTofu-From-Zero-Part-1-Concepts-Install-and-Exercises-1-and-2.md#exercise-2-your-first-init-fmt-validate-plan-apply-destroy), so build it again, then plan each change one at a time. `plan` never changes anything, so you can try them all.

```bash
cd "$HOME/cah-tofu-lab/first"
tofu apply -auto-approve > /dev/null
tofu plan -no-color -var label=b       | grep -E '^(Plan:|  # )'
tofu plan -no-color -var greeting=bye  | grep -E '^(Plan:|  # )'
tofu plan -no-color -var release=2     | grep -E '^(Plan:|  # )'
tofu plan -no-color -var copies=1      | grep -E '^(Plan:|  # )'
tofu plan -no-color -var greeting=bye  | grep -B2 -A6 'forces replacement'
```

PowerShell (est.):

```powershell
Set-Location "$HOME\cah-tofu-lab\first"
tofu apply -auto-approve | Out-Null
foreach ($v in 'label=b','greeting=bye','release=2','copies=1') {
  "--- $v"
  tofu plan -no-color -var $v | Select-String '^(Plan:|  # )'
}
tofu plan -no-color -var greeting=bye | Select-String -Context 2,6 'forces replacement'
```

(`-auto-approve` is acceptable here because it is your scratch folder and the plan is the one you just read in [Exercise 2](OpenTofu-From-Zero-Part-1-Concepts-Install-and-Exercises-1-and-2.md#exercise-2-your-first-init-fmt-validate-plan-apply-destroy). `-no-color` stops the tool from adding color codes that would break the `grep`; use it whenever you filter OpenTofu's output.)

**Check.** What I got on 2026-10-22, trimmed:

```text
(a)  # terraform_data.tag will be updated in-place
     Plan: 0 to add, 1 to change, 0 to destroy.
(b)  # data.local_file.readback will be read during apply
     # (depends on a resource or a module with changes pending)
     # local_file.note[0] must be replaced
     # local_file.note[1] must be replaced
     Plan: 2 to add, 0 to change, 2 to destroy.
(c)  # terraform_data.tag must be replaced
     Plan: 1 to add, 0 to change, 1 to destroy.
(d)  # data.local_file.readback will be read during apply
     # (depends on a resource or a module with changes pending)
     # local_file.note[1] will be destroyed
     # (because index [1] is out of range for count)
     Plan: 0 to add, 0 to change, 1 to destroy.
```

The `data.local_file.readback` lines are the `<=` row of the symbol table: the data source is read again at apply time because the files it reads are changing. It is not counted in the `Plan:` line.

(a) is a `~`: changing `input` on `terraform_data` updates it where it stands. (b) is `-/+` twice: the `content` argument of `local_file` cannot change in place, and the plan prints `# forces replacement` beside it; "2 to add, 2 to destroy" is two replacements. (c) is `-/+` because `triggers_replace` exists to force a replacement when its value changes. (d) is a plain `-`.

Notice the summary lines in (a) and (b): the word "change" is in-place only. A replacement hides inside "add" and "destroy" counts that both went up by the same amount, which is the clue.

**Undo.**

```bash
tofu destroy -auto-approve -no-color | tail -1
tofu state list | wc -l
```

PowerShell (est.): `tofu destroy -auto-approve -no-color | Select-Object -Last 1; @(tofu state list).Count`

Expect `Destroy complete! Resources: 4 destroyed.` and `0`. Leave the folder for Exercise 4.

### Exercise 4: the state file, and why it can hold secrets

**Predict.** If I mark a password `sensitive`, will it be missing from the state file?

**Do.** Add a second file to the same folder, build, and look in three places: the screen, `tofu state show`, and the file itself. The password is a random string made on your computer; it protects nothing.

```bash
cd "$HOME/cah-tofu-lab/first"
cat > secret.tf <<'HCL'
resource "random_password" "demo" {
  length = 16
}

output "demo_password" {
  value     = random_password.demo.result
  sensitive = true
}
HCL
tofu apply -no-color -auto-approve | grep -E 'demo|Apply'
tofu state list
tofu state show random_password.demo | head -6
ls -l terraform.tfstate
grep -m1 '"result"' terraform.tfstate | sed 's/: "[^"]*"/: "<hidden here, visible in the file>"/'
```

PowerShell (est.):

```powershell
Set-Location "$HOME\cah-tofu-lab\first"
@'
resource "random_password" "demo" {
  length = 16
}

output "demo_password" {
  value     = random_password.demo.result
  sensitive = true
}
'@ | Set-Content -Path secret.tf -Encoding utf8NoBOM
tofu apply -no-color -auto-approve | Select-String 'demo|Apply'
tofu state list
tofu state show random_password.demo | Select-Object -First 6
Get-Item terraform.tfstate | Select-Object Name, Length
(Select-String -Path terraform.tfstate -Pattern '"result"' | Select-Object -First 1).Line -replace ': "[^"]*"', ': "<hidden here, visible in the file>"'
```

**Check.**

- The apply output shows `demo_password = <sensitive>` (and in the plan, `(sensitive value)`): OpenTofu hides it **on screen**.
- `tofu state list` shows six addresses: the five resources, including `random_password.demo`, and the data source. `state show` prints `bcrypt_hash = (sensitive value)`: the command also hides it.
- `terraform.tfstate` is a few kilobytes and, searched directly, has a line `"result": "..."` holding the 16 characters in plain text. The `sed` and `-replace` above print the line with the value blanked on purpose, so you see the shape without copying the secret into your terminal history. Open the file in an editor if you want to see it; it is yours and random.
- Also `"sensitive_attributes"` entries in the file mark which values the tool hides on screen. That list is a display hint, not encryption.

So the answer to Predict is no: `sensitive = true` controls what is printed, not what is stored. That is exactly why the state is kept out of git (this repository's `.gitignore` excludes it) and kept in a store with access control and logging when real passwords are in it.

**Undo.**

```bash
tofu destroy -no-color -auto-approve | tail -1
rm secret.tf
```

PowerShell (est.): `tofu destroy -no-color -auto-approve | Select-Object -Last 1; Remove-Item secret.tf`

Expect `Destroy complete! Resources: 5 destroyed.` The `.tfstate` file now lists no resources, but old values may linger in `terraform.tfstate.backup`; the scratch folder is deleted at the end, which removes those too.

### Exercise 5: count against for_each

**Predict.** A list holds `alpha`, `bravo`, `charlie`. You remove `alpha`. How many copies will the `count` version touch? How many will the `for_each` version touch?

**Do.**

```bash
mkdir -p "$HOME/cah-tofu-lab/copies" && cd "$HOME/cah-tofu-lab/copies"
cat > main.tf <<'HCL'
terraform {
  required_providers {
    local = { source = "hashicorp/local", version = "~> 2.5" }
  }
}

variable "names" {
  type    = list(string)
  default = ["alpha", "bravo", "charlie"]
}

# count: copies are numbered 0, 1, 2 in list order
resource "local_file" "by_count" {
  count    = length(var.names)
  filename = "${path.module}/out/count-${var.names[count.index]}.txt"
  content  = "${var.names[count.index]}\n"
}

# for_each: copies are named by their key
resource "local_file" "by_key" {
  for_each = toset(var.names)
  filename = "${path.module}/out/key-${each.key}.txt"
  content  = "${each.key}\n"
}
HCL
tofu init > /dev/null
tofu apply -no-color -auto-approve | tail -1
tofu state list
tofu plan -no-color -var 'names=["bravo","charlie"]' | grep -E '^(Plan:|  # )'
```

PowerShell (est.): create `main.tf` with a here-string as in [Exercise 2](OpenTofu-From-Zero-Part-1-Concepts-Install-and-Exercises-1-and-2.md#exercise-2-your-first-init-fmt-validate-plan-apply-destroy) (the same HCL), then:

```powershell
tofu init | Out-Null
tofu apply -no-color -auto-approve | Select-Object -Last 1
tofu state list
tofu plan -no-color -var 'names=["bravo","charlie"]' | Select-String '^(Plan:|  # )'
```

If PowerShell mangles the quotes in the `-var` value, put the list in a file named `drop.tfvars` containing `names = ["bravo", "charlie"]` and use `-var-file=drop.tfvars` instead (est.).

**Check.** On 2026-10-22 the state listed `by_count[0..2]` and `by_key["alpha"|"bravo"|"charlie"]`, and the plan said:

```text
  # local_file.by_count[0] must be replaced
  # local_file.by_count[1] must be replaced
  # local_file.by_count[2] will be destroyed
  # local_file.by_key["alpha"] will be destroyed
Plan: 2 to add, 0 to change, 4 to destroy.
```

Removing `alpha` made `count` replace two copies it did not need to touch (position 0 was `alpha`, now it is `bravo`, and so on) and destroy the last one. `for_each` removed exactly `alpha`. In a real stack, "replace" can mean a server rebuilt and its data lost; this is the practical reason to prefer `for_each` for lists that change.

**Undo.** `tofu destroy -no-color -auto-approve | tail -1` (PowerShell: `... | Select-Object -Last 1`). Expect `Destroy complete! Resources: 6 destroyed.`

### Exercise 6: a module, and a test with a mock provider

**Predict.** If `tofu test` plans a module with a mock provider, will a file appear in `out`?

**Do.** Write a module with one resource, call it twice, then test it.

```bash
mkdir -p "$HOME/cah-tofu-lab/modlab/modules/note" "$HOME/cah-tofu-lab/modlab/tests"
cd "$HOME/cah-tofu-lab/modlab"
cat > modules/note/main.tf <<'HCL'
terraform {
  required_providers {
    local = { source = "hashicorp/local", version = "~> 2.5" }
  }
}

variable "name" {
  type = string
}

resource "local_file" "this" {
  filename = "${path.root}/out/${var.name}.txt"
  content  = "note: ${var.name}\n"
}

output "path" {
  value = local_file.this.filename
}
HCL
cat > main.tf <<'HCL'
variable "second_name" {
  type    = string
  default = "second"
  validation {
    condition     = can(regex("^[a-z]+$", var.second_name))
    error_message = "second_name must be lower-case letters only."
  }
}

module "first" {
  source = "./modules/note"
  name   = "first"
}

module "second" {
  source = "./modules/note"
  name   = var.second_name
}

output "paths" {
  value = [module.first.path, module.second.path]
}
HCL
cat > tests/note.tftest.hcl <<'HCL'
mock_provider "local" {}

run "paths_are_named_after_the_module_inputs" {
  command = plan
  assert {
    condition     = module.first.path == "./out/first.txt"
    error_message = "first note should land in out/first.txt"
  }
  assert {
    condition     = module.second.path == "./out/second.txt"
    error_message = "second note should land in out/second.txt"
  }
}

run "an_upper_case_name_is_rejected" {
  command = plan
  variables {
    second_name = "LOUD"
  }
  expect_failures = [var.second_name]
}
HCL
tofu init > /dev/null
tofu test
ls out 2>&1
tofu apply -no-color -auto-approve | tail -6
```

PowerShell (est.): create the three files with here-strings exactly as in [Exercise 2](OpenTofu-From-Zero-Part-1-Concepts-Install-and-Exercises-1-and-2.md#exercise-2-your-first-init-fmt-validate-plan-apply-destroy) (same HCL, paths `modules\note\main.tf`, `main.tf`, `tests\note.tftest.hcl`; create the folders with `New-Item -ItemType Directory -Force`), then:

```powershell
tofu init | Out-Null
tofu test
Get-ChildItem out -ErrorAction SilentlyContinue
tofu apply -no-color -auto-approve | Select-Object -Last 6
```

(`path.root` is the root module's folder as OpenTofu reports it; for the root module it is a relative `.` on 1.12.6, which is why the test compares against `./out/first.txt`. If your version reports an absolute path, change the two expected strings to match what the failure message prints.)

**Check.** `tofu test` prints each run as `pass` and ends `Success! 2 passed, 0 failed.` Then `ls out` reports that `out` does not exist: the mock provider replaced `local`, so the test made no file. The `apply` afterward is the real thing: `Apply complete! Resources: 2 added`, and it prints the two paths (`./out/first.txt` and `./out/second.txt`). The second test run passes **because** the bad input fails: change `expect_failures` to something else and it would fail with "Missing expected failure".

Two lessons here. The module is the unit you test; and the test checks the plan's promises (names, counts, guard rails) without any real resource, which is why this repository's CI can test every stack with no cloud credentials.

**Undo.** `tofu destroy -no-color -auto-approve | tail -1` (PowerShell: `| Select-Object -Last 1`). Expect `Destroy complete! Resources: 2 destroyed.`
