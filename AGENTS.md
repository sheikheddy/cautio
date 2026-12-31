This is a Blood package (`package.blood` + `.blood` files).
Run `blood guide` for syntax/laws, `blood guide std` for typed stdlib signatures, and `blood guide list` for all topics.
Run `blood check` and `blood test` after edits (both auto-sync disk).

For credential-free checks build the ops runner in scratch as described in [.github/ci/README.md](.github/ci/README.md). Run `"$scratch/check" ci portable` and, on arm64 macOS, `"$scratch/check" ci native`.
The native suite runs Blood check and selected tests in a disposable copy. Unfiltered test runs can generate signing keys.
See [.github/ci/README.md](.github/ci/README.md) for coverage, prerequisites and how to review test inventory changes.
