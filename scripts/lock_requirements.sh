#!/bin/sh
# Resolve the packages of pyproject.toml (with the gui extra, as the Docker image installs them)
# in the same Python image as the Dockerfile, and write requirements.lock: every package of the
# image with its exact version and the SHA-256 hash of every allowed file. The image installs it
# with --require-hashes, so a file that differs from the one locked here is refused; the tool
# itself is then installed with --no-deps. uv makes the list; it only runs in the throwaway
# container below.
#
#   sh scripts/lock_requirements.sh
#
# Run it after changing the dependencies in pyproject.toml (or to take newer versions), then
# rebuild (sh scripts/build_gui.sh) and commit requirements.lock.
set -eu
cd "$(dirname "$0")/.."
UV_VERSION=0.14.0
image=$(sed -n 's/^FROM \(python:[^ ]*\).*/\1/p' Dockerfile | head -n 1)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
docker run --rm -v "$PWD":/src:ro -v "$work":/out -e UV_VERSION="$UV_VERSION" "$image" sh -c '
    set -eu
    pip install --quiet --root-user-action=ignore --disable-pip-version-check "uv==$UV_VERSION"
    cd /src
    uv pip compile pyproject.toml --extra gui --quiet --no-header --generate-hashes -o /out/lock'
{
    echo '# Exact versions and hashes of every package in the Docker image, from pyproject.toml'
    echo '# (with the gui extra). Do not edit by hand: refresh with scripts/lock_requirements.sh.'
    cat "$work/lock"
} > requirements.lock
echo "requirements.lock: $(grep -c '^[A-Za-z0-9]' requirements.lock) packages."
