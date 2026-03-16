$ErrorActionPreference = "Stop"

if (-not $env:DATABASE_URL) {
  $dbFile = Join-Path $env:TEMP "taxi_whatsapp_dev.db"
  $env:DATABASE_URL = ("sqlite+aiosqlite:///" + ($dbFile -replace "\\\\", "/"))
}

if (-not $env:ENV) { $env:ENV = "dev" }
if (-not $env:LOG_LEVEL) { $env:LOG_LEVEL = "INFO" }

if (-not $env:JWT_SECRET) { $env:JWT_SECRET = "dev-secret" }

if (-not $env:WHATSAPP_VERIFY_TOKEN) { $env:WHATSAPP_VERIFY_TOKEN = "dev-verify" }
if (-not $env:WHATSAPP_ACCESS_TOKEN) { $env:WHATSAPP_ACCESS_TOKEN = "dev-token" }
if (-not $env:WHATSAPP_PHONE_NUMBER_ID) { $env:WHATSAPP_PHONE_NUMBER_ID = "dev-phone" }
# Keep as a dummy URL for local runs (prevents accidental real sends)
if (-not $env:WHATSAPP_GRAPH_API_BASE) { $env:WHATSAPP_GRAPH_API_BASE = "http://127.0.0.1:1" }

if (-not $env:ADMIN_SEED_PHONE) { $env:ADMIN_SEED_PHONE = "+910000000000" }
if (-not $env:ADMIN_SEED_PASSWORD) { $env:ADMIN_SEED_PASSWORD = "admin123" }

if (-not $env:MAP_PROVIDER) { $env:MAP_PROVIDER = "mock" }

Write-Host ("DATABASE_URL=" + $env:DATABASE_URL)
Write-Host "Starting uvicorn on http://127.0.0.1:8000 ..."

python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

