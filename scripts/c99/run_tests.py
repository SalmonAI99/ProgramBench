"""Convert Moon's private-test report to JUnit, rejecting incomplete runs."""

import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def junit(output: str, returncode: int, names: list[str]) -> ET.Element:
    failures: dict[str, str] = {}
    for line in output.splitlines():
        if line.startswith('{"package":'):
            record = json.loads(line)
            if record["filename"] != "c99_priv_test.mbt" or record["test_name"] not in names:
                raise ValueError(f"Unexpected failure: {record}")
            if record["test_name"] in failures:
                raise ValueError(f"Duplicate failure: {record}")
            failures[record["test_name"]] = record["message"]
    summaries = re.findall(r"^Total tests: (\d+), passed: (\d+), failed: (\d+)\.$", output, re.MULTILINE)
    complete = False
    if len(summaries) == 1:
        total, passed, failed = map(int, summaries[0])
        complete = (
            total == len(names) == passed + failed
            and failed == len(failures)
            and returncode == (1 if failed else 0)
        )
    suite = ET.Element("testsuite", name="c99_priv_test", tests=str(len(names)))
    for name in names:
        case = ET.SubElement(suite, "testcase", classname="c99_priv_test", name=name)
        if not complete:
            ET.SubElement(case, "error", message="Incomplete or inconsistent Moon test run").text = output
        elif name in failures:
            ET.SubElement(case, "failure", message="Moon test failed").text = failures[name]
    return suite


def main() -> int:
    Path("eval/results.xml").unlink(missing_ok=True)
    names = json.loads(Path("eval/test_names.json").read_text())
    result = subprocess.run(
        ["moon", "test", "c99_priv_test.mbt", "--test-failure-json"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    print(result.stdout, end="")
    suite = junit(result.stdout, result.returncode, names)
    ET.ElementTree(suite).write("eval/results.xml", encoding="utf-8", xml_declaration=True)
    return 1 if suite.findall("testcase/error") or suite.findall("testcase/failure") else 0


if __name__ == "__main__":
    sys.exit(main())
