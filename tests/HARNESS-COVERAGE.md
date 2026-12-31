# Review of 99 passing Apple harness assertions

[Upstream revision d324d0f6](https://github.com/iabdullah215/apple-security-harness/tree/d324d0f6e479da7dfcc47ecfe0cc1165b26e006c) · [Earlier controls and failed assertions](#application-controls)

Each ID identifies one **passing** line in the archived output, numbered in source order within its own run. The expectation column summarizes that line. The final column explains how the idea applies to Cautio. Several expectations can exercise a single control. These counts measure audit coverage, with overlapping Cautio tests.

| Original run | Strengthened | Existing | Adapted | Reviewed |
| --- | ---: | ---: | ---: | ---: |
| L · Linux isolated self-tests | 34 | 9 | 14 | 57 |
| M · macOS synthetic scanner fixtures | 22 | 10 | 10 | 42 |
| **Total** | **56** | **19** | **24** | **99** |

**Strengthened** includes new regression checks and stricter validation. **Existing** means Cautio already enforced the relevant application rule. **Adapted** identifies the 24 items previously marked **Outside**. These have no direct equivalent in Cautio. The new tests exercise the underlying safety properties at the application boundary. For example, two isolated signed histories can demonstrate record pairing. They cannot demonstrate anything about a second macOS boot.

## Where to verify the changes

- [Boundary suite](../tools/ops/checks/boundary.blood) covers the 24 adaptations together with [helper](../helpers.blood), [receipt](../receipt.blood) and [signer](../tools/signer/signer.blood) unit tests. See [how to read these checks](#the-24-adaptations).
- [Evidence suite](../tools/ops/checks/evidence.blood) covers guidance, observation, review, pairing, replay, anchors, disclosure, coverage and trust. It uses disposable files, test certificates and local helpers.
- [Log](../log.blood) and [CLI](../check.blood) handle the optional `--append-reviewed` operation. See [usage and limitations](../docs/guide.md#preview-a-checkpoint). A preview is an unsigned comparison record and can be fabricated by someone who controls it.
- [Receipt validation](../receipt.blood) and [receipt model](../receipt_model.blood) enforce the C2PA profile, canonical encoded values, unambiguous fields, one measured exclusion and the hash of the covered bytes.
- [Harness](../tools/ops/checks/harness.blood) checks every required result in each suite. [Operations validation](../tools/ops/checks/receipt.blood) binds trust to the correct signature. [Dependency report checks](../tools/ops/scan.blood) have synthetic positive and negative inputs. A report with zero matches cannot certify the inventory is vulnerability-free.
- [Preflight](../tools/ops/checks/preflight.blood), [routing](../tools/ops/checks/routing.blood), [macOS](../tools/ops/checks/mac.blood), [signed log](../tools/ops/checks/log.blood), [signer](../tools/signer/signer.blood) and [path checks](../paths.blood) cover the earlier controls. The signer authorization flow is source-reviewed only. No real Keychain or user approval prompt is used in these tests.

Run `build/ops harness ./build/macos/cautio` on macOS with the [test helpers](README.md). Use `build/ops evidence-suite ./build/macos/cautio` for just the nine evidence checks. [Project CI](../.github/ci/README.md) and the unfiltered [Blood test run](README.md#sqlite-integration-tests) exercise additional parser and inventory cases.

## The 24 adaptations

Filter the tables below for **Adapted** to find all 14 Linux and 10 macOS cases. Each row names the regression check. Run `build/ops boundary-suite ./build/macos/cautio` to see the eleven results. The signer request limits also have dedicated tests in `tools/signer`.

The runner uses disposable credentials and records operation names at the helper boundary. It checks the order of calls, the files and arguments that cross that boundary, and the absence of calls after a refusal. It changes selected inputs after successful verification and checks for both refusal and the absence of a published receipt. The **staging** and **checkpoint** cases extend the lifetime checks to offline validation settings and the trusted HEAD.

Terminal input and known automation markers help prevent accidental production requests. These checks cannot authenticate a person. The tests use a temporary terminal only with synthetic profiles. Directory and certificate comparisons apply when both profiles are configured. They cannot establish that two different certificates use different private keys. File checks before and after a call can detect persistent changes, while a transient change restored between checks may go undetected.

## Linux isolated checks

| ID | Upstream expectation | Disposition | Cautio rule or limitation |
| --- | --- | --- | --- |
| L01 | Pool inventory of eight constants | Adapted | **Inventory**. Compare all eight advertised check flags with an independent set. A missing, extra or repeated operation fails. |
| L02 | Predicted register value | Existing | Preflight log prediction compares independently verified CMS content with the proposed digest. |
| L03 | Matched bits versus controlled bits | Existing | Receipt checks separate a valid signature from issuer trust. A public test key remains untrusted. |
| L04 | Prediction precedes the event | Strengthened | Observation and replay check the local time before signing and verify the resulting signed payload. |
| L05 | Missing prediction record | Strengthened | Review refuses a missing record or operand before any signing call. |
| L06 | Verbatim marker | Strengthened | Disclosure checks known private text and filenames in output and encoded artifacts. |
| L07 | Transformed marker | Strengthened | Disclosure recognizes alternate hex and Base64 forms of fixture markers. |
| L08 | No hits alone cannot prove safety | Strengthened | Disclosure requires a visible control. The dependency report must identify the expected input and Rust matching policy. |
| L09 | Base64 container contents | Strengthened | Disclosure decodes and inspects the embedded manifest. The CLI rejects noncanonical encodings. |
| L10 | Faulting load destination | Adapted | **Errors**. Attribute a helper failure to CMS verification and the exact log entry. Private helper diagnostics stay out of the CLI error. |
| L11 | Measure actual mask width | Strengthened | The receipt parser decodes each reference and requires 32 bytes for its declared SHA-256 profile. |
| L12 | Scratch register convergence | Adapted | **Calls**. Match the staged CMS entry and its certificate to the same private work directory on each verification. |
| L13 | Function prologue warning | Adapted | **Helper**. Inspect executable mode before invoking a helper. A set-group-ID test program must be refused without a call. |
| L14 | Preservation of saved registers | Adapted | **Lifetime**. Change the staged certificate after verification. Refuse to initialize, verify or append. Keep the prior checkpoint intact. |
| L15 | Tail call ends a register lifetime | Adapted | **Lifetime**. Check scratch cleanup after success and after rejection. A second request must get a different scratch path. |
| L16 | Infeasible sign extension | Adapted | **Signer**. Reject negative, signed, padded, undersized and overflowing reservation sizes before user authorization. |
| L17 | Feasible register route | Adapted | **Signer**. Accept both valid size boundaries and verify a disposable ES384 signing request reaches its intended handler. |
| L18 | Identical trailer | Existing | Receipt drawing requires the original suffix byte for byte. A changed element fails. |
| L19 | Explicit benign-only mode | Existing | Routing owner isolates test and production profiles. The harness only requests test receipts with disposable keys. |
| L20 | Read state at run time | Existing | Preflight live-state checks change ACLs, signer permissions and HEAD between observations. |
| L21 | Start from an empty directory | Existing | The harness relocates each child into a fresh cwd, home and temporary directory. |
| L22 | Timestamped prediction | Strengthened | Observation brackets the preview time with two live clock readings. Review rejects zero and future times. |
| L23 | Refusal without confirmation | Strengthened | Reviewed append requires an explicit private proposal. The ordinary append command retains its prior behavior. |
| L24 | Non-terminal gate | Adapted | **Session**. Reject production receipt requests through a pipe or null input before invoking any helper. |
| L25 | Terminal success gate | Adapted | **Session**. Use a temporary terminal to pass the input check. An untrusted issuer must still fail the independent roots check. |
| L26 | Agent-context gate | Adapted | **Session**. Test CI and known agent markers, including an agent with a terminal. Neither route may invoke the signer. |
| L27 | Repeat in a separate boot | Strengthened | Pairing initializes two independent folders and histories. This checks independence without restarting macOS. |
| L28 | Pair each prediction with its result | Strengthened | Pairing swaps previews in both directions and refuses both. Replay verifies signed bytes against the right proposal. |
| L29 | Bounded title | Existing | The receipt profile requires the exact fixed title for each mode. Altered titles fail the report test. |
| L30 | Decimal numeric fields | Strengthened | Reviewed sequence numbers are canonical JSON integers. Quoted numbers fail. |
| L31 | Explicit choice from a saved record | Strengthened | Review compares every field, including the data-match flag. Flipping just that flag fails. |
| L32 | Record chronology | Strengthened | Observation and review require a positive time no later than the local check. This provides no trusted timestamp. |
| L33 | Derived value matches inputs | Strengthened | Coverage recomputes the data digest from the visible SVG and measured boundaries. |
| L34 | Wrong derived value | Strengthened | Coverage tests alter one covered byte and a reported exclusion and require rejection. |
| L35 | Separate privileged and client roles | Existing | macOS file tests exercise owner and ACL restrictions. Production signing is delegated to a separate executable. |
| L36 | Read fault syndrome | Adapted | **Errors**. Distinguish output overflow from an ordinary failed command. Unit tests also cover timeouts, launch errors and invalid UTF-8. |
| L37 | Client-to-daemon UID trace | Adapted | **Calls**. Observe the actual CLI-to-helper arguments and environment. Reject inherited secret markers, unexpected authority or a passphrase reference on a verification call. |
| L38 | Session identity match | Strengthened | Pairing checks root digest and previous signed HEAD together. A different history fails. |
| L39 | Independent runs have distinct evidence | Strengthened | Two newly initialized histories reject each other's proposals. Replay rejects the earlier state of the same history. |
| L40 | Require a benign control | Strengthened | Evidence checks restored verification, successful publication and a visible disclosure marker before accepting negative results. |
| L41 | Keep records associated individually | Strengthened | Replay leaves both original and fresh review files unchanged and matches the successful append to the fresh payload. |
| L42 | Attachment cap | Existing | Receipt SVG reads stop at 256 KiB, CMS entries at 64 KiB. The signer bounds request length and reservation size. |
| L43 | Agent gate in an alternate mode | Adapted | **Roles**. Keep automated development receipts separate. A test request cannot reuse the configured production directory or leaf certificate, including via an alias. |
| L44 | Hexadecimal disclosure | Strengthened | Disclosure tests both uppercase and lowercase hexadecimal text. |
| L45 | Binary disclosure | Strengthened | The marker check handles binary prefixes, zero bytes, the CMS envelope and decoded C2PA data. |
| L46 | Benign lookalike | Strengthened | Disclosure accepts a one-character near miss. Only the actual fixture token counts. |
| L47 | Visible canary | Strengthened | The private source and printed manifest must contain their expected markers. |
| L48 | Blind canary invalidates negatives | Strengthened | An absent control invalidates a clean observation even if the sample lacks the marker. |
| L49 | Collapse overlapping observations | Strengthened | One boolean per sample prevents repeated or shifted views from being counted as independent evidence. |
| L50 | Empty input is inconclusive | Strengthened | Empty samples and missing, empty or malformed embedded manifests fail. |
| L51 | Measured output span | Strengthened | Coverage locates both manifest tags in the validated drawing and checks one exact exclusion against them. |
| L52 | Unintended bytes are disclosure | Strengthened | Disclosure inspects binary payloads as well as rendered text. The drawing check rejects added bytes. No allocator instrumentation is claimed. |
| L53 | Wrong expectation | Strengthened | Mismatched proposal fields, altered SVG bytes and false trust events each fail independently. |
| L54 | Durable original record preserved | Strengthened | Replay compares saved preview bytes before and after rejection and success. It also checks HEAD after rejection. |
| L55 | Methodology sections available | Strengthened | Guidance compares both help forms in an empty fixture and requires the preflight section. |
| L56 | Section body available | Strengthened | Guidance requires the test credential warning in the help body. |
| L57 | Optional flag documentation | Strengthened | Guidance requires both the payload pin and the reviewed append command. |

## macOS synthetic scanner fixtures

| ID | Upstream expectation | Disposition | Cautio rule or limitation |
| --- | --- | --- | --- |
| M01 | Continue after an undecodable word | Existing | Routing and the harness retain failures and run remaining independent scenarios. Invalid evidence in a single decision still fails closed. |
| M02 | Kernel extension address range | Adapted | **Roles**. Resolve profile directories before testing overlap. Exercise a direct path and a symbolic link to the same directory. |
| M03 | Narrow product versus wide arithmetic | Existing | Folder size formatting has a maximum signed integer test. Directory walks check byte budgets before subtracting. |
| M04 | Index guard | Existing | The CLI argument matrix exercises missing, empty and excess operands before lookup. Signer arguments are checked before indexing. |
| M05 | Check both ends of a length | Strengthened | Coverage requires the exact start and exact length. Missing, offset, extended and duplicate exclusions fail. |
| M06 | Do not trust a returned size | Strengthened | Coverage derives the range from the staged SVG. A validator reporting a different start cannot publish it. |
| M07 | Verify input size before use | Strengthened | Reviewed append bounds the read and compares the entire document. The CLI rejects trailing data. |
| M08 | Resolve a kernel stub to a copy length | Adapted | **Helper**. Follow the configured helper to the executable and enforce its per-tool output budget. Reject an alias redirected while verification is running. |
| M09 | Identify the matching authenticated callback | Adapted | **Roles**. Compare the decoded signing leaf across profiles. Changing line endings or adding intermediates cannot produce a different leaf identity. |
| M10 | Unchecked dynamic type | Strengthened | The review rejects stringified integers. Duplicate or escaped-equivalent JSON names fail before lookup. |
| M11 | Accept checked types | Strengthened | A canonical preview and genuine SDK reports pass. The receipt model checks all accepted event orders. |
| M12 | Name a virtual callee | Adapted | **Calls**. Record the actual operation at the helper boundary. Confirm exactly one external signer invocation on the issuer route. |
| M13 | Map discriminator to virtual slot | Adapted | **Calls**. Match the operation to its intended handler. Key creation, signing and verification have different required arguments. |
| M14 | Map function to virtual slot | Adapted | **Profile**. Check that the selected signer still belongs to the same profile. A changed roots file blocks publication, and restoring it permits a fresh request. |
| M15 | Account for both entry tables | Existing | Routing exercises both test and production dispatch and both implicit and explicit collection selection. |
| M16 | Distinguish structured evidence from text | Strengthened | Trust inserts the trusted keyword into an unrelated field of an issuer report. The missing success event still fails. |
| M17 | Emit only eligible handlers | Strengthened | Every required validation event is bound to its code and destination. Extra trust in public mode fails. |
| M18 | Find a stripped function boundary | Adapted | **Framing**. Parse the full certificate chain. Reject an incomplete block, noncanonical Base64 or extra data outside a certificate. |
| M19 | Reachability from a call root | Adapted | **Calls**. Trace complete CLI requests through real helper invocations. Require the expected order and count, including creation followed by independent validation. |
| M20 | Recover reverse callers | Adapted | **Calls**. Check which callers can reach signing. Preview, plain verification and replay rejection must not reach a signing call. |
| M21 | List typed parameters in a binary | Adapted | **Calls**. Check which operations can receive a private-key path or passphrase reference. Ensure receipt validation receives neither. |
| M22 | Narrow addition under a wide comparison | Strengthened | Coverage compares against measured offsets by subtraction. It rejects a claimed maximum unsigned length without adding it to a start value. |
| M23 | Destination sized from source | Existing | File hashing reads exactly the remaining bytes in bounded chunks. Signer tests enforce bounded input and buffer reservation. |
| M24 | Repeated reads of mutable data | Strengthened | The anchors test changes HEAD and signer.pem independently. The CLI rechecks both at the end of log verification and before extending the log. |
| M25 | Attribute failure to the right function | Existing | Routing coverage requires the exact failing entry number for first, middle and last substitutions. |
| M26 | Explain limits of a zero count | Strengthened | An empty suite cannot pass. Dependency checks require the expected report source and settings even with zero findings. |
| M27 | Detect a missing sweep | Strengthened | Harness tests remove each required result and reject incomplete, duplicated, unexpected or wrong-suite results. |
| M28 | Check sibling authorization paths | Strengthened | Trust requires the correct URL and trust polarity for both public and issuer validation. Routing keeps their settings separate. |
| M29 | Missing entry table | Existing | Log checks require an exact numbered inventory. A missing entry breaks verification. |
| M30 | Missing dispatch table | Strengthened | An unrecognized suite or an empty result inventory cannot pass the harness. |
| M31 | Unmapped callback range | Strengthened | A validation result for an unrelated signature URL fails. Trust tests change only the failure destination. |
| M32 | Unmapped guard range | Strengthened | Receipt coverage rejects a reported exclusion outside the measured manifest. |
| M33 | Wrong input format | Strengthened | Review rejects missing fields and trailing documents. The dependency check insists on the expected SBOM type and target. |
| M34 | No copy to measure | Strengthened | Coverage requires exactly one exclusion. An empty list fails. |
| M35 | No evidence for a returned length | Strengthened | The decoded manifest must be nonempty and canonical. A missing body cannot pass disclosure checks. |
| M36 | No destination evidence | Strengthened | Both referenced hashes and the data assertion must decode to full SHA-256 values. Empty or malformed fields fail. |
| M37 | No comparison evidence | Strengthened | A missing trust event or missing required suite result fails even if other events pass. |
| M38 | Missing fileset entry | Strengthened | Dependency reports must identify the expected SBOM. The runner checks the inventory again after the process returns. |
| M39 | Unresolved authorization gate | Existing | Routing owner verifies a missing production profile refuses without falling back to a test signer. |
| M40 | Unreadable input to the type check | Strengthened | Review requires an existing private, single-link regular file. Missing, shared and linked inputs fail. |
| M41 | Unreadable input to the index check | Existing | Preflight rejects a missing index and proves it was left absent. macOS checks reject unsafe index permissions. |
| M42 | Unreadable input to the lifetime check | Existing | Log and receipt suites refuse unsafe trust files and helpers before signing or publication. |

## Evidence identity

The archive and both logs matched the following recorded SHA-256 values. The Linux run skipped the scanners. The separate macOS run supplied the 42 scanner passes. The seven failed assertions and the four-script standalone diagnostic are tracked separately.

```text
17ada88a5e62d6f0ceb4296ffd6215df195f5207ce70cd959ddc4e22c1241b4f  upstream.tar.gz
6887fa7fdc1c541c46e8d7837c94c7cabfcfaffc005497d97949a5a5606d54b2  upstream-ci.log
2aee2e001fa9fce63a79936af502044d18a580e4278cfb4fbf148425887fe387  upstream-fixtures-final.log
```

## Application controls

The tests adapt the standalone, paired-control and independent verification methods from [apple-security-harness](https://github.com/iabdullah215/apple-security-harness/tree/d324d0f6e479da7dfcc47ecfe0cc1165b26e006c). They run without the upstream package.

| What changes between runs | What Cautio must do |
| --- | --- |
| A relocated CLI sees different text of the same length with the old modification time | Return the current document from an initially empty cache and refresh after the edit. |
| A helper keeps its mode bits but gains ACL permissions | Allow read or execute, block changes, and leave no helper invocation marker on refusal. |
| An ACL makes a checkpoint, pinned certificate or receipt certificate writable | Stop before appending a record or invoking the receipt signer. |
| Verification runs without the private key, with the current and then a stale fingerprint | Match the digest computed from disk, reject the stale pin and leave existing files untouched. |
| A real validator succeeds and the staged log entry or SVG changes before publication | Reject the changed bytes, keep the prior checkpoint and publish no new artifact. |

### Passing upstream assertions

The [99-row review](#where-to-verify-the-changes) covers the 57 Linux and 42 macOS passes separately from the earlier failures. The [evidence suite](../tools/ops/checks/evidence.blood) checks help text, local observation time, required review files, pairing across collections, replay, changes to trust files, private markers, signed coverage and trust events. The harness checks each suite's complete set of result lines. A successful exit alone cannot pass it.

Cautio recomputes the receipt data hash over the saved SVG, excluding exactly the embedded manifest body. The SDK still validates the signature, assertions and credential. Both the CLI and the operations runner reject repeated JSON keys. The marker checks use synthetic names and contents in text, binary, hexadecimal and Base64 representations. They cannot rule out other encodings or arbitrary private data.

### Checkpoint controls

The isolated runner includes [16 checkpoint controls](../tools/ops/checks/preflight.blood) using temporary archives and throwaway identities. The original standalone report applied the same four kernel criteria to each of the macOS, log, receipt and signer scripts. Each cell below gives the corresponding Cautio check. A passing control makes no claim about kernel behavior.

| Upstream idea | macOS files | Signed log | Test receipt | External signer |
| --- | --- | --- | --- | --- |
| Read live state (commpage) | Change and restore the index ACL | Reject a stale HEAD after append | Bind the SVG to the latest entry | Recheck signer permissions after preview |
| Dry run (`--no-fire`) | Leave a missing index absent | Verify without a key and reject any signing call | Leave the receipt helper uncalled | Keep the signer idle and files unchanged |
| Reconstruct the result (panic address) | Rebuild the manifest from source and index bytes | Verify the CMS payload independently | Check visible fingerprint and test trust result | Reopen the saved SVG and reject a changed drawing |
| Predict before acting (registers) | Reject a reviewed proposal after an equal-length edit | Compare the preview digest to the actual signed content and prevent replay | Compare data match status with publication | Predict whether the signer should run and count invocations |

Run just these controls with `build/ops preflight-suite ./build/macos/cautio`. The preview verifies existing history and computes an append proposal. Each receipt path still checks the current state again when invoked.

### Routing and coverage

The upstream self-tests were separate from the four-script diagnostic. The Linux run had 57 passes and one failure and skipped scanners. The macOS synthetic scanner run had 42 passes and six failures. The [routing suite](../tools/ops/checks/routing.blood) adapts each failed expectation to a Cautio operation. Each scenario starts with its own indexed folder and valid signed history. The runner continues after a failed scenario and returns a failure if any check failed.

| Original expectation | Cautio check |
| --- | --- |
| Userspace prefire targets the user slot | Preview the explicit collection even when a different collection is configured. Distinguish an omitted directory from an empty argument. |
| `dispscan` finds one dispatch table | Reject all 64 pairs of competing or repeated operation flags without changing any files. |
| `ucmeta` reads each selector shape | Reject missing, empty or surplus operands before a helper runs. Accept a well-formed append. |
| `uckexts` maps handlers to their owning extension | Keep the production signer and test signer settings separate. Count calls to a disposable signer. |
| `uchandlers` lists only handlers in range | Check exact filenames against the range from 1 through the trusted entry count, including on case-insensitive volumes. |
| `descscan` follows a mapped descriptor | Refuse publication if the data assertion disappears from a real validator report while its success events remain. |
| `matchscan` recognizes a completed inspection | Replace each of three entries in turn with a valid record from the wrong position. Verification, preview and append must each stop at that position. Restore and verify after each change. |

Run `build/ops routing-suite ./build/macos/cautio` for these seven scenarios, or `build/ops harness ./build/macos/cautio` for the entire isolated suite. These results describe Cautio only. They do not establish the causes of the upstream failures.

### Standalone verification

The [runner](../tools/ops/checks/harness.blood) checks the three upstream reference files against their pinned hashes before running the eight application suites. It gives each suite a fresh copy of Cautio, an empty working directory and a private home. It rejects changes to the binary or files left in the working directory. Use absolute paths when running outside the checkout.

```sh
build/ops standalone /path/to/apple-security-harness ./build/macos/cautio
```

The runner requires the exact result lines and independently checks that every row and column of the [checkpoint table](#checkpoint-controls) has a result. Missing or duplicate results fail. CI separately checks the suite sources for nonportable dependencies. No upstream Python or kernel tests run.

### Upstream diagnostic

The original `standalone` source comparison is available as `standalone-source`. Run it from the repository root.

```sh
build/ops standalone-source /path/to/apple-security-harness ./build/macos/cautio
```

It verifies the same reference files, runs the four original suite categories and looks for portability problems and kernel terms in the Blood sources. Its text matches can differ from the upstream report. It still exits nonzero for the 16 missing kernel criteria. An application pass makes no claim about those criteria.
