Hemocortex lets your Blood app keep relational data in an embedded journal or talk to a separate database process on the same machine. Both modes provide `sql.Db`. A journal app can use the same story queries as it moves from one local process to several workers.

## Start with an embedded database

`vamp add hemocortex` finishes without a setup prompt. It leaves database creation to the app. Choose a separate development file or a local server before preparing data.

For a new server app, select Hemocortex at creation time.

```sh
vamp new journal --full-stack --hemocortex
cd journal
vamp db prepare
```

For an existing SQLite app, `vamp add hemocortex` adds a connection example in `app/services/vamp_hemocortex.blood`. It leaves the current database and boot configuration in place. Use the generated `extension_hemocortex` probe on a separate file. A result of zero means the probe found no applied migration version. Use migrations to check the schema itself.

The CLI pins the [same commit as v0.0.1](https://github.com/VampiricHQ/vamp_hemocortex/tree/80f44d0c6e953e8eaf6f032cc5328f6141d9adb7). The engine needs filesystem and clock access. The server client needs network and clock access. Review these grants in `workspace.blood`.

## Verify that a story survives reopening

Add this test to your app's test directory under its namespace. It creates a temporary journal, writes one story and opens the same journal again. The two scopes deliberately close the first connection before opening the second.

```blood
test "a story survives reopening" {
    provide { std.sys.SystemEnv, std.sys.SystemFs,
              std.sys.Net.Live, std.sys.Poll.Live, std.sys.Clock.Live } {
        let dir = std.r#test.TempDir.new()?
        defer dir.close_quiet()
        let file = dir.join("stories.hcx")?
        provide { vamp_hemocortex.Open(file) } {
            let _ = sql"CREATE TABLE stories (id BIGINT PRIMARY KEY,
                title TEXT NOT NULL)".exec()?
            let title = "Night train"
            let _ = sql"INSERT INTO stories VALUES (1, $title)".exec()?
        }
        provide { vamp_hemocortex.Open(file) } {
            assert sql"SELECT title FROM stories WHERE id = 1"
                .scalar<str>()? == "Night train"
        }
    }
}
```

Run the test with `blood test --engine native`. In the application, put schema changes in migrations and share a single embedded owner across workers. When copying a journal, close it first and keep the entire matching `.head` directory with the `.hcx` file.

## Move to a local server

Let the server own the journal. Give each database worker its own session with a configured target such as `hc://127.0.0.1:22122`. The experimental listener has no authentication. Keep it on trusted loopback and match engine versions across both modes.

Check new queries against the [supported SQL grammar](https://github.com/VampiricHQ/hemocortex/blob/860d7cdb43cec4db24e9a4a384fb1182da647bab/spec/sql.md). The adapter uses PostgreSQL-style parameters and implements a subset of SQL.
