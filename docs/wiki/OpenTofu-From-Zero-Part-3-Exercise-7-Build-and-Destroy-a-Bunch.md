# OpenTofu from zero, part 3: Exercise 7, build and destroy a bunch

Part 3 of 4 of [OpenTofu from zero: init, plan, apply, destroy](OpenTofu-From-Zero.md): Exercise 7, the centerpiece: build and destroy a bunch, and the optional own-account pointer.

## Hands-on: exercise 7 (from the Hands-on section of the original page)

### Exercise 7 (centerpiece): build and destroy a bunch

This is the habit that makes IaC safe to use: build, look, preview the destroy, destroy, **prove** nothing is left. You will do it ten times, then do a run where the inputs change between applies.

**Predict.** After each destroy, how many resources should `tofu state list` show? What will the destroy preview say for a four-resource build? In the changing-input run, which of these three changes will be a `~`: a different `label`, a different `greeting`, a different `release`?

**Do.** Save the script, read it (it is short, and you should read any script before running it), then run it. It makes one fresh folder per cycle under the lab folder, keeps one shared download cache so providers are fetched once, and stops with an error the moment a state is not empty.

```bash
cat > "$HOME/cah-tofu-lab/bunch.sh" <<'SH'
#!/usr/bin/env bash
# Build and destroy a bunch: N full cycles in scratch folders, state counted after each.
set -euo pipefail

LAB="${1:?usage: bunch.sh LAB_DIR [CYCLES]}"
CYCLES="${2:-10}"
export TF_PLUGIN_CACHE_DIR="$LAB/plugin-cache"   # download each provider once, reuse it
export TF_IN_AUTOMATION=1                        # quieter, script-friendly output
mkdir -p "$TF_PLUGIN_CACHE_DIR"

write_config() {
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
}

variable "label" {
  type    = string
  default = "a"
}

variable "release" {
  type    = number
  default = 1
}

resource "random_pet" "name" {
  length = 2
}

resource "local_file" "note" {
  count    = 2
  filename = "${path.module}/out/note-${count.index}.txt"
  content  = "${var.greeting} from ${random_pet.name.id}\n"
}

resource "terraform_data" "tag" {
  input            = var.label
  triggers_replace = [var.release]
}
HCL
}

# Count what the state file tracks. An empty state prints nothing, so wc gives 0.
count_state() { tofu state list 2>/dev/null | wc -l | tr -d ' '; }

pass=0
for i in $(seq 1 "$CYCLES"); do
  dir="$LAB/cycle-$i"; mkdir -p "$dir"; cd "$dir"; write_config
  tofu init -input=false -no-color > init.log
  tofu apply -auto-approve -input=false -no-color -var "greeting=run-$i" > apply.log
  built=$(count_state)
  # Preview before every destroy: this is the habit. Read it, then destroy.
  preview=$(tofu plan -destroy -input=false -no-color | grep '^Plan:')
  tofu destroy -auto-approve -input=false -no-color > destroy.log
  left=$(count_state)
  echo "cycle $i: built=$built | preview: $preview | left after destroy=$left"
  if [ "$left" -ne 0 ]; then echo "STATE NOT EMPTY in $dir" >&2; exit 1; fi
  pass=$((pass + 1))
done
echo "OK: $pass of $CYCLES cycles ended with an empty state."

# The changing-input run: one change at a time, read each plan, apply, repeat.
dir="$LAB/change-run"; mkdir -p "$dir"; cd "$dir"; write_config
tofu init -input=false -no-color > init.log
tofu apply -auto-approve -input=false -no-color > apply.log
VARS=()    # each change is kept, so each plan differs from the last by exactly one thing
for change in "label=b" "greeting=bye" "release=2"; do
  VARS+=(-var "$change")
  echo "--- change: $change"
  tofu plan -input=false -no-color "${VARS[@]}" | grep -E '^(Plan:|  # )' || true
  tofu apply -auto-approve -input=false -no-color "${VARS[@]}" > /dev/null
done
tofu plan -destroy -input=false -no-color "${VARS[@]}" | grep '^Plan:'
tofu destroy -auto-approve -input=false -no-color "${VARS[@]}" > destroy.log
left=$(count_state)
echo "change-run: state left after destroy=$left"
if [ "$left" -ne 0 ]; then echo "STATE NOT EMPTY in $dir" >&2; exit 1; fi
SH
chmod +x "$HOME/cah-tofu-lab/bunch.sh"
"$HOME/cah-tofu-lab/bunch.sh" "$HOME/cah-tofu-lab/bunch" 10
```

