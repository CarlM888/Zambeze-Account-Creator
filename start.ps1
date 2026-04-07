# start.ps1 - Zambeze Account Creator Launcher

Write-Host "╔════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║   Zambeze Test Account Creator - Windows PowerShell    ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
if (-not (Test-Path ".\venv\Scripts\Activate.ps1")) {
    Write-Host "🔧 Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

# Activate virtual environment
Write-Host "✓ Activating virtual environment..." -ForegroundColor Green
& .\venv\Scripts\Activate.ps1

# Check if requirements installed
Write-Host "✓ Checking dependencies..." -ForegroundColor Green
$requiredPackages = @("flask", "flask-sqlalchemy", "selenium", "python-dotenv")
foreach ($package in $requiredPackages) {
    $installed = pip list | Select-String $package
    if (-not $installed) {
        Write-Host "  ⚠️  Installing $package..." -ForegroundColor Yellow
        pip install $package -q
    }
}

# Check if .env exists
if (-not (Test-Path ".\.env")) {
    Write-Host "⚠️  .env file not found!" -ForegroundColor Red
    Write-Host "   Creating template .env..." -ForegroundColor Yellow
    @"
FLASK_ENV=development
FLASK_APP=app.py
SECRET_KEY=change-me-to-a-random-string
DATABASE_URL=sqlite:///accounts.db
ZAMBEZE_LOGIN_URL=https://login.zambeze.tab.com.au/login
ZAMBEZE_API_URL=https://api.zambeze.beta.tab.com.au
TEST_EMAIL=your-email@gmail.com
TEST_EMAIL_PASSWORD=your-app-password
IMAP_SERVER=imap.gmail.com
IMAP_PORT=993
HEADLESS_MODE=False
CHROME_DRIVER_PATH=./chromedriver.exe
DEBUG=True
"@ | Out-File -FilePath .\.env -Encoding UTF8
    Write-Host "   Created .env - please edit with your credentials!" -ForegroundColor Yellow
    Write-Host ""
}

# Check if ChromeDriver exists
if (-not (Test-Path ".\chromedriver.exe")) {
    Write-Host "⚠️  chromedriver.exe not found!" -ForegroundColor Red
    Write-Host "   Download from: https://chromedriver.chromium.org/" -ForegroundColor Yellow
    Write-Host "   Save to project root folder" -ForegroundColor Yellow
    Write-Host ""
}

# Initialize database
Write-Host "✓ Initializing database..." -ForegroundColor Green
python -c "
from app import create_app, db
try:
    app = create_app()
    with app.app_context():
        db.create_all()
    print('  Database initialized successfully')
except Exception as e:
    print(f'  Database initialization (may already exist): {e}')
" 2>$null

Write-Host ""
Write-Host "════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "🚀 Starting Zambeze Account Creator..." -ForegroundColor Green
Write-Host "📍 Access at: http://localhost:5000" -ForegroundColor Green
Write-Host "════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# Run Flask app
python app.py

# Keep terminal open on exit
Write-Host ""
Write-Host "Press any key to close..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
