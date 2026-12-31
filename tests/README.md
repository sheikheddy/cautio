# Integration tests

For checks without signing keys, use the [local CI suites](../.github/ci/README.md). Build the [operations runner](../tools/README.md) before running the commands below.

## Isolated macOS tests

Run from the repository root on an ACL-capable local volume with Xcode command line tools and the receipt dependencies below. The full harness creates disposable signing identities. Keep production keys and private data out of its environment. For desktop search alone, run `build/ops cli-suite ./cautio` against a development binary.

    build/ops build-mac
    build/ops harness ./build/macos/cautio

The harness runs eight suites in separate homes. See the [control mapping and expected results](HARNESS-COVERAGE.md#application-controls). With a pinned reference checkout, [standalone](HARNESS-COVERAGE.md#standalone-verification) runs the same suites from an empty directory. Use `standalone-source` to reproduce the historical kernel source comparison.

Run `build/ops boundary-suite ./build/macos/cautio` to check helper calls, scratch files, issuer requests, profile separation and changes during verification. This suite requires the macOS `script` command for terminal refusal tests. It uses disposable profiles. See the [24 adaptations](HARNESS-COVERAGE.md#the-24-adaptations) for the scope of these checks.

## Receipt tests

Run these against a development build. Keep all test files outside the collection. The product target is an original SVG checkpoint illustration. No source media or existing Content Credentials are ingested as ingredients.

## End-to-end test

Install OpenSSL 3+ and c2patool 0.29.1 on PATH. Build the [Blood operations runner](../tools/README.md) first. Run all examples from the repository root.

    blood build cautio.main -o cautio
    build/ops receipt-suite ./cautio

This runs on disposable data. It checks the embedded credential, changes the visible fingerprint and expects a hash mismatch, checks that a changed source or incorrect checkpoint stops generation, and checks output isolation. It also removes the disposable log key before requesting a receipt.

## Evaluation with test trust lists

Use an isolated test machine with a trusted installation of [libfaketime](https://github.com/wolfcw/libfaketime). Supply the program's **two distinct PEM lists**, its input SVG and its RFC 3339 evaluation time. For example, on macOS with Homebrew:

    build/ops validate-receipt checkpoint.svg signer-list.pem tsa-list.pem \
        2026-12-30T18:00:00Z \
        "$(brew --prefix libfaketime)/lib/faketime/libfaketime.1.dylib" \
        > result.crjson

The library is executable code. Use a trusted system path, never a library from a test submission. The runner sets a private clock for one read-only c2patool process. The [SDK lacks a validation-time argument](https://github.com/contentauth/c2pa-rs/issues/2228). The runner checks the returned time and emits the original crJSON unmodified, including validation failures. A zero exit code means a report was produced at the requested time. Inspect the validation results separately. No clock override is used for generating receipts or for normal Cautio checks.

This harness only evaluates embedded SVG credentials offline. Use synthetic data. Retain the exact input hashes, tool version, time and results. Reconfirm the SDK's reported validation version and test procedure with the administrator before relying on them as evidence.

## ES384 signing boundary

The [external signer protocol](https://github.com/contentauth/c2patool/blob/v0.29.1/src/main.rs#L355-L421) uses a separate executable. It receives COSE signing input on stdin and returns signature bytes on stdout. Run only trusted executables in a controlled environment. The following checks use short-lived disposable identities and never need a personal Keychain.

    build/ops signer-suite ./cautio
    (cd tools/signer && blood check && blood test)

To also exercise rejection of a test certificate with actual program roots, supply the pinned `C2PA-TRUST-LIST.pem` after the binary path in `build/ops signer-suite`.

| Command | Configuration | Expected validation |
| --- | --- | --- |
| `--test-receipt` | No CAUTIO_TEST_RECEIPT_DIR | Public ES256 test credential with precisely the untrusted credential failure |
| `--test-receipt` | CAUTIO_TEST_RECEIPT_DIR | ES384 test issuer trusted under the configured test roots |
| `--receipt` | CAUTIO_RECEIPT_DIR | ES384 signer with CN Cautio trusted under the pinned program roots |

The production CLI requires terminal input and rejects recognized automated sessions. The signer still receives its input over a pipe. The macOS adapter accepts only canonical decimal reservations of 128 through 131072 bytes for ES384. It checks the profile and staged certificate chains again after approval and before releasing a signature. Tests exercise approval results and file replacement with synthetic inputs. They never open the device approval prompt.

Keep test and production directories disjoint and use separate credentials. When both are configured, test issuance compares the decoded first certificate in each chain. Test issuance also refuses the exact pinned production roots file.

For either external mode set the corresponding variable to an absolute, private (0700) directory outside the archive, log and local trust directories. Use a printable ASCII path without spaces. Its contents must include all three files below.

- `chain.pem` contains only the public signer certificate followed by its intermediates. Use a dedicated P-384 identity with common name Cautio.
- `roots.pem` contains the appropriate public roots. For `--receipt` the exact permitted bytes are the [pinned program snapshot](https://github.com/c2pa-org/conformance-public/blob/66084773fac2fd236ca3aac125b7a69cb04f80f2/trust-list/C2PA-TRUST-LIST.pem). Before any release compare the current program lists to the pins. On change review and update both the generator and evaluator, rerun the controls, and suspend use of stale roots.
- `sign` is a protected executable (0700). The optional [macOS adapter](../tools/signer/signer.blood) expects a separately provisioned matching Keychain identity. Build with `(cd tools/signer && blood check && blood build --release -o /absolute/private/path/sign)` in a private build environment. Sign and restrict access to the final executable under the deployment's code signing policy. It requires device owner authentication for each operation and requests a signature through Security.framework. The service may require additional authorization.

Use a dedicated identity with restricted key access. Never install a test CA in system trust. The adapter cannot enforce CA enrollment, the key's storage policy or revocation by itself. To rotate, provision a new identity and profile, verify the chain, switch directories, confirm the new signer and retire the prior credential under the issuer's process. Stop signing immediately on suspected compromise. Keep public verification evidence. These offline checks have no live revocation lookup or independent TSA timestamp. Test them in the deployment before relying on them.

## Published asset rubric

Use a clean checkout of [conformance-public](https://github.com/c2pa-org/conformance-public/tree/66084773fac2fd236ca3aac125b7a69cb04f80f2) and a disposable environment for their upstream evaluator. The Blood runner verifies the two program lists and the upstream evaluator before invoking it with the absolute interpreter path supplied below. These checks pin the exact evaluator, YAML rubric and both trust lists. Run locally on synthetic receipts.

    python3 -m pip install PyYAML==6.0.5 'git+https://github.com/adobe/json-formula-py.git@327a8d75669673c10db3051da816311ac2df8a32'
    build/ops receipt-rubric checkpoint.svg /path/to/conformance-public "$VIRTUAL_ENV/bin/python3"

The evaluator reopens the SVG with network lookups disabled. A report with all 31 rubric traits passing can still fail the independent certificate and asset checks. Both development modes must exit nonzero here. C2PA performs the actual assessment.

## Dependency checks

The Apple silicon receipt build uses pinned sources, a preloaded Cargo cache and the Xcode command line tools. Use a trusted Cargo and Rust compiler. c2patool requires Rust 1.96 or later. The review build used 1.101.0. Supply the following files in a private input directory.

| File | Source |
| --- | --- |
| `openssl.tar.gz` | [OpenSSL 4.1.1 release archive](https://github.com/openssl/openssl/releases/download/openssl-4.1.1/openssl-4.1.1.tar.gz) |
| `security.diff` | [Upstream backport for CVE-2026-120664](https://github.com/openssl/openssl/commit/93d9177064d51eeb03916a4ad21b7d701682d531.diff) |
| `CVE-2026-121481.diff` | [Upstream backport for CVE-2026-121481](https://github.com/openssl/openssl/commit/8fd92fd0e4a3c35ba9f7de57e25de08c155c82f1.diff) |
| `CVE-2026-133887.diff` | [Upstream backport for CVE-2026-133887](https://github.com/openssl/openssl/commit/0ce18774c6ee44d7cb3a471ec3cbc9e89dc0e04d.diff) |
| `CVE-2026-72896.diff` | [Upstream backport for CVE-2026-72896](https://github.com/openssl/openssl/commit/21f73c3321fd4e0da4ee4110731b91771acd89e7.diff) |
| `CVE-2026-107495.diff` | [Upstream backport for CVE-2026-107495](https://github.com/openssl/openssl/commit/77bd4ca5e559a92e4f0b2b23ce4b98a9d2975bbf.diff) |
| `CVE-2026-95690.diff` | [Upstream backport for CVE-2026-95690](https://github.com/openssl/openssl/commit/a454220a11d2deafca7acef43f529712a96e73ee.diff) |
| `c2patool.tar.gz` | [c2patool v0.29.1 source](https://github.com/contentauth/c2patool/archive/refs/tags/v0.29.1.tar.gz) |
| `poppler-26.12.0.tar.xz` | [Poppler source](https://poppler.freedesktop.org/poppler-26.12.0.tar.xz) for the optional full launcher |

To preload an empty Cargo cache, verify the c2patool archive against the SHA-256 in [the Blood builder](../tools/ops/runtime.blood), extract it and run `cargo tree --locked --target aarch64-apple-darwin -e normal,build` from the source directory. This step may download crates. Keep the same Cargo cache for the offline build. Use new output directories.

```sh
build/ops build-runtime "$PWD/build/receipt-runtime" "$INPUTS" "$INPUTS/c2patool.tar.gz"
build/ops verify-runtime "$PWD/build/receipt-runtime"
build/ops runtime-suite "$PWD/build/receipt-runtime"
```

The builder checks both archives, the [six OpenSSL patches](../patches/openssl-4.1.1.sha256), the [macOS manifest patch](../patches/c2patool-macos.patch) and the original Cargo lock. It applies the fixes in manifest order and disables [RFC 3779](https://github.com/openssl/openssl/blob/openssl-4.1.1/INSTALL.md#no-rfc3779). For CVE-2026-95690 it applies both library changes under `ssl/`. The upstream test and changelog changes target a different revision.

Cargo resolves the native dependencies offline, checks the resulting lock digest and builds with `--frozen`. The manifest patch removes c2patool's WASI-only dependency block. Cautio's standalone satellite experiment is independent.

The verifier checks the installed lock and build files, local code signatures, private library links, OpenSSL feature configuration and crypto library exports. Keep the inputs and build directory under trusted control. Local checksums detect accidental changes. They cannot authenticate a replacement of the entire build and its evidence. Ad hoc signatures provide no publisher identity. Use the [staging instructions](#stage-the-macos-runtime) for the full launcher and its explicit OpenSSL configuration.

Run the scanner with Grype and a preloaded, current database. The first command scans the exact native lock and the private OpenSSL version. The second is a separate reference scan of the original cross-platform lock with the tools on PATH. Never substitute a detached native lock for a build.

```sh
build/ops scan ./build/security ./build/native-scan
build/ops scan /path/to/upstream/Cargo.lock ./build/upstream-scan
grype sbom:/path/to/full-release.cdx.json --fail-on high
```

These partial scans retain version-only matches, including backports. A High or Critical match exits with status 2 and requires independent review before release. Keep the original reports, exact build hashes, upstream changes, test results, date and reviewer. Recheck the complete release inventory. Track applicable fixes through verification within 90 days. The [ops tests](../tools/ops/scan.blood) check report handling with synthetic findings.

## Stage the macOS runtime

Use the [verified inputs](#dependency-checks), including the Poppler archive, with Homebrew CMake and Xcode command line tools. Use fresh destinations. Keep the staged launchers and libraries together.

```sh
build/ops build-mac
build/ops build-runtime "$PWD/build/receipt-runtime" "$INPUTS" "$INPUTS/c2patool.tar.gz"
build/ops stage-mac "$PWD/build/security" "$PWD/build/macos/cautio" \
    "$PWD/build/receipt-runtime" "$INPUTS/poppler-26.12.0.tar.xz"
(cd build/security && shasum -a 256 -c SHA256SUMS)
build/ops verify-runtime "$PWD/build/security"
build/ops runtime-suite ./build/security
CAUTIO_MEMORY_ONLY=1 ./build/security/cautio search example ~/Papers
```

## SQLite integration tests

The full `blood test` run also includes two vendored [SQLite integration tests](../pkg/bsqlite/wal_shm_rw_tests.blood). One expects the matching Blood source tree with `std`, `pkg/bsqlite` and `pkg/verify` together. For a disposable run, place the Cautio checkout directly inside that tree and run from the Cautio directory. The other expects the SQLite CLI to remove its WAL files on close. With Homebrew SQLite installed, run `PATH="$(brew --prefix sqlite)/bin:$PATH" blood test --timeout 180` to allow time for large database cases.

For example, set `BLOOD_SRC` to a disposable copy of the matching toolchain source (tested with `0d07ddcf89721ce27cff19f8a346029fc0f28937`). It must contain `std/package.blood`, `pkg/bsqlite` and `pkg/verify`. Use a fresh `cautio` directory. From the Cautio checkout, after fetching its dependencies, run the following on macOS.

    mkdir -p "$BLOOD_SRC/cautio/.blood"
    cp -R .blood/pkgs "$BLOOD_SRC/cautio/.blood/"
    cp -R *.blood package.lock pkg "$BLOOD_SRC/cautio/"
    cd "$BLOOD_SRC/cautio"
    export PATH="$(brew --prefix sqlite)/bin:$PATH"
    export BLOOD_WS_TEST_COMPILER="$(command -v blood)"
    blood check
    blood test --frozen --timeout 600

To rerun only the two environment-sensitive tests, use `blood test --frozen pkg/bsqlite/wal_shm_rw_tests.blood -k 'another package can read a borrowed map' -k 'cross-process stock sqlite3' --timeout 300` from that same directory.