PowerShell (est.), same loop in PowerShell 7. Two steps: save the configuration as a template file, then save and run the script (a here-string cannot contain another one, so the script copies the template).

```powershell
New-Item -ItemType Directory -Force -Path "$HOME\cah-tofu-lab" | Out-Null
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
}

variable "label" {
  type    = string
  default = "a"
}

variable "release" {
  type    = number
  default = 1
}

resource "random_pet" "name" {
  length = 2
}

resource "local_file" "note" {
  count    = 2
  filename = "${path.module}/out/note-${count.index}.txt"
  content  = "${var.greeting} from ${random_pet.name.id}\n"
}

resource "terraform_data" "tag" {
  input            = var.label
  triggers_replace = [var.release]
}

'@ | Set-Content -Path "$HOME\cah-tofu-lab\template.tf" -Encoding utf8NoBOM

@'
# Build and destroy a bunch: N full cycles in scratch folders, state counted after each.
param(
  [Parameter(Mandatory)][string]$Lab,
  [int]$Cycles = 10
)
$ErrorActionPreference = 'Stop'

$env:TF_PLUGIN_CACHE_DIR = Join-Path $Lab 'plugin-cache'   # download each provider once
$env:TF_IN_AUTOMATION = '1'                                # quieter, script-friendly output
New-Item -ItemType Directory -Force -Path $env:TF_PLUGIN_CACHE_DIR | Out-Null
$template = Join-Path (Split-Path $Lab -Parent) 'template.tf'

# Run tofu and stop the script if it exits non-zero (PowerShell does not do this by itself).
function Tofu {
  & tofu @args
  if ($LASTEXITCODE -ne 0) { throw "tofu $($args -join ' ') failed with exit code $LASTEXITCODE" }
}

# Count what the state file tracks. An empty state prints nothing, so the count is 0.
function Count-State { @(& tofu state list 2>$null).Count }

$pass = 0
foreach ($i in 1..$Cycles) {
  $dir = Join-Path $Lab "cycle-$i"
  New-Item -ItemType Directory -Force -Path $dir | Out-Null
  Set-Location $dir
  Copy-Item $template main.tf
  Tofu init -input=false -no-color | Out-File init.log
  Tofu apply -auto-approve -input=false -no-color -var "greeting=run-$i" | Out-File apply.log
  $built = Count-State
  # Preview before every destroy: this is the habit. Read it, then destroy.
  $preview = (Tofu plan -destroy -input=false -no-color | Select-String '^Plan:').Line
  Tofu destroy -auto-approve -input=false -no-color | Out-File destroy.log
  $left = Count-State
  Write-Host "cycle ${i}: built=$built | preview: $preview | left after destroy=$left"
  if ($left -ne 0) { throw "STATE NOT EMPTY in $dir" }
  $pass++
}
Write-Host "OK: $pass of $Cycles cycles ended with an empty state."

# The changing-input run: one change at a time, read each plan, apply, repeat.
$dir = Join-Path $Lab 'change-run'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
Set-Location $dir
Copy-Item $template main.tf
Tofu init -input=false -no-color | Out-File init.log
Tofu apply -auto-approve -input=false -no-color | Out-File apply.log
$vars = @()   # each change is kept, so each plan differs from the last by exactly one thing
foreach ($change in 'label=b', 'greeting=bye', 'release=2') {
  $vars += '-var', $change
  Write-Host "--- change: $change"
  Tofu plan -input=false -no-color @vars | Select-String '^(Plan:|  # )' | ForEach-Object { $_.Line }
  Tofu apply -auto-approve -input=false -no-color @vars | Out-Null
}
Tofu plan -destroy -input=false -no-color @vars | Select-String '^Plan:' | ForEach-Object { $_.Line }
Tofu destroy -auto-approve -input=false -no-color @vars | Out-File destroy.log
$left = Count-State
Write-Host "change-run: state left after destroy=$left"
if ($left -ne 0) { throw "STATE NOT EMPTY in $dir" }
'@ | Set-Content -Path "$HOME\cah-tofu-lab\bunch.ps1" -Encoding utf8NoBOM

& "$HOME\cah-tofu-lab\bunch.ps1" -Lab "$HOME\cah-tofu-lab\bunch" -Cycles 10
```

