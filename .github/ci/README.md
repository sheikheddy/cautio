# Cautio regression checks

The [workflow](../workflows/ci.yml) builds the Blood [ops runner](../../tools/ops/ci/runner.blood). Run the following from the repository root on a trusted checkout with Blood 0.0.22, the approved local package stores and their provenance cache already available. The local commands use an external scratch directory, keep the operations build out of the checkout and disable network resolution.

```sh
set -eu
scratch="$(mktemp -d)"
export BLOOD_OFFLINE=1 BLOOD_TOOLCHAIN_AUTO=0 BLOOD_NO_VERDICT_CACHE=1
shasum -a 256 -c .github/ci/manifests.sha256
mkdir "$scratch/ops"
cp -R tools/ops/. "$scratch/ops/"
(
  cd "$scratch/ops"
  blood pkg fetch --offline --frozen
  blood check
  blood build --frozen -o "$scratch/check"
)
"$scratch/check" ci portable
# Apple Silicon macOS with Xcode tools, the root dependencies and sandbox-exec
"$scratch/check" ci native
```

The outer command checks Git paths, rejects linked inputs and disallowed source files and prints a snapshot digest. The single binary input, `docs/cautio.gif`, must match its exact SHA-256 in [the input list](manifests.sha256). Review the entire recording for sensitive text before updating this pin. The snapshot includes non-ignored untracked work and omits unstaged deletions. A local pass can depend on files missing from a pull request. Review the staged inputs separately. The macOS inner run uses a temporary home and the [sandbox profile](ci.sb). Never run an untrusted checkout on a personal machine.

## Coverage

Both jobs check the macOS suite sources for nonportable dependencies. The operations tests also require all eight suites and each of the 16 checkpoint results. Run the [standalone application checks](../../tests/HARNESS-COVERAGE.md#standalone-verification) separately for end-to-end execution with disposable credentials.

- **Portable** verifies dependency and workflow pins, parses the workflow, checks lint and runs reviewed tests for ops and satellite ARM. A fresh copy needs `blood check` before frozen test discovery.
- **Native** checks descriptor policy, runs workspace checks, lint and approved tests, builds the desktop, ops, benchmark, signer and launcher programs, and runs the synthetic desktop CLI suite. The signer is linked only.
- **Benchmark** runs pure canonical-header, corpus, attention, SSH argument construction and bounded-context tests. It never opens a connection. The built benchmark must reject the stale substitute and observe the equal-size refresh on the built desktop CLI. RSS and timings are observations, with no performance threshold.
- **Ops** checks the lint gate, deferred cleanup failures, a synthetic image table, bad pins, incomplete replicas, exact recovery from disjoint copies, bare output paths, no overwrite and rejection of linked or duplicate runtime checksums. Its Grype test uses artificial reports. No actual release scan is performed.
- **Signer** checks request bounds, full certificate envelope framing and single-file restrictions using fabricated bytes. It skips temporary key generation and the Keychain. These cases cannot establish certificate trust or device authorization.

## Review changes to the checks

- Compare [root names](blood-tests.txt) and each workspace's `ci-tests.txt` with actual test bodies. Review the [selection logic](../../tools/ops/ci/selection.blood) before updating an inventory. The complete list and selected preview must agree with the approved names. Execution counts, skips, failures and refusals are checked. Never run the full signing suites in this gate.
- Review [root](lint-baseline.txt) and [workspace](workspace-lint.txt) lint diagnostics against the complete output of `blood lint --frozen` after the workspace check. Each row contains the workspace, symbol, rule and SHA-256 of one diagnostic line without the newline. This binds the location when Blood emits one, along with the full text. For example, hash a reviewed line with `printf '%s' "$line" | shasum -a 256`. Ordering is immaterial. Added, missing, changed or duplicate diagnostics fail the gate. Remove stale rows when resolving findings. Only the exact clean summary is accepted for an empty workspace baseline.
- The remaining entries are dependency diagnostics for Blood 0.0.22. Check local patches against the locked source before changing them. Baselines record review scope and do not certify dependency safety.
- Inspect source, licenses, effects, FFI and changes to every [pinned input](manifests.sha256) before repinning. Both hosted jobs check the pins around package preparation. Local checks do not verify hosted downloads or runner availability.

## Hosted checks

The workflow runs on pull requests, merge groups, pushes to `main` and manual dispatch. Native checks depend on the portable job. Local results cannot establish hosted execution or branch protection.

For merge enforcement, require **Cautio required** from GitHub Actions, current results and independent review of changes to [owner rules](../CODEOWNERS), workflows, manifests, tests and baselines. Verify a failing pull request actually blocks merging. Keep default tokens read-only and restrict bypass rights.

No job signs, uploads an artifact, publishes, deploys, submits an intake or changes repository settings. The workflow uses no repository secrets. It omits key creation, Keychain execution, production trust, real archive and hardware tests, external signing helpers and release SBOM or vulnerability scans. Those release checks remain separate. Passing CI grants no production or conformance approval.
