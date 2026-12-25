# Installs Kimodo without Llama. Everything goes into this folder: delete the folder to remove it.
#   .\install.ps1              Kimodo and the model
#   .\install.ps1 -Interface   also Kimodo's own interface (about 1.5 GB more, needs Node.js and Git LFS)
param([switch]$Interface)
$root = $PSScriptRoot
$python = "$root\.venv\Scripts\python.exe"
if (-not $env:UV_CACHE_DIR) { $env:UV_CACHE_DIR = "$root\cache\uv" }

function Test-Step([string]$What) { if ($LASTEXITCODE) { Write-Host "FAILED: $What" -ForegroundColor Red; exit 1 } }
function Get-Code([string]$Name, [string]$Url, [string]$Commit) {
    # The exact version that was tested
    $to = "$root\third_party\$Name"
    if (-not (Test-Path "$to\.git")) { git init -q $to; git -C $to remote add origin $Url }
    git -C $to fetch -q --depth 1 origin $Commit; Test-Step "download of $Name"
    git -C $to checkout -q $Commit; Test-Step "checkout of $Name"
}
$needed = @('git', 'uv') + $(if ($Interface) { 'npm' })
foreach ($tool in $needed) {
    if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) { Write-Host "Missing: $tool. See docs\INSTALL.md" -ForegroundColor Red; exit 1 }
}

Write-Host '1. Code of Kimodo from NVIDIA' -ForegroundColor Cyan
Get-Code 'kimodo' 'https://github.com/nv-tlabs/kimodo.git' 'e1c219c99b4b94ba48be1fb6a1cbc64ecee4c954'
Write-Host '2. Private Python and PyTorch (2.4 GB)' -ForegroundColor Cyan
if (-not (Test-Path $python)) { uv venv "$root\.venv" --python 3.13; Test-Step 'Python' }
uv pip install --python $python torch==2.14.1 --index-url https://download.pytorch.org/whl/cu126; Test-Step 'PyTorch'
uv pip install --python $python -r "$root\requirements.txt"; Test-Step 'packages'
Write-Host '3. The model (1.1 GB)' -ForegroundColor Cyan
& $python "$root\scripts\download_model.py"; Test-Step 'model'

if ($Interface) {
    Write-Host "4. Kimodo's own interface" -ForegroundColor Cyan
    Get-Code 'viser' 'https://github.com/nv-tlabs/kimodo-viser.git' '7c82ad8f8640bad9dff8ded5c5eee908eeb08f11'
    Get-Code 'soma' 'https://github.com/NVlabs/SOMA-X.git' '01ab5b5c0876058bd27d34b1607d74b2e55e0cf4'
    if (-not (Test-Path "$root\third_party\viser\src\viser\client\build\index.html")) {
        Push-Location "$root\third_party\viser\src\viser\client"
        npm ci --legacy-peer-deps --ignore-scripts --no-audit --no-fund
        if (-not $LASTEXITCODE) { npx --no-install vite build --base ./ --outDir build }
        Pop-Location
        Test-Step 'page of the interface'
    }
    uv pip install --python $python -e "$root\third_party\viser" -e "$root\third_party\soma"; Test-Step 'interface packages'
}
& $python -c "import torch; print('Graphics card:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'none found, Kimodo will be slow')"
Write-Host 'Installed. Next: docs\USAGE.md' -ForegroundColor Green
