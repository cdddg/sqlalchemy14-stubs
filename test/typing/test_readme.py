"""The example and the table of the README are correct."""

from pathlib import Path
import re
import subprocess
import sys
import textwrap
from typing import List
from typing import Tuple

import pytest

import checkers

README = Path(__file__).resolve().parents[2] / "README.rst"

IMPORTS = """\
from typing import Any, List, Optional
from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import RelationshipProperty, Session
from sqlalchemy.orm import declarative_base, relationship
from typing_extensions import assert_type
"""


def quoted(pattern: str) -> str:
    """The only code between backticks that matches the pattern."""

    [code] = re.findall(f"``({pattern})``", README.read_text())
    return str(code)


def block(start: str) -> str:
    """The code block that starts with the text."""

    pattern = rf"::\n\n((?= {{4}}{re.escape(start)})(?: {{4}}.*\n|\n)+)"
    [code] = re.findall(pattern, README.read_text())
    return textwrap.dedent(code).strip()


def models(base: str = "") -> str:
    """The example, with the parts that the README only describes."""

    lines = [
        IMPORTS,
        base or quoted("Base: .+?"),
        block("class User(Base):"),
        "class Post(Base):",
        "    __tablename__ = 'post'",
        "    id = Column(Integer, primary_key=True)",
        f"    user_id = {quoted('Column.Integer, .+?')}",
    ]
    return "\n".join(lines) + "\n"


def table() -> List[Tuple[str, str]]:
    """The expressions and their types, the last column of the table."""

    row = r"^``(.+?)`` +``.+?`` +``(.+?)``$"
    return re.findall(row, README.read_text(), re.MULTILINE)


def errors_of(
    checker: str, source: str, tmp: Path, config: bool = True
) -> List[str]:
    (tmp / "readme.py").write_text(source)
    if checker == "mypy" and config:
        # the configuration of the README, instead of the one of the cases
        (tmp / "mypy.ini").write_text(block("[mypy]"))
        args = ["mypy", "--no-error-summary", f"--cache-dir={tmp / 'cache'}"]
        args += [f"--config-file={tmp / 'mypy.ini'}", "readme.py"]
        output = checkers._run(args, ok=(0, 1))
        return [line for line in output.splitlines() if ": error: " in line]
    errors = checkers.run(checker, tmp)
    assert {name for name, _ in errors} <= {"readme.py"}
    return [text for messages in errors.values() for text in messages]


def source_with_types() -> str:
    lines = [
        models(),
        "def check(user: User, post: Post, session: Session) -> None:",
        *[f'    assert_type({code}, "{type_}")' for code, type_ in table()],
        '    assert_type(user.posts, "List[Post]")',
        '    assert_type(post.user_id, "Optional[int]")',
    ]
    return "\n".join(lines) + "\n"


def test_example_is_found() -> None:
    assert "class User(Base):" in models()
    assert len(table()) == 3


@pytest.mark.parametrize("checker", ["mypy", "pyright", "pyrefly"])
def test_types(
    checker: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkers.check_installed_stubs()
    monkeypatch.setattr(checkers, "CASES", tmp_path)
    assert errors_of(checker, source_with_types(), tmp_path) == []


def test_mypy_needs_the_annotation_and_the_option(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(checkers, "CASES", tmp_path)
    # the cases also use --strict, but not the option
    errors = errors_of("mypy", models(), tmp_path, config=False)
    assert len(errors) == 2
    assert all('cannot subclass "Base"' in text for text in errors)
    source = models("Base = declarative_base()")
    assert errors_of("mypy", source, tmp_path) != []


@pytest.mark.parametrize("checker", ["mypy", "pyright", "pyrefly"])
def test_annotations_for_the_plugin_are_errors(
    checker: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(checkers, "CASES", tmp_path)
    annotation = quoted("id: int")
    source = models().replace("    id =", f"    {annotation} =")
    assert len(errors_of(checker, source, tmp_path)) == 2


def test_example_runs() -> None:
    code = """
from sqlalchemy import create_engine
engine = create_engine("sqlite://")
Base.metadata.create_all(engine)
with Session(engine) as session:
    session.add(User(name="a", posts=[Post(), Post()]))
    session.commit()
    user = session.query(User).first()
    assert (user.id, user.name, len(user.posts)) == (1, "a", 2)
    assert user.posts[0].user_id == 1
"""
    subprocess.run([sys.executable, "-c", models() + code], check=True)


def as_declarative_models(base: str) -> str:
    lines = [
        IMPORTS.replace("import Any,", "import Any, TYPE_CHECKING,"),
        "from sqlalchemy import MetaData, Table, create_engine",
        "from sqlalchemy.orm import as_declarative",
        base,
        "class User(Base):",
        "    __tablename__ = 'user'",
        "    id = Column(Integer, primary_key=True)",
        "    name = Column(String)",
        "user = User(name='a')",
        "table_name: str = User.__table__.name",
        "Base.metadata.create_all(create_engine('sqlite://'))",
        "assert (user.name, table_name) == ('a', 'user')",
    ]
    return "\n".join(lines) + "\n"


@pytest.mark.parametrize("checker", ["mypy", "pyright", "pyrefly"])
def test_as_declarative(
    checker: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(checkers, "CASES", tmp_path)
    source = as_declarative_models(block("@as_declarative()"))
    assert errors_of(checker, source, tmp_path) == []
    typo = source + "user.nmae\n"
    [error] = errors_of(checker, typo, tmp_path)
    assert "nmae" in error
    # the reason for the example
    source = as_declarative_models("@as_declarative()\nclass Base: ...")
    assert any("name" in text for text in errors_of(checker, source, tmp_path))


def test_as_declarative_runs() -> None:
    code = as_declarative_models(block("@as_declarative()"))
    subprocess.run([sys.executable, "-c", code], check=True)
