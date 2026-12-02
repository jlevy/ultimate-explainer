# Supply-Chain Security

This repository follows the **Supply-Chain Hardening** policy
(`tbd guidelines supply-chain-hardening`; full playbooks at
<https://github.com/jlevy/supply-chain-hardening>). Read this file before adding or
upgrading a dependency.

## The Policy Here

- **14-day cool-off.** Do not add or upgrade to a dependency version less than 14 days
  old unless an exception below applies.
  [uv.toml](uv.toml) sets `exclude-newer = "14 days"`, and the [Makefile](Makefile) and
  CI select that file with `UV_CONFIG_FILE` so personal uv settings cannot change
  resolution.
- **Lockfile committed, installs frozen.** `uv.lock` is checked in.
  Routine commands use `uv sync --locked`, and CI runs `uv lock --check`. The lock
  records the relative 14-day span from `uv.toml`, so it resolves the same way on every
  machine that uses the project configuration.
- **Exact pins for zero-install runners.** Unattended `uvx` calls pin exact versions,
  such as `FLOWMARK_VERSION` in the [Makefile](Makefile).
  GitHub Actions are pinned to full commit SHAs, and the uv installer is pinned with its
  checksum.
- **The installable skill has no required dependencies.** `skills/ultimate-explainer/`
  is Markdown and data, plus optional scripts whose inline metadata pins every
  dependency exactly (`ruamel.yaml`, `markdown-it-py`, `jinja2`, `pypdf`, `playwright`),
  each past the cool-off, and the first-party `kpress`. Playwright’s browser download is
  outside the lockfile’s trust boundary, so the edition scripts take `--chromium PATH`
  to use an already installed browser.
  Recipes that use optional tools tell the agent to prefer a compatible
  project-installed command and to record the exact version it used.
- **Bump only for a stated reason.** Each upgrade names the fix or feature it needs.

## First-Party Exemption

Packages maintained by this repository’s author at `github.com/jlevy` are exempt from
the cool-off, as in Practical Prose and tbd.
Use the latest release, pin it exactly, and record the pin where it is used:

| Package | Pin | Used for |
| --- | --- | --- |
| `flowmark-rs` | 0.4.0 | Markdown formatting (`make format`) |
| `softschema` | 0.11.0 | Structural validation of the explainer’s record contracts (tests) |
| `kpress` | 0.3.13 | Local web and PDF editions (`assets/editions/build.py` and tests) |
| `get-tbd` | 0.12.1 (fallback 0.11.0) | Issue tracking and agent workflows; `tbd_version` in `.tbd/config.yml` is informational, and the session hooks install only the pinned fallback, with `npx --before` 14 days and `--ignore-scripts` |

Third-party packages never inherit this exemption.
An urgent third-party exception, such as a security fix, needs a dated record with the
package, version, reason, and human sign-off in the commit or PR that adopts it.

## Untrusted Inputs

Treat source repositories under explanation as untrusted.
The [Read a Repository](skills/ultimate-explainer/references/read-a-repository.md)
recipe runs project code, build hooks, and Lean or Lake commands only in an authorized,
isolated environment and records the effective toolchain.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
