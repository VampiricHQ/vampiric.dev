# List a Vampiric extension

Each entry in [catalog.json](catalog.json) generates a directory listing, an installation guide and a worked use case. One catalog edit is enough to propose a community package. The site does not fetch or run submitted packages.

## Before opening a pull request

1. Search the catalog and `vamp docs extensions` for an existing solution. If a package covers the same job, propose a change there first.
2. Publish a public Blood 0.0.24 repository named `vamp_<name>` with a version tag, license, installation instructions, a working example and tests. Describe each host capability and native dependency. Use synthetic examples and keep provider tests offline.
3. Copy one object in [catalog.json](catalog.json). Use these fields and plain text. The builder escapes prose and constructs links and commands from validated metadata.

| Fields | Accepted values |
| --- | --- |
| `name` | Unique short name such as `events`. Start with a lower-case letter and use lower-case letters, digits and underscores. Omit the `vamp_` prefix. Maximum 48 characters. |
| `title`, `summary` | Display name and one sentence describing what works in the tagged version. |
| `category` | `Access`, `Data`, `Integrations` or `Publishing`. |
| `owner`, `version` | GitHub account or organization and an exact release tag such as `v0.1.0`. |
| `cli` | Omit this optional flag for a community entry. Only reviewed first-party packages in the framework’s CLI registry can set it to `true`. |
| `use_case`, `steps`, `check` | A real task, an array of three instructions and an observable check for that task. |
| `caps`, `allow_ffi` | Unique Blood host capabilities such as `["Clock", "Fs"]` or `[]`, plus a boolean declaring native bindings. |

## Test the listing

Run these from this directory with Blood 0.0.24. The extension directory builds offline from a clean checkout, using only Blood.

```sh
blood check
blood lint
blood test --engine native
blood run
```

The directory preview appears in `../../_site/ecosystem/`. For the complete site, run `vamp build --release` from this folder and inspect `dist/`. See [build instructions](../README.md). Check the entry in `/ecosystem/` and its `/ecosystem/<name>/` page. Review the tagged repository link, the commands, narrow-screen wrapping and keyboard navigation.

[Open a pull request](https://github.com/maplepreneur/vampiric.dev/compare) with the release URL, the purpose of the extension, any overlapping package you considered, a description of required access and the results of the package and site checks. Leave generated pages out of the diff. The [extension skill](../../skills/vampiric-extension/SKILL.md) gives an agent the same workflow.

## Review checklist

- Confirm the listing solves a distinct task, links to the intended owner and tag, and describes the tagged code accurately.
- Review the manifest and source before running anything. Compare the listed grants against the package, including dependencies, native symbols and platform requirements.
- Run the package’s checks and offline tests in an isolated workspace. Install the reviewed tag in a fresh generated app. Run the example, verify the expected outcome, then run `vamp check` and `vamp test`.
- Run the site checks above. Confirm the page makes no unsupported installation or production claims.

Community pages use `blood pkg add` with the tagged source. The framework maintains its own reviewed short-name list for `vamp add`. A website listing does not automatically register a CLI command. For a new first-party package, verify that the framework recognizes the short name before merging the listing.
