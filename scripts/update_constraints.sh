#!/usr/bin/env bash
#
# Regenerate the per-Python-version constraint files in constraints/.
#
# These files are intentionally generated from the package metadata (including
# all optional dependencies) so that they stay in sync with pyproject.toml.
# CI runs this script and fails if the generated files differ from the
# checked-in versions.
#
set -euo pipefail

cd "$(dirname "$0")/.."

PYTHON_VERSIONS=("3.10" "3.11" "3.12" "3.13" "3.14")
mkdir -p constraints

for py in "${PYTHON_VERSIONS[@]}"; do
    out="constraints/py${py//./}.txt"
    echo "Generating ${out}..."
    uv pip compile pyproject.toml \
        --all-extras \
        --python-version "${py}" \
        --no-emit-package elfen \
        --quiet \
        -o "${out}"
done

echo "Done."
