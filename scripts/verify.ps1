$ErrorActionPreference = 'Stop'
Push-Location (Join-Path $PSScriptRoot '..')
try {
    $python = '.\.venv\Scripts\python.exe'
    if (!(Test-Path $python)) { throw 'Run scripts/setup.ps1 first.' }
    & $python -c "import playwright.sync_api"
    if ($LASTEXITCODE) { throw 'Install tests/requirements-browser.txt in .venv first.' }

    Write-Host '== TypeScript and production build =='
    & pnpm.cmd --dir frontend build
    if ($LASTEXITCODE) { throw 'Frontend build failed.' }

    Write-Host '== Backend unit tests =='
    & $python -m unittest discover -s tests -v
    if ($LASTEXITCODE) { throw 'Backend tests failed.' }

    foreach ($suite in 'smoke_windows', 'smoke_study', 'smoke_resources', 'smoke_todo_apps', 'smoke_e2e') {
        Write-Host "== $suite =="
        & $python "tests/$suite.py"
        if ($LASTEXITCODE) { throw "$suite failed." }
    }
    Write-Host 'PASS: Phase 1 verification. Screenshots: .cache/qa/'
} finally {
    Pop-Location
}
