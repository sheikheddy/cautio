# Signed H200 token stream

The Linux guest reads local Qwen3-8B safetensors using Blood, CUDA and cuBLAS. The Mac signs the received JSONL bytes and checks receipts before acknowledging each prefix. A run contains a start record, individual model tokens and a final record. Checkpoints cover the start, every eight tokens and completion. The source signs the record sequence with an ephemeral key. A later record includes the previous acknowledgement.

## Trust boundary

Retain the capture pin and software pin outside the capture directory. A capture pin identifies the complete public metadata, including the signing certificates, count, report digest and last receipt. The software profile covers the witness and guest and the measured library files. The evidence signature connects each challenge and reply to the capture. The development credentials do not confer a public identity.

**Hardware execution remains unverified.** The diagnostic run on Gigabyte 2 produced 35 tokens and six checkpoints. All six NVML evidence requests returned 999. The guest could not find the TSM report interface. No hardware-rooted statement establishes the guest program's execution or the accuracy of its counters. A fresh preflight confirmed that the CPU supports SEV-SNP but firmware has memory encryption disabled. KVM reports SNP off. Both H200s are CC-capable with CC off. Linux is running on the bare host. `preflight` records the first checkpoint without acknowledging it or starting inference. `diagnose` is the two-board diagnostic run. An authentic GPU report alone would still leave the logger outside the measured boundary.

The experiment uses CUDA device 0 on a host with two idle H200 NVLs at 600 W each. Each inference step except the terminating step waits at least 40 ms and at least its measured busy time before proceeding. This paces work. It does not change a power limit or bound instantaneous power. Two Blood runs recorded maximum combined samples of 192.528 W and 192.280 W. The counters and sampling intervals are recorded in the last line.

## Hardware admission

The Mac requires an independently pinned [platform policy](PLATFORM.md) for strict capture. The policy names an approved measured guest image that protects its logger key, a chip-specific AMD endorsement and an enrolled H200 signing key and reference state. The verifier checks both reports before acknowledging a prefix and during replay. It rejects incomplete hardware evidence, debug guests, device changes and an unavailable or expired policy. This path still needs a live test on a provisioned guest.

## Build and run

Use Blood 0.0.22. Run these commands from `benchmarks` on each respective machine. The guest needs the installed CUDA driver, NVML, cuBLAS 13 and cached model revision specified in the [producer](producer.blood). The [receiver](receiver.blood) specifies the installed shared library directory. The host name, model revision and prompt are fixed. The Mac needs the trusted Homebrew OpenSSL and c2patool binaries.

    blood check
    blood build bench.main -o ../build/bench

    blood build bench.guest.main --release --opt=2 -o guest

On the Mac, use the authorized SSH destination, identity file and absolute guest binary path. Standard known-host checking is required. Start with `measure` and review the exact program and library digests independently. Changes to the Mac executable also require a new profile. The two destination directories and the evidence sibling must be new. Use a private vault separate from the public copy.

    build/bench measure "$HOST" "$IDENTITY" "$GUEST"
    build/bench preflight "$HOST" "$IDENTITY" "$GUEST" "$PROBE_OUT" "$PROBE_VAULT" "$SOFTWARE_PIN"
    build/bench capture "$HOST" "$IDENTITY" "$GUEST" "$OUT" "$VAULT" "$SOFTWARE_PIN" "$PLATFORM_FILE" "$PLATFORM_PIN"
    build/bench diagnose "$HOST" "$IDENTITY" "$GUEST" "$NEW_OUT" "$NEW_VAULT" "$SOFTWARE_PIN"

A diagnostic preflight without policy exits nonzero after preserving the signed observation. Run it with the two additional platform arguments to require approval. A preflight has one record and cannot be presented as a completed run. Never sign up a guest's first observed values as its own trusted reference.

## Verify locally

Use the capture and software pins recorded at acquisition. Prefix verification accepts an incomplete run only with its own saved prefix pin. The audit uses disposable copies and a second, independently pinned capture. It checks every signed row, order, completion, cross-session substitutions and the accompanying files. Search consumes a verified snapshot.

    build/bench verify "$OUT" "$PIN"
    build/bench verify-prefix "$VAULT/prefix-9" "$PREFIX_PIN"
    build/bench review-preflight "$PROBE_OUT" "$PROBE_PIN" "$PROBE_OUT-evidence" "$SOFTWARE_PIN"
    build/bench review "$OUT" "$PIN" "$OUT-evidence" "$SOFTWARE_PIN" "$PLATFORM_FILE" "$PLATFORM_PIN"
    build/bench review "$NEW_OUT" "$DIAGNOSTIC_PIN" "$NEW_OUT-evidence" "$SOFTWARE_PIN"
    build/bench context "$OUT" "$PIN" Ottawa 2048 ./cautio
    build/bench audit "$OUT" "$PIN" "$OTHER_OUT" "$OTHER_PIN" ./cautio

The publication contains the prompt, answer and system telemetry. Use a synthetic prompt and review the publication before sharing. A successful software review prints the hardware limitation explicitly.
