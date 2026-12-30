# Compare one application at a fixed request rate

The [MySQL follow-up](../results/mysql-v1/) uses the [current memory settings](NATIVE.md) on all three apps. It preserves the failures under the previous defaults. Repeat a whole comparison with the same driver before comparing providers.

The [Coven and Fangmates archive](../results/communities-v1/) uses the same limits and a separate set of preflight checks. To capture either app, set `app=coven` or `app=fangmates` below. The log and report names include the app so runs can share one sealed environment.

See [the Nightwire results](../results/writer-v1/) for the six configurations, both memory exclusions and an optional glibc experiment. The experiment sets `MALLOC_ARENA_MAX=1` on **both** embedded services. Use a separate output directory and keep the original reports.

Use this check to answer a narrow question. Can the same app handle 600 scheduled actions in a minute, including its HTTP workers and its database, on one CPU with 512 MiB and no swap? It uses the large fixture and a fresh store for each attempt. Each provider gets one turn. The [capacity study](CAMPAIGN.md) uses independent pilots and six balanced rounds and cannot accept these files as scores.

To run an app on its own, start with [Nightwire](https://github.com/VampiricHQ/nightwire#run-locally), [Coven](https://github.com/VampiricHQ/coven#run-locally) or [Fangmates](https://github.com/VampiricHQ/fangmates#run-locally). None of those quickstarts needs the benchmark host.

## Capture a comparison

From this directory, follow [Prepare a new run](CAMPAIGN.md#prepare-a-new-run) through `--seal-pins`. Use a new directory, the same disk-backed `TMPDIR` throughout, CPU 8 for the driver and CPU 0 for the service, or equivalent distinct cores recorded in your environment. Retain the private log files outside the public results. The following commands assume Bash and the `driver`, `run`, `apps` and `native` paths from preparation.

```sh
app=nightwire
folder="$app-micro"
mkdir "$run/$folder"
for mode in embedded server sqlite postgres mysql mongodb
do
  extra=()
  case "$mode" in
    embedded|server) provider="hemocortex-$mode" ;;
    sqlite) provider=sqlite ;;
    postgres) provider=postgresql; extra=("$native/postgresql/bin") ;;
    mysql|mongodb) provider=$mode; extra=("$native/$mode/bin") ;;
  esac
  status=0
  taskset -c 8 "$driver" --trial micro 0 "$app" "$apps/$app" "$mode" scored 1 600 "${extra[@]}" \
    > "$run/$folder/$provider.json" 2> "$run/$app-$provider.log" || status=$?
  printf '%s exited %s\n' "$provider" "$status"
done
```

Inspect every failure before sealing. Keep the original output whenever a sample exists, even if the process reported failure. If a service died before producing a report, document the supporting evidence and save just the corresponding [failure code](../harness/campaign.blood) as a compact JSON object with one trailing newline. For example, use `{"failure":"oom"}` only after checking the kernel or service manager. Without evidence, record `missing-evidence`. Preserve an incomplete attempt even if you plan a rerun. Use a separate directory for each new comparison.

```sh
(
  cd "$run"
  sha256sum pins.json "$folder"/{hemocortex-embedded,hemocortex-server,sqlite,postgresql,mysql,mongodb}.json \
    > "$folder.sha256"
)
digest=$(sha256sum "$run/$folder.sha256" | cut -c1-64)
printf '%s\n' "$digest"
"$driver" --audit-load "$run" "$app" micro "$digest" > "$run/$app-results.json"
"$driver" --load-chart "$run" "$app" micro "$digest" > "$run/$app-latency.svg"
```

Publish the digest independently of the raw files. For offline review use the published digest rather than calculating a new one from the files under review. Both commands verify the six files, sealed environment, executable hashes, database settings, recovery evidence and generated input hashes. For measured windows they check timing, page history and recovered rows where available. A failure code alone is an operator report. A checksum can detect changed files but cannot independently establish the cause of a missing measurement.

## Read the chart

- **Shorter is faster.** P95 is the 570th duration after sorting 600 actions from shortest to longest. Each duration starts at the scheduled time, so it includes queueing, retries and the final page after a write.
- **Each group has its own Hemocortex baseline.** Divide the other database's p95 by the Hemocortex p95 in that group, using the original nanoseconds. At 2.00× the other database took twice as long. At 0.50× the other database took half as long. No ratio appears if the baseline was excluded.
- **Lower peak memory is better.** The limit covers the entire service. The chart uses the cgroup peak during the measurement window, after warmup. It includes charged file cache. Setup and restart have separate checks.
- **More on-time successes are better.** These are successful HTTP actions inside the two-second deadline. A full 600/600 means the app kept up at this rate. The offered load places a ceiling on the count. It cannot reveal how much higher the maximum rate might be.
- **A missing bar is an exclusion.** Check the raw report and the failure reason in `$app-results.json`. Failed requests can make an apparent response time shorter. The chart withholds durations for failed windows.
