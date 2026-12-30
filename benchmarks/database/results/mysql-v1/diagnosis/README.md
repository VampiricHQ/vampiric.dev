# Where MySQL reached the limit

We repeated the earlier exclusions with the newer [app revisions](../pins.json) on one CPU with a 512 MiB service limit and no swap. Each attempt started with an empty database. The MySQL daemon accepted a connection. When the HTTP application imported the larger fixture, the group started hitting its memory ceiling. No timed report survived in the four failed attempts. The service manager classified each one as an out-of-memory kill. These are observations from this reproduction. They cannot locate the exact point of failure in an older run.

| Capture | Input and settings | Highest anonymous memory sampled during import | Outcome |
| --- | --- | ---: | --- |
| base-tiny | Nightwire quick, original defaults | No import sample | [100/100 and 1,129 records](quick.json) |
| base-nw | Nightwire large, original defaults | 532,881,408 B | [Out of memory](base-nw.json) |
| base-coven | Coven large, original defaults | 532,819,968 B | [Out of memory](base-coven.json) |
| base-fang | Fangmates large, original defaults | 532,688,896 B | [Out of memory](base-fang.json) |
| test64-nw | Nightwire large, 64 MiB pool | 533,024,768 B | [Out of memory](test64-nw.json) |
| test-off-nw | Nightwire large, 128 MiB pool, Performance Schema off | 311,578,624 B | [600/600 and 260,174 records](no-instrumentation.json) |

The [sample sequence](samples.csv) covers the service control group, including its database and the application. A local observer checked the group approximately every 100 ms plus collection time. The sample number orders observations within one run. It cannot establish an exact duration. `bench-import` means the app was running its importer at the time of inspection. `db` means no app process was detected. File cache and anonymous memory come from `memory.stat`. `max_events` counts charges that hit the group limit. Each counter was read separately. These samples can miss short peaks and cannot establish which process was killed. The failure labels come from the operator’s service log. Machine-specific logs stay private.

We used the [original capture driver](https://github.com/VampiricHQ/vampiric.dev/tree/65deadd2ef1601df5e1e938f2331b768ff4c5002/benchmarks/database/host) for the four base runs. Its executable SHA-256 was `9367aafdc3638532e23810ccb146b33e877f218f3a58bca20255ee4f306d96e1`. MySQL 8.4.13 reported defaults of 128 MiB for the pool and Performance Schema enabled in its startup help. The original five-field session record did not query those two settings. Two diagnostic builds set the pool explicitly and read it back. The second also disabled and checked Performance Schema. Halving the pool alone failed. The second configuration retained the normal pool, InnoDB flush at commit, synchronized binary logging and repeatable read.

The [fresh three-app run](../) uses a single versioned driver with that second configuration in both the recovery preflight and each native service. The two successful diagnostic samples above are separate from those runs.
