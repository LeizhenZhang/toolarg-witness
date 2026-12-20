# toolarg-witness

<picture>
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/LeizhenZhang/toolarg-witness/main/docs/assets/banner-mobile.svg">
  <img src="https://raw.githubusercontent.com/LeizhenZhang/toolarg-witness/main/docs/assets/banner.svg" alt="toolarg-witness: Keep argument meaning through each adapter.">
</picture>

[![Documentation Status](https://github.com/LeizhenZhang/toolarg-witness/actions/workflows/docs.yml/badge.svg)](https://leizhenzhang.github.io/toolarg-witness/) [![Tests](https://github.com/LeizhenZhang/toolarg-witness/actions/workflows/test.yml/badge.svg)](https://github.com/LeizhenZhang/toolarg-witness/actions/workflows/test.yml) [![PyPI version](https://img.shields.io/pypi/v/toolarg-witness?color=7c3aed)](https://pypi.org/project/toolarg-witness/) [![Python requirement](https://img.shields.io/badge/Python-%3E%3D3.10-3776AB?logo=python&logoColor=white)](https://github.com/LeizhenZhang/toolarg-witness/blob/main/pyproject.toml) [![License](https://img.shields.io/github/license/LeizhenZhang/toolarg-witness)](https://github.com/LeizhenZhang/toolarg-witness/blob/main/LICENSE)

[![Release History](https://img.shields.io/badge/%E2%9C%8D%EF%B8%8F_Release_History%21--None.svg?style=social&logo=github)](https://github.com/LeizhenZhang/toolarg-witness/releases) [![GitHub stars](https://img.shields.io/github/stars/LeizhenZhang/toolarg-witness?style=social)](https://github.com/LeizhenZhang/toolarg-witness/stargazers)

[Documentation](https://leizhenzhang.github.io/toolarg-witness/) · [Quick start](#quick-start) · [User guide](https://leizhenzhang.github.io/toolarg-witness/guide/) · [API reference](https://leizhenzhang.github.io/toolarg-witness/reference/) · [Examples](https://leizhenzhang.github.io/toolarg-witness/examples/) · [Release history](https://github.com/LeizhenZhang/toolarg-witness/releases)

Find argument meaning lost by pure tool-schema conversion adapters.

## What it does

- Inspect Python signatures without calling tool bodies.
- Compare omission, null, defaults and explicit input.
- Export pure offline regression witnesses.

## Install

```sh
python -m pip install toolarg-witness==0.1.0
```

Python >=3.10 is declared by the package metadata. See [validation](https://leizhenzhang.github.io/toolarg-witness/validation/) for the interpreters and integrations actually tested.

## Quick start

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

## How it works

<picture>
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/LeizhenZhang/toolarg-witness/main/docs/assets/workflow-mobile.svg">
  <img src="https://raw.githubusercontent.com/LeizhenZhang/toolarg-witness/main/docs/assets/workflow.svg" alt="toolarg-witness workflow">
</picture>

## Documentation

| Start here | What you will find |
|---|---|
| [Getting started](https://leizhenzhang.github.io/toolarg-witness/getting-started/) | Installation, first run and environment requirements |
| [User guide](https://leizhenzhang.github.io/toolarg-witness/guide/) | Project-specific behavior, options and supported inputs |
| [API and CLI reference](https://leizhenzhang.github.io/toolarg-witness/reference/) | Source-derived interfaces and command entry points |
| [Examples](https://leizhenzhang.github.io/toolarg-witness/examples/) | Runnable examples and configuration recipes |
| [Validation and limits](https://leizhenzhang.github.io/toolarg-witness/validation/) | Actual checks and compatibility boundaries |
| [Troubleshooting](https://leizhenzhang.github.io/toolarg-witness/troubleshooting/) | Common failure states and what to inspect |
| [Release history](https://github.com/LeizhenZhang/toolarg-witness/blob/main/CHANGELOG.md) | Published version history and unreleased changes |

## Release status

Current PyPI release: **0.1.0**. Install from PyPI with the command above.

Documentation follows the current `main` branch. Version-tagged source is available from [GitHub Releases](https://github.com/LeizhenZhang/toolarg-witness/releases).

## Contributing

See [CONTRIBUTING.md](https://github.com/LeizhenZhang/toolarg-witness/blob/main/CONTRIBUTING.md) for local checks, documentation builds and issue guidance.

## License

[MIT License](https://github.com/LeizhenZhang/toolarg-witness/blob/main/LICENSE). Copyright (c) 2026 Leizhen Zhang.
