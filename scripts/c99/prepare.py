"""Prepare local ProgramBench c99 metadata, test blob, and submission."""

import argparse
import io
import json
import re
import tarfile
from pathlib import Path

INSTANCE = "sweagi__c99.0000000"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def add_text(archive: tarfile.TarFile, name: str, text: str, mode: int = 0o644) -> None:
    data = text.encode()
    info = tarfile.TarInfo(name)
    info.size = len(data)
    info.mode = mode
    archive.addfile(info, io.BytesIO(data))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("solution", type=Path)
    parser.add_argument("--task-source", required=True, type=Path)
    parser.add_argument("--blob-dir", required=True, type=Path)
    parser.add_argument("--run-dir", required=True, type=Path)
    args = parser.parse_args()
    source = args.task_source
    names = [json.loads(name) for name in re.findall(
        r'^test\s+("(?:[^"\\]|\\.)*")\s*\{',
        (source / "c99_priv_test.mbt").read_text(), re.MULTILINE,
    )]
    if not names or len(names) != len(set(names)):
        raise ValueError("Private test names must be nonempty and unique")
    task = ROOT / "src/programbench/data/tasks" / INSTANCE
    task.mkdir(parents=True, exist_ok=True)
    (task / "task.yaml").write_text(
        "repository: sweagi/c99\ncommit: '0000000'\nlanguage: moonbit\neval_clean_hashes: []\n"
    )
    (task / "tests.json").write_text(json.dumps({"branches": {"priv": {
        "tests": [f"c99_priv_test.{name}" for name in names], "ignored_tests": [],
    }}}, indent=2) + "\n")
    blob = args.blob_dir / INSTANCE / "tests/priv.tar.gz"
    blob.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(blob, "w:gz") as archive:
        for name in ("c99_priv_test.mbt", "c99_spec.mbt"):
            archive.add(source / name, arcname=f"eval/{name}")
        for name in ("run.sh", "run_tests.py"):
            archive.add(HERE / name, arcname=f"eval/{name}")
        add_text(archive, "eval/test_names.json", json.dumps(names))
    submission = args.run_dir / INSTANCE / "submission.tar.gz"
    submission.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(submission, "w:gz") as archive:
        for path in sorted(args.solution.glob("*.mbt")):
            if not path.name.endswith("_test.mbt") and not path.name.endswith("_wbtest.mbt"):
                archive.add(path, arcname=path.name)
        manifest = "moon.mod" if (args.solution / "moon.mod").exists() else "moon.mod.json"
        for name in (manifest, "moon.pkg"):
            archive.add(args.solution / name, arcname=name)
        add_text(archive, "compile.sh", """#!/usr/bin/env bash
set -euo pipefail
if [ ! -f moon.mod ]; then moon fmt; fi
moon check
touch ./executable
chmod +x ./executable
""", 0o755)
    print(f"Prepared {len(names)} tests\n{blob}\n{submission}")


if __name__ == "__main__":
    main()
