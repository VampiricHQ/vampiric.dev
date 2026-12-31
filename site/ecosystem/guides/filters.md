Use Vampiric Filters to let people narrow a list without exposing every column in your database. An events page might accept a title search, a minimum seat count and an online-only switch. The extension checks those fields and gives your Blood code typed values.

## Choose the controls

There is no local setup prompt. Your app defines which fields people can search. Try the form against a small set of sample events before enabling it for members.

After `vamp add filters`, open `app/services/vamp_filters.blood`. The generated `extension_filters` accepts a title search. Replace it with this version for the events page.

```blood
priv fn extension_filters(pairs: [(str, str)]) -> vamp_filters.Filters
    fails { vamp_filters.FilterError } {
    vamp_filters.parse(pairs, [
        .Contains("title"),
        .AtLeast("seats"),
        .Flag("online"),
    ], extras: ["page"])?
}
```

Give the form controls the names `title_cont`, `seats_gteq` and `online_eq`. A checked box can submit `1`, and an unchecked box can omit the field. Both `0` and `false` request offline events. Leaving the field out includes both kinds.

In the action, decode the query once with `http.parse_query_pairs`. Pass the pairs directly to `extension_filters` so repeated keys remain visible. Return a bad request for invalid input. The parser also accepts `q[title_cont]`, but sending both spellings in one request fails.

## Apply the filters in the database

Derive the organization from the signed-in user's authorized scope. Keep that condition in the query even when every form control is blank. This SQLite example treats percent signs and underscores in a title as literal characters.

```blood
priv fn event_scope(org: i64, filters: vamp_filters.Filters) -> sql.Query {
    sql.where_all([
        sql"organization_id = $org AND published = 1",
        sql.opt(filters.contains("title"), |v| sql"instr(title, $v) > 0"),
        sql.opt(filters.at_least("seats"), |v| sql"seats >= $v"),
        sql.opt(filters.flag("online"), |v| sql"online = $v"),
    ])
}
```

Reuse the scope for both the count and the ordered page query. The parser accepts `page` as a separate control and leaves validation to [Vampiric Pagination](https://vampiric.dev/ecosystem/pagination/). Pass `filters.pairs()` to the navigation helper to keep the normalized search terms in each link.

## Try a search

Create a published online workshop titled “Night garden” with five seats. Visit `/events?title_cont=garden&seats_gteq=5&online_eq=1`. The workshop should appear. Raise the minimum to six and it should disappear.

Try a second organization with an identical event. Verify that the first organization cannot see it. A request containing `organization_id_eq` should fail because the form grants no control over that field.
