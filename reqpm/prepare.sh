#!/bin/bash
# Vendor the Receptor sources so the RPM build can compile them offline.
set -euo pipefail

RECEPTOR_GIT_URL=${RECEPTOR_GIT_URL:-https://github.com/ansible/receptor.git}
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
src=$work/receptor-src

git clone --quiet -- "$RECEPTOR_GIT_URL" "$src"

ref=${REQPM_PARAM_RECEPTOR_REF:-}
if [ -z "$ref" ]; then
    ref=$(git -C "$src" tag -l 'v*' | grep -E '^v[0-9]+\.[0-9]+\.[0-9]+$' | sort -V | tail -n 1 || true)
    [ -n "$ref" ] || { echo "No stable Receptor tag found" >&2; exit 1; }
fi
commit=$(git -C "$src" rev-parse --verify --quiet --end-of-options "$ref^{commit}") ||
    commit=$(git -C "$src" rev-parse --verify --quiet --end-of-options "origin/$ref^{commit}") ||
    { echo "Receptor ref '$ref' was not found" >&2; exit 1; }
git -C "$src" checkout --quiet --detach "$commit"

if [[ $ref =~ ^v([0-9]+\.[0-9]+\.[0-9]+)$ ]]; then
    version=${BASH_REMATCH[1]}
else
    version="0^git${commit:0:12}"
fi
go_version=$(sed -nE 's/^go ([0-9]+\.[0-9]+(\.[0-9]+)?)$/\1/p' "$src/go.mod" | head -n 1)
[ -n "$go_version" ] || { echo "Receptor go.mod does not declare a Go version" >&2; exit 1; }

echo "Vendoring Receptor $version ($ref, ${commit:0:12}), requires Go $go_version"
(cd "$src" && GOTOOLCHAIN=local go mod vendor)
tar -czf "$REQPM_OUTPUT/receptor-src.tar.gz" --exclude=.git -C "$work" receptor-src

printf 'receptor_version %s\nreceptor_go_version %s\n' "$version" "$go_version" > "$REQPM_OUTPUT/reqpm-macros"
printf 'Receptor: %s: %s (%s)\n' "$version" "$ref" "${commit:0:12}" > "$REQPM_OUTPUT/reqpm-info"
