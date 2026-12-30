# Decisions

Why the stubs are like this.  Please read this before you propose a change to one of
these points.  A decision can change when there is something new, like a correct
program that is rejected, or a new version of a type checker.  A reason that is only
about one line is a comment in the stubs instead.

## 1. Accept correct code, also when a mistake is missed

A stub that rejects a correct program is worse than one that misses a mistake.  When
the exact type would reject correct code, the type is `Any`.

| | Why it is `Any` |
|---|---|
| `Join.left`, `Join.right`, the items of `Select.froms`, `RelationshipProperty.secondary` | The type would be `FromClause`, but it is a `Table` most of the time, and `join.left.name` is correct |
| `Query.with_entities()`, `Query.add_columns()` | `Query[Any]` does not have the methods of a subclass of `Query` |
| `association_proxy()` | `names: List[str] = association_proxy("tags", "name")` is correct |
| `StatementError.orig` | It is an exception of the driver |

`Union[X, Any]` is for a value that can be `None` when the stubs can not know it.  A
check for `None` is possible, but not needed.

## 2. `user.id` is the Python value, without the mypy plugin

`Column` has `__get__()` in the stubs, but not when the program runs.  The original
stubs decided against this: there, the value comes from the mypy plugin or from an
annotation with `Mapped`.

* Why: SQLAlchemy 1.4 models are written as `id = Column(Integer)`, and pyright and
  Pyrefly can not run a mypy plugin.
* Cost: a `Column` in a class that is not a model, like a `NamedTuple`, is also read
  as its value.  mypy 1.9 or newer is needed.
* More: [#16]

## 3. `id: Mapped[int] = Column(Integer)` is an error without the plugin

`Column` is not a subclass of `Mapped`.

* Why: `Mapped` has a base class that is `Any`, so pyright and Pyrefly would not
  check a `Column` at all.  Without that base class mypy still reports the
  assignment, and `User.name == "a"` becomes a `bool`.
* Instead: write `id = Column(Integer)`.
* More: `sqlalchemy/sqlalchemy2-stubs#235`

## 4. The value of `relationship()` is `Any` without an annotation

* Why: the class is only known as a string, and whether it is one object or a list
  depends on the foreign keys.  An error would reject every relationship of an
  existing program.
* Instead: `posts: "RelationshipProperty[List[Post]]" = relationship("Post")`.
* More: [#17], [#19]

## 5. Writing to an attribute is not checked

`user.id = "a"` is not reported.

* Why: a SQL expression is also correct there, like `user.count = User.count + 1`.
  A check would also reject a `list[float]` for `ARRAY(Numeric)`.
* More: [#16], [#19]

## 6. `Session.execute()` returns a `CursorResult` for INSERT, UPDATE and DELETE

It returns a `Result` for everything else.

* Why: `rowcount` is only in `CursorResult`.
* Cost: a subclass that overrides `execute()` with `-> Result` is an error.  It can
  use `-> Any`.
* More: [#21]

## 7. Old versions are supported

Python 3.8 and mypy 1.9 are the oldest versions, and the newest type checkers are
tested as well.  The plugin of SQLAlchemy only works with mypy older than 1.14.
SQLAlchemy 2.0 has its own types and is not supported.

* Why: as many programs with SQLAlchemy 1.4 as possible can use the stubs.  mypy 1.4
  to 1.8 report an error for `Column[Integer]`.
* Cost: new typing features have to wait, see [CONTRIBUTING.md](CONTRIBUTING.md).
* More: [#15], [#16]

## 8. Problems of the mypy plugin are not fixed here

The plugin is a part of SQLAlchemy, not of the stubs.  Its tests run in CI, so that
the stubs keep working with it.

## 9. Many arguments of functions are `Any`

`select(User).order_by(1.5)` is not reported.  There is no plan to change all of them.

* Why: most of these arguments accept many kinds of values.  `order_by()` accepts
  `"name"`, `User.name`, `User.name.desc()`, `text("name")` and more, and a list of
  them that is not complete rejects correct code.
* Instead: open an issue with a mistake that you made and that was not reported.  The
  type of that function can be fixed alone.

## 10. `@as_declarative` needs an `__init__()` in `Base`

Without it, `User(name="a")` is an error.  [`README.rst`](../README.rst) has an example.

* Why: `@as_declarative` adds `__init__()` when the program runs.  mypy and Pyrefly
  ignore the type that a decorator of a class returns, so the stubs can not add it.

[#15]: https://github.com/cdddg/sqlalchemy14-stubs/pull/15
[#16]: https://github.com/cdddg/sqlalchemy14-stubs/pull/16
[#17]: https://github.com/cdddg/sqlalchemy14-stubs/pull/17
[#19]: https://github.com/cdddg/sqlalchemy14-stubs/pull/19
[#21]: https://github.com/cdddg/sqlalchemy14-stubs/pull/21
