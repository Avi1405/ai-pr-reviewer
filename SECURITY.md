# Security policy

## Reporting a concern

Please keep sensitive details out of public issues. Use [GitHub private vulnerability reporting](https://github.com/Avi1405/ai-pr-reviewer/security/advisories/new) if it is available. Otherwise, open a minimal issue asking the maintainer for a private contact channel. Share affected revisions, a minimal sanitized example and observed behavior privately. Omit credentials, customer data and confidential source.

## What runs locally

The demonstration and replay runner compile and execute bundled Java source on the host. Review the checkout, including the Python runner, probe templates, expected hashes and Java toolchain, before running anything. Use only trusted revisions. Do not run these commands on an unreviewed PR or fork.

- The corpus restricts case IDs and checks fixture hashes. An author who can change the runner can also change those hashes.
- Separate temporary directories, a limited child environment and process timeouts reduce accidental interference. They provide no security sandbox, network denial or protection from malicious code.
- Replay and scoring require no provider credentials. Optional local inference requires downloading and verifying a runtime and model. Keep private source and secrets out of prompts, logs and evidence. Never execute model-generated checks without independent review.
- A matching hash establishes byte identity against a trusted reference. A passing check covers only its inputs and schedule. Review results before relying on them.

## Supported scope

The experimental pilot supports the reviewed synthetic fixtures only. External PR execution remains outside the supported scope pending [isolation and evidence validation](https://github.com/Avi1405/ai-pr-reviewer/issues/3). Do not grant the runner repository write access or automatically approve or merge changes from its output.