**Check.** The whole run, including the one-time provider download, took about 30 seconds on 2026-10-22. Output, trimmed to cycles 1, 10 and the end:

```text
cycle 1: built=4 | preview: Plan: 0 to add, 0 to change, 4 to destroy. | left after destroy=0
...
cycle 10: built=4 | preview: Plan: 0 to add, 0 to change, 4 to destroy. | left after destroy=0
OK: 10 of 10 cycles ended with an empty state.
--- change: label=b
  # terraform_data.tag will be updated in-place
Plan: 0 to add, 1 to change, 0 to destroy.
--- change: greeting=bye
  # local_file.note[0] must be replaced
  # local_file.note[1] must be replaced
Plan: 2 to add, 0 to change, 2 to destroy.
--- change: release=2
  # terraform_data.tag must be replaced
Plan: 1 to add, 0 to change, 1 to destroy.
Plan: 0 to add, 0 to change, 4 to destroy.
change-run: state left after destroy=0
```

What each part proves:

- Ten init, apply, destroy cycles, each in its own folder, each ending with the counter at `0` and the script stopping if it were not. "It said `Destroy complete`" is a claim; a count of zero from the state is evidence.
- The preview (`plan -destroy`) matched the build every time: four things built, four to destroy. If a preview ever lists something you did not expect, you stop. That habit is what saves you on a real stack.
- The changing-input run answers Predict: `label` is the `~` (in place), `greeting` is a double replacement, and `release` is a replacement because that is what `triggers_replace` is for.

Look in a cycle folder to see what the script left: `ls "$HOME/cah-tofu-lab/bunch/cycle-1"` (PowerShell: `Get-ChildItem`) shows `apply.log`, `destroy.log`, `init.log`, `main.tf`, the state files and an empty `out`. Open `destroy.log` and find the lines "Destroying..." and "Destruction complete".

What the counter cannot catch: a resource the state has **forgotten** is not in the count, so a destroy can report success while the real thing keeps running. With local files that is harmless; with servers it is a bill. Lesson I2 covers how that happens and how to recover.

**Undo.** The script already destroyed everything it built, and it counted to prove it. Delete its cycle folders:

```bash
cd "$HOME" && rm -rf "$HOME/cah-tofu-lab/bunch"
```

PowerShell (est.): `Set-Location $HOME; Remove-Item -Recurse -Force "$HOME\cah-tofu-lab\bunch"`

The rest of the lab is removed at the end of the next section, [Build it, break it, detect it, defend it](OpenTofu-From-Zero-Part-4-Build-Break-Defend-the-Checkpoint-and-Claims.md#build-it-break-it-detect-it-defend-it) in part 4. If you want to stop here, run the last command of that section now.

## Optional: your own account

This lesson stops short of a real cloud on purpose, because the first bill is the one you remember. When you are ready, lesson I4, [Build and destroy: a stack per service](Build-and-Destroy-Stack-Per-Service.md), repeats Exercise 7 against your own account with small, costed resources, one stack per service, and the cost and teardown steps come first on that page. The Spacelift side is lesson I3, [Spacelift from zero](Spacelift-From-Zero.md). Neither is needed to finish this page, and nothing here uses a Spacelift account.
