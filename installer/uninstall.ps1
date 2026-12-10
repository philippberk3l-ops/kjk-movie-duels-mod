# Removes KJK Movie Duels. The mod's saves and
# settings are left as they are, and so is the official KJK.

param(
    # Wait for a key before the window closes (the Start menu's shortcut).
    [switch]$Pause
)

$ErrorActionPreference = 'Stop'
$target = Join-Path $env:LOCALAPPDATA 'Programs\KJK-Movie-Duels'
# Versions 2.0 to 2.5 of the mod were installed into the official KJK's
# folder, and kept the kjk.exe they replaced under this name.
$official = Join-Path $env:LOCALAPPDATA 'Programs\KJK'
$kept = Join-Path $official 'kjk.exe.before-lightsaber-mod'
$saves = Join-Path $env:APPDATA 'kjk-movie-duels'
$name = 'KJK Movie Duels'
# The mod's name up to version 2.9, whose shortcuts may still be there.
$oldName = 'KJK Lightsaber Mod'

function Finish($code) {
    if ($Pause) {
        Write-Host ''
        Write-Host 'Press any key to close this window.'
        [void]$Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')
    }
    exit $code
}

# The mod's own folder.
try {
    if (Test-Path $target) {
        Remove-Item $target -Recurse -Force
        Write-Host "The mod is removed from $target." -ForegroundColor Green
    }
} catch {
    Write-Host 'The mod''s kjk.exe could not be removed. Close the mod and run the uninstaller again.' -ForegroundColor Red
    Finish 1
}

# An earlier version of the mod in the official KJK's folder, and the
# kjk.exe it replaced.
try {
    $officialExe = Join-Path $official 'kjk.exe'
    if (Test-Path $kept) {
        Copy-Item $kept $officialExe -Force
        Remove-Item $kept
        Write-Host "The earlier version of the mod is taken out of $official, and the kjk.exe that was there before it is back." -ForegroundColor Green
    } elseif (Test-Path (Join-Path $official 'lightsaber-mod-README.txt')) {
        Remove-Item $officialExe -ErrorAction SilentlyContinue
        Write-Host "The earlier version of the mod is taken out of $official." -ForegroundColor Green
    }
    if (Test-Path $official) {
        Get-ChildItem $official -Filter 'lightsaber-mod-*' | Remove-Item
        if (-not (Get-ChildItem $official -Force)) { Remove-Item $official }
    }
} catch {
    Write-Host "The earlier version of the mod in $official could not be taken out. Close KJK and run the uninstaller again." -ForegroundColor Red
    Finish 1
}

$menu = Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs'
foreach ($folder in [Environment]::GetFolderPath('Desktop'), $menu) {
    foreach ($each in $name, $oldName) {
        Remove-Item (Join-Path $folder "$each.lnk") -ErrorAction SilentlyContinue
    }
}
foreach ($each in $name, $oldName) {
    Remove-Item (Join-Path $menu "Uninstall $each.lnk") -ErrorAction SilentlyContinue
}

# The mod's versions in the kjk launcher. The installer named each one with
# "movie-duels" in it, which no official KJK version has. If one of them was
# the selected version, the launcher selects another installed version.
$kjk = if ($env:KJK_HOME) { $env:KJK_HOME } else { Join-Path $env:APPDATA 'kjk' }
$settings = Join-Path $kjk 'launcher\launcher.json'
if (Test-Path $settings) {
    $versions = Join-Path $kjk 'versions'
    try {
        $chosen = (Get-Content $settings -Raw | ConvertFrom-Json).install_dir
        if ($chosen) { $versions = $chosen }
    } catch { }
    foreach ($folder in Get-ChildItem $versions -Directory -Filter '*-movie-duels.*' -ErrorAction SilentlyContinue) {
        if (-not (Test-Path (Join-Path $folder.FullName 'kjk-launcher.json'))) { continue }
        try {
            Remove-Item $folder.FullName -Recurse -Force
            Write-Host "The kjk launcher no longer lists the mod's version $($folder.Name)."
        } catch {
            Write-Host "The mod's version $($folder.Name) could not be removed from the kjk launcher. Close KJK and remove it on the launcher's Versions page." -ForegroundColor Yellow
        }
    }
}

Write-Host ''
Write-Host 'The mod is uninstalled.'
if (Test-Path $saves) {
    Write-Host "The mod's saves and settings are kept in $saves."
    Write-Host 'If you install the mod again, it uses them again.'
}
Finish 0
