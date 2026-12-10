# c99 Docker evaluation

Run from the ProgramBench root. Requires Python 3.10+, Docker, and `uv`.
Use an absolute path for `PROGRAMBENCH_BLOB_DIR`.

```bash
python3 scripts/c99/prepare.py ../SWE-AGI-tasks/c99 \
  --task-source ../SWE-AGI-tasks/c99 --blob-dir "$PWD/.cache/c99/blobs" \
  --run-dir "$PWD/.cache/c99/run"
docker build --build-arg BASE_IMAGE="$BASE_IMAGE" \
  --build-arg MOONBIT_VERSION=latest \
  -t local/sweagi_1776_c99.0000000:sweagi scripts/c99
PROGRAMBENCH_BLOB_DIR="$PWD/.cache/c99/blobs" \
PROGRAMBENCH_DOCKER_ORG=local \
uv run programbench eval "$PWD/.cache/c99/run" \
  --image-tag sweagi --filter 'sweagi__c99.*'
```

The task source supplies trusted private tests and declarations separately from
the solution. Only root-level implementation files and package manifests are
submitted; tests, logs, and build artifacts are excluded. This adapter targets
the single-package c99 task, not arbitrary MoonBit projects.

Set `BASE_IMAGE` to an existing agent image providing the `agent` user, Bash,
curl, a C compiler, Python 3, and CA certificates. The toolchain is installed in
`/opt/moon` and checked as `agent`; evaluation runs as root in `/workspace`.
Pin `MOONBIT_VERSION` instead of `latest` for reproducible builds.
Preserve the built image for repeatable evaluations. Existing `moon.mod`
is preferred; legacy `moon.mod.json` submissions are migrated with `moon fmt`
before checking. Compilation runs offline under ProgramBench.

The runner checks the total and failure counts before inferring passes from
Moon's failure-only JSON. Missing summaries, skipped tests, crashes, or inconsistent
exit codes produce JUnit errors rather than false passes. Unexpected failure
records stop the runner without a report. Private test names become
`priv/c99_priv_test.<test name>` in ProgramBench.
