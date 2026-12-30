# Contributing

These stubs are only for SQLAlchemy 1.4.  Please open an issue or a pull request
in this repository, not in the repositories of SQLAlchemy.

* SQLAlchemy 1.4 at runtime decides what is correct.
* Every change has a test in `test/typing/cases`, see
  [`test/typing/README.rst`](../test/typing/README.rst).
* Correct code must not be rejected.  When a type can not be expressed, the stubs
  accept more.
* [`DECISIONS.md`](DECISIONS.md) explains choices that may look like mistakes.  Please
  read it before you propose a change.

## Typing features

The stubs follow the
[typing specification](https://typing.python.org/en/latest/spec/).  A feature is
used only when Python 3.8 with mypy 1.9, pyright and Pyrefly understand it.  Names
that are newer than Python 3.8 are imported from `typing_extensions`.

| | PEPs |
|---|---|
| Used | 484, 526 (annotations), 544 (`Protocol`), 561 (stub packages), 586 (`Literal`), 589 (`TypedDict`), 612 (`ParamSpec`), 696 (default of a `TypeVar`) |
| Allowed | 570 (`/`), 585 (`list[int]`), 591 (`Final`), 604 (`X \| None`), 613 (`TypeAlias`), 655 (`Required`), 673 (`Self`), 692 (`Unpack` for `**kwargs`), 702 (`@deprecated`) |
| Not used | 695 (`class C[T]`), 705, 728, 742, 747 and 800: not understood by the oldest version.  675 (`LiteralString`): rejects correct code like `text(variable)` |
