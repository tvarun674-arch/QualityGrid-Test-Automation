# QualityGrid-Test-Automation


Run a matrix of JSON response checks concurrently, classify intermittent failures and export JUnit XML.

## Run the examples and tests

Python 3.11+ with the standard library. From the repository root run

```sh
python -m doctest -v examples.txt
```

## Example session

```pycon
>>> from quality import *
>>> cases = [("health", "/health", 200, {"ok": True})]
>>> check(cases, lambda _: (200, {"ok": True}))
[('health', 'passed', '')]
>>> responses = iter([(503, {}), (200, {"ok": True})])
>>> check(cases, lambda _: next(responses))
[('health', 'flaky', '')]
>>> rows = check(cases, lambda _: (200, {}))
>>> rows
[('health', 'failed', 'Mismatch at ok')]
>>> ET.fromstring(junit(rows)).get("failures")
'1'
```

## Design and limits

Supply a trusted adapter that returns (status, JSON body). The examples use fixtures so CI runs offline. Only retry read-only checks.

This standalone engineering demo runs without a Salesforce org.
