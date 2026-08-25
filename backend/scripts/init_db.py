"""
Runs once at container startup (before uvicorn) when targeting SQL Server.

SQLAlchemy's create_all() can create TABLES, but not the DATABASE itself.
This script connects to the SQL Server instance's default 'master' database,
waits for the server to be reachable, and issues CREATE DATABASE IF NOT EXISTS
for the app's target database — mirroring backend/sql/schema.sql.

For SQLite (local dev), this script is a no-op.
"""
import os
import re
import sys
import time

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./financedb.sqlite3")


def main():
    if not DATABASE_URL.startswith("mssql"):
        print("[init_db] Non-SQL Server DATABASE_URL detected, skipping database bootstrap.")
        return

    import pyodbc

    # Parse mssql+pyodbc://user:pass@host:port/dbname?driver=...
    match = re.match(
        r"mssql\+pyodbc://(?P<user>[^:]+):(?P<password>[^@]+)@(?P<host>[^:/]+)(:(?P<port>\d+))?/(?P<db>[^?]+)",
        DATABASE_URL,
    )
    if not match:
        print(f"[init_db] Could not parse DATABASE_URL, skipping bootstrap: {DATABASE_URL}")
        return

    user = match.group("user")
    password = match.group("password")
    host = match.group("host")
    port = match.group("port") or "1433"
    db_name = match.group("db")

    conn_str = (
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER={host},{port};DATABASE=master;UID={user};PWD={password};TrustServerCertificate=yes"
    )

    max_attempts = 30
    for attempt in range(1, max_attempts + 1):
        try:
            conn = pyodbc.connect(conn_str, autocommit=True, timeout=5)
            cursor = conn.cursor()
            cursor.execute(f"IF DB_ID('{db_name}') IS NULL CREATE DATABASE [{db_name}]")
            conn.close()
            print(f"[init_db] Database '{db_name}' is ready.")
            return
        except Exception as exc:  # noqa: BLE001
            print(f"[init_db] Attempt {attempt}/{max_attempts}: SQL Server not ready yet ({exc})")
            time.sleep(3)

    print("[init_db] ERROR: Could not reach SQL Server after retries.", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()
