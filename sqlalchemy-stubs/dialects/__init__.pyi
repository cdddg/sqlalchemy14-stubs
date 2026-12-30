from typing import Type

from .. import util
from ..engine.interfaces import Dialect

# Names in __all__ with no definition:
#   firebird
#   mssql
#   mysql
#   oracle
#   postgresql
#   sqlite
#   sybase

registry: util.PluginLoader[Type[Dialect]]
