# toolarg-witness

Find argument meaning lost by pure tool-schema conversion adapters. The reference function is inspected with `inspect.signature`; its body is never dispatched.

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

`audit_tool(function=..., adapter=..., cases=None, distinguish_provided=True, equivalent=None)` accepts one pure conversion callable or a list of `(stage_name, callable)` stages. Each stage accepts and returns a Python argument mapping. Wrap schema generation and restoration into a single pure adapter when its intermediate representation is different. Function signatures are bound without invoking the function.

By default, required primitive parameters receive synthetic values. Nullable integer parameters include omission, explicit null, zero and the declared default. Supply explicit JSON-compatible cases for other required annotations or a domain-specific valid-input set. Binding checks argument names and defaults and follows Python's runtime binding behavior; it does not perform annotation-based validation. Input cases must be declared semantically valid by the caller.

Reports distinguish default loss, null confusion, changed requiredness, type conversion, changed providedness and value differences. Final semantic differences are attributed to their first observed mismatching stage. Temporary representation changes that are restored are accepted. Collision witnesses show two inputs with distinct reference meanings that produce the same final binding.

Use `distinguish_provided=False` when the business contract treats an omitted argument and its explicit default as equivalent. A custom `equivalent(Binding, Binding)` callback can state further equivalences. `report.passed`, `report.to_dict()` and `report.to_json()` provide the outcome. `report.export(directory, function_ref="module:callable", adapter_ref="module:pure_adapter")` writes JSON evidence and an offline pytest regression. A local callable needs an explicit importable reference before exporting. When a custom equivalence callback is used, export also requires it to be importable or supplied as `equivalent_ref="module:equivalent"`; the generated test preserves that exact contract.

Only supplied trusted, pure converters run. No tool registry, model request, network client or function dispatcher is used. Inspect an exported report before sharing any real argument data.

## Local development

```sh
python -m pip install -e '.[dev]'
python -m pytest -q
python -m build
python -m twine check dist/*
```

The wheel example is `examples/arguments.py`. Licensed under the MIT License. See [LICENSE](LICENSE). PyPI publication is pending.

Source: https://github.com/LeizhenZhang/toolarg-witness
