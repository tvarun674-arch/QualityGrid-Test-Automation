"""Run a matrix of JSON response checks concurrently, classify intermittent failures and export JUnit XML."""

from concurrent.futures import ThreadPoolExecutor
from xml.etree import ElementTree as ET


def check(cases, request, workers=4, attempts=2):
    if attempts < 1:
        raise ValueError("Expected at least one attempt")

    def execute(case):
        name, path, status, fields = case
        for index in range(attempts):
            try:
                code, body = request(path)
                if code != status:
                    raise AssertionError(f"HTTP {code}, expected {status}")
                for key, value in fields.items():
                    if key not in body or body[key] != value:
                        raise AssertionError(f"Mismatch at {key}")
                return name, "flaky" if index else "passed", ""
            except (AssertionError, OSError, ValueError) as exc:
                detail = str(exc)
        return name, "failed", detail

    with ThreadPoolExecutor(workers) as pool:
        return list(pool.map(execute, cases))


def junit(rows):
    failures = sum(state == "failed" for _, state, _ in rows)
    suite = ET.Element("testsuite", name="QualityGrid", tests=str(len(rows)),
                       failures=str(failures))
    for name, state, detail in rows:
        case = ET.SubElement(suite, "testcase", name=name)
        if state == "failed":
            ET.SubElement(case, "failure").text = detail
        elif state == "flaky":
            ET.SubElement(case, "system-out").text = "Passed on retry"
    return ET.tostring(suite, encoding="unicode")
