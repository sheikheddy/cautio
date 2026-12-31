# ARM recovery bench

**Ground rehearsal only. Flight remains on hold.** The [Blood reader](arm/reader.blood) reconstructs a specific synthetic archive. The PRETTY telemetry packages answer a different question. See the [flight blockers](FLIGHT-READINESS.md) before treating any test as evidence for a mission.

## What the reader does

The [builder](../tools/ops/satellite/reader.blood) checks the manifest against a digest supplied by the caller. It compiles a table with the image length, whole-image SHA-256 and one SHA-256 for each one-MiB block into a static ARMv7 reader. The reader checks the table before use. It accepts no arguments and looks only for `replica-1.bin`, `replica-2.bin` and `replica-3.bin` in a trusted read-only directory.

For each offset the first block matching the recorded digest wins. Two identical wrong copies cannot overrule a correct one. A complete first pass verifies the entire image. The second pass checks all the blocks and the whole image again as it writes to stdout. Losing every valid copy of one block prevents recovery.

**Quarantine stdout.** A failure during the second pass can leave a partial transfer. A separate supervisor must enforce a deadline, check the exit status and keep the capture private. Only after successful completion should the ground operator run `accept` and reverify the result. Use a new destination in a private directory supporting hard links and directory sync. Recheck every visible output after a reset. A stuck storage controller still needs an independent watchdog.

## Reproduce the Blood rehearsal

From the repository root use a trusted Apple silicon host, the pinned Blood 0.0.22 compiler, cached packages, the [reviewed tool image](../tools/ops/satellite/build.blood) and Docker with ARMv7 emulation. Use the [scratch build procedure](../.github/ci/README.md) to build the operations tool and set `OPS="$scratch/check"`. Confirm the arm package passes `blood check` before running the trial. These commands need no spacecraft interface.

```sh
set -eu
umask 077
mkdir -p satellite/build
D="$PWD/satellite/build/new-blood-trial"
PIN=6d7205ed0ec71c2ff9fd78b84d9ecd0084d67bd1ba543f5a5b8f629c2443c583
(cd satellite/arm && blood check && blood test --frozen --timeout 300)
"$OPS" reader-trial "$D"
```

The [trial](../tools/ops/satellite/trial.blood) uses a new directory. It requires two matching builds before emulation. Inspect `results.json`, `release/build.json`, `demo.record`, the sample manifest and the actual files. For an independently reviewed run, supply the previously retained record digest in `ANCHOR`. The following commands refuse inconsistent evidence.

```sh
"$OPS" check-record "$D/sample.manifest" "$PIN" "$D/release" \
  "$D/boot.placeholder" "$D/READ-FIRST.txt" "$D/demo.record" "$ANCHOR"
"$OPS" transfer-trial "$D" "$ANCHOR" "$D/transfer-test.json"
"$OPS" handoff "$D" "$PIN" "$D/offline.zip"
```

The demo boot file explicitly contains placeholder text. Recording a digest cannot enforce what runs after reset. A real mission needs an independently protected boot chain, edition selection, custody and a verified receiver. Hashes check the bytes, leaving the truth of the original content to a separate review.

## Evidence from 31 December 2026

The local Blood run under `satellite/build/blood-recovery-v1` uses a 136,608-byte ARM reader. Its six recorded ARM source hashes matched the checkout during review. The Blood tool and the earlier ground implementation both verified the same custody record. The test image consists of one MiB each of ASCII A, B and C followed by lowercase abc with no newline. It is exactly 3,145,731 bytes.

| Case | Observation |
| --- | --- |
| Intact, third copy alone, disjoint damage, two matching wrong copies, one valid file beside a link and a pipe | Five complete recoveries with exit 0 |
| No copies, same block missing, oversized copies, only nonregular inputs, different edition | Five refusals with exit 1 and no output |
| External shell closed its pipe at 65,536 bytes | Pipeline status 141. The receiver refused the partial file. |
| Full output device | Status 1 with no output. No file published. |
| Uninterrupted control and retry | Both produced the complete reference image. |

The pipeline check was run separately under an emulated ARM shell. The Blood transfer trial also ran the control, closed pipe, full device and retry cases. It captured 65,536 bytes and zero bytes in the two error cases, both with exit 1, and published only the two complete 3,145,731-byte transfers. The [Blood transfer fixture](arm/transfer.blood) explicitly ignores SIGPIPE before invoking the reader and expects a handled write failure. Always treat any nonzero exit, signal or timeout as an unsuccessful run. No power interruption or physical storage fault was tested.

| Local comparison value | SHA-256 |
| --- | --- |
| Image | `5103e1a0e56e65106dc02446047791bc0ccc4d9b7246bc5c25624102e50b3cd1` |
| Blood reader | `1da5c6fe7ef6ad97450988b3089b1e034d3164517be19961456f605e922ab130` |
| Blood demo record | `6880aed32397052a7fef7bc6222b748e7a2ffd957901640235e35e7fc14e69de` |
| Blood handoff ZIP | `0f69c5474212ba79ad20e4b8203b8809eb8b041d8d461b081bf357bb6c59fec0` |

These values live beside the code. They confer no independent authority. A second builder and separate custodians must reproduce and verify them.

## Offline handoff

Give an independent reviewer the ZIP, a separately authenticated digest of the ZIP and the manifest digest. The [instructions](COLD-RESTORE.txt) need no online account. On the local machine two implementations recovered exactly the same image. The first two replicas contributed one block each and the third contributed two. Omitting the third copy prevented publication. An independent human restore remains open.

## Frozen tools

The local `satellite/build/qualification-tools-v1` holds a 713-file rehearsal inventory with the compiler, linker, saved images and frozen sources of the earlier implementation. Using a trusted operations binary and a digest retained independently, run the [inventory check](../tools/ops/satellite/cache.blood) before using the files.

```sh
"$OPS" verify-tools "$PWD/satellite/build/qualification-tools-v1" "$TOOLS_PIN"
```

Keep a read-only copy away from the workstation. The earlier static Rust reader and Python receiver are preserved as a separate reference in the source archive. The local record `satellite/build/arm-recovery-v1/BENCH.md` explains that build. The third matching rebuild from vendored crates and the Rust dependency review apply only to that implementation. The Blood build needs its own independent reproduction and target inventory.

## Physical pilot

Agree on platform limits and the safe state before collecting results. On two boards run six supervised interruptions in each of five phases covering boot, opening media, the first pass, the transfer and receiver publication. Keep controls and missed triggers separate. Record media readbacks, status, timing, power, memory and accepted bytes after cold restart. Stop on any incorrect acceptance, unexplained write, breached limit or host ability to replace the trusted reference. Passing the pilot would leave mission-specific environmental qualification, retention, independent review and operator approval open.
