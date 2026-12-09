# Starts backend (FastAPI) and frontend (Vite) for local development.
# Requires: Python 3.11, Node 20+, and a running PostgreSQL (see backend/.env).
$root = Split-Path -Parent $PSScriptRoot

Start-Process powershell -WorkingDirectory "$root\backend" -ArgumentList @(
  '-NoExit', '-Command',
  'if (-not (Test-Path venv)) { py -3.11 -m venv venv }; .\venv\Scripts\Activate.ps1; pip install -r requirements-dev.txt; alembic upgrade head; uvicorn app.main:app --reload --port 8000'
)

Start-Process powershell -WorkingDirectory "$root\frontend" -ArgumentList @(
  '-NoExit', '-Command', 'npm install; npm run dev'
)
