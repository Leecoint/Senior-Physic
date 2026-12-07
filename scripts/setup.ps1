$ErrorActionPreference = 'Stop'
Push-Location (Join-Path $PSScriptRoot '..')
try {
    py -3.12 -m venv .venv
    if ($LASTEXITCODE) { throw 'Python environment setup failed' }
    & .\.venv\Scripts\python.exe -m pip install --cache-dir .cache/pip -r backend/requirements.txt
    if ($LASTEXITCODE) { throw 'Backend installation failed' }
    pnpm.cmd --dir frontend install --frozen-lockfile
    if ($LASTEXITCODE) { throw 'Frontend installation failed' }
    pnpm.cmd --dir frontend build
    if ($LASTEXITCODE) { throw 'Frontend build failed' }
} finally {
    Pop-Location
}
