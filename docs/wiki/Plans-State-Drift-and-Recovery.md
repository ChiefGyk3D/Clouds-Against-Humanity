# OpenTofu plans, state, drift and recovery

Side page to the infrastructure-as-code pages, and lesson 2 of 4 in the infrastructure-as-code track. Read it after [OpenTofu from zero: init, plan, apply, destroy](OpenTofu-From-Zero.md) (lesson 1) and [What is infrastructure as code](What-Is-Infrastructure-as-Code.md) (core step 5), and before [OpenTofu, stacks and modules](OpenTofu-Stacks-and-Modules.md) (core step 15) if reading a plan, the state file or the word "drift" still feels like guessing.

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: written from OpenTofu's documentation; every free exercise's Bash commands were run on 2026-10-22, and the PowerShell versions were not.** The behavior claims are cited to [opentofu.org/docs](https://opentofu.org/docs/) in the [claims register](Plans-State-Drift-and-Recovery-Part-4-The-Drill-and-the-Checkpoint.md#claims-register) at the end of part 4, with the date each page was read. The documentation site showed version 1.13 as current that day; the commands were run with OpenTofu **1.12.6** (the version this repository's CI pins) on Linux, with `hashicorp/local` 2.9.1 and `hashicorp/random` 3.9.1 (the newest releases on [registry.opentofu.org](https://registry.opentofu.org/) that day; the exercises ask for `~> 2.5` and `~> 3.6`). Output shown is trimmed and the generated names and ids will differ on your machine. The PowerShell commands are **est.** (estimates): there was no PowerShell on the machine that ran the exercises, so I wrote them to mirror the Bash ones and did not run them. Nothing on this page is applied to this repository's real stacks, and none of it asks you to run `tofu` against them.

> **Prerequisites.** [OpenTofu from zero: init, plan, apply, destroy](OpenTofu-From-Zero.md) (installing `tofu`, the init, plan, apply, destroy cycle and what a provider is), or the same ideas from [What is infrastructure as code](What-Is-Infrastructure-as-Code.md); a terminal ([The terminal and your first script](Terminal-and-Your-First-Script.md)); and, for the exercises, OpenTofu on your own computer (written for 1.8 or newer, est.; the exercises were run on 1.12.6). `jq` is used in the Bash exercises that read JSON (PowerShell users need nothing extra). About 3 hours for all the free exercises (est.); the reading alone is about 45 minutes (est.).

## The parts

This page is split into four parts so each stays readable. Read them in order; the text is unchanged from the single page.

1. [Reading plans, state and drift](Plans-State-Drift-and-Recovery-Part-1-Reading-Plans-and-State.md): The concepts, then Exercises 1 and 2.
2. [State, locking and drift exercises](Plans-State-Drift-and-Recovery-Part-2-State-Locking-and-Drift-Exercises.md): Exercises 3 to 7.
3. [Moving and losing state](Plans-State-Drift-and-Recovery-Part-3-Moving-and-Losing-State.md): Exercises 8 to 10.
4. [The drill and the checkpoint](Plans-State-Drift-and-Recovery-Part-4-The-Drill-and-the-Checkpoint.md): Exercise 11, the optional bucket, the checkpoint and the claims register.

## Exercise index

Every exercise follows predict, do, check, undo. All are free and local.

- [Exercise 1: read a create plan, and a no-op](Plans-State-Drift-and-Recovery-Part-1-Reading-Plans-and-State.md#exercise-1-read-a-create-plan-and-a-no-op)
- [Exercise 2: update in place versus replace](Plans-State-Drift-and-Recovery-Part-1-Reading-Plans-and-State.md#exercise-2-update-in-place-versus-replace)
- [Exercise 3: a saved plan, a reviewer script and a stale plan](Plans-State-Drift-and-Recovery-Part-2-State-Locking-and-Drift-Exercises.md#exercise-3-a-saved-plan-a-reviewer-script-and-a-stale-plan)
- [Exercise 4: look at the state, and find the secret in it](Plans-State-Drift-and-Recovery-Part-2-State-Locking-and-Drift-Exercises.md#exercise-4-look-at-the-state-and-find-the-secret-in-it)
- [Exercise 5: locking, from two terminals](Plans-State-Drift-and-Recovery-Part-2-State-Locking-and-Drift-Exercises.md#exercise-5-locking-from-two-terminals)
- [Exercise 6: create drift, see it, then revert and accept](Plans-State-Drift-and-Recovery-Part-2-State-Locking-and-Drift-Exercises.md#exercise-6-create-drift-see-it-then-revert-and-accept)
- [Exercise 7: the index shift](Plans-State-Drift-and-Recovery-Part-2-State-Locking-and-Drift-Exercises.md#exercise-7-the-index-shift)
- [Exercise 8: rename, and lost state](Plans-State-Drift-and-Recovery-Part-3-Moving-and-Losing-State.md#exercise-8-rename-and-lost-state)
- [Exercise 9: import, `state rm` and `removed`](Plans-State-Drift-and-Recovery-Part-3-Moving-and-Losing-State.md#exercise-9-import-state-rm-and-removed)
- [Exercise 10: lifecycle seat belts, and `-target`](Plans-State-Drift-and-Recovery-Part-3-Moving-and-Losing-State.md#exercise-10-lifecycle-seat-belts-and--target)
- [Exercise 11: the drill (break it on purpose, recover from a state copy)](Plans-State-Drift-and-Recovery-Part-4-The-Drill-and-the-Checkpoint.md#exercise-11-the-drill-break-it-on-purpose-recover-from-a-state-copy)
