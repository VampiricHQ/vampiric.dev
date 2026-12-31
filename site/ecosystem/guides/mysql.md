Use Vampiric MySQL when your app needs to work with an existing MySQL database. A ticketing app can reserve a seat with a parameterized update and use the affected row count to decide whether to show a confirmation.

## Configure a database worker

There is no local setup prompt. Choose a development database and user before connecting the worker. Adding the driver leaves your current schema and data in place.

Install MariaDB Connector/C 3.x and its development files on the build host. The runtime also needs `libmariadb`. The native bindings target the Connector/C layout on little-endian LP64 systems. The package was tested on Linux x86-64 with MySQL 8.4.

After `vamp add mysql`, review `app/services/vamp_mysql.blood`. The generated `extension_mysql` starts with `garden` for both database and user. Change these to match your application. Supply the password from your server's secret store.

For a private Unix socket, pass an absolute path to the starter.

```blood
let config = extension_mysql(.Socket("/run/mysqld/mysqld.sock"), password)
```

For a remote host, use the database hostname and the trusted certificate authority file installed on the server.

```blood
let config = extension_mysql(.Tls {
    host: "db.example.org", port: 3306, ca: "/etc/garden/db-ca.pem",
}, password)
```

Provide `vamp_mysql.Native` at the native entry point. Open one `vamp_mysql.Open(config)` layer per database worker and keep it for that worker's lifetime. The calls are synchronous. Choose the worker count to fit your database's connection budget.

## Reserve a seat

Use an InnoDB table named `events` with a unique numeric `id` and a nonnegative `seats` count. Check the viewer's permission to reserve that event before calling this helper.

```blood
priv fn reserve_seat(id: i64) -> bool needs { sql.Db } fails { sql.Error } {
    let changed = sql.tx_write(|mut tx: sql.Tx| -> i64 {
        tx.exec(sql"UPDATE events SET seats = seats - 1
                    WHERE id = $id AND seats > 0")?
    })?
    changed == 1
}
```

The adapter binds `id` as a value. Keep table names, column names and ordering in application code. A result of `false` means the event is missing or sold out. Handle a database error separately. Send a confirmation only after the transaction commits.

## Check the result

In a disposable database, give event 7 one seat. Call `reserve_seat(7)` twice. Expect `true`, then `false`, and a remaining count of zero.

Review schema changes for the MySQL dialect before switching an app from SQLite. Execute one statement per call and keep DDL outside transactions. The [adapter tests](https://github.com/VampiricHQ/vamp_mysql/blob/v0.0.1/adapter_tests.blood) include temporary tables, parameter binding and rollback examples.
