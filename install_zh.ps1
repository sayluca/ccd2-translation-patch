# City Car Driving 2.0 - Simplified Chinese patch installer
$ErrorActionPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$pak = Join-Path $PSScriptRoot 'pakchunk999-Windows_P.pak'
if (-not (Test-Path $pak)) {
  Write-Host "ERROR: pakchunk999-Windows_P.pak not found next to this script." -ForegroundColor Red
  Read-Host "Press Enter to exit"; exit
}
$relPaks = 'CityCarDriving2\Content\Paks'
$libs = New-Object System.Collections.Generic.List[string]
$steam = (Get-ItemProperty 'HKCU:\Software\Valve\Steam' -Name SteamPath).SteamPath
if (-not $steam) { $steam = (Get-ItemProperty 'HKLM:\SOFTWARE\WOW6432Node\Valve\Steam' -Name InstallPath).InstallPath }
if ($steam) {
  $steam = $steam -replace '/', '\'
  $libs.Add($steam)
  $vdf = Join-Path $steam 'steamapps\libraryfolders.vdf'
  if (Test-Path $vdf) {
    foreach ($m in (Select-String -Path $vdf -Pattern '"path"\s+"(.+?)"').Matches) {
      $libs.Add(($m.Groups[1].Value -replace '\\\\', '\'))
    }
  }
}
foreach ($d in 'C', 'D', 'E', 'F', 'G') {
  $libs.Add("${d}:\SteamLibrary"); $libs.Add("${d}:\Program Files (x86)\Steam"); $libs.Add("${d}:\Games\Steam")
}
$dest = $null
foreach ($lib in ($libs | Select-Object -Unique)) {
  $cand = Join-Path $lib "steamapps\common\City Car Driving 2.0\$relPaks"
  if (Test-Path $cand) { $dest = $cand; break }
}
if (-not $dest) {
  Write-Host "Could not auto-detect the game folder." -ForegroundColor Yellow
  Write-Host "Manual install (see the .txt readme):"
  Write-Host "  Copy pakchunk999-Windows_P.pak into:"
  Write-Host "  ...\City Car Driving 2.0\CityCarDriving2\Content\Paks\"
  Read-Host "Press Enter to exit"; exit
}
$target = Join-Path $dest 'pakchunk999-Windows_P.pak'
if (Test-Path $target) { Copy-Item $target "$target.bak" -Force }
Copy-Item $pak $target -Force
Write-Host ""
Write-Host "==================================" -ForegroundColor Green
Write-Host "   INSTALL SUCCESS / 安装成功" -ForegroundColor Green
Write-Host "==================================" -ForegroundColor Green
Write-Host ("Game folder: " + $dest)
Write-Host ""
Write-Host "Now launch the game, then:"
Write-Host "  Settings -> Language -> Chinese (Simplified)"
Write-Host "  设置 -> 语言 -> 中文(简体)"
Read-Host "Press Enter to exit"
