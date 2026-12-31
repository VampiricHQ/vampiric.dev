Give support staff a way to correct a member’s display name. The table can show a membership level for context, while the edit form accepts only the new name. Billing data can stay out of the admin resource entirely.

## Choose the fields

There is no local setup prompt. The starter leaves routing to your app. Register only the resources staff should reach.

Run `vamp add admin` in an HTML server app. Open `app/admin/vamp_admin.blood` and adapt the sample resource. Each request supplies the result of a fresh permission check.

```blood
priv fn member_admin(can_list: bool) -> vamp_admin.Resource {
    vamp_admin.Resource {
        key: "members", label: "Members", visible: can_list,
        fields: [
            .{ key: "display_name", label: "Display name", input: .Text },
            .{ key: "level", label: "Membership level" },
        ],
    }
}
```

Fields default to read-only. Use `.Text` for a single line or `.Multiline` for longer entries. A field with `listed: false` can still appear on the detail screen. Omit anything staff must never see.

Call `vamp_admin.register` to check the resource declarations. Your application registers the HTTP routes and performs all database reads and writes.

## Render an editor

Scope the query to the current staff member’s organization before counting or loading records. Map the approved values and current policy decisions into a `vamp_admin.Row`. This test uses a fictional member and an explicit edit grant.

```blood
test "support can change only the display name" {
    let members = member_admin(true)
    vamp_admin.register([members.clone()])?
    let row = vamp_admin.Row {
        id: "42", version: 3, readable: true, editable: true,
        values: [("display_name", "Jo"), ("level", "Annual")],
    }
    let editor = vamp_admin.edit(members, row, "test-token")?
    assert editor.as_str().contains("name=\"display_name\"")
    assert !editor.as_str().contains("name=\"level\"")
    assert vamp_admin.update_fields(members, row)? == ["display_name"]
}
```

Use `vamp_admin.index` for `/admin/members`. Each ID links to a detail page, so serve `/admin/members/42` with `vamp_admin.show`. For `/admin/members/42/edit`, pass the current session’s form token to `vamp_admin.edit`. The editor posts to `/admin/members/42` with a PATCH override and a hidden `lock_version`.

## Save without overwriting another edit

1. Verify the origin, session, token and operation. Reload the scoped member and current grants.
2. Get the writable keys from `vamp_admin.update_fields`. Pass them to `vamp_web.mutation_form` with the decoded pairs and verified verb. Validate the new name.
3. Update the authorized member only if the stored version still matches the submitted one. Increment it on success.

Try saving the same form twice. The second submission should report a conflict. Submitting an extra `level` attribute should fail before any update.
