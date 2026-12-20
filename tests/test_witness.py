import importlib.util
import json

import pytest

from toolarg_witness import audit_tool


def search(query: str, limit: int | None = 10):
    raise AssertionError("The real tool body must never execute")


def test_identity_and_declared_equivalence():
    result = audit_tool(function=search, adapter=lambda value: dict(value))
    assert result.passed and len(result.cases) == 4
    result = audit_tool(
        function=search, adapter=lambda value: {"limit": 10, **value}, distinguish_provided=False
    )
    assert result.passed
    assert json.loads(result.to_json())["passed"]


def test_falsy_values_collapse_and_first_stage():
    result = audit_tool(
        function=search,
        adapter=[("copy", dict), ("drop_falsy", lambda d: {k: v for k, v in d.items() if v})],
    )
    assert not result.passed
    assert result.collisions
    assert result.findings[0]["stage"] == "drop_falsy"
    assert {None, 0} <= {case.get("limit") for case in result.cases}


def test_required_default_and_type_changes():
    def require_limit(data):
        if "limit" not in data:
            raise ValueError("limit became required")
        return data

    assert any(
        f["category"] == "requiredness_changed"
        for f in audit_tool(function=search, adapter=require_limit).findings
    )
    result = audit_tool(function=search, adapter=lambda d: {**d, "limit": str(d.get("limit", 10))})
    assert any(f["category"] == "type_conversion" for f in result.findings)


def test_temporary_representation_changes_that_roundtrip_are_allowed():
    result = audit_tool(
        function=search,
        adapter=[
            (
                "serialize",
                lambda d: (
                    {**d, "limit": str(d["limit"])}
                    if "limit" in d and d["limit"] is not None
                    else d
                ),
            ),
            (
                "restore",
                lambda d: {**d, "limit": int(d["limit"])} if isinstance(d.get("limit"), str) else d,
            ),
        ],
    )
    assert result.passed


def test_export_is_replayable_without_tool_body(tmp_path):
    result = audit_tool(function=search, adapter=dict)
    result.export(tmp_path, function_ref="test_witness:search", adapter_ref="builtins:dict")
    assert (tmp_path / "test_regression.py").is_file()
    spec = importlib.util.spec_from_file_location(
        "_exported_toolarg_test", tmp_path / "test_regression.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.test_argument_contract()


def test_invalid_binding_and_unsupported_required_input():
    with pytest.raises(ValueError):
        audit_tool(function=search, adapter=dict, cases=[{}])


def test_automatic_nonnullable_cases_do_not_invent_null_inputs():
    def nonnullable(query: str, limit: int = 10):
        raise AssertionError("Never dispatched")

    def strict_adapter(data):
        if data.get("limit", 10) is None:
            raise TypeError("null is not a declared input")
        return dict(data)

    assert audit_tool(function=nonnullable, adapter=strict_adapter).passed


def test_export_never_silently_replaces_custom_semantics(tmp_path):
    report = audit_tool(function=search, adapter=dict, equivalent=lambda a, b: a.values == b.values)
    with pytest.raises(ValueError, match="equivalence"):
        report.export(tmp_path, function_ref="test_witness:search", adapter_ref="builtins:dict")
    assert not (tmp_path / "reproduction.json").exists()
