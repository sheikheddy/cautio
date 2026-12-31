# Blood operations reference

Build once from the repository root with Blood 0.0.22. Run the commands below from that same root. The CLI, signer, launcher, benchmark and ARM source have separate package boundaries.

    mkdir -p build
    (cd tools/ops && blood pkg fetch && blood check && blood test && blood build --frozen -o ../../build/ops)
    (cd benchmarks && blood check && blood build --frozen -o ../build/bench)

## Mac and receipt checks

| Command following `build/ops` | Effect |
| --- | --- |
| `build-mac` | Build and test a hardened, locally signed CLI in `build/macos`. |
| `cli-suite EXE` | Check indexing, refresh, archive privacy, memory-only search, helper isolation and context. |
| `harness EXE` | Run `mac-suite`, `log-suite`, `receipt-suite`, `signer-suite`, `preflight-suite`, `routing-suite`, [`evidence-suite`](ops/checks/evidence.blood) and [`boundary-suite`](ops/checks/boundary.blood) with private temporary homes. Each also accepts `EXE` individually. |
| `boundary-suite EXE` | Trace helper use and check signer isolation, input integrity and refusal before publication. See the [24 adaptations](../tests/HARNESS-COVERAGE.md#the-24-adaptations). |
| `routing-suite EXE` | Exercise the [seven routing and coverage checks](../tests/HARNESS-COVERAGE.md#routing-and-coverage) with disposable collections and identities. |
| `standalone UPSTREAM EXE` | Verify the pinned reference files and run all eight Cautio suites, including the [16 checkpoint controls](../tests/HARNESS-COVERAGE.md#checkpoint-controls). Works outside the checkout. |
| `standalone-source UPSTREAM EXE` | Reproduce the previous `standalone` source comparison from the checkout. It still reports missing kernel criteria and exits nonzero. |
| `build-runtime NEW_DIR INPUTS C2PA_TARBALL` | Build the pinned local receipt helpers. See [the build prerequisites](../tests/README.md). |
| `stage-mac NEW_DIR CAUTIO RUNTIME POPPLER_TARBALL` | Stage the hardened CLI with private launchers and reduced PDF converter. Use absolute paths. |
| `verify-runtime DIR` or `runtime-suite DIR` | Verify installed files or run regression tests against a private copy. |
| `inventory SOURCE` or `scan SOURCE NEW_DIR` | Print CycloneDX or scan with a local Grype database. Use an installed runtime or the upstream lockfile. |
| `validate-receipt SVG SIGNER_PEM TSA_PEM RFC3339 CLOCK_LIBRARY` | Evaluate using the supplied test time in a separate process. Read the actual validation results. |
| `receipt-rubric SVG CONFORMANCE_PUBLIC INTERPRETER` | Use the pinned C2PA evaluator with its own external environment. Require all 31 traits, a bound claim, the correct profile and credential trust. |
| `ci portable` or `ci native` | Run reviewed tests in a disposable snapshot. See [CI](../.github/ci/README.md). |

The signing tests use disposable keys. The Keychain adapter is a separate [Blood package](signer/signer.blood). See [the signer setup](../tests/README.md) before provisioning. No build command enrolls an identity.

## Ground operations

Use a fresh destination when publishing. Keep SHA-256 pins outside the files being checked. The [satellite guide](../satellite/README.md) covers the emulator, package constraints and flight hold.

| Command following `build/ops` | Effect |
| --- | --- |
| `fixture` or `context-suite EXE EMPTY_DIR` | Write synthetic telemetry to stdout or test context against the predicted packet. |
| `build-satellite ID scan` or `build-satellite ID compare` | Cross-compile and package a new version. |
| `pack ID ARM_EXECUTABLE PROFILE` | Package a reviewed build with its sibling `run`. |
| `package ARCHIVE...` | Inspect the package structure and print digests. |
| `rehearse ARCHIVE PIN NEW_DIR` | Run twice in emulation, compare outputs and check interruptions and bad inputs. |
| `ground ARCHIVE PIN RETURN...` | Check returned directories or archives against the pinned package and local prediction. |
| `seal IMAGE NEW_MANIFEST` | Record block and full image hashes and print the manifest pin. |
| `verify-image MANIFEST PIN IMAGE` | Check every block and the full image. |
| `recover MANIFEST PIN NEW_IMAGE COPY...` | Reconstruct using any matching block, verify, then publish without replacement. |
| `build-reader MANIFEST PIN RELEASE` | Embed the pinned table into the ARM reader and write build provenance. |
| `record MANIFEST PIN RELEASE BOOT NOTES NEW_RECORD` | Record the hashes of the installation inputs. |
| `check-record MANIFEST PIN RELEASE BOOT NOTES RECORD ANCHOR` | Check those inputs against the independently retained record hash. |
| `accept MANIFEST PIN TRANSFER NEW_IMAGE` | Verify a quarantined transfer before publication. |
| `reader-trial NEW_DIR` | Rebuild the synthetic reader twice and exercise ten recovery cases. |
| `transfer-trial TRIAL ANCHOR NEW_REPORT` | Test full output, broken pipe, write failure and retry. |
| `handoff TRIAL MANIFEST_PIN NEW_ZIP` | Export the synthetic offline restoration exercise. |
| `verify-tools CACHE PIN` | Check a frozen tool inventory against its external hash. |

The [stream benchmark](../benchmarks/stream/README.md) has its own `build/bench` commands. A successful diagnostic capture carries no hardware-execution guarantee.
