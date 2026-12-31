# Cautio on OPS-SAT PRETTY

**Flight release is on hold.** See the [immutable archive review](FLIGHT-READINESS.md) for outstanding hardware, custody and recovery decisions. The [ARM recovery bench](BENCH.md) and [ground tool](../tools/ops/satellite/preserve.blood) are separate from these synthetic telemetry packages.

**Local rehearsal.** Can an operator recover the lead-up to a warning in a 500-byte reply? Cautio tests that question using a simulated log of the PRETTY experimental processor (SEPP) and GNSS receiver. Only the data format and experiment are specific to this demonstration. All readings, times, event names and thresholds are invented. The executable has no connection to either device.

Flight requires [ESA registration](https://opssat.esa.int/register), an assigned experiment ID, current ESA instructions and the SEPP environment. Never submit an `exp0000` archive. ESA [describes the mission](https://opssat.esa.int/missions/pretty?tab=general+overview) and [explains eligibility, scheduling and ground testing](https://opssat.esa.int/faq).

## What changes compared with a log tail

AlbertaSat’s public Ex-Alta 2 code [rotates its log](https://github.com/AlbertaSat/ex2_obc_software/blob/18faab8950754e0c569d1073470b44e9af3d2fa7/ex2_system/source/logger/logger.c#L265-L287) and [returns up to the last 500 bytes](https://github.com/AlbertaSat/ex2_obc_software/blob/18faab8950754e0c569d1073470b44e9af3d2fa7/ex2_services/Services/source/logger/logger_service.c#L32-L107) from the selected file. Its separate [housekeeping service](https://github.com/AlbertaSat/ex2_obc_software/blob/18faab8950754e0c569d1073470b44e9af3d2fa7/ex2_services/Services/source/housekeeping/housekeeping_service.c#L623-L658) retrieves records by time or file number. We chose the same 500-byte budget for the reply, independent of ESA’s upload and downlink budgets. [Ex-Alta 3](https://albertasat.ca/ex-alta-3/) describes a Rust flight software design. Porting this idea would require its record format and resource limits.

The 16,384 synthetic records span 128 segments of 128 lines each. The first line of segment 73 contains the only `seppThermalWarning`. At the time of the warning, the last 500 bytes already include the full lead-up. Another 7,039 readings bring the combined trace to 1,135,351 bytes and move the warning out of the tail. In the optional comparison, both searches must select the same byte offset and return the same seven lines (9338–9344), including six readings from segment 72. The original JSONL occupies 497 bytes. Reframing those records as a compact JSON array costs 498 bytes. The budget applies to the array alone. The rest of the experiment report includes measurements and checksums.

Reproduce the lookup locally from the repository root with a freshly built CLI. Build the [operations tool](../.github/ci/README.md) and set `OPS="$scratch/check"` first.

```sh
mkdir -p satellite/build
"$OPS" fixture > satellite/build/pretty.jsonl
./cautio context seppThermalWarning satellite/build/pretty.jsonl
"$OPS" context-suite ./cautio "$(mktemp -d)"
```

The CLI reads a single stable file backwards. The flight benchmark generates the same bytes in memory, where it can time search separately from data generation. The indexed lookup is specific to this unique marker. Cautio’s folder search finds the segment, a literal match verifies the byte position within it, and both methods use the same line selection logic over the entire trace. The raw trace remains available alongside the index during this comparison.

## Local result

Use **scan** for the first experiment. It answers a single literal query without building or storing an index. The [scan prediction](prediction-scan.toml) includes the exact expected array. Keep **compare** for measuring the cost of Cautio’s full indexed search. Its [prediction](prediction.toml) includes the same array and checks for stale results. The [original v1.0 prediction](prediction-v1.0.toml) covers the earlier [desktop fixture](../tools/ops/satellite/ground.blood).

Both archives passed four emulated ARMv7 runs on Alpine 3.21 with the Cortex-A9 CPU model. All eight packet arrays matched byte for byte. The table gives the first two runs of each build. A second rehearsal with stricter output inventory checks took 393–608 ms for scan and 24,478–25,901 ms for compare. Each run exited cleanly. Both launchers rejected an output symlink, damage to a file and an executable change accompanied by a regenerated checksum manifest. Termination left no successful run status.

| Measurement | Scan · exp0000_v1.6 | Compare · exp0000_v1.7 |
| --- | ---: | ---: |
| Upload size | 192,061 B | 5,229,684 B |
| Unpacked size | 517,526 B | 10,020,700 B |
| Peak RSS | 9,740–9,864 KiB | 61,492–61,696 KiB |
| Executable time including generation and checks | 475–493 ms | 22,764–24,642 ms |
| Tail check | 3.95–3.96 ms | 4.1–4.9 ms |
| Reverse lookup | 68–96 ms | 96–117 ms |
| Index construction | — | 20.7–22.7 s |
| Lookup after indexing | — | 167–366 ms |

For the same query within the comparison build, the reverse lookup took less time than indexed retrieval even after excluding index construction. Compare also runs regex, replacement and integrity checks, so its total runtime covers more work. A tail is cheaper if the operator only needs recent records. The first scan run returned 1,700 bytes across all files, including the 498-byte array. Validate timing and memory use on FlatSat before drawing conclusions about flight performance.

## What runs in each package

* [Scan](../pretty_scan.blood) generates the trace and uses the shared [context selection](../context.blood) and [packet formatting](../telemetry.blood). It needs only standard output.
* [Compare](../pretty.blood) adds an in-memory filesystem, the desktop [folder database operations](../folder.blood) and [regex engine](../regex_search.blood). The index is recreated from scratch on every invocation.
* Blood 0.0.22 has no native ARMv7 target. The host build compiles to scalar WASI Preview 1, translates that to C with WABT, then links a static ARMv7 hard-float executable with Alpine musl. The [host](arm/host.blood) implements only output and exit for Blood. No interpreter, toolchain, mounted library, terminal, archive, credentials or live telemetry are needed on board.
* The compiled [launcher](arm/launch.blood) requires the physical experiment home and the `exp` account with UID 1024. It compares fixed filenames against the manifest, checks the executable against the digest embedded during packaging, then replaces itself with the worker. Setup taking 30 seconds or longer prevents launch. The single worker may use one full core. It has a 210-second wall alarm, 180 CPU seconds, 128 MiB of address space, disabled core dumps and a 64 KiB limit per output. SIGTERM stops it directly. Interrupted output is incomplete.
* The [expected transcript](../tools/ops/satellite/ground.blood) is generated from the prediction. The host rejects stderr and any missing, additional or changed guest bytes. It syncs files before reporting success and records the same final measurements in both output files. Check the operator’s independent exit record as well.
* The only writes are three files in `toGround/`. On a repeat run, the launcher removes those three names, refuses a symlink or unexpected residual files, and recreates the directory. Preserve each return before reuse.
* No special scheduling, network, instruments or platform controls are requested. The comparison covers indexed segment retrieval and explicit database replacement. Neither package exercises file change detection, the interactive picker, signed logs or GPU attestation.

## Blood launcher rehearsals

Two additional local packages ran twice each under ARMv7 emulation. Both transcripts matched the predictions and both rehearsals rejected interruption, redirected output and invalid contents. These durations are local worker times during concurrent builds.

| Package | Profile | Worker time per run | Saved archive SHA-256 |
| --- | --- | --- | --- |
| exp0000_v1.8 | scan | 1.405 s, 0.877 s | `5d340501fd2976e7f11ffc04ec74e0b55b98848cab4877ba9cb51f2455cf694d` |
| exp0000_v1.9 | compare | 72.477 s, 76.338 s | `ae2f3400d9bd7c644e5fc036c4da0d42050f1ce8d07aa7ab182a8bbdb8d35663` |

The v1.9 compile exceeded the first wrapper's 15-minute deadline. Linking resumed from the saved objects built with the same compiler flags and image. A clean rebuild has yet to establish reproducibility. The package verifier pins these two archives as well as the earlier v1.6 and v1.7. Use new IDs for new builds and keep independent pins. Flight remains on hold.

## Build and rehearse

**The optional comparison is on hold for reproduction.** The scan archive matched the recorded v1.6 digest. Rebuilding the comparison from a clean directory produced a different executable for v1.7. The [packager](../tools/ops/satellite/archive.blood) refuses a digest mismatch on those IDs even in an empty directory. Retain the original archives and their separate references. Do not promote a different build under either name. See the [reproduction evidence](FLIGHT-READINESS.md#scope-of-the-arm-evidence).

The current [Blood build](../tools/ops/satellite/build.blood) requires the reviewed local builder, compiler and linker. Save each upload digest independently. The earlier scan and comparison measurements apply to v1.6 and v1.7 alone. New builds need new IDs and measurements. Use the [bench guide](BENCH.md#frozen-tools) for the archived reference toolchain.

To inspect the original locally retained packages and rehearse the historical scan, set `SCAN_PIN` from the separate record and choose an unused output directory.

```sh
blood check
blood test context.blood telemetry.blood --timeout 240
"$OPS" package satellite/dist/exp0000_v1.6.tar.gz satellite/dist/exp0000_v1.7.tar.gz
"$OPS" rehearse satellite/dist/exp0000_v1.6.tar.gz "$SCAN_PIN" "$PWD/satellite/build/scan-rehearsal"
```

The rehearsal disables networking, restricts the container to one CPU and 200 MiB, unpacks as `exp`, checks the package before and after each run and compares results against the prediction. It also stops a third run, redirects the output directory to a symlink, damages the operator note and checks a changed executable with a newly generated local manifest. Each case must fail inside the disposable container. A termination message is expected only during this negative test. On macOS, prefix the test command with `caffeinate -i` for long runs. Results stay in the specified output directory.

The [Mru template](https://github.com/mruspace/opssat-pretty-template/tree/5e2d40b1c728c6a0b4f52659e9ee105a01d4d5d8) informed the runner, upload format, predictions, restart checks and operating budgets. Its `scripts/check-package.py`, `scripts/test-local.sh` and `scripts/check-results.py` work independently with this archive and TOML. Its [rules](https://github.com/mruspace/opssat-pretty-template/blob/5e2d40b1c728c6a0b4f52659e9ee105a01d4d5d8/docs/rules.md) give provisional ceilings of 300 seconds, 25 MB up and down compressed, 100 MB storage and 250 MB memory. Follow ESA's supplied documents if they differ.

## Before handing over a package

1. Save ESA's files promptly outside the repository. Confirm the assigned ID, runtime and CPU allowance, target ABI, available BusyBox tools, owner and home directory. Confirm the contact in [the scan note](README-scan.txt.in) or [the comparison note](README.txt.in). Keep ESA's image private.
2. Build from a reviewed revision. Replace the sample ID below with the assigned one. Change the version for every changed upload. The packaging tool refuses to overwrite different bytes under an existing name.
3. Rehearse the exact archive in ESA's image. Save the upload, printed SHA-256, prediction, source revision, operator note and both result directories together. Review any warnings and both sets of timings.

```sh
docker import --platform linux/arm/v7 /path/to/exp_env.tar.gz opssat-pretty-env
name=expNNNN_v1.6
"$OPS" build-satellite "$name" scan
pkg="satellite/dist/$name.tar.gz"
# The local rehearsal uses Alpine. Arrange the separate operator-environment run with ESA.
"$OPS" rehearse "$pkg" "$SCAN_PIN" "$PWD/satellite/build/assigned-rehearsal"
tar -xOf "$pkg" README.txt
```

4. Send only the approved archive, operator note and prediction through ESA's requested channel. Request the software environment and FlatSat results. Run the following on each return, keeping the original upload unchanged.

```sh
"$OPS" ground "$pkg" "$SCAN_PIN" /path/to/pack-flatsat-NNNN_TIMESTAMP.tar.gz
"$OPS" ground "$pkg" "$SCAN_PIN" /path/to/pack-NNNN_TIMESTAMP.tar.gz
```

5. Inspect the journal, host, UTC times, margin under load, user, phase timings and checksums. Resolve unexplained differences before giving flight approval. Any package change requires another rehearsal and ground review. Coordinate publication with ESA and credit the OPS-SAT Space Lab and TU Graz.

## Reading a return

Omitting `--sha256` enables local consistency checks only. A `MATCH` report does not establish origin or freshness. The verifier reads a result directory or a single ESA-style tar archive with `chg/toGround/` and a journal. Use plain tar files and directories. The reader rejects links, extension headers (including PAX and sparse files), mixed output directories and additional data after tar termination. Limits include 25 MB compressed, 101 MB for the expanded tar stream including padding, 100 MB of file data, 128 members and 64 KiB per output. It compares the returned SHA-256 values to all six upload members, rejects missing, mixed or unexpected results and checks the predictions. Checksums establish consistency with the saved upload. Host identity and run provenance still depend on the operator's records.

The verifier chooses the prediction from the uploaded operator note. The scan rows time generation and checksum, the tail check, reverse lookup, JSON framing and reporting success. In the comparison, the first six rows time log generation and checksum, the tail check, reverse lookup, building the index, indexed lookup and JSON framing. Subsequent rows measure four folder queries, segment replacement, three queries verifying the change and an integrity check. Times are differences between monotonic checkpoints in `run-info.txt` and include result checks and logging overhead. Treat small durations as approximate. The ground test independently reconstructs the log, the marker offset, the seven complete lines and the exact returned JSON array.

The 16,384-record fixture represents one query pattern. Comparing methods for a different mission requires representative data, query frequencies, a resource budget and approval from the operator. There is no retained index between runs.
