
$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

Write-Host "`n====================================" -ForegroundColor Cyan
Write-Host "       ORDERSATHI AI STARTING" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan

# 1. Python environment
$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (!(Test-Path $python)) {
    Write-Host "Creating virtual environment..."
    python -m venv .venv
    $python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
}

# 2. Dependencies
Write-Host "`n[1/4] Checking dependencies..." -ForegroundColor Yellow
& $python -m pip install -r requirements.txt

if ($LASTEXITCODE -ne 0) {
    throw "Dependency installation failed."
}

# 3. Syntax check
Write-Host "`n[2/4] Checking Python files..." -ForegroundColor Yellow
& $python -m compileall -q src app.py

if ($LASTEXITCODE -ne 0) {
    throw "Python syntax check failed."
}

# 4. Database initialization
Write-Host "`n[3/4] Initializing database..." -ForegroundColor Yellow

& $python -c "from src.database.db import initialize_database; from src.database.purchase_db import initialize_purchase_table; initialize_database(); initialize_purchase_table(); print('Database ready!')"

if ($LASTEXITCODE -ne 0) {
    throw "Database initialization failed."
}

# 5. Start application
Write-Host "`n[4/4] Launching OrderSathi AI..." -ForegroundColor Green

& $python -m streamlit run app.py
