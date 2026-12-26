# Changelog

The website and the data change without a version. The one-file clients (`sdk-v...`) and the MCP server (`mcp-v...`) have their own.

## sdk 1.0.2 (26 December 2026)

- Python: the client opens only `https://` addresses, and `http://` on this computer for tests. It doesn't follow a redirect to another host, so the API key stays with the API
- Node.js: no change except the number
- The release files are signed. `gh attestation verify` shows from which commit they come

## Repository (26 December 2026)

- One command, `npm test`, runs all tests, now also on every push. New tests use random prices, amounts and broken answers
- The Python tools open web addresses only through `tools/open_https.py`, which knows a short list of hosts
- New: [every field of the price answer](docs/README.md), [examples](examples/README.md), CodeQL and weekly update requests
- The older releases sdk 1.0.1, mcp 1.2.0 and mcp 1.0.0 get a signature afterwards. `tools/check_older_releases.sh` first compares their files with the tags
- [SECURITY.md](SECURITY.md) says how long a report stays private

## mcp 1.2.0

- Wrong input is refused with a clear message. Before, a negative amount or an unknown value was replaced by a default
- Large batches are priced in equal parts

## sdk 1.0.1

- Every request uses the live environment. Older copies sent `sandbox` by default, and the API now refuses it
- TypeScript finds the types when `tronergy.d.mts` is next to `tronergy.mjs`

## mcp 1.0.0

- First version: four read-only tools for live prices and fee estimates
