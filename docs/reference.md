# API and CLI reference

The import package is `toolarg_witness`. The following interfaces are taken from the current source declarations. See the [user guide](guide.md) for input contracts, outcome semantics and operational limits.

## Package exports

```python
from toolarg_witness import AuditReport, Binding, audit_tool
```

## `AuditReport`

| Field | Annotation |
|---|---|
| `cases` | `list[dict]` |
| `findings` | `list[dict]` |
| `collisions` | `list[dict]` |
| `distinguish_provided` | `bool` |
| `function_reference` | `str \| None` |
| `adapter_references` | `list[tuple[str, str \| None]]` |
| `custom_equivalence` | `bool` |
| `equivalence_reference` | `str \| None` |

Public methods and properties: `passed`, `to_dict`, `to_json`, `export`.

[Implementation source](https://github.com/LeizhenZhang/toolarg-witness/blob/main/src/toolarg_witness/audit.py)

## `Binding`

| Field | Annotation |
|---|---|
| `accepted` | `bool` |
| `values` | `dict` |
| `provided` | `list[str]` |
| `reason` | `str \| None` |

Public methods and properties: `key`.

[Implementation source](https://github.com/LeizhenZhang/toolarg-witness/blob/main/src/toolarg_witness/audit.py)

## `audit_tool`

```python
audit_tool(*, function, adapter, cases=None, distinguish_provided=True, equivalent=None) -> AuditReport
```

Inspect the function signature; invoke only the supplied pure adapters.

[Implementation source](https://github.com/LeizhenZhang/toolarg-witness/blob/main/src/toolarg_witness/audit.py)

## Implementation modules

- [`toolarg_witness.__init__`](https://github.com/LeizhenZhang/toolarg-witness/blob/main/src/toolarg_witness/__init__.py)
- [`toolarg_witness.audit`](https://github.com/LeizhenZhang/toolarg-witness/blob/main/src/toolarg_witness/audit.py)
