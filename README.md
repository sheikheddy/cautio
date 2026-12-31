# Cautio

Search saved pages, PDFs and notes from the terminal. Type a phrase to preview the passage. Press **Enter** to print the local link.

![Searching Songs of Experience for “night” and “invisible”, then reading both stanzas of “The Sick Rose”.](docs/cautio.gif)

William Blake, “The Sick Rose” from *Songs of Experience* (1794). The picker searches ten excerpts. The last screen shows `cautio context` output with the verse breaks restored.

## Build and search

Use [Blood 0.0.22](https://github.com/anomalyco/blood/releases/tag/v0.0.22) from the repository root.

```sh
blood pkg fetch --frozen
blood check
blood build --frozen -o cautio
CAUTIO_MEMORY_ONLY=1 ./cautio ~/Documents
```

Use **↑/↓** to select a file, **Shift+↑/↓** to scroll the preview, **Ctrl+R** for regex and **Esc** to quit. Type at least three characters to search the text inside files.

Memory-only mode skips PDF bodies. For a persistent index, omit `CAUTIO_MEMORY_ONLY`. Cautio caches extracted text under `~/.cache/cautio/` by default and leaves the source files alone. PDF text extraction uses Poppler’s `pdftotext`.

```sh
./cautio search 'invisible worm' ~/Books
./cautio search -r 'night|storm' ~/Books
./cautio check ~/Books
```

`check` compares an existing index with its sources without refreshing it. If you keep a [signed log](docs/guide.md#verify-an-index-and-keep-a-signed-log), verify the old checkpoint before a search refreshes the index.

With ArchiveBox, run `./cautio` to search all available collections under `~/archivebox`, newest first. Use `./cautio history` or `./cautio recovery` to stay in one collection. Query counting is off by default.

## Reference

- [Search, collections, log context and signed checkpoints](docs/guide.md)
- [Hardened macOS build](tools/README.md) · [Local CI](.github/ci/README.md) · [Integration tests](tests/README.md)
- [Security reports and release limits](SECURITY.md) · [Experimental C2PA receipts](docs/guide.md#c2pa-checkpoint-receipts-experimental)
- [Search benchmark](benchmarks/README.md) · [Satellite experiment](satellite/README.md) · [GPU experiment](benchmarks/stream/README.md)

Cautio is source-available under the [MIT + No Capture License (MITNC-1.1)](LICENSE). Vendored Blood libraries retain their [original licenses](pkg/THIRD-PARTY-NOTICES.md).
