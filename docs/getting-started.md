# Getting started

## Install

```sh
python -m pip install toolarg-witness==0.1.0
```

Python >=3.10 is declared by the package metadata. See [validation](validation.md) for the interpreters and integrations actually tested.

## Run the first example

```python
from toolarg_witness import audit_tool


def search(query: str, limit: int | None = 10):
    raise AssertionError("This body is never dispatched")


report = audit_tool(function=search, adapter=lambda data: {k: v for k, v in data.items() if v})
assert not report.passed
assert report.collisions
assert audit_tool(function=search, adapter=dict).passed
print(report.to_json())
```

An executable version is available in `examples/arguments.py`.

## Continue

Read the [user guide](guide.md) for the full behavior contract and the [troubleshooting guide](troubleshooting.md) for incomplete or failed outcomes.
