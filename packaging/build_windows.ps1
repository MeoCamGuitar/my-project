param()

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

$Python = Join-Path $Root ".venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    $Python = "python"
}

Write-Host "==> Cài thư viện build từ desktop\requirements-build.txt"
& $Python -m pip install -r desktop\requirements-build.txt
if ($LASTEXITCODE -ne 0) {
    throw "Không cài được thư viện build."
}

Write-Host "==> Build CafeTLU.exe bằng PyInstaller"
& $Python -m PyInstaller --noconfirm desktop\cafe_tlu.spec
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller build thất bại."
}

if (-not (Test-Path (Join-Path $Root "dist\CafeTLU.exe"))) {
    throw "Không thấy dist\CafeTLU.exe sau khi build."
}
Write-Host "Đã tạo: dist\CafeTLU.exe"

$IsccCandidates = @(
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
    "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
)
$Iscc = $IsccCandidates |
    Where-Object { $_ -and (Test-Path $_) } |
    Select-Object -First 1

if (-not $Iscc) {
    Write-Warning "Không tìm thấy Inno Setup 6 (ISCC.exe). Cài Inno Setup 6 rồi chạy lại script để tạo bộ cài."
    Write-Host "File thực thi hiện có: dist\CafeTLU.exe"
    exit 0
}

Write-Host "==> Tạo bộ cài bằng Inno Setup: $Iscc"
& $Iscc "packaging\installer.iss"
if ($LASTEXITCODE -ne 0) {
    throw "Inno Setup build thất bại."
}

$Installer = Join-Path $Root "dist\installer\CafeTLU-Setup.exe"
if (-not (Test-Path $Installer)) {
    throw "Không thấy bộ cài sau khi build: $Installer"
}
Write-Host "Đã tạo bộ cài: dist\installer\CafeTLU-Setup.exe"
