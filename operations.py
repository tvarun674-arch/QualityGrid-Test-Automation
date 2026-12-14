"""API regression lab|Run suite|Replay HTTP status codes in order against a fixture. Compare retries with a stable baseline and inspect the JUnit report."""
from quality import check, junit

DEFAULTS = dict(status_sequence="503, 200", expected="200")


def execute(status_sequence, expected):
    codes = [int(n) for n in status_sequence.split(",")]
    if not all(100 <= n <= 599 for n in codes + [int(expected)]):
        raise ValueError("Use HTTP codes between 100 and 599")
    stream = iter(codes)
    cases = [("baseline", "/health", 200, {"ok": True}),
             ("replay", "/orders", int(expected), {})]

    def fixture(path):
        return (200, {"ok": True}) if path == "/health" else (next(stream), {})

    rows = check(cases, fixture, attempts=len(codes))
    return dict(checks=rows, junit=junit(rows))
