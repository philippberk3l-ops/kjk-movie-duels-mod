# Installs KJK Movie Duels.
#
# The mod ships only its own program. It reads KOTOR, Jedi Academy and
# Movie Duels from the player's own installs, as KJK itself does, and never
# copies or changes their files.

param(
    # Install even when a requirement is not found.
    [switch]$Force,
    # Only list what the mod needs and what was found.
    [switch]$CheckOnly,
    # Make no desktop or Start menu shortcut.
    [switch]$NoShortcuts
)

$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
# The mod's own folder. The official KJK's folder is left as it is.
$target = Join-Path $env:LOCALAPPDATA 'Programs\KJK-Movie-Duels'
# Versions 2.0 to 2.5 of the mod were installed into the official KJK's
# folder instead, and kept the kjk.exe they replaced under this name.
$official = Join-Path $env:LOCALAPPDATA 'Programs\KJK'
$backup = 'kjk.exe.before-lightsaber-mod'
$name = 'KJK Movie Duels'
# The mod's name up to version 2.9. An update removes its old shortcuts.
$oldName = 'KJK Lightsaber Mod'
# The mod's own folder for saves and settings. kjk.exe fills it from the
# official KJK's folder the first time the mod starts.
$saves = Join-Path $env:APPDATA 'kjk-movie-duels'
# The version the kjk launcher shows for this release of the mod. It is made
# of the KJK version the mod is built on and the mod's own version. Change
# both lines for each release.
$launcherVersion = '0.26.0-movie-duels.3.7'
$released = '2026-12-25T12:00:00Z'

function Say($text, $color = 'Gray') { Write-Host $text -ForegroundColor $color }

# The folder where the kjk launcher keeps its versions, or nothing if the
# player has never run the launcher. The launcher keeps its settings in the
# "launcher" folder of the kjk folder. A player can move the versions to a
# folder of their own, and launcher.json then names it as install_dir.
function Launcher-Versions {
    $kjk = if ($env:KJK_HOME) { $env:KJK_HOME } else { Join-Path $env:APPDATA 'kjk' }
    $settings = Join-Path $kjk 'launcher\launcher.json'
    if (-not (Test-Path $settings)) { return $null }
    try {
        $chosen = (Get-Content $settings -Raw | ConvertFrom-Json).install_dir
        if ($chosen) { return $chosen }
    } catch { }
    Join-Path $kjk 'versions'
}

