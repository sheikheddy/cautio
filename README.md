# cautio

A local, read-only terminal viewer and full-text search tool in Blood for **ArchiveBox** libraries and **any local folder of saved web pages or documents** (SingleFile `.html`, `.pdf`, `.md`, `.txt`). Named for *cautio usufructuaria* (*Digest* 7.9.1): search and draw fruit from saved text while enforcing preservation of the underlying archive.

**Security and conformance reports** can be sent to [security@abdur-raheem.com](mailto:security@abdur-raheem.com) or through [GitHub private vulnerability reporting](https://github.com/sheikheddy/cautio/security/advisories/new). See [SECURITY.md](SECURITY.md) for what to include.

Search titles, paths/URLs, timestamps, and tags as you type. Queries of at least three characters also search full extracted page and PDF text via SQLite FTS5 trigrams. Regex search (`-r` / `--regex`, inline `/pattern/` or `/pattern/i`, or `Ctrl+R` in the picker) runs Blood's linear-time `regex` engine with Russ Cox-style FTS5 trigram prefiltering and streaming fallback. `Enter` prints the local snapshot or `file://` URL.

No ArchiveBox required: run `./cautio ~/Downloads` (or bare `./cautio` when `~/archivebox` is not present) and `cautio` automatically builds and updates a private trigram index under `~/.cache/cautio/` without touching a single file in your folder, then opens the interactive picker.

## Build and run

Use Blood v0.0.22. The interactive picker is built directly in Blood (`terminal` + `ui.tokens`) with no external picker dependency (no `fzf` required). Install `pdftotext` from Poppler to include PDFs when building the index. Search and indexing use the local `bsqlite` library directly.

    blood check
    blood test main.blood check.blood log.blood extract.blood index.blood folder.blood regex_search.blood search_tests.blood stats.blood picker.blood pkg/bsqlite/fts5/
    blood build cautio.main --release --opt=3 --lto=full -o cautio
    ./cautio --help
    ./cautio ~/Downloads            # zero-setup folder mode (auto-indexes HTML/PDF/MD/TXT)
    ./cautio                        # ArchiveBox if ~/archivebox exists, else current dir / ~/Downloads
    ./cautio search 'example'       # tab-separated CLI results
    ./cautio search -r '2412\.\d+'  # regex search (or inline '/2412\.\d+/')
    ./cautio index [DIR]            # explicitly build or refresh the index

In the interactive picker: type to filter (`Ctrl+U`/`Ctrl+W`/`Ctrl+K` edit query, `Ctrl+R` toggles regex mode, or wrap a query in `/pattern/`), `↑`/`↓` or `Ctrl+P`/`Ctrl+N` or `PgUp`/`PgDn` select a document, `Shift+↑`/`Shift+↓` or `Ctrl+B`/`Ctrl+F` scroll the wrapped preview (mouse click and scroll wheel are also supported), `Enter` prints the local URL to stdout (`open "$(./cautio ~/Papers)"`), and `Esc` or `Ctrl+C` quits.

`CAUTIO_DIR` / `ARCHIVEBOX_DIR` select the target library (`~/archivebox` by default when `data/index.sqlite3` exists). In ArchiveBox mode, the expected metadata database is `data/index.sqlite3`, captures live in `data/archive/<timestamp>/`, and `ARCHIVEBOX_URL` defaults to `http://127.0.0.1:8000` (tested on macOS with ArchiveBox 0.7.2). In standalone folder mode, source directories are never modified; per-folder FTS5 indexes are stored privately in `$XDG_CACHE_HOME/cautio/` (default `~/.cache/cautio/`, overridable with `CAUTIO_CACHE_DIR`). Use a local filesystem.

The [synthetic telemetry benchmark](benchmarks/README.md) measures folder indexing and CLI search and checks how the cache handles edits.

## Index and privacy

Folder mode refreshes its cache on startup, search, preview, and explicit indexing. It checks file size and modification time, so a same-size edit with a preserved timestamp requires touching the file. A failed refresh leaves the previous index on disk and reports an error. The scan covers at most 20,000 documents and descends up to 16 directories. Folder queries are never counted.

In ArchiveBox mode, only `index` and its alias `init` publish an index. Completed searches can also update private usage counts. Indexing reads the captures and writes `automation/search/text.sqlite3`. Search and preview open separate read-only connections and combine matches by snapshot ID, leaving ArchiveBox's own files untouched. A missing index leaves metadata search available.

Scheduled refreshes can pin a built `cautio` binary and share `build.lock` with an optional fallback indexer. Incremental indexing uses the nanosecond mtime of each snapshot's `index.json` to detect changes. Edits to body files or the extractor alone do not trigger re-indexing. After changing extraction rules, build and verify a fresh generation in a separate directory before replacing the live index. The writer commits batches in a private staging directory and publishes by atomic rename. Allow space for a second copy; a failed run leaves the previous generation in place.

The text extractor tries the canonical PDF first, then text exports, HTML, the wget target, and SingleFile. It reads up to 8 MiB of plain text or 16 MiB of HTML. A nonempty HTML file can yield empty text, for example when it contains only an embed. In that case the scanner tries the next source. Compare extractors on the same input file and check source selection separately. PDF extraction has a 30-second timeout and treats embedded NULs as whitespace.

The HTML scanner skips comments, scripts, styles, and incomplete tags. It keeps template text, including paper lists displayed on demand. It preserves literal markup in text fields and frame fallback content, decoding character references in `textarea` and `title` while keeping them literal in raw text such as `iframe`. It replaces invalid literal control characters, ignores stray closing anchor tags, and moves loose text between cells before the containing table. These rules target static text search. The scanner does not build a complete HTML tree, run scripts, or simulate visibility in a browser.

Treat the index as private browsing data. Keep captures, index files, logs, the compiler store, and local binaries out of any public repository.

## Verify an index and keep a signed log

`./cautio check ~/Papers` checks the existing index without refreshing it. It runs bsqlite's `PRAGMA integrity_check`, compares the source inventory and timestamps, and checks each indexed page's document or snapshot ID. Empty extractions may have no page. Check one root at a time, including Recovery and History.

Signed checks and their tests require OpenSSL 3 or later on `PATH`. Start with a known-good, idle collection and a new log directory outside it. Run the first command once, then use the second for routine verification.

    ./cautio check --init-log ~/papers-log ~/Papers
    ./cautio check --verify-data ~/papers-log ~/Papers

After an intentional change, refresh the index, inspect the changes, and record the new state with `./cautio check --append ~/papers-log ~/Papers`. This verifies the **previous history** before accepting the **current files** as a new baseline. A rebuild can change the index hash. Keep the collection idle throughout. Neither search nor indexing signs anything automatically.

### Protect the key and checkpoint

Initialization prints a trust directory under `~/.cautio-trust/` (override its parent with `CAUTIO_TRUST_DIR`). Keep it private and separate from the archive and log. Back up the self-signed certificate `signer.pem`, the latest `HEAD`, and the unencrypted owner-only `key.pem`. Verification needs only the certificate and checkpoint. Keep the key offline between appends and restore it with mode 0600 for signing. The certificate expires after ten years. The log is bound to the collection's resolved absolute path.

Save the printed HEAD fingerprint independently after every append. To detect rollback of both the log and its local checkpoint, supply that saved value when checking or appending.

    CAUTIO_EXPECT_HEAD="$saved_fingerprint" ./cautio check --verify-data ~/papers-log ~/Papers

New logs use ECDSA P-384 (`secp384r1`) with SHA-384 for the self-signed certificate and each [CMS SignedData](https://www.rfc-editor.org/rfc/rfc5652#section-5) entry. Cautio signs with [OpenSSL's CAdES options](https://docs.openssl.org/3.5/man1/openssl-cms/). Existing P-256 logs retain their original keys and remain verifiable. New signatures use SHA-384. File hashes, chain links and HEAD fingerprints remain SHA-256 for compatibility.

Each numbered `.p7m` binds the collection path hash, sequence number, previous entry's full SHA-256 and current manifest hash. Cautio verifies the whole chain using the separate pinned certificate and compares its tip with HEAD. Entries are created exclusively before HEAD is durably replaced. An interruption between writes causes a mismatch. Preserve both copies and compare with your independent checkpoint before recovering. The log detects tampering but cannot prevent deletion or prove capture time. The log format is specific to Cautio and carries no FIPS certification.

`--print-manifest` exports the unsigned inventory for inspection. It covers the exact search index and all files in the normal folder scan, or all regular files under scanned snapshots plus searchable ArchiveBox metadata and tags. Links and special files inside captures fail the scan. Keep inventories private. Older unsigned manifests cannot serve as signed logs. Verify the original sources independently before initializing a new log.

## Local bsqlite changes

The Blood sources under `pkg` come from `anomalyco/blood` v0.0.22 at `0d07ddcf89721ce27cff19f8a346029fc0f28937`. The upstream MIT license and notices are in `pkg`. The local changes are collected in [the patch](patches/bsqlite-fts5.patch). It applies at the upstream repository root. The library supports `UNINDEXED` columns and the default FTS5 trigram tokenizer for reads and writes. Nondefault trigram options and general SQL `ATTACH` are outside this patch. The app uses two connections so it can read the original files in place.

This is an experimental local build. Before scheduling a new writer, check a separate generation with stock SQLite. Run `PRAGMA integrity_check` and the FTS5 `integrity-check` command against a disposable copy. Verify known queries, changed captures, deletions, and previews as well.

## Optional local recovery library

When `ARCHIVEBOX_DIR/recovery/data/index.sqlite3` exists, the picker and search also read that collection and its separate `automation/search/text.sqlite3`. Keep local recovery collections outside web and capture mounts. No token or network is needed. Search results and previews may include sensitive private data; keep terminal recordings and logs private.

- `cautio recovery` opens only the saved recovery records. An optional initial query, e.g. `cautio recovery example`, narrows the list.
- `cautio search-recovery QUERY` prints only matching recovery records. `Enter` in the picker prints a `file://` URL for a saved copy and the normal ArchiveBox link for a web capture.
- The regular `index` command refreshes only the current root. To rebuild only the recovery index, run `ARCHIVEBOX_DIR="$HOME/archivebox/recovery" ./cautio index`. Update a changed snapshot's `index.json` mtime to invalidate it.
- Do not run `archivebox add`, `update`, or `publish` against local recovery data. Its core tables and snapshot layout serve offline search, not a Django web deployment.

## Optional local history library

Use `cautio history` to browse local visits, `cautio history "some words"` to start with a filter, and `cautio search-history "some words"` for tab-separated results. Ordinary searches include this collection when `ARCHIVEBOX_DIR/htu/data/index.sqlite3` exists. History cards group repeat visits by original URL. Their text contains titles, site names, sanitized addresses, and visit dates. `Enter` prints the local record link. Search for three or more characters to match body text.

Keep local history data, exports, and 30-day query counts outside all web and capture mounts. The normal `index` command refreshes only the current root. Use `ARCHIVEBOX_DIR="$HOME/archivebox/htu" ./cautio index` for the local visit collection alone. Never point a web capture queue at its files.

## Local query reporting

`cautio stats` shows the 20 most frequent repeated query and scope combinations, with misses, average result counts, and average search milliseconds. Times cover lookup and result generation only. For the picker, timing measures the final result recheck. The report is based on 30 UTC calendar days.

An accepted selection counts once. An explicit `search`, `search-history`, or `search-recovery` command counts once, even for a miss. Automatic interactive reloads, preview, cancellation, empty input, and indexing are excluded. Case and whitespace are normalized for the counters. Reports show a term when it has been seen twice in the same scope. The local database also stores first occurrences. It holds plain text, day numbers, scope, and aggregates, with no event stream, result URLs, or page content. Common credentials, addresses, long numbers, and URL-like strings are filtered heuristically. Ordinary personal terms can still be recorded.

Counts live in `.cautio-local/query-counts.sqlite3` under the ArchiveBox library you searched. An explicit directory takes precedence over `CAUTIO_DIR`, then `ARCHIVEBOX_DIR`, then `~/archivebox`. To view or clear counts for a specific library, run `CAUTIO_DIR=/path/to/library cautio stats` or add `clear`. The first eligible search creates the database. Old counters expire on the next counted search after the window, and the store is capped at 4,096 daily rows. A busy stats writer may skip an update. Search continues even when counting fails. No analytics are sent over the network.

- `CAUTIO_LOG_QUERIES=0 cautio` skips logging for this session. Export that variable to opt out for subsequent calls, including scripts or benchmarks.
- `cautio stats clear` removes the local counts. It leaves both optional local collections and the web archive untouched.

## License

`cautio` is licensed under the **MIT + No Capture License (MITNC-1.1)** (`SPDX-License-Identifier: LicenseRef-MITNC-1.1`, source-available) in [LICENSE](LICENSE). Third-party Blood library sources vendored under `pkg/` from `anomalyco/blood` remain under their original MIT license in [pkg/LICENSE](pkg/LICENSE) and [pkg/THIRD-PARTY-NOTICES.md](pkg/THIRD-PARTY-NOTICES.md).
