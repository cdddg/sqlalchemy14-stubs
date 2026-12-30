from pathlib import Path
import shutil
from typing import Callable
from typing import Dict

import pytest

import checkers
from checkers import CASES
from checkers import CHECKERS
from checkers import compare
from checkers import Errors
from checkers import Expected
from checkers import expected_errors
from checkers import STUBS

FILES = sorted(path.name for path in CASES.glob("*.py"))


@pytest.fixture(scope="session")
def errors_of(
    tmp_path_factory: pytest.TempPathFactory,
) -> Callable[[str], Errors]:
    """Run each checker only once, for all the files together."""

    checkers.check_installed_stubs()
    cache: Dict[str, Errors] = {}

    def go(checker: str) -> Errors:
        if checker not in cache:
            tmp = tmp_path_factory.mktemp(checker)
            cache[checker] = checkers.run(checker, tmp)
        return cache[checker]

    return go


@pytest.mark.parametrize("checker", CHECKERS)
@pytest.mark.parametrize("name", FILES)
def test_case(
    checker: str, name: str, errors_of: Callable[[str], Errors]
) -> None:
    errors = {
        line: messages
        for (file, line), messages in errors_of(checker).items()
        if file == name
    }
    expected = expected_errors((CASES / name).read_text())
    problems = compare(checker, expected, errors)
    assert not problems, "\n".join([f"{checker}: {name}", *problems])


@pytest.mark.parametrize("checker", CHECKERS)
def test_no_errors_elsewhere(
    checker: str, errors_of: Callable[[str], Errors]
) -> None:
    other = {
        key: messages
        for key, messages in errors_of(checker).items()
        if key[0] not in FILES
    }
    assert not other


@pytest.mark.parametrize("name", FILES)
def test_no_type_ignore(name: str) -> None:
    assert "type: ignore" not in (CASES / name).read_text()


def test_expected_errors() -> None:
    source = "\n".join(
        [
            "a = 1",
            "a = ''  # E",
            "b  # E[mypy, pyright]",
            "c  # E: some text",
            "d  # E[pyrefly]: other text",
            "e  # Example",
        ]
    )
    assert expected_errors(source) == [
        Expected(2, CHECKERS, ""),
        Expected(3, ("mypy", "pyright"), ""),
        Expected(4, CHECKERS, "some text"),
        Expected(5, ("pyrefly",), "other text"),
    ]
    for wrong in ("# E[mypi]", "# E [mypy]", "# E(mypy)", "# e", "# E text"):
        with pytest.raises(ValueError):
            expected_errors(f"a  {wrong}")


def test_installed_stubs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    paths = {"purelib": str(tmp_path)}
    monkeypatch.setattr(checkers.sysconfig, "get_paths", lambda: paths)
    with pytest.raises(RuntimeError, match="not installed"):
        checkers.check_installed_stubs()
    installed = tmp_path / STUBS.name
    shutil.copytree(STUBS, installed)
    checkers.check_installed_stubs()
    (installed / "new.pyi").write_text("")
    with pytest.raises(RuntimeError, match="new.pyi"):
        checkers.check_installed_stubs()
    (installed / "new.pyi").unlink()
    (installed / "types.pyi").write_text("changed")
    with pytest.raises(RuntimeError, match="types.pyi"):
        checkers.check_installed_stubs()
    (installed / "types.pyi").unlink()
    with pytest.raises(RuntimeError, match="types.pyi"):
        checkers.check_installed_stubs()


def test_unreachable_code_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # mypy does not check the last line, so the test must not pass
    source = "a: int = 1\nassert a is None\nb: str = 1\n"
    (tmp_path / "test_a.py").write_text(source)
    monkeypatch.setattr(checkers, "CASES", tmp_path)
    errors = checkers.run_mypy(tmp_path, plugin=False)
    assert list(errors) == [("test_a.py", 3)]


def test_compare() -> None:
    expected = [Expected(2, ("mypy",), "text")]
    assert compare("mypy", expected, {2: ["some text"]}) == []
    assert compare("mypy", expected, {}) != []
    assert compare("mypy", expected, {2: ["other"]}) != []
    assert compare("mypy", expected, {2: ["text"], 3: ["more"]}) != []
    # the expectation is not for pyright, so any error is unexpected
    assert compare("pyright", expected, {}) == []
    assert compare("pyright", expected, {2: ["text"]}) != []


def test_run_failure_is_not_ignored(tmp_path: Path) -> None:
    with pytest.raises(RuntimeError):
        checkers._run(["mypy", "--no-such-option"], ok=(0, 1))
