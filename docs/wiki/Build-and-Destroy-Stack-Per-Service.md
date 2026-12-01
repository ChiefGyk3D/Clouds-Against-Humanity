# Build and destroy a bunch: one stack per service

Side page to [OpenTofu, stacks and modules](OpenTofu-Stacks-and-Modules.md) (core step 15), and the fourth lesson of a four-lesson infrastructure-as-code track: [OpenTofu from zero](OpenTofu-From-Zero.md), then [plans, state, drift and recovery](Plans-State-Drift-and-Recovery.md), then [Spacelift from zero](Spacelift-From-Zero.md), then this page. It teaches how to split an environment into one stack per service, how to wire the stacks together, and how to build and destroy the whole set without leaving a bill behind.

Next: [Teardown checklist](Teardown-Checklist.md).

> Unfamiliar word or acronym? The [Glossary](Glossary.md) defines it.

> **Status: the free lab was run on Linux; the cloud lab was only validated, never applied; PowerShell was not run.** On **2026-10-22** the author ran the whole free lab on Linux with OpenTofu 1.12.6 (the version CI pins) and the `hashicorp/local` provider 2.9.1: five full build-and-destroy cycles, each ending with a checker that found every state empty, plus the wrong-order and forgotten-resource exercises ([Exercise 5](Build-and-Destroy-Stack-Per-Service-Part-3-Exercises-5-to-8-and-the-Cloud-Lab.md#exercise-5-destroy-in-the-wrong-order-on-purpose) and [Exercise 6](Build-and-Destroy-Stack-Per-Service-Part-3-Exercises-5-to-8-and-the-Cloud-Lab.md#exercise-6-a-forgotten-resource-and-an-untagged-one)); the output shown is from that run, trimmed. The cloud lab's five stacks were checked with `tofu init` and `tofu validate` against the `digitalocean/digitalocean` provider 2.106.0 (a schema check: no token, no API call, nothing created), so their argument names are right, but **nothing in them was ever applied**. Expect to fix something. The PowerShell scripts were written from Microsoft's and OpenTofu's documentation and **were not run** (there was no Windows machine): treat every PowerShell line as **est.** Vendor facts come from the pages listed in the [claims register](Build-and-Destroy-Stack-Per-Service-Part-4-Spacelift-Break-Detect-Defend-and-Claims.md#claims-register), read on **2026-10-22**. Nothing here was run against this project's own stacks, which are locked.
> **Prerequisites.** The three earlier lessons of the track: [OpenTofu from zero](OpenTofu-From-Zero.md) (init, plan, apply, destroy), [Plans, state, drift and recovery](Plans-State-Drift-and-Recovery.md) and [Spacelift from zero](Spacelift-From-Zero.md). If you want less first, [What is infrastructure as code](What-Is-Infrastructure-as-Code.md) and [OpenTofu, stacks and modules](OpenTofu-Stacks-and-Modules.md) cover the minimum (provider, resource, plan, apply, state, stack). Also useful: [The terminal and your first script](Terminal-and-Your-First-Script.md) and [Teardown checklist](Teardown-Checklist.md). The free lab needs OpenTofu 1.8 or newer, a terminal and a few megabytes of disk; no account, no money. About 60 minutes of reading and 90 minutes for the free lab (est.); the optional cloud lab adds about an hour (est.) and uses your own account.

## The parts

This page is split into four parts so each stays readable. Read them in order; the text is unchanged from the single page.

1. [Why and how to split, and the lab script](Build-and-Destroy-Stack-Per-Service-Part-1-Why-and-How-Stacks-Are-Split-and-the-Lab-Script.md): The concepts (why one stack per service, layout, passing values, build and destroy order, tags, costs, lessons), then the start of the free path: costs and the Bash setup script.
2. [The PowerShell lab and exercises 1 to 4](Build-and-Destroy-Stack-Per-Service-Part-2-The-PowerShell-Lab-and-Exercises-1-to-4.md): The PowerShell version of the lab, then Exercises 1 to 4: predicting, building, destroying and five full cycles.
3. [Exercises 5 to 8 and the cloud lab](Build-and-Destroy-Stack-Per-Service-Part-3-Exercises-5-to-8-and-the-Cloud-Lab.md): Exercises 5 to 7 (wrong order, a forgotten resource, golden addresses), then the optional cloud lab with Exercise 8.
4. [Spacelift, break and defend, and the claims register](Build-and-Destroy-Stack-Per-Service-Part-4-Spacelift-Break-Detect-Defend-and-Claims.md): The Spacelift option, build, break, detect, evade, defend, common mistakes and the claims register.

## Exercise index

Every exercise follows predict, do, check, undo. Exercises 1 to 7 are free and local; Exercise 8 is optional and uses your own cloud account.

- [Exercise 1: predict before you build](Build-and-Destroy-Stack-Per-Service-Part-2-The-PowerShell-Lab-and-Exercises-1-to-4.md#exercise-1-predict-before-you-build)
- [Exercise 2: build all five, in order](Build-and-Destroy-Stack-Per-Service-Part-2-The-PowerShell-Lab-and-Exercises-1-to-4.md#exercise-2-build-all-five-in-order)
- [Exercise 3: destroy all five, in reverse, and prove it](Build-and-Destroy-Stack-Per-Service-Part-2-The-PowerShell-Lab-and-Exercises-1-to-4.md#exercise-3-destroy-all-five-in-reverse-and-prove-it)
- [Exercise 4: five full cycles](Build-and-Destroy-Stack-Per-Service-Part-2-The-PowerShell-Lab-and-Exercises-1-to-4.md#exercise-4-five-full-cycles)
- [Exercise 5: destroy in the wrong order, on purpose](Build-and-Destroy-Stack-Per-Service-Part-3-Exercises-5-to-8-and-the-Cloud-Lab.md#exercise-5-destroy-in-the-wrong-order-on-purpose)
- [Exercise 6: a forgotten resource and an untagged one](Build-and-Destroy-Stack-Per-Service-Part-3-Exercises-5-to-8-and-the-Cloud-Lab.md#exercise-6-a-forgotten-resource-and-an-untagged-one)
- [Exercise 7: read how this project pins its addresses (read-only)](Build-and-Destroy-Stack-Per-Service-Part-3-Exercises-5-to-8-and-the-Cloud-Lab.md#exercise-7-read-how-this-project-pins-its-addresses-read-only)
- [Exercise 8: build and destroy the cloud set](Build-and-Destroy-Stack-Per-Service-Part-3-Exercises-5-to-8-and-the-Cloud-Lab.md#exercise-8-build-and-destroy-the-cloud-set)
