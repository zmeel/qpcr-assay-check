---
type: Session
title: "Locked package versions for the Docker image"
description: "Session log of 2026-12-19."
tags: [session]
session_date: 2026-12-19
session_label: "2026-12-19"
generated: { by: claude-code/agent, at: 2026-12-19T12:00:00Z }
---

# 2026-12-19: Locked package versions for the Docker image

- **The request:** a lockfile, so that the vulnerability check of another app on the NAS reads
  the package versions that run, not the lower bounds of `pyproject.toml`.
- **Built** ([decision](../decisions/2026-12-19-locked-image-packages.md)):
  - `requirements.lock`: 34 packages with exact versions and SHA-256 hashes;
  - `scripts/lock_requirements.sh`: writes it with uv in the Dockerfile's Python image;
  - the Dockerfile installs the lockfile with `--require-hashes`, then the tool with
    `--no-deps`, then runs `pip check`.
- **Checked:**
  - Docker was not available in this environment. The lockfile was made with the same uv
    version and command, for Python 3.12 on Linux; the script ran with a stand-in for
    `docker run` and wrote the same lockfile.
  - The Dockerfile's install steps in a clean Python 3.12 environment: hashes accepted,
    `pip check` clean, `qpcr-assay-check fingerprint` runs.
  - ruff, ruff format and `pytest -m "not live"` pass with the locked versions (1,400 passed).
- **For the user:** rebuild the GUI image after `git pull` (`sh scripts/build_gui.sh`); the
  first build after this change checks every package against its hash.

# Related

- [The Docker image installs locked package versions](../decisions/2026-12-19-locked-image-packages.md)
