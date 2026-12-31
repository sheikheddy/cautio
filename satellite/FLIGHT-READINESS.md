# Immutable archive review

**Flight decision on 2026-12-31 — hold.** The two PRETTY packages process invented telemetry in RAM. The separate [ARM recovery reader](arm/reader.blood) reconstructs a synthetic archive from read-only replica files. All three have run under emulation. No spacecraft, flight media or actual boot chain has been tested.

## Evidence available for review

| Area | Completed locally | Still needs another party or hardware |
| --- | --- | --- |
| Content | Known calibration pattern and two offline exercises with no intact image. The frozen Python reference and [Blood](COLD-RESTORE.txt) recovered the same bytes. | Approve the actual content, rights and custodians. Have an independent person restore it. |
| Trust | The compiled reader binds the block table. A separately pinned record covers boot bytes, reader, build report, manifest and instructions. Tests rejected an older record and recomputed local checksums. | The boot file is a placeholder. Provision and verify the real root of trust, edition selection and independent custody. |
| Isolation | Static ARMv7 executable, three fixed filenames, read-only inputs and stdout. The container ran without privileges or networking, with a read-only filesystem and bounded resources. | Demonstrate isolation and watchdog behavior from reset on the target. |
| Recovery | Five ARM cases returned all 3,145,731 bytes. Five refused with empty output. The receiver refused a 65,536-byte interrupted transfer and an empty failed write. A retry matched exactly. Tests also covered corruption, overwrite refusal and process exit before and after publication. | Exercise disconnects, stalled reads, real power interruption and recovery on the chosen storage. |
| Build | The Blood trial required matching local builds. The archived reference reader also reproduced from its frozen compiler and vendored crates. The frozen PRETTY builder, compiler and linker hashes are checked. | A second builder must reproduce the artifacts independently. Review firmware, OS and hardware dependencies and obtain operator approval. |

The [bench instructions](BENCH.md) give the limits, reproduction commands, test digests and proposed acceptance criteria. The calibration data is public-safe synthetic content. It carries no real mission information.

## Trust and failure assumptions

Assume that after final integration a party can replace files, the ground service, its signing credentials and the downlink history. Assume that a storage device can return incorrect data or disappear during a read. Keep the accepted content and the authority to select that content independent of those systems.

For a preservation-only payload, prefer an immutable reader and read-only media with no command input. Keep that partition independent of the spacecraft's flight controls, radios and maintenance interfaces. Any unavoidable command interface needs its own safety and security review. Physical separation, boot enforcement, storage isolation and resource budgets must be demonstrated on the selected platform. A software process under a compromised kernel cannot establish those guarantees.

## Open flight blockers

| Evidence needed | What would close the item |
| --- | --- |
| Approved content and recovery instructions | Independent custodians agree on a frozen corpus. Include plain-language decoding instructions, formats, rights, provenance and a small known example. Someone outside the build team restores it without network services, account access or a secret stored only on Earth. |
| Independent trust anchor | Record the accepted image manifest digest, boot image and reader identity in a separately protected, read-only location. Demonstrate that replacing the media, launcher and local checksums together cannot change the accepted bytes, including after resets and rollback. Retain independent copies of the trust record. |
| Verified execution and isolation | Trace the reset path through firmware, OS, launcher and executable. Verify write protection, bus permissions, debug access policy and the absence of a command, update or DMA path into preserved storage. Demonstrate safe behavior with all external inputs disconnected. |
| Survival of the actual medium | Specify mission duration, radiation environment, shielding, retention and temperature range. Qualify the selected parts, error correction and replica placement against single-device and correlated loss. Establish whether any powered maintenance is necessary and test unpowered retention. |
| Recoverable faults | On representative hardware, interrupt boot, reads and every publication step. Disconnect one medium. Verify recovery against an independent reference after a cold start. A broken reader must stop safely without affecting flight controls or destroying the last intact copy. |
| Build and operations | Reproduce the exact approved artifact from independently reviewed sources with frozen tools and dependencies. Rehearse in the operator's environment and on FlatSat under worst-case loads. Confirm the ABI, UID, limits, watchdog and independent run/exit records. Resolve deviations and obtain operator and independent review. |

