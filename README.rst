==================
sqlalchemy14-stubs
==================

Type stubs for `SQLAlchemy <https://www.sqlalchemy.org>`_ **1.4**, for mypy,
pyright and Pyrefly.

This is an unofficial fork of `sqlalchemy2-stubs
<https://github.com/sqlalchemy/sqlalchemy2-stubs>`_.  It gives the attributes of
your models their Python types, without the mypy plugin::

    Base: Any = declarative_base()  # mypy needs this annotation

    class User(Base):
        __tablename__ = "user"
        id = Column(Integer, primary_key=True)
        name = Column(String)
        posts: "RelationshipProperty[List[Post]]" = relationship("Post")

===============================  ===================  ==================
Without the plugin               sqlalchemy2-stubs    sqlalchemy14-stubs
===============================  ===================  ==================
``user.id``                      ``Column[Integer]``  ``int``
``user.name``                    ``Column[String]``   ``Optional[str]``
``session.query(User).first()``  ``Optional[Any]``    ``Optional[User]``
===============================  ===================  ==================

A column is ``Optional`` unless it is a primary key or has ``nullable=False``, so
you may see new errors.

Installation
------------

Uninstall other SQLAlchemy stubs **first**, because they use the same directory::

    pip uninstall sqlalchemy2-stubs sqlalchemy-stubs
    pip install git+https://github.com/cdddg/sqlalchemy14-stubs

* There are no releases yet.  Add ``@`` and a commit hash to the URL to pin it.
* You need Python 3.8 or newer, and mypy 1.9 or newer if you use mypy.
* Do not install ``sqlalchemy[mypy]``, it brings ``sqlalchemy2-stubs`` back.
* Uninstall this package when you upgrade to SQLAlchemy 2.0, which has its own types.

If you use the mypy plugin
--------------------------

Remove it from your mypy configuration.  In the same change:

* Remove annotations like ``id: int`` or ``id: Mapped[int]`` from columns.
* Write ``Base`` and the relationships like in the example above.
* Give a column with only a ``ForeignKey`` its type, or its value is ``Any``.

Help and license
----------------

Report problems `here <https://github.com/cdddg/sqlalchemy14-stubs/issues>`_, not
to SQLAlchemy.  MIT license.  The original stubs are by Mike Bayer and the
SQLAlchemy authors.
