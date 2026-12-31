# List a Vampiric extension

Each entry in [catalog.json](catalog.json) generates a directory listing, installation instructions and a worked use case. One catalog edit is enough to propose a community package. You can also [import a Markdown guide](#import-a-markdown-guide) from the package repository. The site builds offline and never runs submitted packages.

## Before opening a pull request

1. Search the catalog and `vamp docs extensions` for an existing solution. If a package covers the same job, propose a change there first.
2. Publish a public Blood 0.0.24 repository named `vamp_<name>` with a version tag, license, installation instructions, a working example and tests. Describe each host capability and native dependency. Use synthetic examples and keep provider tests offline.
3. Copy one object in [catalog.json](catalog.json). Remove any copied `guide` and `cli` fields. Use these fields and plain text. The builder escapes prose and constructs links and commands from validated metadata.

| Fields | Accepted values |
| --- | --- |
| `name` | Unique short name such as `events`. Start with a lower-case letter and use lower-case letters, digits and underscores. Omit the `vamp_` prefix. Maximum 48 characters. |
| `title`, `summary` | Display name and one sentence describing what works in the tagged version. |
| `category` | `Access`, `Data`, `Integrations` or `Publishing`. |
| `owner`, `version` | GitHub account or organization and an exact release tag such as `v0.1.0`. |
| `cli` | Omit this optional flag for a community entry. Only reviewed first-party packages in the [Vamp CLI registry](https://github.com/VampiricHQ/cli) can set it to `true`. |
| `use_case`, `steps`, `check` | A real task, an array of three instructions and an observable check for that task. |
| `caps`, `allow_ffi` | Unique Blood host capabilities such as `["Clock", "Fs"]` or `[]`, plus a boolean declaring native bindings. |
| `guide` | Optional object with the full Git `commit` and file `sha256` printed by the importer. |

## Import a Markdown guide

Write `GUIDE.md` at the root of the public `OWNER/vamp_NAME` repository. Explain what the extension does, show one working example and include a way to verify it. See the [Image source](https://github.com/VampiricHQ/vamp_image/blob/main/GUIDE.md) and [rendered page](https://vampiric.dev/ecosystem/image/#guide). The site supplies the page title, install commands and verification section.

- Use UTF-8 up to 64 KiB. Leave a blank line between paragraphs. Use `##` and `###` headings, flat numbered or bulleted lists with one item per line, inline backticks, `*emphasis*` and `**strong text**`. Keep inline formatting on one line without nesting.
- Use triple-backtick fences. The labels `blood`, `sh`, `shell`, `bash`, `html`, `css` and `js` select the site's code examples. Other labels display plain code.
- Use absolute HTTPS links without credentials. Relative links and external images keep their labels. Raw HTML displays as text. Tables, front matter and embedded widgets are outside the supported Markdown subset.

Commit and push `GUIDE.md`. Copy the full lowercase commit ID from `git rev-parse HEAD` in the extension checkout. After adding the catalog entry, run the following from the **vampiric.dev repository root** with Blood 0.0.24 and curl. Replace `events` and `COMMIT`.

```sh
blood run tools/extension_guide.blood -- events COMMIT
```

The [importer](../../tools/extension_guide.blood) uses the catalog owner and short name to fetch only that commit’s `GUIDE.md`. Paste the printed `guide` field into the same catalog entry. Review and commit both `site/ecosystem/catalog.json` and `site/ecosystem/guides/events.md`. To check the snapshot against GitHub without writing files, run

```sh
blood run tools/extension_guide.blood -- events --check
```

The preview and release build verify the local file's digest. A declared guide that is missing, changed or malformed stops publication. For a correction, edit the original, push it and import the new commit. The installation tag stays pinned to `version`, so documentation fixes can ship independently. Confirm that the guide still applies to that version. Entries without `guide` use the catalog instructions alone.

## Test the listing

Run these from this directory with Blood 0.0.24. The extension directory builds offline from a clean checkout, using only Blood.

```sh
blood check
blood lint
blood test --engine native
blood run
```

The directory preview appears in `../../_site/ecosystem/`. For the complete site, run `vamp build --release` from this folder and inspect `dist/`. See [build instructions](../README.md). Check the entry in `/ecosystem/` and its `/ecosystem/<name>/` page. Review the tagged repository link, the commands, narrow-screen wrapping and keyboard navigation.

[Open a pull request](https://github.com/VampiricHQ/vampiric.dev/compare) with the release URL, the purpose of the extension, any overlapping package you considered, a description of required access and the results of the package and site checks. Leave generated pages out of the diff. The [extension skill](../../skills/vampiric-extension/SKILL.md) gives an agent the same workflow.

## Review checklist

- Confirm the listing solves a distinct task, links to the intended owner and tag, and describes the tagged code accurately.
- For a guide, run the importer's `--check` command, review the actual Markdown and test the examples. Check the links and code blocks at `/ecosystem/<name>/#guide`.
- Review the manifest and source before running anything. Compare the listed grants against the package, including dependencies, native symbols and platform requirements.
- Run the package’s checks and offline tests in an isolated workspace. Install the reviewed tag in a fresh generated app. Run the example, verify the expected outcome, then run `vamp check` and `vamp test`.
- Run the site checks above. Confirm the page makes no unsupported installation or production claims.

Community pages use `blood pkg add` with the tagged source. Vamp CLI maintains a separate list of reviewed short names for `vamp add`. For a new first-party package, verify that the released CLI recognizes the short name before merging the listing.
