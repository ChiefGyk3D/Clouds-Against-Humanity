# Build and destroy a stack per service, part 3: exercises 5 to 8 and the cloud lab

<!-- BEGIN GENERATED PAGE CONTENTS: rewritten from the page's own headings by scripts/gen_wiki_nav.py; edit the headings, not this block -->
**On this page:**

- [Free path, continued: exercises 5 to 7 (from the Free path section of the original page)](#free-path-continued-exercises-5-to-7-from-the-free-path-section-of-the-original-page)
  - [Exercise 5: destroy in the wrong order, on purpose](#exercise-5-destroy-in-the-wrong-order-on-purpose)
  - [Exercise 6: a forgotten resource and an untagged one](#exercise-6-a-forgotten-resource-and-an-untagged-one)
  - [Exercise 7: read how this project pins its addresses (read-only)](#exercise-7-read-how-this-project-pins-its-addresses-read-only)
- [Optional: the same shape on your own cloud account](#optional-the-same-shape-on-your-own-cloud-account)
  - [Cost and teardown (read first)](#cost-and-teardown-read-first)
  - [The files](#the-files)
  - [Exercise 8: build and destroy the cloud set](#exercise-8-build-and-destroy-the-cloud-set)
<!-- END GENERATED PAGE CONTENTS -->

Part 3 of 4 of [Build and destroy a bunch: one stack per service](Build-and-Destroy-Stack-Per-Service.md): Exercises 5 to 7 (wrong order, a forgotten resource, golden addresses), then the optional cloud lab with Exercise 8.

Previous: [The PowerShell lab and exercises 1 to 4](Build-and-Destroy-Stack-Per-Service-Part-2-The-PowerShell-Lab-and-Exercises-1-to-4.md) / Next: [Spacelift, break and defend, and the claims register](Build-and-Destroy-Stack-Per-Service-Part-4-Spacelift-Break-Detect-Defend-and-Claims.md)

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: the free lab was run on Linux; the cloud lab was only validated, never applied; PowerShell was not run.** On **2026-10-22** the author ran the whole free lab on Linux with OpenTofu 1.12.6 (the version CI pins) and the `hashicorp/local` provider 2.9.1: five full build-and-destroy cycles, each ending with a checker that found every state empty, plus the wrong-order and forgotten-resource exercises ([Exercise 5](Build-and-Destroy-Stack-Per-Service-Part-3-Exercises-5-to-8-and-the-Cloud-Lab.md#exercise-5-destroy-in-the-wrong-order-on-purpose) and [Exercise 6](Build-and-Destroy-Stack-Per-Service-Part-3-Exercises-5-to-8-and-the-Cloud-Lab.md#exercise-6-a-forgotten-resource-and-an-untagged-one)); the output shown is from that run, trimmed. The cloud lab's five stacks were checked with `tofu init` and `tofu validate` against the `digitalocean/digitalocean` provider 2.106.0 (a schema check: no token, no API call, nothing created), so their argument names are right, but **nothing in them was ever applied**. Expect to fix something. The PowerShell scripts were written from Microsoft's and OpenTofu's documentation and **were not run** (there was no Windows machine): treat every PowerShell line as **est.** Vendor facts come from the pages listed in the [claims register](Build-and-Destroy-Stack-Per-Service-Part-4-Spacelift-Break-Detect-Defend-and-Claims.md#claims-register), read on **2026-10-22**. Nothing here was run against this project's own stacks, which are locked.
> **Prerequisites.** The three earlier lessons of the track: [OpenTofu from zero](OpenTofu-From-Zero.md) (init, plan, apply, destroy), [Plans, state, drift and recovery](Plans-State-Drift-and-Recovery.md) and [Spacelift from zero](Spacelift-From-Zero.md). If you want less first, [What is infrastructure as code](What-Is-Infrastructure-as-Code.md) and [OpenTofu, stacks and modules](OpenTofu-Stacks-and-Modules.md) cover the minimum (provider, resource, plan, apply, state, stack). Also useful: [The terminal and your first script](Terminal-and-Your-First-Script.md) and [Teardown checklist](Teardown-Checklist.md). The free lab needs OpenTofu 1.8 or newer, a terminal and a few megabytes of disk; no account, no money. About 60 minutes of reading and 90 minutes for the free lab (est.); the optional cloud lab adds about an hour (est.) and uses your own account.

## Free path, continued: exercises 5 to 7 (from the Free path section of the original page)

### Exercise 5: destroy in the wrong order, on purpose

**Predict.** If you destroy `00-tag` first while the other four exist, what do you expect when you then run the normal destroy? Which stacks will fail, and which will not?

**Do.**

```bash
cd ~/iac4-lab
./lab.sh build > /dev/null
tofu -chdir=stacks/00-tag destroy -auto-approve -no-color | tail -1
./lab.sh destroy
./lab.sh check; echo "exit=$?"
```

```powershell
Set-Location $HOME\iac4-lab
.\lab.ps1 build | Out-Null
tofu -chdir=stacks/00-tag destroy -auto-approve -no-color | Select-Object -Last 1
.\lab.ps1 destroy
.\lab.ps1 check; "exit=$LASTEXITCODE"
```

**Check.** The first command succeeds (`Destroy complete! Resources: 1 destroyed.`). Then the normal destroy fails for the four consumers, one after another:

```text
== destroy 40-server-b
Error: Unsupported attribute
Error: Error in function call
destroy failed at 40-server-b
...
== destroy 00-tag
Destroy complete! Resources: 0 destroyed.
```

and the check ends `CHECK FAILED: something remains` with exit 1, showing 2, 3, 4 and 4 items still in the four consumer states and 4 files left. The error, in full, is that `data.terraform_remote_state.up["00-tag"].outputs is object with no attributes`: the producer no longer publishes the tag, and the consumers cannot plan anything, including their own destruction. In a real cloud, the failure would usually come earlier and from the provider, and the cure is the same.

**Undo (recovery).** Put the producer back, then destroy properly. The build is safe to repeat; it recreates `00-tag` and leaves the rest as they are:

```bash
./lab.sh build > /dev/null
./lab.sh destroy
./lab.sh check; echo "exit=$?"
```

```powershell
.\lab.ps1 build | Out-Null
.\lab.ps1 destroy
.\lab.ps1 check; "exit=$LASTEXITCODE"
```

The check passes again. Note what you did: you rebuilt in order so you could destroy in order. That is the standard recovery.

### Exercise 6: a forgotten resource and an untagged one

**Predict.** Suppose a destroy stops early and leaves `40-server-b` built, and somebody also creates one file by hand with no tag. Which of the two does a tag-based search find? Which does the whole-folder listing find?

**Do.**

```bash
cd ~/iac4-lab
./lab.sh build > /dev/null
tofu -chdir=stacks/30-server-a destroy -auto-approve -no-color | tail -1   # 30 only; 40 is "forgotten"
printf 'owner=someone\n' > world/handmade.txt                               # a resource nobody tagged
echo "--- tag search:"; grep -l '^tag=cah-lab$' world/*
echo "--- whole-folder audit:"; ./audit.sh; echo "audit exit=$?"
./lab.sh check | tail -3
```

```powershell
Set-Location $HOME\iac4-lab
.\lab.ps1 build | Out-Null
tofu -chdir=stacks/30-server-a destroy -auto-approve -no-color | Select-Object -Last 1
Set-Content .\world\handmade.txt 'owner=someone'
"--- tag search:"; Select-String -Path .\world\* -Pattern '^tag=cah-lab$' -List | ForEach-Object Path
"--- whole-folder audit:"; .\audit.ps1; "audit exit=$LASTEXITCODE"
.\lab.ps1 check | Select-Object -Last 3
```

**Check.** The tag search lists the four tagged files and **not** `handmade.txt`. The audit lists all five, and marks the last as `UNTAGGED  handmade.txt`; it exits 1 because anything left at all is a failure. `check` fails too. The lesson: a tag search proves "everything I tagged is gone" and nothing more. The untagged file was invisible to it.

**Undo.**

```bash
rm world/handmade.txt
./lab.sh destroy && ./lab.sh check
```

```powershell
Remove-Item .\world\handmade.txt
.\lab.ps1 destroy; .\lab.ps1 check
```

### Exercise 7: read how this project pins its addresses (read-only)

You need a clone of the repository for this one. It reads files and changes nothing.

**Predict.** If a pull request added one new resource to `stacks/00-foundation` and forgot to touch `docs/golden-addresses/00-foundation.json`, what would `scripts/plan_noop_check.py` say about a plan from that code?

**Do.** From the root of a clone:

```bash
python3 -I -c "import json; g=json.load(open('docs/golden-addresses/00-foundation.json')); print(len(g['addresses']), 'addresses'); print(*sorted(g['addresses']), sep='\n')"
python3 -I scripts/plan_noop_check.py --help | head -20
```

```powershell
python -I -c "import json; g=json.load(open('docs/golden-addresses/00-foundation.json')); print(len(g['addresses']), 'addresses'); print(*sorted(g['addresses']), sep='\n')"
python -I scripts/plan_noop_check.py --help | Select-Object -First 20
```

**Check.** You get the list of resource addresses stack 00 plans. The checker's header says it fails on any change that is not a no-op, on an address missing from the golden list, and on a golden address missing from the plan. So the answer to the predict question is: it would name the new address as not in the golden file. The pull request has to add it on purpose, and a reviewer sees that edit.

**Undo.** Nothing changed.

## Optional: the same shape on your own cloud account

> **Status of this path: the files validate against the provider's schema; nothing here was ever applied.** Run it expecting to fix something.

This path builds the same five boxes on DigitalOcean: a tag, a firewall attached by that tag, a private network, and two of the smallest droplets. It uses your own account and your own bill. It is optional, and the free path above teaches the same lesson.

### Cost and teardown (read first)

**Teardown first, in this order.** Write these down before you build anything.

```bash
cd ~/iac4-cloud && ./lab.sh destroy && ./lab.sh check        # the normal route
# If the stacks' state is lost and the check shows leftovers, use the tag (flags from the doctl reference):
doctl compute droplet delete --tag-name cah-lab-iac4 --force
doctl compute firewall list --format ID,Name                 # note the cah-lab-iac4 ID, then:
doctl compute firewall delete FIREWALL_ID --force
doctl vpcs list --format ID,Name                             # note the cah-lab-iac4-net ID, then:
doctl vpcs delete VPC_ID --force
doctl compute tag delete cah-lab-iac4 --force
```

```powershell
# est.: the cloud lab is Bash-first. On Windows, run lab.sh from WSL or Git Bash; these doctl lines are the same in PowerShell.
doctl compute droplet delete --tag-name cah-lab-iac4 --force
doctl compute firewall list --format ID,Name
doctl compute firewall delete FIREWALL_ID --force
doctl vpcs list --format ID,Name
doctl vpcs delete VPC_ID --force
doctl compute tag delete cah-lab-iac4 --force
```

(`FIREWALL_ID` and `VPC_ID` are placeholders for the IDs you read. Whether `--force` is accepted by the `firewall delete`, `vpcs delete` and `tag delete` commands should be confirmed with `--help` on your doctl version; est.)

**Prove nothing remains.** Use a read-only token. The `proof.sh` the setup script writes lists droplets, firewalls, VPCs and tags whose names start with `cah-lab-`, and also lists your volumes, snapshots and reserved addresses, which do not carry the lab's name; use a dedicated account or project, because any item in those three lists fails the proof until you explain or delete it. It **fails closed**: if `doctl` is missing or the token is rejected, it says the listing failed and exits 1, instead of printing zero. An API alternative, read-only: `GET https://api.digitalocean.com/v2/droplets?tag_name=cah-lab-iac4`, which per DigitalOcean's published API description needs the `tag:read` scope.

**Cost.** Computed from `docs/cost-prices.json` only (retrieved 2026-10-21 from DigitalOcean's sizes API) and DigitalOcean's pricing page (read 2026-10-22):

| Fact | Value | Where it comes from |
|---|---|---|
| Smallest droplet size in the file | `s-1vcpu-512mb-10gb`, $4 a month | `docs/cost-prices.json` |
| Next size | `s-1vcpu-1gb`, $6 a month, verified available in `tor1` on 2026-10-21 | `docs/cost-prices.json`, `docs/cost.md` |
| Billing unit | per second, minimum charge of 60 seconds or $0.01, whichever is higher | DigitalOcean pricing page |
| Monthly cap | usage capped at 672 hours (28 days) a month | DigitalOcean pricing page |
| Powered off | still billed; destroy to stop billing | DigitalOcean pricing page |
| Hourly rate | about monthly price divided by 672, so $4 gives about $0.006 an hour (**est.**: the hourly rate itself was not read) | derived |
| Firewall, tag, VPC | no line in `docs/cost.md` or the gate's price list; DigitalOcean's firewall page calls cloud firewalls "at no additional cost" | repository and DigitalOcean docs |

Region and size availability differ by account: the file lists `s-1vcpu-512mb-10gb`, but `docs/cost.md` only re-read five other sizes for `tor1`, so check yours first with `doctl compute size list` (read-only) and fall back to `s-1vcpu-1gb` if it is missing.

**Hard budget: $1.00 for the whole path.** The planned run is 2 droplets x 3 cycles x 30 minutes. Each droplet-run is billed at least the $0.01 minimum. The budget covers that run **and one forgotten day** (about $0.29, est.). A forgotten month would be $8.00 at $4 each, which is eight times the budget: the script prints it but does not count it as covered, because only the destroy, your calendar reminder and a spend alert cover that. Do not trust my arithmetic: this script recomputes it from the file in your clone, and refuses to say OK if the covered number is over budget or the size is not in the file.

```python
# budget.py: worst-case cost of the cloud lab, from the repository's own price file only.
# SPDX-License-Identifier: Apache-2.0
# Usage: python3 -I budget.py PRICES_JSON SIZE DROPLETS HOURS_EACH CYCLES BUDGET_USD
import json
import sys

path, size = sys.argv[1], sys.argv[2]
droplets, hours, cycles, budget = int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6])
with open(path, encoding="utf-8") as fh:
    prices = json.load(fh)["droplets"]
if size not in prices:
    sys.exit(f"STOP: {size} is not in {path}; no price read, no run")
monthly = float(prices[size])
hourly = monthly / 672  # est.: DigitalOcean caps bundled droplets at 672 hours; the hourly rate itself was not read
one_run = max(hours * hourly, 0.01)  # DigitalOcean's minimum charge is 60 seconds or $0.01, whichever is higher
planned = droplets * cycles * one_run
forgotten_day = droplets * 24 * hourly
forgotten_month = droplets * monthly
# The guard covers the planned run and one forgotten day. A forgotten month is shown, not allowed.
print(f"size {size}: ${monthly:.2f} a month (file), about ${hourly:.5f} an hour (est.)")
print(f"planned: {droplets} droplet(s) x {cycles} cycle(s) x {hours:g} h each: about ${planned:.3f} (est.)")
print(f"if you forget them for a day: about ${forgotten_day:.3f} (est.)")
print(f"if you forget them for a month: ${forgotten_month:.2f} (NOT covered by the budget: only destroying covers that)")
ok = max(planned, forgotten_day) <= budget
print(f"budget ${budget:.2f}:", "OK" if ok else "OVER, do not run")
sys.exit(0 if ok else 1)
```

```bash
python3 -I budget.py path/to/Clouds-Against-Humanity/docs/cost-prices.json s-1vcpu-512mb-10gb 2 0.5 3 1.00
```

```powershell
python -I budget.py path\to\Clouds-Against-Humanity\docs\cost-prices.json s-1vcpu-512mb-10gb 2 0.5 3 1.00
```

The output the author got on 2026-10-22:

```text
size s-1vcpu-512mb-10gb: $4.00 a month (file), about $0.00595 an hour (est.)
planned: 2 droplet(s) x 3 cycle(s) x 0.5 h each: about $0.060 (est.)
if you forget them for a day: about $0.286 (est.)
if you forget them for a month: $8.00 (NOT covered by the budget: only destroying covers that)
budget $1.00: OK
```

**Set a spend alert, and know what it is.** In the billing area, create a spend alert for a small monthly budget (say $5) with thresholds. DigitalOcean's page is explicit that this is not a cap. It emails you; it does not stop anything. The reminder to destroy is the control.

**Data and credentials.** No real data goes on these machines. Keep the API token in your shell session or password manager, not in a file in the folder; the provider reads `DIGITALOCEAN_TOKEN` from the environment. Use a separate account or project for experiments, and revoke the token when you finish. This lab never logs in to the droplets.

### The files

The setup script copies `lab.sh` from your free lab, writes the five cloud stacks, and replaces `order.txt` and `proof.sh`. It calls no API. Save it as `setup-cloud.sh`. Run it only after the budget script said OK, passing the size the budget approved.

```bash
#!/usr/bin/env bash
# setup-cloud.sh: write the same five-stack shape for DigitalOcean. It writes files only; it calls no API.
# SPDX-License-Identifier: Apache-2.0
# Usage: SIZE=<slug from budget.py> bash setup-cloud.sh [FOLDER]   (needs ~/iac4-lab/lab.sh from the free tier)
set -euo pipefail
: "${SIZE:?set SIZE to a droplet size slug that budget.py approved}"
REGION="${REGION:-tor1}"
LAB="${1:-$HOME/iac4-cloud}"
mkdir -p "$LAB/stacks"
LAB="$(cd "$LAB" && pwd)"
cp "${FREE_LAB:-$HOME/iac4-lab}/lab.sh" "$LAB/lab.sh"

hdr() { cat <<'EOF'
terraform {
  required_providers {
    digitalocean = {
      source  = "digitalocean/digitalocean"
      version = "~> 2.0"
    }
  }
}
# The token comes from the environment (DIGITALOCEAN_TOKEN), never from a file.
provider "digitalocean" {}
EOF
}
up() { cat <<'EOF'
variable "root" { type = string }
data "terraform_remote_state" "tag" {
  backend = "local"
  config  = { path = "${var.root}/stacks/00-tag/terraform.tfstate" }
}
locals { tag = data.terraform_remote_state.tag.outputs.tag }
EOF
}

mkdir -p "$LAB/stacks/00-tag"
{ hdr; cat <<'EOF'
variable "tag" { type = string }
resource "digitalocean_tag" "this" { name = var.tag }
output "tag" { value = digitalocean_tag.this.name }
EOF
} > "$LAB/stacks/00-tag/main.tf"
printf 'tag = "cah-lab-iac4"\n' > "$LAB/stacks/00-tag/terraform.tfvars"

mkdir -p "$LAB/stacks/10-firewall"
{ hdr; up; cat <<'EOF'
# No inbound and no outbound rules: DigitalOcean's cloud firewalls block what no rule permits.
resource "digitalocean_firewall" "this" {
  name = "cah-lab-iac4-baseline"
  tags = [local.tag]
}
output "id" { value = digitalocean_firewall.this.id }
EOF
} > "$LAB/stacks/10-firewall/main.tf"
printf 'root = "%s"\n' "$LAB" > "$LAB/stacks/10-firewall/terraform.tfvars"

mkdir -p "$LAB/stacks/20-network"
{ hdr; up; cat <<'EOF'
variable "region" { type = string }
data "terraform_remote_state" "fw" {
  backend = "local"
  config  = { path = "${var.root}/stacks/10-firewall/terraform.tfstate" }
}
resource "digitalocean_vpc" "this" {
  name     = "cah-lab-iac4-net"
  region   = var.region
  ip_range = "10.99.0.0/24"
  # Reading the firewall's id makes the order real: the network cannot even be planned without it.
  lifecycle {
    precondition {
      condition     = data.terraform_remote_state.fw.outputs.id != ""
      error_message = "Build 10-firewall first."
    }
  }
}
output "id" { value = digitalocean_vpc.this.id }
EOF
} > "$LAB/stacks/20-network/main.tf"
printf 'root = "%s"\nregion = "%s"\n' "$LAB" "$REGION" > "$LAB/stacks/20-network/terraform.tfvars"

for d in 30-server-a 40-server-b; do
  mkdir -p "$LAB/stacks/$d"
  { hdr; up; cat <<'EOF'
variable "name" { type = string }
variable "region" { type = string }
variable "size" { type = string }
data "terraform_remote_state" "fw" {
  backend = "local"
  config  = { path = "${var.root}/stacks/10-firewall/terraform.tfstate" }
}
data "terraform_remote_state" "net" {
  backend = "local"
  config  = { path = "${var.root}/stacks/20-network/terraform.tfstate" }
}
resource "digitalocean_droplet" "this" {
  name       = var.name
  image      = "ubuntu-24-04-x64"
  region     = var.region
  size       = var.size
  vpc_uuid   = data.terraform_remote_state.net.outputs.id
  tags       = [local.tag]
  backups    = false
  monitoring = false
  ipv6       = false
  # The firewall stack ran first. Reading its id here makes the order explicit.
  lifecycle {
    precondition {
      condition     = data.terraform_remote_state.fw.outputs.id != ""
      error_message = "Build 10-firewall first: a droplet must never exist without it."
    }
  }
}
output "id" { value = digitalocean_droplet.this.id }
EOF
  } > "$LAB/stacks/$d/main.tf"
  printf 'root = "%s"\nname = "cah-lab-%s"\nregion = "%s"\nsize = "%s"\n' "$LAB" "$d" "$REGION" "$SIZE" > "$LAB/stacks/$d/terraform.tfvars"
done

printf '%s\n' 00-tag 10-firewall 20-network 30-server-a 40-server-b > "$LAB/order.txt"

# proof.sh: the second look, from DigitalOcean's side. Read-only doctl listings.
cat > "$LAB/proof.sh" <<'EOF'
#!/usr/bin/env bash
# Needs doctl logged in with a READ-ONLY token. Lists only; changes nothing.
bad=0
show() { # show LABEL COMMAND...  : count lines whose name starts with cah-lab-
  local label="$1" out n; shift
  out=$("$@" 2>&1) || { echo "$label: the listing FAILED, so this proves nothing: $out"; bad=1; return; }
  n=$(printf '%s\n' "$out" | grep -c '^cah-lab-' || true)
  printf '%-10s %s left named cah-lab-*\n' "$label" "$n"
  [ "$n" = 0 ] || bad=1
}
show droplets  doctl compute droplet list --no-header --format Name
show firewalls doctl compute firewall list --no-header --format Name
show vpcs      doctl vpcs list --no-header --format Name
show tags      doctl compute tag list --no-header --format Name
for kind in "volume list" "snapshot list" "reserved-ip list"; do
  out=$(doctl compute $kind --no-header 2>&1) || { echo "$kind: the listing FAILED: $out"; bad=1; continue; }
  n=$(printf '%s\n' "$out" | grep -c . || true)
  printf '%-16s %s item(s)\n' "$kind" "$n"
  # These do not carry the lab's name, so use a dedicated account or project: any item fails the proof.
  [ "$n" = 0 ] || { echo "  ^ not empty: explain it or delete it, then run the proof again"; bad=1; }
done
exit $bad
EOF
chmod +x "$LAB/lab.sh" "$LAB/proof.sh"
echo "cloud lab written to $LAB (no API was called)"
```

```bash
cd ~
SIZE=s-1vcpu-512mb-10gb bash setup-cloud.sh
```

```powershell
# est.: the generator is a Bash script. On Windows run it from WSL or Git Bash; the files it writes are identical.
wsl bash -c 'cd ~ && SIZE=s-1vcpu-512mb-10gb bash setup-cloud.sh'
```

Read before you run. Open each stack and answer: what does it read, what does it create, what does it output? Notice that the firewall has **no rules**: DigitalOcean's documentation says cloud firewalls block all traffic that is not expressly permitted, so the droplets are closed from the first second, which is why the firewall stack is built before the servers. Whether the tag-attached firewall is in effect before a new droplet finishes booting is **est.**

### Exercise 8: build and destroy the cloud set

**Predict.** How many billable resources will exist after the build, and what is the worst case if you walk away right now?

**Do.**

```bash
read -rsp 'token: ' DIGITALOCEAN_TOKEN; export DIGITALOCEAN_TOKEN; echo   # typed at the prompt; not echoed, not saved
cd ~/iac4-cloud
tofu -chdir=stacks/00-tag init -input=false -no-color > /dev/null
tofu -chdir=stacks/00-tag plan -no-color | tail -5     # read it; it should show 1 to add
./lab.sh build
bash proof.sh; echo "exit=$?"                          # EXPECTED to fail: things exist
./lab.sh destroy
bash proof.sh; echo "exit=$?"                          # now 0
```

```powershell
# est.: not run. The cloud lab's scripts are Bash, so on Windows run the Bash lines above inside WSL or Git Bash.
# The only PowerShell-specific part is setting and clearing the token for a session that calls doctl or tofu directly:
$sec = Read-Host -AsSecureString 'token'
$env:DIGITALOCEAN_TOKEN = [System.Net.NetworkCredential]::new('', $sec).Password
# ... work ...
Remove-Item Env:DIGITALOCEAN_TOKEN
```

**Check.** After the build, `proof.sh` reports droplets and firewalls and VPCs and a tag with a count above zero, and exits 1: the proof can fail, which is what makes it a proof. After the destroy all four show `0 left named cah-lab-*` and the script exits 0. Look at the billing page the next day: usage for the hours you ran, and nothing continuing. Then run `unset DIGITALOCEAN_TOKEN` (PowerShell: `Remove-Item Env:DIGITALOCEAN_TOKEN`), revoke the token, and delete the folder.

**Undo.** The destroy is the undo. If anything is left, use the tag-based teardown at the top of this section.
