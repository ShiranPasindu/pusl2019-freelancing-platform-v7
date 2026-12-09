
SQL_SERVER = "localhost"
SQL_DATABASE = "AI_Freelancing_Platform"
SQL_DRIVER = "ODBC Driver 17 for SQL Server"

TRY_SQL_SERVER = True

SQLITE_DB = "freelancing.db"

import os

SECRET_KEY = os.environ.get("SECRET_KEY", "pusl2019-freelancing-platform-demo-key")
