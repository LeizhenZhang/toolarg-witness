# Examples

## `arguments.py`

[Source](https://github.com/LeizhenZhang/toolarg-witness/blob/main/examples/arguments.py)

```sh
python examples/arguments.py
```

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
