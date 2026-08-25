FROM python:3.12-slim

# --- Install Microsoft ODBC Driver 17 for SQL Server (needed by pyodbc) ---
RUN apt-get update && apt-get install -y --no-install-recommends \
        curl gnupg2 apt-transport-https ca-certificates unixodbc unixodbc-dev gcc g++ \
    && curl -sSL -O https://packages.microsoft.com/keys/microsoft.asc \
    && apt-key add microsoft.asc \
    && curl -sSL -O https://packages.microsoft.com/config/debian/12/prod.list \
    && mv prod.list /etc/apt/sources.list.d/mssql-release.list \
    && apt-get update \
    && ACCEPT_EULA=Y apt-get install -y --no-install-recommends msodbcsql17 \
    && rm -rf /var/lib/apt/lists/* microsoft.asc

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD sh -c "python scripts/init_db.py && uvicorn app.main:app --host 0.0.0.0 --port 8000"
