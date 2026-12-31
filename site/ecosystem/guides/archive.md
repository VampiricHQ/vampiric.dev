Let a member take a copy of their profile and booking history in one download. Vampiric Archive packages UTF-8 documents into a ZIP in memory. The app decides which records belong in the export and how long to keep it.

## Prepare the documents

`vamp add archive` needs no setup prompt or temporary folder. If you keep completed exports, choose a private location and a retention period in your app.

Check the requesting member's permissions before reading any rows. If a background job handles the request, repeat that check when the job starts. Select the allowed fields explicitly. Leave staff notes, login credentials and internal IDs out of the result.

Produce each document with an appropriate serializer. If members will open CSV files in a spreadsheet, account for formula interpretation when exporting user-entered fields.

## Build a ZIP

The CLI puts `extension_export` in `app/services/vamp_archive.blood`. Try a small example inside a Blood test.

```blood
let documents = [
    vamp_archive.File {
        name: "profile.json",
        content: "{\"name\":\"Zoë\"}\n",
    },
    vamp_archive.File {
        name: "bookings.csv",
        content: "workshop,date\r\nField sketching,2026-06-19\r\n",
    },
]
let bytes = extension_export(documents)?
assert bytes == extension_export(documents)?
```

The result is a `Vec<u8>` ready for a binary response or private storage. Keep a stable file order for repeatable output on the same toolchain. The filenames are flat, up to 128 ASCII bytes each. Start with a letter or digit and use only letters, digits, underscores, hyphens and periods. The exporter rejects reserved device names, consecutive periods, trailing periods and names that differ only in case.

## Set a smaller export budget

The package accepts 1 to 256 files, up to 8 MiB per file and 32 MiB in total before compression. The worker also needs memory for the compressed entries and final archive. To enforce a smaller budget, call the package directly.

```blood
let limits = vamp_archive.Limits {
    max_files: 4,
    max_file_bytes: 262144,
    max_total_bytes: 524288,
}
let small = vamp_archive.export_zip(documents, limits)?
assert small == bytes
```

Try setting `max_files` to 1 for these two documents. The export should fail with `.Count` before publishing any bytes. Handle `ArchiveError` in the job and keep failed exports out of the download list.

## Deliver the file

Authorize each download, set the content type to `application/zip` and use an attachment filename such as `membership.zip`. Expire saved archives according to your retention policy. Open the ZIP and check both filenames and the spelling of Zoë. Confirm that a member who loses access cannot fetch a previously prepared file.
