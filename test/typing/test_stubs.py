from pathlib import Path

import checkers

KNOWN = Path(__file__).parent / "known_stub_problems.txt"


def test_names_and_imports(tmp_path: Path) -> None:
    known = {
        line
        for line in KNOWN.read_text().splitlines()
        if line and not line.startswith("#")
    }
    found = checkers.stub_problems(tmp_path)
    new = sorted(found - known)
    assert not new, "\n".join(["new problems in the stubs:", *new])
    fixed = sorted(known - found)
    assert not fixed, "\n".join([f"remove from {KNOWN.name}:", *fixed])
