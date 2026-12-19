---
type: Decision
title: "The Docker image installs locked package versions"
description: "requirements.lock holds every package of the Docker image (pyproject.toml with the gui extra) at an exact version with the SHA-256 hashes of its files; the image installs it with --require-hashes and then the tool with --no-deps and a pip check. pip and pipx installs outside Docker are unchanged."
tags: [decision, docker]
status: draft
decided_on: 2026-12-19
generated: { by: claude-code/agent, at: 2026-12-19T12:00:00Z }
sources:
  - id: dockerfile
    resource: ../../../Dockerfile
    title: "Dockerfile"
  - id: script
    resource: ../../../scripts/lock_requirements.sh
    title: "scripts/lock_requirements.sh"
  - id: lock
    resource: ../../../requirements.lock
    title: "requirements.lock"
---

# Decision

The Docker image no longer takes the newest package versions `pyproject.toml` allows at build
time. It installs `requirements.lock`:[^lock]

- every package of the image (the dependencies plus the `gui` extra), at an exact version, with
  the SHA-256 hashes of its files; pip installs it with `--require-hashes` and refuses any other
  file;[^dockerfile]
- then the tool itself with `--no-deps`, and `pip check`, which fails the build when
  `pyproject.toml` asks for a package the lockfile lacks.

`scripts/lock_requirements.sh` writes the lockfile with uv 0.14.0 in the Dockerfile's Python
image (`python:3.12-slim`), so the versions are resolved for the Python that runs them.[^script]
Run it after changing the dependencies, or to take newer versions, then rebuild and commit.

# Who and why

The user, 2026-12-19, for the vulnerability check of another app on the NAS that reads the
packages of each app from its repository. With only the ranges in `pyproject.toml` it could not
know which versions run, and reported old versions that were not installed (for example Jinja2
3.1 and requests 2.31). The lockfile names exactly what the image holds, and every image built
from one commit holds the same packages.

# Effect

- The analysis code and its code fingerprint do not change: the fingerprint covers the tool's
  own files.
- The packages are those of 2026-12-19 until the lockfile is refreshed. CI still tests the
  ranges of `pyproject.toml` on Python 3.11 and 3.12; the tests also pass with the locked
  versions (1,400 passed).
- `pip install` and `pipx install` outside Docker are unchanged.

[^dockerfile]: Dockerfile
[^script]: scripts/lock_requirements.sh
[^lock]: requirements.lock
