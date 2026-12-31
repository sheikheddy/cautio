# Folder search on synthetic telemetry

On Apple Silicon macOS, run `build/ops ci native` from the
repository root with the [CI prerequisites](../.github/ci/README.md). The
suite builds both Cautio and the Blood benchmark in scratch. To use two
already built binaries, run `build/bench telemetry ./cautio`. The benchmark
uses a temporary folder and cache. It checks the matching filenames and
reports wall time for complete CLI calls, including startup and refresh.

The fixture contains 16,384 JSON records in 128 plain-text files. Each result
identifies a **file**. The benchmark does not measure per-event lookups, radio
latency or onboard performance.

For live token streams, signed prefixes, hardware limitations and software measurement, see [the H200 procedure](stream/README.md).

## ARM64 Linux example

One run of commit `7076a95` used Blood 0.0.22 with `BLOOD_CPU=generic`,
`--target linux-arm64 --release --opt=s`. The objects were linked with GCC
on Debian Bookworm and the executable was stripped. The ARM64 Linux container
had a one-CPU quota and a 256 MiB memory limit on a busy Apple Silicon host.

| Operation | Runs | Median | Range |
| --- | ---: | ---: | ---: |
| Build fresh index | 1 | 2,424.20 ms | — |
| Literal matching one file | 11 | 16.09 ms | 11.93–54.26 ms |
| Literal matching all files | 5 | 37.43 ms | 21.29–119.60 ms |
| Regex full scan with no matches | 5 | 48.94 ms | 22.50–197.32 ms |

The executable occupied 5,836,016 bytes. The 1,141,045 bytes of input produced
a 3,215,360-byte index. These measurements describe one run of the original
harness. The current Blood benchmark checks both refreshes and captures
stdout through a pipe.

## Freshness check

The benchmark replaces a marker with another of equal length and restores
the file's modification time. It requires the old marker to disappear and
the replacement to match exactly one file before it appends a record. After
the append it checks all three markers. CI also runs a deliberately stale
search implementation to confirm that the first refresh check fails.
