# Makes Epic's Kimodo plugin work without Llama in ONE project. Your Unreal installation is not changed.
#   .\unreal\install.ps1 -Project C:\MyGame\MyGame.uproject
#   -Engine "D:\Epic Games\UE_5.9"   if Unreal is not found by itself
#   -Force                           to replace a copy that is already there
param([Parameter(Mandatory)][string]$Project, [string]$Engine = '', [switch]$Force)
$ErrorActionPreference = 'Stop'
function Stop-Here([string]$Why) { Write-Host $Why -ForegroundColor Red; exit 1 }

if (-not (Test-Path $Project) -or $Project -notlike '*.uproject') { Stop-Here "Not a .uproject file: $Project" }
$Project = (Resolve-Path $Project).Path
$folder = Split-Path $Project
if (Get-CimInstance Win32_Process -Filter "Name like 'UnrealEditor%'" | Where-Object { $_.CommandLine -and $_.CommandLine.Replace('/', '\').Contains((Split-Path $Project -Leaf)) }) { Stop-Here 'Close this project in Unreal first.' }
if (-not $Engine) {
    # Unreal is listed in one of three places, depending on how it was installed.
    $installed = "$env:ProgramData\Epic\UnrealEngineLauncher\LauncherInstalled.dat"
    $places = @(
        (Get-ItemProperty 'HKCU:\Software\Epic Games\Unreal Engine\Builds' -ErrorAction SilentlyContinue).'5.9'
        (Get-ItemProperty 'HKLM:\SOFTWARE\EpicGames\Unreal Engine\5.9' -ErrorAction SilentlyContinue).InstalledDirectory
        if (Test-Path $installed) { ((Get-Content $installed -Raw | ConvertFrom-Json).InstallationList | Where-Object AppName -eq 'UE_5.9').InstallLocation }
    )
    $Engine = $places | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
}
if (-not $Engine) { Stop-Here 'Unreal Engine 5.9 was not found. Name its folder with -Engine.' }
$source = Join-Path $Engine 'Engine\Plugins\Experimental\Animation\Kimodo'
if (-not (Test-Path $source)) { Stop-Here "There is no Kimodo plugin in $source. It comes with Unreal Engine 5.9." }

# The names that kimodo_without_llama.py replaces have to be there.
$code = Get-Content "$source\Content\Python\kimodo\kimodo_generate.py" -Raw
foreach ($name in '_check_huggingface_token', '_needs_weight_download', '_kimodo_checkpoint_cached', '_load_model_with_progress', '_install_cached_text_encoder') {
    if ($code -notmatch "def $name\(") { Stop-Here "This version of the plugin is different ($name is missing). Nothing was changed." }
}

$copy = "$folder\Plugins\Kimodo"
if (Test-Path $copy) {
    if (-not $Force) { Stop-Here "$copy exists already. Use -Force to replace it." }
    # The downloaded model is kept.
    Get-ChildItem $copy -Force | Where-Object Name -ne 'Models' | Remove-Item -Recurse -Force
}
New-Item -ItemType Directory -Force $copy | Out-Null
Copy-Item "$source\*" $copy -Recurse -Force
$python = "$copy\Content\Python\kimodo"
Copy-Item "$PSScriptRoot\kimodo_without_llama.py" $python -Force
[IO.File]::AppendAllText("$python\kimodo_generate.py", "`n# Works without Llama, see kimodo_without_llama.py`nimport kimodo_without_llama`nkimodo_without_llama.apply(globals())`n")

# Switch the plugins on
$json = Get-Content $Project -Raw | ConvertFrom-Json
$list = @($json.Plugins | Where-Object { $_ })
$missing = @('AnimGenOffline', 'Kimodo', 'PythonScriptPlugin' | Where-Object { $n = $_; -not ($list | Where-Object { $_.Name -eq $n -and $_.Enabled }) })
if ($missing) {
    Copy-Item $Project "$Project.bak" -Force
    $list = @($list | Where-Object { $missing -notcontains $_.Name }) + @($missing | ForEach-Object { [pscustomobject]@{ Name = $_; Enabled = $true } })
    $json | Add-Member -NotePropertyName Plugins -NotePropertyValue $list -Force
    [IO.File]::WriteAllText($Project, ($json | ConvertTo-Json -Depth 20))
    Write-Host "Switched on: $($missing -join ', '). The old project file is $Project.bak"
}
Write-Host "Ready: $copy" -ForegroundColor Green
Write-Host 'The first start of the project installs about 3 GB of Python packages and takes about 10 minutes.'
