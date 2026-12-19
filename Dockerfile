# qpcr-assay-check: in silico re-evaluation of one real-time PCR (TaqMan) assay per run.
#
# No local BLAST database is built or shipped: all NCBI searching is remote, at run time, over
# the network. Give NCBI_EMAIL (required for any network use) and NCBI_API_KEY (optional) as
# environment variables; never bake credentials into the image. Mount a host directory over
# /work/results to keep evaluation records outside the container.

FROM python:3.12-slim AS build

WORKDIR /src
# The packages first, at the exact versions and SHA-256 hashes of requirements.lock
# (scripts/lock_requirements.sh): every image has the same ones, and --require-hashes refuses any
# other file. Then the tool itself without dependencies; pip check fails the build when
# pyproject.toml asks for a package the lockfile lacks.
COPY requirements.lock ./
RUN pip install --no-cache-dir --no-compile --require-hashes -r requirements.lock
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir --no-compile --no-deps . && pip check

FROM python:3.12-slim

# Which commit the image was built from, for every record it makes (scripts/build_gui.sh passes
# them; a plain `docker compose build` leaves "unknown", and the code fingerprint still names the
# code). Read by qpcr_assay_check.provenance.
ARG QAC_GIT_COMMIT=unknown
ARG QAC_GIT_DIRTY=unknown
ENV QAC_GIT_COMMIT=$QAC_GIT_COMMIT QAC_GIT_DIRTY=$QAC_GIT_DIRTY

# Match the build stage's installed site-packages and console script without repeating the build.
COPY --from=build /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=build /usr/local/bin/qpcr-assay-check /usr/local/bin/qpcr-assay-check
COPY LICENSE /LICENSE

RUN useradd --create-home --uid 1000 qpcr
USER qpcr
WORKDIR /work
# the browser interface (qpcr-assay-check gui serve --host 0.0.0.0); see docker-compose.yml
EXPOSE 8080

ENTRYPOINT ["qpcr-assay-check"]
CMD ["--help"]
