# H200 and logger admission

This is an offline verification policy for one production H200 NVL passed through to a measured AMD SEV-SNP guest on Gigabyte 2. It has not been validated on a live confidential VM. The Mac signs its observations locally. A self-signed Mac receipt supplies neither a GPU identity nor an AMD endorsement.

## Before enrolling a policy

1. Check that the EPYC host firmware enables memory encryption and SNP with a valid reverse map table. After a coordinated reboot, verify KVM SNP support and the host SEV device. A Linux driver on the bare host cannot issue a guest quote.
2. Use the [NVIDIA deployment procedure](https://docs.nvidia.com/confidential-computing/virtual-machines/dev/deployment-guide/gpu-mode) with an approved driver and a production CC device. The guest needs one H200 and the normal trusted readiness service. This tool does not transition devices, set readiness or change power limits. Confirm the site's power requirements independently before inference. Production CC can hide performance counters, so the single-device record format omits unavailable power and energy fields.
3. Compute the expected SNP launch measurement independently from the approved boot inputs. The measured chain must enforce immutable logger code, libraries, boot arguments, authenticated storage and an exclusive report interface. Generate the ephemeral signing key there. Restrict the transport to the measured entry point, with no general shell, arbitrary workloads, report oracle or key export. Merely measuring stock firmware or a general-purpose VM cannot identify the logger. The program cannot infer these properties from a digest.
4. Run the [software measurement and preflight](README.md) against that guest. The hostname and model cache paths are fixed in the producer. Review the witness and guest files independently. The report interface must allow the logger to create its own Linux TSM configfs report. The driver commits the nonce on file close. A preflight never acknowledges the start record.
5. Have a trusted enrollment process verify the exact device and software values, including production CC, assignment to the guest, firmware reference manifests, signed boot inputs, current revocation status, CPU patch levels and the AMD certificate extensions for this chip. Use [NVIDIA appraisal](https://docs.nvidia.com/attestation/nv-attestation-sdk-cpp/latest/sdk-cli/command-reference.html) and [AMD KDS](https://kdsintf.amd.com/vcek/v1/Turin/cert_chain). Never infer the expected launch measurement or firmware state from an untrusted probe. This verifier uses pinned values and local OpenSSL. It does not refresh RIM, OCSP or CRL data online.

## Private Mac policy

Keep a JSON object in a regular file outside the capture and pin its exact SHA-256 independently. There is no default approval file. Hex strings use lowercase. Never include private keys.

| Field | Required value |
| --- | --- |
| `purpose`, `image`, `gpu` | `cautio.snp-h200.v1`, `measured-logger-only`, `NVIDIA H200 NVL` |
| `software_pin` | Reviewed joint witness and guest profile SHA-256 |
| `measurement` | 48-byte approved SNP launch digest in hex |
| `chip`, `tcb` | 64-byte CHIP_ID field and 8-byte TCB field in report wire order, in hex. Current, reported, committed and launch TCB must match. |
| `ark`, `ask`, `vcek` | Standard base64 of each DER certificate. The Turin root digest is pinned in [platform.blood](platform.blood). |
| `gpu_key` | SHA-256 of the approved leaf's public key in OpenSSL `x509 -pubkey -noout` PEM form, including the final newline |
| `gpu_state` | SHA-256 of the signed SPDM response header, measurement records and length-prefixed opaque data in wire order. [measured_gpu](platform.blood) includes bytes from offset 36 up to the responder nonce and from the opaque length up to the signature. This excludes the first 36 bytes, 32-byte responder nonce and 96-byte signature. |
| `expires` | Unix seconds as an integer, in the future and at most 24 hours away |

Use the platform file and its pin for both acquisition and replay. Expired references fail current approval. Keep the original platform file, signed evidence, software profile, capture pin and independent enrollment records. Generic `verify` checks log signatures only.

## What the proof covers

The Mac chooses a fresh 32-byte salt after signing each prefix. The GPU signs a challenge derived from that salt, the session key, run, software and policy pins, exact prefix hash and Mac receipt. The SNP report data includes the same challenge and a digest of the complete GPU response. The logger signs the reply with the stream key. The Mac checks the same GPU, guest report ID and both endorsements throughout the stream. The detached C2PA and CAWG evidence binds the replies to the capture pin.

This checks the enrolled execution environment and its statements. It cannot independently prove every GPU instruction, model weight or token, nor can a later hardware report retrospectively establish the origin of an earlier diagnostic stream.