# Every Steam library folder on this computer.
function Steam-Libraries {
    $libraries = @()
    foreach ($key in 'HKCU:\Software\Valve\Steam', 'HKLM:\SOFTWARE\WOW6432Node\Valve\Steam') {
        $steam = (Get-ItemProperty -Path $key -ErrorAction SilentlyContinue)
        $path = if ($steam.SteamPath) { $steam.SteamPath } else { $steam.InstallPath }
        if (-not $path) { continue }
        $path = $path -replace '/', '\'
        $libraries += $path
        $vdf = Join-Path $path 'steamapps\libraryfolders.vdf'
        if (Test-Path $vdf) {
            foreach ($line in Get-Content $vdf) {
                if ($line -match '"path"\s+"([^"]+)"') {
                    $libraries += ($Matches[1] -replace '\\\\', '\')
                }
            }
        }
    }
    $libraries | Select-Object -Unique
}

# Every game folder GOG Galaxy and GOG's installers registered.
function Gog-Folders {
    $folders = @()
    foreach ($key in 'HKLM:\SOFTWARE\WOW6432Node\GOG.com\Games', 'HKLM:\SOFTWARE\GOG.com\Games') {
        if (-not (Test-Path $key)) { continue }
        foreach ($game in Get-ChildItem $key) {
            $path = (Get-ItemProperty -Path $game.PSPath -ErrorAction SilentlyContinue).path
            if ($path) { $folders += $path }
        }
    }
    $folders
}

# The first folder among the Steam and GOG installs that holds `file`.
function Find-Game($steamFolder, $file) {
    foreach ($library in Steam-Libraries) {
        $folder = Join-Path $library "steamapps\common\$steamFolder"
        if (Test-Path (Join-Path $folder $file)) { return $folder }
    }
    foreach ($folder in Gog-Folders) {
        if (Test-Path (Join-Path $folder $file)) { return $folder }
    }
    return $null
}

Say ''
Say "$name installer" 'Cyan'
Say ''
Say 'Checking what the mod needs...'
Say ''

$kotor1 = Find-Game 'swkotor' 'swkotor.exe'
$kotor2 = Find-Game 'Knights of the Old Republic II' 'swkotor2.exe'
$academy = Find-Game 'Jedi Academy' 'GameData\base\assets0.pk3'
$movieDuels = if ($env:KJK_MOVIEDUELS) { $env:KJK_MOVIEDUELS }
    elseif ($academy) { Join-Path $academy 'GameData\MD' }
$movieDuelsFiles = 'MD_Hilts.pk3', 'MD_Assets2.pk3'
$movieDuelsFound = $movieDuels -and -not ($movieDuelsFiles | Where-Object {
    -not (Test-Path (Join-Path $movieDuels $_))
})

$missing = @()
function Report($what, $folder, $need) {
    if ($folder) {
        Say "  Found:     $what ($folder)" 'Green'
    } else {
        Say "  Not found: $what. $need" 'Yellow'
    }
}
Report 'Star Wars: Knights of the Old Republic' $kotor1 'KJK needs it. Its setup does not start without it.'
Report 'Star Wars: Knights of the Old Republic II' $kotor2 'KJK draws its menus and Lightsaber Creation from it.'
Report 'Star Wars Jedi Knight: Jedi Academy' $academy 'KJK needs it for its combat.'
if ($movieDuelsFound) {
    Say "  Found:     Movie Duels ($movieDuels)" 'Green'
} else {
    Say '  Not found: Movie Duels. The mod takes its hilts, stances and player models from it.' 'Yellow'
    Say '             Install Movie Duels into Jedi Academy''s GameData\MD folder, or set the' 'Yellow'
    Say '             KJK_MOVIEDUELS environment variable to the folder that holds MD_Hilts.pk3.' 'Yellow'
}
if (-not $kotor1) { $missing += 'KOTOR' }
if (-not $kotor2) { $missing += 'KOTOR 2' }
if (-not $academy) { $missing += 'Jedi Academy' }
if (-not $movieDuelsFound) { $missing += 'Movie Duels' }
# The game needs Microsoft's Visual C++ runtime (2015 to 2022), as Movie
# Duels does. Nearly every PC has it; a fresh Windows may not. Proton has
# its own, so this is told only, never a reason to stop.
$runtime = Join-Path $env:SystemRoot 'System32\vcruntime140.dll'
if (-not (Test-Path $runtime)) {
    Say '  Not found: the Microsoft Visual C++ runtime. KJK needs it to start.' 'Yellow'
    Say '             Install it from https://aka.ms/vs/17/release/vc_redist.x64.exe' 'Yellow'
}
Say ''

if ($CheckOnly) {
    if ($missing.Count -gt 0) { Say "Missing: $($missing -join ', ')." 'Yellow' } else { Say 'Everything the mod needs is installed.' 'Green' }
    exit 0
}
if ($missing.Count -gt 0 -and -not $Force) {
    Say "The mod cannot be installed yet. These are missing: $($missing -join ', ')." 'Red'
    Say 'Install them and run this installer again. If they are installed in a place this'
    Say 'installer does not look, run "Install.bat -Force". KJK''s first-run setup then lets'
    Say 'you choose the game folders yourself.'
    exit 1
}

# An earlier version of the mod in the official KJK's folder is taken out,
# and the kjk.exe it replaced goes back.
$kept = Join-Path $official $backup
$earlier = (Test-Path $kept) -or (Test-Path (Join-Path $official 'lightsaber-mod-README.txt'))
if ($earlier) {
    try {
        $officialExe = Join-Path $official 'kjk.exe'
        if (Test-Path $kept) {
            Copy-Item $kept $officialExe -Force
            Remove-Item $kept
            Say "The earlier version of the mod is taken out of $official,"
            Say 'and the kjk.exe that was there before it is back.'
        } else {
            Remove-Item $officialExe -ErrorAction SilentlyContinue
            Say "The earlier version of the mod is taken out of $official."
        }
        Get-ChildItem $official -Filter 'lightsaber-mod-*' | Remove-Item
        if (-not (Get-ChildItem $official -Force)) { Remove-Item $official }
    } catch {
        Say "The earlier version of the mod in $official could not be taken out." 'Red'
        Say 'Close KJK and run the installer again.' 'Red'
        exit 1
    }
}

# Install into the mod's own folder.
New-Item -ItemType Directory -Force -Path $target | Out-Null
$exe = Join-Path $target 'kjk.exe'
try {
    Copy-Item (Join-Path $here 'kjk.exe') $exe -Force
} catch {
    Say 'kjk.exe could not be replaced. Close the mod and run the installer again.' 'Red'
    exit 1
}
foreach ($file in 'README.txt', 'LICENSE.txt', 'NOTICE.txt', 'THIRD-PARTY-LICENSES.html', 'THIRD-PARTY-LICENSES-save-editor.html', 'uninstall.ps1') {
    $from = Join-Path $here $file
    if (Test-Path $from) { Copy-Item $from (Join-Path $target $file) -Force }
}
# The save editor. The game does not need it, so a copy that is still open
# does not stop the installation.
try {
    Copy-Item (Join-Path $here 'kjk-save-editor.exe') (Join-Path $target 'kjk-save-editor.exe') -Force
} catch {
    Say 'The save editor could not be replaced. Close it and run the installer again to update it.' 'Yellow'
}

# Shortcuts on the desktop and in the Start menu.
$shell = New-Object -ComObject WScript.Shell
$menu = Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs'
$folders = if ($NoShortcuts) { @() } else { @([Environment]::GetFolderPath('Desktop'), $menu) }
foreach ($folder in [Environment]::GetFolderPath('Desktop'), $menu) {
    Remove-Item (Join-Path $folder "$oldName.lnk") -ErrorAction SilentlyContinue
}
Remove-Item (Join-Path $menu "Uninstall $oldName.lnk") -ErrorAction SilentlyContinue
foreach ($folder in $folders) {
    $link = $shell.CreateShortcut((Join-Path $folder "$name.lnk"))
    $link.TargetPath = $exe
    $link.WorkingDirectory = $target
    $link.Description = 'KJK with Lightsaber Creation, Movie Duels stances and player models'
    $link.Save()
}
# The uninstaller in the Start menu, beside the game. It runs PowerShell
# itself rather than a batch file in the mod's folder, so it can remove
# that whole folder.
if (-not $NoShortcuts) {
    $link = $shell.CreateShortcut((Join-Path $menu "Uninstall $name.lnk"))
    $link.TargetPath = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
    $link.Arguments = "-NoProfile -ExecutionPolicy Bypass -File `"$(Join-Path $target 'uninstall.ps1')`" -Pause"
    $link.WorkingDirectory = $env:TEMP
    $link.Description = 'Removes the mod. Your saves and settings are kept.'
    $link.Save()
}

# The mod as a version in the kjk launcher, for a player who uses the
# launcher. The launcher finds a version by its folder and by the
# kjk-launcher.json in that folder. It never downloads this version, because
# it only reads the official KJK releases.
$listed = $false
$versions = Launcher-Versions
if ($versions) {
    $folder = Join-Path $versions $launcherVersion
    try {
        New-Item -ItemType Directory -Force -Path $folder | Out-Null
        Copy-Item (Join-Path $here 'kjk.exe') (Join-Path $folder 'kjk.exe') -Force
        $about = [ordered]@{
            tag = "v$launcherVersion"
            published_at = $released
            prerelease = $false
            installed_at = (Get-Date).ToString('o')
        }
        # WriteAllText writes UTF-8 without a byte order mark. Set-Content in
        # Windows PowerShell would start the file with one, and JSON readers
        # such as the launcher's may refuse it.
        [IO.File]::WriteAllText((Join-Path $folder 'kjk-launcher.json'), ($about | ConvertTo-Json))
        $listed = $true
    } catch {
        Say 'The mod could not be added to the kjk launcher. If the launcher started the mod,' 'Yellow'
        Say 'close the mod and run the installer again. The shortcuts start the mod either way.' 'Yellow'
    }
}

Say ''
Say "$name is installed in $target." 'Green'
if ($NoShortcuts) {
    Say 'Start it with kjk.exe in that folder.'
} else {
    Say 'Start it from the desktop shortcut or the Start menu.'
}
Say ''
Say 'The save editor is kjk-save-editor.exe in the same folder.'
Say ''
Say "The mod keeps its saves and settings in $saves,"
Say 'apart from the official KJK. The official KJK never sees the mod''s saves.'
if (-not (Test-Path $saves) -and (Test-Path (Join-Path $env:APPDATA 'kjk\settings.json'))) {
    Say 'The first time the mod starts, it copies your KJK saves and settings there, so you'
    Say 'keep your progress. Your KJK saves stay where they are.'
} elseif (-not (Test-Path $saves)) {
    Say 'On its first start, KJK''s setup finds your games, or asks you where they are.'
}
Say ''
Say 'In the game, Lightsaber Creation is under Options > Gameplay, and the player model is'
Say 'under Options > Graphics > Interface.'
if ($listed) {
    Say ''
    Say "The kjk launcher lists the mod as version $launcherVersion. To play the mod from the"
    Say 'launcher, select that version on its Versions page. If the launcher is open, close it'
    Say 'and open it again first.'
}
