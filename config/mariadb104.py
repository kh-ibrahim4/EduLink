"""
Compatibility patch for MariaDB 10.4 (the version bundled with XAMPP).

Django 5.2 officially requires MariaDB 10.5+. Enable this patch with
DB_MARIADB_104=True in .env. It is not needed with MySQL 8 or a newer MariaDB.
"""
from django.db.backends.mysql.base import DatabaseWrapper
from django.db.backends.mysql.features import DatabaseFeatures


def apply():
    # Skip the minimum version check.
    DatabaseWrapper.check_database_version_supported = lambda self: None
    # "INSERT ... RETURNING" only exists from MariaDB 10.5.
    DatabaseFeatures.can_return_columns_from_insert = False
    DatabaseFeatures.can_return_rows_from_bulk_insert = False
