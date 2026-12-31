# Searching and checking a collection

[Build Cautio](../README.md#build-and-search) and run these examples from the repository root. For the hardened macOS build use `./build/macos/cautio` in place of `./cautio`.

## Search

    ./cautio ~/Books
    ./cautio search 'invisible worm' ~/Books
    ./cautio search -r 'night|storm' ~/Books
    ./cautio index ~/Books
    ./cautio context WARN events.log 500

Search titles, paths/URLs, timestamps, and tags as you type. Queries of at least three characters also search full extracted page and PDF text via SQLite FTS5 trigrams. Regex search (`-r` / `--regex`, inline `/pattern/` or `/pattern/i`, or `Ctrl+R` in the picker) runs Blood's linear-time `regex` engine with Russ Cox-style FTS5 trigram prefiltering and streaming fallback. `Enter` prints the local snapshot or `file://` URL.

| Action | Keys |
| --- | --- |
| Select a result | ↑/↓, Ctrl+P/N, PgUp/PgDn or mouse |
| Scroll the preview | Shift+↑/↓, Ctrl+B/F or mouse wheel |
| Edit the query | Ctrl+U, Ctrl+W, Ctrl+K |
| Toggle regex | Ctrl+R |
| Print a link and exit | Enter |
| Cancel | Esc or Ctrl+C |

`CAUTIO_DIR` / `ARCHIVEBOX_DIR` select the target library (`~/archivebox` by default when any collection exists). In ArchiveBox mode, the expected metadata database is `data/index.sqlite3`, captures live in `data/archive/<timestamp>/`, and `ARCHIVEBOX_URL` defaults to `http://127.0.0.1:8000` (tested on macOS with ArchiveBox 0.7.2). In standalone folder mode, source directories are never modified; per-folder FTS5 indexes are stored privately in `$XDG_CACHE_HOME/cautio/` (default `~/.cache/cautio/`, overridable with `CAUTIO_CACHE_DIR`). Use a local filesystem.

The [synthetic telemetry benchmark](../benchmarks/README.md) measures folder indexing and CLI search and checks how the cache handles edits.

### Find the events leading up to a warning

`cautio context LITERAL FILE [BYTES]` finds the last exact, case-sensitive occurrence in one UTF-8 text log and prints the matching line with as many complete preceding lines as fit. The default budget is 500 bytes, configurable from 1 to 65,536. Line endings count. An unterminated last line is preserved. No match gives empty output. An oversized matching line, unsafe control characters or invalid UTF-8 in the reply cause an error. Use a stable regular file. The command refuses final symlinks and checks for file changes during the read.

It searches backwards in 64 KiB blocks with overlap, so a one-off lookup needs no index, cache or query statistics. It treats slashes and regex characters literally. Use `search` for regex queries across documents.

The [OPS-SAT PRETTY experiment](../satellite/README.md) uses the same line selection code to recover a simulated warning and three minutes of history in a 498-byte JSON reply. The small ARMv7 build uses a reverse scan. A separate benchmark compares it with Cautio’s indexed search.

## Helper programs

Cautio searches for helpers in `/opt/homebrew/bin`, `/usr/local/bin`, `/usr/bin` and `/bin`, in that order. To use another installation, set `CAUTIO_PDFTOTEXT`, `CAUTIO_OPENSSL` or `CAUTIO_C2PATOOL` to the absolute path of the trusted executable. Keep these paths and their parent directories under trusted control.

Mac builds with Hardened Runtime or library validation use the OpenSSL command for log replay. Development builds can use the selected installation’s local libcrypto. Cautio chooses the verifier before checking any entries. A verification failure stops replay.

On macOS, helpers, log checkpoints, pinned certificates and receipt certificate files must belong to the current user or root. Cautio permits read and execute access to these files and rejects group or world write permissions and ACL grants that allow changes. Helper executables must have no set-user-ID or set-group-ID bits. Cautio checks the resolved path and file metadata before and after a helper call and limits the output it accepts. The private signing key and receipt signer have stricter rules. If a PDF converter fails these checks, Cautio skips PDF body extraction. A rejected signing or verification helper stops the operation.

## Index and privacy

For a folder you want to search without creating or reading a persistent index, use one of these commands.

    CAUTIO_MEMORY_ONLY=1 ./cautio search 'meeting' ~/Papers
    CAUTIO_MEMORY_ONLY=1 ./cautio ~/Papers

The index lives in memory for one invocation. Preview works with the same setting and `CAUTIO_DIR`. PDF names remain searchable. The converter normally stages files on disk, so this mode skips PDF bodies. It rejects more than 32 MiB of extracted text, incomplete scans, ArchiveBox searches and persistent operations such as indexing or signing. This limit counts text bytes. The index itself uses additional RAM. Existing caches, shell history, terminal output, swap and backups are outside this setting.

macOS builds also check who owns Cautio's private files and directories and inspect their [extended access control lists](https://developer.apple.com/library/archive/documentation/MacOSX/Conceptual/BPFileSystem/Articles/ACLs.html). Even a file showing `0600` can have additional access grants. Cautio refuses any allow entry on these paths, including inherited and owner-specific grants. Deny-only lists are accepted. For a refusal, inspect the path with `ls -lde` and choose a private location you own. Cautio leaves existing permissions alone. These checks apply to private state, not the documents you search.

Folder mode refreshes its cache on startup, search, preview, and explicit indexing. It checks size, modification time and filesystem change time. The first refresh of a folder index created before change-time tracking rebuilds it. **For a signed folder, verify the old checkpoint before refreshing.** After reviewing the rebuild, append a new checkpoint to cover the changed index bytes. A failed refresh leaves the previous index on disk and reports an error. The scan covers at most 20,000 documents and descends up to 16 directories. Deep checks refuse an inventory that exceeds either limit. Folder queries are never counted. Use an absolute cache path with a private per-folder directory (0700) and index (0600). There is no shared temporary cache fallback.

In ArchiveBox mode, only `index` and its alias `init` publish an index. Completed searches update private usage counts only when enabled. Indexing reads the captures and writes `automation/search/text.sqlite3`. Search and preview open separate read-only connections and combine matches by snapshot ID, leaving ArchiveBox's own files untouched. A missing index leaves metadata search available.

Scheduled refreshes can pin a built `cautio` binary and share `build.lock` with an optional fallback indexer. Incremental indexing uses the nanosecond mtime of each snapshot's `index.json` to detect changes. Edits to body files or the extractor alone do not trigger re-indexing. After changing extraction rules, build and verify a fresh generation in a separate directory before replacing the live index. The writer commits batches in a private staging directory and publishes by atomic rename. Allow space for a second copy; a failed run leaves the previous generation in place.

The text extractor tries the canonical PDF first, then text exports, HTML, the wget target, and SingleFile. It reads up to 8 MiB of plain text or 16 MiB of HTML. A nonempty HTML file can yield empty text, for example when it contains only an embed. In that case the scanner tries the next source. Snapshot metadata is limited to 16 MiB. PDF extraction uses a temporary private copy, a 128 MiB input limit, an 8 MiB output limit and a 30-second timeout. If conversion fails or exceeds these limits, the extractor skips that PDF body and can try the next source.

The HTML scanner skips comments, scripts, styles, and incomplete tags. It keeps template text, including paper lists displayed on demand. It preserves literal markup in text fields and frame fallback content, decoding character references in `textarea` and `title` while keeping them literal in raw text such as `iframe`. It replaces invalid literal control characters, ignores stray closing anchor tags, and moves loose text between cells before the containing table. These rules target static text search. The scanner does not build a complete HTML tree, run scripts, or simulate visibility in a browser.

Treat the index as private browsing data. Keep captures, index files, logs, the compiler store, and local binaries out of any public repository.

## Verify an index and keep a signed log

**Verification covers local archive integrity.** A successful `--verify-data` check means the covered files and index match the latest entry in a log signed with the key you pinned. It does not establish authorship, origin, or whether a document's contents are true. Cautio does not validate C2PA Content Credentials in archived files.

`./cautio check ~/Papers` checks the existing index without refreshing it. It runs bsqlite's `PRAGMA integrity_check`, compares the source inventory and timestamps, and checks each indexed page's document or snapshot ID. Empty extractions may have no page. Check one root at a time, including Recovery and History.

Signed checks and their tests require OpenSSL 3 or later. Start with a known-good, idle collection and a new log directory outside it. Set [the passphrase file](#protect-the-key-and-checkpoint) before initialization. Run the first command once, then use the second for routine verification.

    ./cautio check --init-log ~/papers-log ~/Papers
    ./cautio check --verify-data ~/papers-log ~/Papers

Omit the last directory argument to use the configured collection. An explicit empty argument is rejected, including an empty quoted shell variable. Keep the log's numbered files exactly as written (`1.p7m`, `2.p7m`, and so on). Cautio checks their spelling even on case-insensitive volumes.

After an intentional change, refresh the index, inspect the changes, and record the new state with `./cautio check --append ~/papers-log ~/Papers`. This verifies the **previous history** before accepting the **current files** as a new baseline. A rebuild can change the index hash. Keep the collection idle throughout. Neither search nor indexing signs anything automatically.

### Preview a checkpoint

    ./cautio check --preflight ~/papers-log ~/Papers

This verifies the existing log, checks the current index and hashes the covered files. It needs no signing key or passphrase. It uses temporary verification files and leaves the collection, index, log and trust state unchanged.

Read `data_matches` in the JSON output. A successful preview can report `false` after an intentional change. For a strict match check, use `--verify-data`. A stale index, broken chain or mismatched `CAUTIO_EXPECT_HEAD` stops the preview.

The report includes the local observation time in Unix milliseconds (`observed_at_unix_ms`), the hashed root, signed and current manifest digests, current sequence and HEAD, and proposed next sequence. `next_payload_sha256` covers the exact unsigned bytes proposed for signing. The final signed entry will have its own fingerprint. Keep the preview private, since these hashes can link copies of a collection.

To require the complete review record, save the output outside the collection in a private directory. Use a fresh filename. Inspect the file and confirm the intended changes before running the append command.

    (umask 077 && set -C && ./cautio check --preflight ~/papers-log ~/Papers > ~/papers-review.json)
    cat ~/papers-review.json

    ./cautio check --append-reviewed ~/papers-log ~/papers-review.json ~/Papers

Cautio reads at most 2 KiB from a private, single-link regular file. It compares the exact JSON including its final newline against a fresh proposal under the log writer lock. Missing, reformatted, mismatched and future-dated records stop the operation before signing. After a successful append the old proposal no longer matches. This unsigned record pins the proposed state. Its local clock reading cannot establish who approved it or prove when it was created. Protect the record from changes and keep the source files idle.

For a digest-only comparison, copy the reviewed `next_payload_sha256` value in place of the placeholder.

    CAUTIO_EXPECT_PAYLOAD='<reviewed digest>' ./cautio check --append ~/papers-log ~/Papers

This optional check applies only to appends. Cautio recomputes the proposal from a fresh scan and the verified log. A different digest stops the append before signing. Keep the collection idle during both operations. The preview neither locks source files nor tests signer availability.

### Protect the key and checkpoint

Initialization prints a trust directory under `~/.cautio-trust/` (override its parent with `CAUTIO_TRUST_DIR`). Keep it private and separate from the archive and log. Back up the self-signed certificate `signer.pem`, the latest `HEAD`, and the owner-only `key.pem`. Verification needs only the certificate and checkpoint. Keep the key offline between appends and restore it with mode 0600 for signing. The certificate expires after ten years. The log is bound to the collection's resolved absolute path.

**Key creation requires a passphrase file by default.** Set `CAUTIO_LOG_PASSPHRASE_FILE` for `--init-log`, `--append` and `--append-reviewed` with encrypted keys. Use an absolute path, a private directory (0700), a single-link file (0600) and one high-entropy line of 16 to 512 bytes with an optional final LF. Keep it outside the collection, trust and log trees. For example, with a secret already provisioned on a separate encrypted volume, run the following before the first signature.

    export CAUTIO_LOG_PASSPHRASE_FILE=/Volumes/Secrets/cautio/.cautio-passphrase

To deliberately create a plaintext key, leave the variable unset and pass `--unencrypted-key` with `--init-log`. Anyone who copies that file can sign new entries. The flag is rejected for other operations and cannot be combined with a passphrase file.

OpenSSL receives a file reference. Verification and receipts need no passphrase. Setting the variable for a legacy unencrypted key stops signing. It never converts or rotates existing keys. Losing the key or its passphrase prevents further appends.

Save the printed HEAD fingerprint independently after every append. To detect rollback of both the log and its local checkpoint, supply that saved value when checking or appending.

    CAUTIO_EXPECT_HEAD="$saved_fingerprint" ./cautio check --verify-data ~/papers-log ~/Papers

When macOS permits library loading, Cautio can use the selected OpenSSL 3 or 4 installation’s protected libcrypto for replay. It checks every signature and the full hash chain in memory, one entry at a time. Hardened Runtime builds, library validation, custom command wrappers and installations without that library retain per-entry OpenSSL CLI verification. A failed library or signature check stops replay.

New logs use ECDSA P-384 (`secp384r1`) with SHA-384 for the self-signed certificate and each [CMS SignedData](https://www.rfc-editor.org/rfc/rfc5652#section-5) entry. Cautio signs with [OpenSSL's CAdES options](https://docs.openssl.org/3.5/man1/openssl-cms/). Existing P-256 logs retain their original keys and remain verifiable. New signatures use SHA-384. File hashes, chain links and HEAD fingerprints remain SHA-256 for compatibility.

Each numbered `.p7m` binds the collection path hash, sequence number, previous entry's full SHA-256 and current manifest hash. Cautio verifies the whole chain using the separate pinned certificate and compares its tip with HEAD. Entries are created exclusively before HEAD is durably replaced. An interruption between writes causes a mismatch. Preserve both copies and compare with your independent checkpoint before recovering. The log detects tampering but cannot prevent deletion or prove capture time. The log format is specific to Cautio and carries no FIPS certification.

`--print-manifest` exports Cautio's unsigned inventory for inspection. It covers the exact search index and all files in the normal folder scan, or all regular files under scanned snapshots plus searchable ArchiveBox metadata and tags. Links and special files inside captures fail the scan. **Keep the inventory private.** It prints relative paths in plain text, which can reveal names and browsing history. The signed entry contains a digest of the inventory. Older unsigned manifests cannot serve as signed logs. Verify the original sources independently before initializing a new log.

### C2PA checkpoint receipts (experimental)

With `c2patool` 0.29.1, you can create a new SVG illustrating a verified checkpoint. **Cautio has no C2PA conformance approval.** By default the development command uses the tool's public ES256 test key. Anyone can produce one. Keep using your independently pinned log for verification.

    ./cautio check --test-receipt ~/papers-log ~/checkpoint.svg ~/Papers

Choose a new output path outside the collection, log and trust directories. The receipt shows the entry number and HEAD fingerprint. Sharing that fingerprint can link copies of the same checkpoint. Archived files are never sent to the claim generator. The embedded credential covers only the new SVG.

Cautio checks the signed SVG again before writing it and prints the SDK's crJSON report to stdout. The default development command expects `signingCredential.untrusted`. It rejects additional failures, a missing signature check or a missing asset hash match.

Run `check --receipt LOG OUT.svg [DIR]` from an interactive terminal. Cautio refuses redirected input and recognized automated sessions. It checks `CI`, `GITHUB_ACTIONS`, `CODEX_THREAD_ID`, `CLAUDECODE` and `CURSOR_AGENT`. Empty values, `0` and `false` are inactive. These checks help avoid accidental requests. Authorization still requires an approved ES384 signer, a pinned C2PA trust snapshot and a trusted result with no failures. The archive's P-384 log key is never used for receipts.

Use `--test-receipt` for automation with disposable credentials. Keep test and production signer directories and leaf certificates separate. Cautio rechecks the external signer, certificate chain, trust roots, verification settings and trusted checkpoint before publishing. See [signer setup and evaluation](../tests/README.md#es384-signing-boundary) for limitations.

## Local bsqlite changes

The Blood sources under `pkg` come from `anomalyco/blood` v0.0.22 at `0d07ddcf89721ce27cff19f8a346029fc0f28937`. The upstream MIT license and notices are in `pkg`. The local changes are collected in [the patch](../patches/bsqlite-fts5.patch). It applies at the upstream repository root. The library supports `UNINDEXED` columns and the default FTS5 trigram tokenizer for reads and writes. Nondefault trigram options and general SQL `ATTACH` are outside this patch. The app uses two connections so it can read the original files in place.

This is an experimental local build. Before scheduling a new writer, check a separate generation with stock SQLite. Run `PRAGMA integrity_check` and the FTS5 `integrity-check` command against a disposable copy. Verify known queries, changed captures, deletions, and previews as well.

## Collections

The default picker combines available collections. With no ArchiveBox library, point it at a folder explicitly. A request for a missing `history` or `recovery` picker stops before any fallback search or folder indexing. For a directory with one of those names, use `./history` or `./recovery`.

Cautio checks the selected library for each of these databases. Each collection has its own full-text index. The picker lists the collections it found, even when the web archive is absent.

| Collection | Metadata database | Filter the picker | Filter CLI results |
| --- | --- | --- | --- |
| ArchiveBox | `data/index.sqlite3` | | |
| Recovery | `recovery/data/index.sqlite3` | `cautio recovery [QUERY]` | `cautio search-recovery QUERY` |
| History | `htu/data/index.sqlite3` | `cautio history [QUERY]` | `cautio search-history QUERY` |

History records group visits by original URL and include titles, site names, sanitized addresses, and dates. Pressing Enter rechecks the selected row. A history or recovery link must match the existing `data/archive/<timestamp>/index.html` under its own collection. Web captures use an HTTP or HTTPS ArchiveBox base URL. The picker refuses ambiguous snapshot IDs.

`cautio index` refreshes only the selected root. To rebuild a single collection, pass its directory, for example `./cautio index ~/archivebox/recovery` or `./cautio index ~/archivebox/htu`. Keep local records, exports, and query counts outside web and capture mounts. Never run ArchiveBox capture or publishing jobs against those records.

## Local query reporting

Query counting is off by default. To record eligible searches, use `CAUTIO_LOG_QUERIES=1 cautio`. Turning it off leaves existing counts intact.

`cautio stats` shows the 20 most frequent repeated query and scope combinations, with misses, average result counts, and average search milliseconds. Times cover lookup and result generation only. For the picker, timing measures the final result recheck. The report is based on 30 UTC calendar days.

An accepted selection counts once. An explicit `search`, `search-history`, or `search-recovery` command counts once, even for a miss. Automatic interactive reloads, preview, cancellation, empty input, and indexing are excluded. Case and whitespace are normalized for the counters. Reports show a term when it has been seen twice in the same scope. The local database also stores first occurrences. It holds plain text, day numbers, scope, and aggregates, with no event stream, result URLs, or page content. Common credentials, addresses, long numbers, and URL-like strings are filtered heuristically. Ordinary personal terms can still be recorded.

Counts live in `.cautio-local/query-counts.sqlite3` under the ArchiveBox library you searched. An explicit directory takes precedence over `CAUTIO_DIR`, then `ARCHIVEBOX_DIR`, then `~/archivebox`. To view or clear counts for a specific library, run `CAUTIO_DIR=/path/to/library cautio stats` or add `clear`. The first eligible search creates the database. Old counters expire on the next counted search after the window, and the store is capped at 4,096 daily rows. A busy stats writer may skip an update. Search continues even when counting fails. No analytics are sent over the network.

- Unset `CAUTIO_LOG_QUERIES` or set it to `0` to stop counting.
- `cautio stats clear` removes the local counts. It leaves both optional local collections and the web archive untouched.
