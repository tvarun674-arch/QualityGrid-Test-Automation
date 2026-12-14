# QualityGrid-Test-Automation


Run a matrix of JSON response checks concurrently, classify intermittent failures and export JUnit XML.

## API regression lab

Replay HTTP status codes in order against a fixture. Compare retries with a stable baseline and inspect the JUnit report.

Start with Python 3.11 or later. No third-party packages are required.

```sh
python server.py
```

Open [the dashboard](http://127.0.0.1:8080) and select **Run suite**. Set PORT to run multiple projects on separate ports. Each submission calls the same API as this example.

```sh
curl -X POST http://127.0.0.1:8080/api/run -H 'Content-Type: application/json' -d '{"status_sequence": "503, 200", "expected": "200"}'
```

All fields are required strings. Invalid bodies return 400, oversized requests 413, unsupported media types 415 and operation validation errors 422. GET /health checks liveness. GET /metrics reports process-local operation counts and last latency, including queue time. Rejected counts cover operation failures after parsing.

## Container and verification

```sh
docker build -t qualitygrid .
docker run --rm -p 127.0.0.1:8080:8080 -v qualitygrid-data:/data qualitygrid
python -m unittest -v
python -m doctest -v examples.txt
```

The container runs as UID 10001. CI runs both suites, builds the image and checks its HTTP endpoint. Integration tests use a temporary working directory.

## Operating limits

This single-process console serializes operations. Keep the unauthenticated interface on localhost and use synthetic data. Add identity, access controls and a production HTTP server before exposing it to other users. Runtime changes reset on restart.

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
