---
name: vampiric-extension
description: Build, test, review or list a reusable Vampiric Web extension as a Blood package. Use for vamp_* libraries, package setup and ecosystem submissions. App-only route changes and local generators use the app's own workflow.
---

# Build a Vampiric extension

## Pick the boundary

Check `vamp docs extensions`, the [catalog](../../site/ecosystem/catalog.json) and the framework's existing services. A new provider for an existing API can share its tests and conventions. Record what the new package adds. Keep the app's users, policies, SQL predicates, routes and migrations in the app. Prefer the existing `vamp test` workflow for integration tests.

## Package the capability

- Use one public package name and namespace, `vamp_<name>`. Match the pinned app toolchain in `workspace.blood`. The current ecosystem uses Blood 0.0.24. Write the library and its tests in Blood. Use `blood show NAME --sig` to check APIs.
- Declare only needed dependencies and capabilities in `package.blood`. Separate test grants. Document the reason for each grant and the exact install flags. For native code, list the allowed symbols, host library version, setup and supported targets. Treat FFI as a separate trust decision.
- Prefer typed inputs, bounded work and explicit failures. Inject a transport, clock or store when the operation has effects. Keep credentials, request bodies and provider responses out of diagnostics. A missing identity, failed permission check or unavailable provider must leave protected state unchanged.
- Give the app an editable integration point in `app/services`, `app/policies`, `app/pages` or `config` as appropriate. Describe schema changes and reruns. Preserve app edits, hand-written scopes and applied migrations.
- Include a license, lockfile, supported versions, a fictional use case with a working call, a failure example and removal instructions. Ignore local build output. Document remaining limits and external prerequisites.

## Declare local setup

Follow the [setup contract](../../site/ecosystem/README.md#extension-setup). Include `setup.blood` at the repository root with `namespace vamp_NAME.setup`, a blank line and `pub const SUMMARY: str = ""`. Leave the summary empty and omit `run()` if there is no local work.

For required app folders or file edits, describe every change in a single-line summary. Add a self-contained `pub fn run() needs { std.sys.Fs } fails { std.sys.IoError }`. Leave `main` out of the library. The CLI supplies the wrapper that calls `run()` from the app root. Use only paths inside the app root, check for conflicts and links before writing, preserve user changes and allow safe retries. Document manual steps, including credentials, native libraries and migrations. Test the script twice in an isolated app and check failure cases.

The CLI bundles reviewed scripts separately. Follow the maintainer sync and parity checks in the setup contract for a CLI change. A catalog listing or `blood pkg add` never runs the script. With Vamp CLI 0.0.14 or later, verify a dry run makes no changes, the prompt appears only for packages with local work, Enter accepts, `n` skips and `vamp add NAME --setup` retries after installation. Check `--no-setup` overrides automatic setup and JSON output stays prompt-free.

## Prove the integration

1. Write a focused failing test first. Exercise success, invalid inputs, provider errors and boundaries relevant to the package. Include duplicate delivery for callbacks, cross-tenant denial for scoped data and escaping for rendered content. Use offline fixtures.
2. Run `blood check --frozen`, `blood lint` and `blood test` from the package root. Run `blood test --engine native` for native code, SQLite or OS behavior.
3. In a disposable generated app install the local package using `blood pkg add --path /absolute/path/to/package` and its reviewed grants. Check a real caller with `vamp check` and `vamp test`. For an existing CLI entry preview `vamp add NAME --dry-run --json` and exercise installation twice in another clean app. Confirm the second run preserves changes.
4. Verify the public tag in a clean app before listing it. Use `blood pkg add github:OWNER/vamp_NAME@vX.Y.Z` with the reviewed flags and inspect `blood pkg why vamp_NAME`. Report the tested version and any unverified platform or service. Performance claims need matched workloads, identical correctness checks, durability settings and measured results.

## Submit a directory entry

Follow the [listing guide](../../site/ecosystem/README.md). Add one plain-text object to the catalog, with a unique short name, owner, exact tag, category, purpose, use case, three steps, observable check, capabilities and FFI flag. Omit `cli` and `setup` for community packages. Include `setup` only to describe reviewed local changes in a CLI entry that prompts. The site builds commands from metadata. Changes to the reviewed package list require a separate change and tests in [Vamp CLI](https://github.com/VampiricHQ/cli).

For optional usage documentation, publish `GUIDE.md` in the package root following the [Markdown format](../../site/ecosystem/README.md#import-a-markdown-guide). In vampiric.dev, add the listing first. Run `blood run tools/extension_guide.blood -- NAME COMMIT` from the repository root, copy the printed `guide` field into the listing and run `blood run tools/extension_guide.blood -- NAME --check`. Include the reviewed snapshot at `site/ecosystem/guides/NAME.md`. Check that examples apply to the tagged package. Edit the original and reimport for updates.

From `site/ecosystem` run `blood check`, `blood lint`, `blood test --engine native` and `blood run`. Check the directory and detail page against the released README. Keep generated pages out of the change. Prepare the PR with the release URL, access rationale and observed test results. Publish or open a PR only when authorized.
