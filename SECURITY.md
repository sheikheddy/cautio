# Security and conformance reporting

Email **[security@abdur-raheem.com](mailto:security@abdur-raheem.com)** to report vulnerabilities, privacy concerns or suspected conformance issues in Cautio.

You can also [report a vulnerability privately on GitHub](https://github.com/sheikheddy/cautio/security/advisories/new). Sign in to GitHub to use the form.

Keep sensitive details out of public issues. For a non-sensitive conformance question, [open an issue](https://github.com/sheikheddy/cautio/issues/new).

## What to send privately

Include your Cautio revision, operating system, relevant tool versions, the command you ran, what you expected and what happened. A minimal example using synthetic files is helpful.

Keep private keys, archive documents, search indexes, query history, file paths and customer data out of the report. Use a synthetic checkpoint when sharing a receipt or validation report.

## Sensitive data

- The folder index contains extracted text. Use `CAUTIO_MEMORY_ONLY=1` to skip the disk index and PDF bodies. Shell history, terminal output, swap, backups and old indexes remain separate. ArchiveBox query counts require `CAUTIO_LOG_QUERIES=1`.
- Keep the library, caches, trusted helpers, parent directories and log checkpoints under your control. Avoid concurrent writers during verification. macOS ownership and ACL checks do not protect against another process with your privileges.
- **Key creation requires `CAUTIO_LOG_PASSPHRASE_FILE` by default.** The explicit `--init-log` option `--unencrypted-key` stores a plaintext private key. Existing keys retain their original protection. Protect the certificate and an independent copy of the last trusted HEAD. A valid local log cannot establish when the source was captured. See [key protection](docs/guide.md#protect-the-key-and-checkpoint).
- The direct Blood build lacks macOS Hardened Runtime. The [hardened build](tools/README.md) uses an ad hoc signature. It supplies neither publisher identity nor notarization. Review helper paths and packages separately.

## Release limits

**Production release and C2PA conformance remain on hold.** Local checks do not establish program approval. Administrator assessment, the program corpus, privacy review, confirmation of a monitored reporting channel, CA enrollment, production trust, timestamping and key custody remain outstanding. See [receipt tests](tests/README.md) and [flight restrictions](satellite/FLIGHT-READINESS.md).

## Resource limits

- Each directory allows 100,000 entries. A folder walk allows 250,000 entries. A deep archive walk allows two million entries and 64 levels below each snapshot. Each walk has a 128 MiB cumulative path budget.
- Folder scans cover up to 20,000 supported documents and 16 levels. Deep checks and memory-only mode fail on overflow. Memory-only mode allows 32 MiB of extracted body text in total. Actual memory usage includes the index and working buffers.
- A combined archive result allows 100,000 hits and 64 MiB including sort keys. Folder result text also has a 64 MiB limit. Printed manifests allow 128 MiB. A signed history allows 10,000 entries of up to 64 KiB each.
- Signer input and certificate data each allow 64 KiB. The WASI host accepts up to 1,024 vectors per call. Only the exact predicted stdout transcript is accepted from the guest. The kernel caps each output file at 64 KiB.

## Dependency review

The following results apply to the local Apple silicon review builds scanned with Grype 0.124.0 and its 2026-12-31 06:20 UTC database. **The receipt scan still exited 2.** Require independent disposition or a fixed upstream release and a complete inventory of the release artifact. Partial scans omit platform libraries, toolchain internals and some runtime-loaded components.

| Component | Observation | Disposition |
| --- | --- | --- |
| OpenSSL 4.1.1 | Grype marks CVE-2026-120664 High. [OpenSSL rates it Low](https://openssl-library.org/news/vulnerabilities-4.1/). The [release archive](https://openssl-library.org/source/) still listed 4.1.1 on the review date. | Applied the [upstream fix](https://github.com/openssl/openssl/commit/93d9177064d51eeb03916a4ad21b7d701682d531) and disabled [RFC 3779](https://github.com/openssl/openssl/blob/openssl-4.1.1/INSTALL.md#no-rfc3779) at compile time. Both executables link to the private libraries. The compiled configuration, disabled feature list and absent address and AS identifier API exports agree. Certificate verification remains present. The version match stays visible. |
| c2patool 0.29.1 | The upstream lock included `rsa` 0.9.10, flagged Medium under [GHSA-c38w-74pg-36hr](https://github.com/RustCrypto/RSA/security/advisories/GHSA-c38w-74pg-36hr). | Removed the [WASI-only dependency section](https://github.com/contentauth/c2patool/blob/v0.29.1/Cargo.toml) from the private macOS build. Cargo pruned 29 entries. The remaining versions and checksums are unchanged. The native 368-package dependency tree matches the original. Built the binary from source with a frozen lock and verified its links. The new scan contains no Rust alert. |
| Poppler 26.12.0 | The full Homebrew build linked OpenJPEG 2.5.4 and HarfBuzz 12.2.0. The candidate inventory returned three High and two Medium matches across those libraries. | The local [Poppler](https://poppler.freedesktop.org/) text-only build omits both libraries, network support and several optional backends. Recursive link inspection found three external Homebrew dependencies, FreeType, libpng and Brotli. The four-component PDF scan returned zero matches. Image decoding, font subsetting and some unusual PDF features are unavailable. |

The [OpenSSL 4.1 advisory list](https://openssl-library.org/news/vulnerabilities-4.1/) also identified five fixes absent from the scan. The build includes the upstream library changes for CVE-2026-72896 and CVE-2026-107495 (CCM), CVE-2026-121481 (encoding), CVE-2026-133887 (X9.31 verification) and CVE-2026-95690 (DTLS). For DTLS, only the two library files apply cleanly to 4.1.1. The upstream test and changelog changes were excluded. See the [source links](tests/README.md#dependency-checks) and [patch hashes](patches/openssl-4.1.1.sha256). These are dependency maintenance changes. The review did not establish that Cautio invokes each affected path.
