# Pinned explicitly to Debian 12 "Bookworm" — the unversioned "python:3.12-slim"
# tag floats to whatever Debian release is current, which breaks Microsoft's
# ODBC driver repo below (it's published per Debian version) the moment the
# base image moves to a new Debian release.
FROM python:3.12-slim-bookworm

# --- Install Microsoft ODBC Driver 17 for SQL Server (needed by pyodbc) ---
# Uses the modern GPG keyring method (apt-key was removed in newer Debian/Ubuntu).
# The repo line is written directly rather than rewriting Microsoft's downloaded
# prod.list with sed: that file already ships its own [arch=...] bracket, and
# sed-inserting a second [signed-by=...] bracket produces two bracket groups on
# one line, which apt rejects as a malformed entry (URI parse error).
RUN apt-get update && apt-get install -y --no-install-recommends \
        curl gnupg2 apt-transport-https ca-certificates unixodbc unixodbc-dev gcc g++ \
    && curl -sSL https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor -o /usr/share/keyrings/microsoft-prod.gpg \
    && echo "deb [arch=amd64,arm64,armhf signed-by=/usr/share/keyrings/microsoft-prod.gpg] https://packages.microsoft.com/debian/12/prod bookworm main" > /etc/apt/sources.list.d/mssql-release.list \
    && apt-get update \
    && ACCEPT_EULA=Y apt-get install -y --no-install-recommends msodbcsql17 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["sh", "-c", "python scripts/init_db.py && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