These criteria use the protection, detection and recovery model in [NIST SP 800-193](https://csrc.nist.gov/pubs/sp/800/193/final). The media review should account for actual recorder behavior and part testing. [NASA's solid-state recorder review](https://nepp.nasa.gov/files/24462/Ladbury_SEE-MAPLD2013_20YrSSRs.pdf) discusses error correction and device-level failure modes. Neither reference certifies this implementation.

## Offline recovery rehearsal

Build the [Blood operations tool](../.github/ci/README.md) and set `OPS="$scratch/check"`. Use its [recovery commands](../tools/ops/satellite/preserve.blood) on a trusted ground computer in a private directory with regular files. It treats the image as opaque bytes. It never extracts, interprets or runs its contents. The tool offers integrity checks and recovery. It provides no encryption, provenance authority or hardware protection.

1. Freeze the image and inspect the content independently. Run `"$OPS" seal image.bin image.manifest`. It reads the original twice and creates a new manifest. Keep the printed manifest SHA-256 separately under independent custody. A digest taken from the returned media would let those media define their own expected contents.
2. Store copies of the image, manifest and decoding instructions on independent media. Verify **each** full copy against the same trusted digest after writing. Keep multiple readable copies of the manifest as well.
3. Supply the previously recorded digest as `PIN`. Recovery needs a matching manifest and at least one intact copy of every block. Supply a new destination in a trusted directory on a filesystem supporting hard links and directory sync.

```sh
"$OPS" verify-image image.manifest "$PIN" replica-a.bin
"$OPS" recover image.manifest "$PIN" restored.bin replica-a.bin replica-b.bin
"$OPS" verify-image image.manifest "$PIN" restored.bin
(cd tools/ops && blood check && blood test --frozen -k "recover verified blocks only and publish without clobbering" --timeout 300)
```

The manifest is ASCII with LF endings. Line one contains `cautio-v1`, the decimal byte count and the lowercase SHA-256 of the whole image, separated by single spaces. Subsequent lines contain one lowercase SHA-256 for each consecutive 1,048,576-byte block, starting at byte zero. The last block is unpadded. The independent digest covers all manifest bytes including the final LF. This version accepts 1 byte through 64 GiB and reads at most eight replicas.

Recovery takes the first matching block at each offset, checks the entire temporary file again and publishes with a non-overwriting hard link. It leaves sources untouched. Mismatched replicas cannot outvote a matching block. A missing block stops publication. A reset can leave a private partial file or interrupt the directory sync after linking. Always reverify the destination after a reset. A stalled device still needs an external timeout or watchdog.

## Scope of the ARM evidence

The following measurements came from the earlier v1.6 and v1.7 packages. The current Blood implementation uses a different host and launcher. Its results need separate qualification. The following SHA-256 values identify **local rehearsal archives only**. They are public comparison values. Their presence in the same source tree confers no independent authority.

| File | SHA-256 |
| --- | --- |
| `exp0000_v1.6.tar.gz` (scan) | `74a8a0a2f1c1220b444c6f2f48f892881c99958f20a72572d209a42c53fb75e0` |
| `exp0000_v1.7.tar.gz` (compare) | `d1721d8bb92282912411cfacb4500b808b9597806eeb4159936c69a0d67fdd6f` |

**Reproduction hold on the optional comparison.** The scan rebuilt byte for byte. A clean rebuild of the comparison from the available snapshot produced archive SHA-256 `d6d683d0a6ba5c4da70606e0a355af510876fbf446e703799221c075bbeb91d3`. Its worker digest was `344d79e950b9e37b688cad9495d4d48f5e48c9f511dd9ec8c066a8c1fe644960`. The original worker digest was `b37c6c40f05805ea3f52e25e89dc5300b2fb4bcd74402d428fa14315cb63c6ba`. Repacking that original worker reproduced the original archive. The cause of the executable difference remains unknown. Local source edits overlapped the build history. The original v1.7 remains unchanged. The new version check rejected the differing bytes both as build input and as an existing archive. Reconcile the source and tool inputs and obtain an independent matching build before reconsidering it. The comparison is optional and separate from the recovery reader.

The PRETTY tool image ID was `sha256:be9ec1aeef39730f386276c0d96aa59aa44ce0fe960363fc8b1916abf60d93b7`. The builder now requires that exact local image. Rebuilding the Dockerfile resolves packages from the available repositories and requires a fresh review. Independent toolchain reproduction and a complete target dependency inventory remain open.

Both profiles returned the same 498-byte packet in all eight runs under ARMv7 emulation, four per profile across two rehearsals. Both rejected a changed binary with recomputed local checksums, a changed operator note and a redirected output directory. An interrupted third process left no successful completion record. Separate ground checks rejected a mix of two scan returns, a missing final byte and a changed reading.

The recovery drill used 4,518,000 synthetic bytes. Three replicas each failed standalone verification. Recovery produced an exact match. Forcing process exit just before publication left no file at the requested destination, and a fresh run completed successfully. This simulated process loss only. Physical power loss, media degradation, retained data after long storage and radiation effects remain untested.

The rehearsal requires the upload digest recorded at build time. The launcher compares a fixed list of files, including an embedded executable digest, and assumes the operator protects the input directory against writes during execution. The host accepts only the predetermined synthetic report, synchronizes the files before the completion record and repeats the variable measurements in the run log. The verifier checks both copies. Use the operator's separate exit record and run identity as well. Matching files alone cannot distinguish a replay, a fabricated report or an untrusted host.

Keep the original uploads and ground returns separate from the archive. The macOS receipt helpers, OpenSSL and PDF converter are outside the ARM payload. The ARM reader is separate from the PRETTY experiments. No flight, uplink, device access, mission credentials or actual preserved content were used for these tests.
