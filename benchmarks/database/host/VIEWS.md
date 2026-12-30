# What could each visitor actually see?

A final vote total can be right even if someone saw a stale ranking. A chat can exist after a restart even if both visitors were told they created the match. To test these cases, the [timed driver](live.blood) now checks the final page for each action, and the [offline reader](screens_archive.blood) checks whether one transaction order explains **all the pages and the reopened store together**.

## Quick fixture

All 18 controls passed on December 30, 2026. Each linked report contains 100 untimed warmup reads followed by 100 scheduled actions over five seconds. Each application and its database shared one logical CPU, 512 MiB and zero swap. A POST and its redirected GET count as two separate transactions in the replay. Together, the 1,800 timed actions produced 2,280 transactions. No retry was needed.

| Raw samples | Hemocortex embedded | Hemocortex server | SQLite | PostgreSQL | MySQL | MongoDB | Rows after restart |
| --- | --- | --- | --- | --- | --- | --- | ---: |
| Nightwire | [100/100](views/nightwire-embedded.json) | [100/100](views/nightwire-server.json) | [100/100](views/nightwire-sqlite.json) | [100/100](views/nightwire-postgres.json) | [100/100](views/nightwire-mysql.json) | [100/100](views/nightwire-mongodb.json) | 1,129 |
| Coven | [100/100](views/coven-embedded.json) | [100/100](views/coven-server.json) | [100/100](views/coven-sqlite.json) | [100/100](views/coven-postgres.json) | [100/100](views/coven-mysql.json) | [100/100](views/coven-mongodb.json) | 1,120 |
| Fangmates | [100/100](views/fangmates-embedded.json) | [100/100](views/fangmates-server.json) | [100/100](views/fangmates-sqlite.json) | [100/100](views/fangmates-postgres.json) | [100/100](views/fangmates-mysql.json) | [100/100](views/fangmates-mongodb.json) | 1,131 |

For each app the recovered records had the same digest across all six configurations. These are fresh controls. The [earlier excluded runs](NATIVE.md) remain excluded. The workload here cannot measure sustained capacity.

The [larger runs](TRAFFIC.md) use the same checks for a minute at ten actions a second on Hemocortex server. One service rejected requests under load. The [Coven follow-up](COVEN.md) keeps those failures visible.

## How a response becomes evidence

The driver authenticates each visitor with a real session, checks the signed-in name and extracts a compact set of public facts. Forms, headers, cookies and page HTML are discarded. The last GET has its own start and end, including when an earlier attempt returned 503. The elapsed time of the logical action still includes queueing, retries and redirects. The driver records the response time before parsing the HTML.

| App | Facts checked |
| --- | --- |
| [Nightwire](../harness/screen_night.blood) | Story, title, link, author, rank, distinct votes, whether the viewer voted and number of comments. The story view also binds the ordered thread to each comment ID, parent, author and body. |
| [Coven](../harness/screen_coven.blood) | Total visible count and the newest 50 accessible notes, ordered by descending ID. Each card binds ID, author, friends-only audience and text. A pending invitation gives no access. A direct read must return exactly the requested note by the visitor. |
| [Fangmates](../harness/screen_fang.blood) | Highest eligible profile, its fields and decision buttons, match count, chat partner and empty conversation. Only the completing like may redirect to a new chat. |

Each entry in `warm_views` must match the initial fixture. The `page` of an observation stores public IDs, counts and where needed a digest of the validated fields. Coven's recovered `post_ids` associate generated IDs with publish actions by the unique text of each post. Nightwire obtains reply IDs from the validated redirect fragment.

## How the order is checked

For action number *i*, the number `2*i-1` represents a POST, when present. The number `2*i` represents the GET, including the final GET after a redirect. For example, if action 1 casts a vote and action 2 reads a ranking while it is in flight, `[4, 1, 2]` means the ranking was read first. It can still show the old score. If the vote had completed before that read started, the same order would be rejected.

The [search](../harness/visibility.blood) considers operations starting before the earliest outstanding response. Compatible reads can run first because they change no records. If several writers are possible it tries a different order when later evidence contradicts an earlier choice. It accepts only a complete order. Requests that overlap in time form a group. A long-running request can connect several otherwise separate pairs. A failed pass can identify a new writer order for each independent group. No part of that pass counts as evidence. The checker starts again from the fixture and accepts only a pass that explains every operation. The search stops after 32 passes. The [regression tests](../harness/visibility_tests.blood) cover 32 independent pairs, a full 2,000-action Nightwire trace and an overlapping group that exhausts the limit. An unresolved result stays ineligible, even if some other order would have worked.

Search and independent replay both reject more simultaneous transactions than the [client limit for that offer](../harness/driver.blood), at most 64. A slot can be reused as soon as its prior interval ends. The report also checks overlap across entire actions, including the gap between a POST and its follow-up GET.

The offline reader checks the proposed order again without searching. Each operation must appear exactly once. Its earliest legal time must precede its own response. The reader recomputes the screens and expected final inventory, then compares that inventory with both recorded digests. Negative tests cover contradictory reads of the same vote, reversed writer order, stale warmups, a false completing like, exchanged post IDs and altered transaction tokens.

This establishes consistency with **one possible order** of the measured operations. It cannot reveal the engine's actual internal ordering, prove isolation for arbitrary SQL or vouch for an untrusted capture host. Earlier samples with no page evidence retain `state_checked: false`. A failed read, missing outcome or unresolved history cannot pass just because the store reopened.

## Verify offline

Use Blood 0.0.24 in this directory. The digest covers the filename, LF and unmodified report bytes in table order. No database installation is required.

```sh
blood run --frozen -- --verify-views views 9429b67db5175c8998999de2a18a0aaf69884288dfdad6e6132e9d9dc0d4d5f4
```

## Reproduce the live controls

Build the [capture revision](https://github.com/VampiricHQ/vampiric.dev/tree/5c56129b4225a42395d23df0cc2be5e7eedcb0af/benchmarks/database/host) with the [host prerequisites](README.md#drive-the-imported-workloads) and [native database binaries](NATIVE.md). Each report identifies the executable digests. We used the existing application benchmark builds on a shared Linux development machine. Keep test builds on loopback and use a disposable private `TMPDIR` on the volume under study.

```sh
app=nightwire
root=/absolute/path/to/nightwire
taskset -c 8 "$build/db_host" --exercise micro 0 "$app" "$root" embedded quick 1 100
```

Substitute `server`, `sqlite`, `postgres`, `mysql` or `mongodb`. Append the absolute native binary directory for the last three. Repeat for Coven and Fangmates with matching lowercase app names and checkout roots. The driver core must be physically distinct from the service core. Keep failed reports and exit statuses. A startup failure needs a separate record.
