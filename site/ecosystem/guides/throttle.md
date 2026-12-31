Limit how often a member can request a sign-in email. Vampiric Throttle shares a counter across workers using the same SQLite file on one host. Each organization gets its own allowance for the same email address.

## Create the counter table

There is no local setup prompt. Your app assigns the migration number and runs the migration. Choose a shared SQLite file for the workers that enforce this limit.

Run `vamp add throttle` in your server app. Open `app/services/vamp_throttle.blood`. The generated `extension_login_budget()` policy permits five requests per minute.

Add the migration to your next numbered file in `database/changes/`. If the next version is 4, use `004_create_vamp_throttles.blood` and put this function in the app namespace.

```blood
priv fn create_vamp_throttles_004() -> sql.Migration {
    vamp_throttle.migration(4)
}
```

Append `create_vamp_throttles_004()` to the migration list in `database/migrations.blood` and run `vamp db migrate`. Leave the version and schema unchanged after migration.

## Check before sending mail

1. Take the tenant from the current organization. Use a stable identifier of up to 128 ASCII letters, digits, hyphens or underscores.
2. Normalize the email exactly as you do for account lookup. Use `std.crypto.hmac_sha256` with a dedicated application secret to turn it into a 32-byte subject. Keep the secret and raw address out of policy names and logs.
3. Call `vamp_throttle.consume(extension_login_budget(), tenant, subject, now)` with `sql.Db` and server Unix seconds. Use the same secret, policy and time source across workers. Keep this check outside any transaction that might roll back the attempt.
4. Queue the email only when `allowed` is true. On denial, return HTTP 429 with `retry_after` seconds in the `Retry-After` header. Handle a database failure separately with HTTP 503.

## Test the window boundary

This test uses two requests per minute and a fixed subject so you can see exactly when the counter resets. Add it to your app’s tests and run `vamp test`.

```blood
test "each organization has its own sign-in allowance" {
    provide { std.sys.Clock.Live, sql.sqlite.Memory } {
        let _ = sql.migrate([vamp_throttle.migration(1)])?
        let policy = vamp_throttle.Policy { name: "login/email", limit: 2, seconds: 60 }
        let subject = [7u8; 32]
        assert vamp_throttle.consume(policy, "north", subject, 60)?.allowed
        assert vamp_throttle.consume(policy, "north", subject, 65)?.remaining == 0
        let denied = vamp_throttle.consume(policy, "north", subject, 90)?
        assert !denied.allowed && denied.retry_after == 30
        assert vamp_throttle.consume(policy, "south", subject, 90)?.allowed
        assert vamp_throttle.consume(policy, "north", subject, 120)?.allowed
    }
}
```

Fixed UTC windows allow a burst on either side of a boundary. Schedule `vamp_throttle.prune(now, 500)?` to reclaim space in batches. An expired counter stops affecting requests even if cleanup runs late.
