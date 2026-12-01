# OpenTofu from zero: init, plan, apply, destroy

Side page to the start-from-zero pages, and lesson I1 of a four-lesson infrastructure-as-code track. Read it after [What is infrastructure as code](What-Is-Infrastructure-as-Code.md) and before [OpenTofu, stacks and modules](OpenTofu-Stacks-and-Modules.md), or at any point you want to type the commands yourself instead of reading about them. Next: [OpenTofu, stacks and modules](OpenTofu-Stacks-and-Modules.md).

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: the Bash half was run, the PowerShell half was not.** On **2026-10-22** I ran every Bash exercise in this lesson on Linux with OpenTofu 1.12.6 (the version this repository's CI pins) and pasted the output, trimmed to the lines that matter; the "build and destroy a bunch" script ([Exercise 7](OpenTofu-From-Zero-Part-3-Exercise-7-Build-and-Destroy-a-Bunch.md#exercise-7-centerpiece-build-and-destroy-a-bunch)) ran ten cycles plus the changing-input run and finished with an empty state every time. I did **not** run any PowerShell command: it is written from the same commands and marked **est.** (estimate) until someone runs it. I did not test macOS or Windows. Providers, versions and install steps were read from [opentofu.org](https://opentofu.org/docs/intro/install/) and [registry.opentofu.org](https://registry.opentofu.org/) on 2026-10-22; the [claims register](OpenTofu-From-Zero-Part-4-Build-Break-Defend-the-Checkpoint-and-Claims.md#claims-register) in part 4 lists each one. Versions move; your output may differ in ids, random names and small wording.

> **Prerequisites.** A computer with a terminal and internet access (to download OpenTofu and three small providers once). No cloud account, no money, no programming. If you have never opened a terminal, do the terminal part of [Git from zero](Git-From-Zero.md) or [The terminal and your first script](Terminal-and-Your-First-Script.md) first. About three hours for everything (est.); the centerpiece exercise alone is about 30 minutes (est.).

## The parts

This page is split into four parts so each stays readable. Read them in order; the text is unchanged from the single page.

1. [Concepts, install and exercises 1 and 2](OpenTofu-From-Zero-Part-1-Concepts-Install-and-Exercises-1-and-2.md): What infrastructure as code is, installing OpenTofu, the lifecycle, reading a plan, state, count and for_each, modules, tests, OpenTofu and Terraform, then Exercises 1 and 2.
2. [Exercises 3 to 6](OpenTofu-From-Zero-Part-2-Exercises-3-to-6-Plan-Symbols-State-Count-and-Modules.md): Exercises 3 to 6: the plan symbols, the state file, count against for_each, and a module with a mock-provider test.
3. [Exercise 7, build and destroy a bunch](OpenTofu-From-Zero-Part-3-Exercise-7-Build-and-Destroy-a-Bunch.md): Exercise 7, the centerpiece: build and destroy a bunch, and the optional own-account pointer.
4. [Build, break, defend, checkpoint and claims](OpenTofu-From-Zero-Part-4-Build-Break-Defend-the-Checkpoint-and-Claims.md): Build it, break it, detect it, defend it, how this repository uses it, the checkpoint, the claims register and where to next.

## Exercise index

Every exercise follows predict, do, check, undo. All are free and local.

- [Exercise 1: check the install](OpenTofu-From-Zero-Part-1-Concepts-Install-and-Exercises-1-and-2.md#exercise-1-check-the-install)
- [Exercise 2: your first init, fmt, validate, plan, apply, destroy](OpenTofu-From-Zero-Part-1-Concepts-Install-and-Exercises-1-and-2.md#exercise-2-your-first-init-fmt-validate-plan-apply-destroy)
- [Exercise 3: read the plan symbols](OpenTofu-From-Zero-Part-2-Exercises-3-to-6-Plan-Symbols-State-Count-and-Modules.md#exercise-3-read-the-plan-symbols)
- [Exercise 4: the state file, and why it can hold secrets](OpenTofu-From-Zero-Part-2-Exercises-3-to-6-Plan-Symbols-State-Count-and-Modules.md#exercise-4-the-state-file-and-why-it-can-hold-secrets)
- [Exercise 5: count against for_each](OpenTofu-From-Zero-Part-2-Exercises-3-to-6-Plan-Symbols-State-Count-and-Modules.md#exercise-5-count-against-for_each)
- [Exercise 6: a module, and a test with a mock provider](OpenTofu-From-Zero-Part-2-Exercises-3-to-6-Plan-Symbols-State-Count-and-Modules.md#exercise-6-a-module-and-a-test-with-a-mock-provider)
- [Exercise 7 (centerpiece): build and destroy a bunch](OpenTofu-From-Zero-Part-3-Exercise-7-Build-and-Destroy-a-Bunch.md#exercise-7-centerpiece-build-and-destroy-a-bunch)
