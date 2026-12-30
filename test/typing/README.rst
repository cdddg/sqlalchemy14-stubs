Typing tests
============

``test/files`` is checked by the test suite of SQLAlchemy itself, which only
runs mypy together with the SQLAlchemy mypy plugin.  The tests in this
directory check the stubs with every supported type checker, and also run the
same code against SQLAlchemy 1.4, so that the types are known to match what
really happens.

Each file in ``cases`` is used in two ways:

1. It is a normal pytest module.  Its ``test_*`` functions run against the
   installed SQLAlchemy.
2. It is checked by mypy (with and without the SQLAlchemy plugin), pyright and
   Pyrefly, see ``test_checkers.py``.

Writing a case
--------------

* Use ``assert_type()`` from ``typing_extensions`` for the expected type.
* A line that must be rejected ends with ``# E``.  The test fails when a
  checker does not report an error on that line, or reports an error on any
  other line.
* ``# E[mypy,pyright]`` limits the expectation to the named checkers.  The
  names are ``mypy``, ``mypy-plugin``, ``pyright`` and ``pyrefly``.  Say why
  the checkers differ in a comment above the line.
* ``# E: some text`` also requires the message to contain the text.
* Code that must be rejected and can not run goes below
  ``if TYPE_CHECKING:``.
* Do not use ``# type: ignore``, it hides errors from all checkers.
* ``Statement is unreachable`` means that mypy does not check the code below,
  often because of an ``assert x is None``.  Use ``assert not x``.

Running
-------

::

    tox -e typing-pinned
    tox -e typing-pinned -- -k dispose

Use tox, because the type checkers use the installed stubs.  ``pytest`` alone
fails when they are not the ones of this repository.

There are three environments, CI runs all of them, also once a week:

* ``typing-oldest`` uses the oldest supported versions of Python and mypy.
* ``typing-pinned`` uses exact versions of every type checker.
* ``typing-latest`` uses the newest versions.  A failure can be caused by a new
  release instead of the change.

Checks of the stubs
-------------------

``test_stubs.py`` looks for names, imports and type arguments inside of the
stubs that are wrong.  A type checker silently uses ``Any`` for them.  The ones that were
there before this test are in ``known_stub_problems.txt``; remove a line when
the problem is fixed, do not add new ones.

Check of the package
--------------------

``test_package.py`` checks the installed package: the name, the license, and that
every stub is in it.
