====================
SQLAlchemy 1.4 Stubs
====================

PEP 484 typing stubs for `SQLAlchemy <https://www.sqlalchemy.org>`_ **1.4
only**.  They work with mypy, pyright and Pyrefly.

This is a fork of `sqlalchemy2-stubs
<https://github.com/sqlalchemy/sqlalchemy2-stubs>`_ by Mike Bayer and the
SQLAlchemy authors.  It starts from the release 0.0.2a38 (commit ``1ceec9e``)
and is for applications which still use SQLAlchemy 1.4.  It is not a project of
the SQLAlchemy authors, please report problems with these stubs `here
<https://github.com/cdddg/sqlalchemy14-stubs/issues>`_.

This project should be considered **alpha level**.

Installation
------------

The package is not on PyPI::

    pip uninstall sqlalchemy2-stubs sqlalchemy-stubs
    pip install git+https://github.com/cdddg/sqlalchemy14-stubs

**Do not install it together with sqlalchemy2-stubs or sqlalchemy-stubs.** All
of them write to the same directory ``sqlalchemy-stubs``, so the files of one
package replace the files of the other, and removing one breaks the other.

``sqlalchemy[mypy]`` installs ``sqlalchemy2-stubs``.  Install ``sqlalchemy`` and
``mypy`` without this extra instead.

Supported versions
------------------

* SQLAlchemy 1.4
* Python 3.8 or newer
* mypy 1.9 or newer
* the `mypy plugin of SQLAlchemy 1.4
  <https://docs.sqlalchemy.org/en/14/orm/extensions/mypy.html>`_, which does not
  work with mypy 1.14 and newer; the stubs do not need it

Differences from sqlalchemy2-stubs
----------------------------------

The biggest one is that the attribute of an instance has the type of its value,
without the mypy plugin and without an annotation::

    class User(Base):
        __tablename__ = "user"
        id = Column(Integer, primary_key=True)
        name = Column(String)

    User.name    # Column, for SQL expressions
    user.id      # int
    user.name    # Optional[str], because the column is nullable

* ``relationship()``, ``column_property()``, ``synonym()`` and ``composite()`` do
  not need an annotation.  The value is ``Any`` then.  With an annotation it is
  the type of the annotation::

      children: "RelationshipProperty[List[Child]]" = relationship("Child")

* ``declared_attr``, ``hybrid_property`` and ``hybrid_method`` use the types of
  the function.
* ``execute()`` of a session returns a ``CursorResult`` with a ``rowcount`` for
  INSERT, UPDATE and DELETE.
* The functions of ``func`` which SQLAlchemy knows have a return type.
* ``Table()``, ``run_sync()`` and ``insert()`` of the dialects check their
  arguments.
* Modules, names and arguments which were missing have been added.

SQLAlchemy 2.0
--------------

SQLAlchemy 2.0 contains its own types and is **not compatible with any stubs**.
Type checkers prefer installed stubs, so this package has to be uninstalled when
upgrading to SQLAlchemy 2.0.

License
-------

SQLAlchemy and these stubs are distributed under the `MIT license
<http://www.opensource.org/licenses/mit-license.php>`_.
