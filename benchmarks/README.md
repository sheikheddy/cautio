# Folder search on synthetic telemetry

From the repository root, run `python3 benchmarks/telemetry.py ./cautio` on
Linux or macOS with Python 3.9 or later. The script uses the standard library
and a temporary folder and cache. It checks the matching filenames and reports
wall time for complete CLI calls, including startup and the folder refresh check.

The fixture contains 16,384 JSON records in 128 plain-text files. Each result
identifies a **file**. The benchmark does not measure per-event lookups, radio
latency or onboard performance.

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
harness. The script here adds checks after the refresh and captures stdout
through a pipe.

## Freshness check

The script replaces a marker with another of equal length and restores the
file's modification time. In the example run, Cautio still found the old
marker and missed the new one. Appending a record changed the file size and
triggered a refresh. The script checks that all three markers have the expected
results after that refresh. Keep the original records independently if you
need to audit changes.
