#!/bin/bash
# Downloads the files of the three older releases into older/TAG and compares them with the tagged commits.
# Stops at the first difference. Changes nothing online. Needs gh, git with all tags, and unzip.
set -euo pipefail
cd "$(dirname "$0")/.."
repository="${GITHUB_REPOSITORY:-vladyslav-prytula/tronergy-energy-price}"
rm -rf older

expect() { # expect FOLDER name...: exactly these files, no more and no fewer
  local folder=$1
  shift
  rm -f "$folder"/*.sigstore.json # from an earlier run of sign-older-releases.yml
  diff <(printf '%s\n' "$@" | LC_ALL=C sort) <(cd "$folder" && find . -type f | sed 's|^\./||' | LC_ALL=C sort)
}

tag=sdk-v1.0.1
gh release download "$tag" --repo "$repository" --dir "older/$tag"
expect "older/$tag" tronergy.d.mts tronergy.mjs tronergy.py
for name in tronergy.d.mts tronergy.mjs tronergy.py; do
  git show "refs/tags/$tag:sdk/$name" | cmp - "older/$tag/$name"
  echo "$tag $name: same as in the tag"
done

for tag in mcp-v1.0.0 mcp-v1.2.0; do
  gh release download "$tag" --repo "$repository" --dir "older/$tag"
  expect "older/$tag" tronergy-energy-price-mcp.mcpb
  inside=$(mktemp -d)
  unzip -q "older/$tag/tronergy-energy-price-mcp.mcpb" -d "$inside"
  expect "$inside" manifest.json server/index.mjs
  git show "refs/tags/$tag:mcp/tronergy-mcp.mjs" | cmp - "$inside/server/index.mjs"
  grep -qF "\"version\": \"${tag#mcp-v}\"" "$inside/manifest.json"
  rm -r "$inside"
  echo "$tag tronergy-energy-price-mcp.mcpb: program same as in the tag, version fits"
done
