import os

# PyMySQL como reemplazo de MySQLdb para el dialecto mysql:// de SQLAlchemy
try:
    import pymysql
    pymysql.install_as_MySQLdb()
except ImportError:
    pass  # Si no hay PyMySQL, se usará el driver por defecto

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
