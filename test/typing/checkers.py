"""Run the type checkers and collect the lines on which they report errors."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import sysconfig
from typing import Dict
from typing import List
from typing import NamedTuple
from typing import Set
from typing import Tuple

CASES = Path(__file__).resolve().parent / "cases"
STUBS = CASES.parents[2] / "sqlalchemy-stubs"

CHECKERS = ("mypy", "mypy-plugin", "pyright", "pyrefly")

# (file name, line number) -> messages
Errors = Dict[Tuple[str, int], List[str]]

_expected_re = re.compile(r"#\s*E(?:\[([\w,\s-]+)\])?(?::\s*(.+?))?\s*$")
# also finds a marker with a mistake, such as "# E [mypy]"
_marker_re = re.compile(r"#\s*[Ee]\b")
_mypy_re = re.compile(r"^(.+?\.pyi?):(\d+): error: (.*)$")


class Expected(NamedTuple):
    line: int
    checkers: Tuple[str, ...]
    text: str


def expected_errors(source: str) -> List[Expected]:
    result = []
    for num, line in enumerate(source.splitlines(), 1):
        match = _expected_re.search(line)
        if match is None:
            if _marker_re.search(line):
                raise ValueError(f"line {num}: wrong marker in {line!r}")
            continue
        names, text = match.groups()
        checkers = (
            tuple(name.strip() for name in names.split(","))
            if names
            else CHECKERS
        )
        unknown = set(checkers).difference(CHECKERS)
        if unknown:
            raise ValueError(f"line {num}: unknown checkers {unknown}")
        result.append(Expected(num, checkers, text or ""))
    return result


def compare(
    checker: str, expected: List[Expected], errors: Dict[int, List[str]]
) -> List[str]:
    """Return a description of every difference, empty if there is none."""

    problems = []
    wanted = {e.line: e for e in expected if checker in e.checkers}
    for line, item in sorted(wanted.items()):
        messages = errors.get(line, [])
        if not messages:
            problems.append(f"line {line}: expected an error, got none")
        elif not any(item.text in message for message in messages):
            problems.append(
                f"line {line}: expected {item.text!r}, got {messages}"
            )
    for line, messages in sorted(errors.items()):
        if line not in wanted:
            problems.append(f"line {line}: unexpected {messages}")
    return problems


def check_installed_stubs() -> None:
    """The type checkers use the installed stubs, not the ones of this
    repository.  Fail if they are different."""

    installed = Path(sysconfig.get_paths()["purelib"]) / STUBS.name
    if not installed.is_dir():
        raise RuntimeError("the stubs are not installed, use tox")
    names = {
        file.relative_to(folder)
        for folder in (STUBS, installed)
        for file in folder.rglob("*.pyi")
    }
    different = [
        name.as_posix()
        for name in sorted(names)
        if not (STUBS / name).is_file()
        or not (installed / name).is_file()
        or (STUBS / name).read_bytes() != (installed / name).read_bytes()
    ]
    if different:
        raise RuntimeError(
            f"the installed stubs are not the ones of this repository, use "
            f"tox or install them again: {different}"
        )


def _run(args: List[str], ok: Tuple[int, ...]) -> str:
    result = subprocess.run(
        [sys.executable, "-m", *args],
        cwd=CASES,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
    )
    if result.returncode not in ok:
        raise RuntimeError(
            f"{args[0]} failed with exit code {result.returncode}\n"
            f"{result.stdout}\n{result.stderr}"
        )
    return result.stdout


def _add(errors: Errors, filename: str, line: int, message: str) -> None:
    # errors outside of the cases, such as in the stubs, are kept as well and
    # make test_no_errors_elsewhere fail
    path = (CASES / filename).resolve()
    name = path.name if path.parent == CASES.resolve() else str(path)
    errors.setdefault((name, line), []).append(message)


def _files() -> List[str]:
    return sorted(path.name for path in CASES.glob("*.py"))


def run_mypy(tmp: Path, plugin: bool) -> Errors:
    config = tmp / "mypy.ini"
    lines = ["[mypy]"]
    if plugin:
        lines.append("plugins = sqlalchemy.ext.mypy.plugin")
    config.write_text("\n".join(lines) + "\n")
    output = _run(
        [
            "mypy",
            "--strict",
            # mypy does not check code that it thinks is never reached
            "--warn-unreachable",
            "--no-pretty",
            "--no-color-output",
            "--no-error-summary",
            "--show-traceback",
            f"--cache-dir={tmp / 'cache'}",
            f"--config-file={config}",
            *_files(),
        ],
        ok=(0, 1),
    )
    errors: Errors = {}
    for line in output.splitlines():
        match = _mypy_re.match(line)
        if match:
            _add(errors, match.group(1), int(match.group(2)), match.group(3))
    return errors


def run_pyright(tmp: Path) -> Errors:
    config = tmp / "pyrightconfig.json"
    config.write_text(
        json.dumps(
            {
                # pyright ignores absolute paths here
                "include": [
                    os.path.relpath(CASES / name, tmp.resolve())
                    for name in _files()
                ],
                "typeCheckingMode": "standard",
                # hybrid_property and others need to define a name twice
                "reportRedeclaration": False,
            }
        )
    )
    output = _run(
        [
            "pyright",
            "--outputjson",
            f"--pythonpath={sys.executable}",
            f"--project={config}",
        ],
        ok=(0, 1),
    )
    report = json.loads(output)
    if report["summary"]["filesAnalyzed"] != len(_files()):
        raise RuntimeError(f"pyright did not check all files\n{output}")
    errors: Errors = {}
    for item in report["generalDiagnostics"]:
        if item["severity"] == "error":
            line = item["range"]["start"]["line"] + 1
            _add(errors, item["file"], line, item["message"])
    return errors


def run_pyrefly(tmp: Path) -> Errors:
    config = tmp / "pyrefly.toml"
    config.write_text("")
    output = _run(
        [
            "pyrefly",
            "check",
            f"--config={config}",
            f"--python-interpreter-path={sys.executable}",
            f"--search-path={CASES}",
            "--output-format=json",
            *_files(),
        ],
        ok=(0, 1),
    )
    errors: Errors = {}
    for item in json.loads(output)["errors"]:
        if item["severity"] == "error":
            _add(errors, item["path"], item["line"], item["description"])
    return errors


def run(checker: str, tmp: Path) -> Errors:
    if checker == "mypy":
        return run_mypy(tmp, plugin=False)
    elif checker == "mypy-plugin":
        return run_mypy(tmp, plugin=True)
    elif checker == "pyright":
        return run_pyright(tmp)
    elif checker == "pyrefly":
        return run_pyrefly(tmp)
    raise ValueError(checker)


def stub_problems(tmp: Path) -> Set[str]:
    """Names, imports and type arguments inside of the stubs that are wrong.

    A type checker does not report errors that are inside of an installed
    package, it uses Any instead.  Such a mistake is invisible in the cases.
    """

    # the folder needs the name of the package, for absolute imports
    package = tmp.resolve() / "typings" / "sqlalchemy"
    shutil.copytree(STUBS, package)
    config = tmp / "pyrightconfig.json"
    config.write_text(
        json.dumps(
            {
                "include": ["typings/sqlalchemy"],
                "stubPath": "typings",
                "typeCheckingMode": "off",
                "reportUndefinedVariable": "error",
                "reportMissingImports": "error",
                "reportAttributeAccessIssue": "error",
                "reportInvalidTypeArguments": "error",
            }
        )
    )
    output = _run(
        [
            "pyright",
            "--outputjson",
            f"--pythonpath={sys.executable}",
            f"--project={config}",
        ],
        ok=(0, 1),
    )
    report = json.loads(output)
    if report["summary"]["filesAnalyzed"] != len(list(STUBS.rglob("*.pyi"))):
        raise RuntimeError(f"pyright did not check all stubs\n{output}")
    return {
        f"{Path(item['file']).relative_to(package).as_posix()}: "
        f"{item['message'].splitlines()[0]}"
        for item in report["generalDiagnostics"]
        if item["severity"] == "error"
    }
