Write-Host "Starting HEIC to JPG Converter..." -ForegroundColor Green
Write-Host ""

Set-Location $PSScriptRoot

# Start Flask app
& ".\.venv\Scripts\python.exe" app.py

Read-Host -Prompt "Press Enter to exit"
