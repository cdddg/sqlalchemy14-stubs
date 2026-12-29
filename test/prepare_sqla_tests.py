"""Change the tests of SQLAlchemy 1.4 where these stubs differ on purpose.

tox runs this in the checkout of SQLAlchemy.
"""

from importlib.metadata import version
from pathlib import Path

FILES = Path("test/ext/mypy/files")

# the name in the messages of mypy
NEVER = (
    "NoReturn"
    if tuple(map(int, version("mypy").split(".")[:2])) < (1, 11)
    else "Never"
)

CHANGES = [
    # Column has a second type parameter, mypy shows it in a message
    ("issue_9102.py", '"Column[Integer]"', f'"Column[Integer, {NEVER}]"'),
    ("typing_err2.py", '"Column[String]"', '"Column[String, Any]"'),
    # the comment hides that relationship() needed an annotation, mypy reports
    # that it is not used any more
    ("dataclasses_workaround.py", "  # type: ignore", ""),
]

for name, old, new in CHANGES:
    path = FILES / name
    text = path.read_text()
    if text.count(old) != 1:
        raise SystemExit(f"{path}: expected {old} exactly once")
    path.write_text(text.replace(old, new))
