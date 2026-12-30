# Releasing a new version of the mod

**Do not delete this file, `release.py`, `fixes.txt` or any `v*` release folder.** Every update of the mod is released with them.

This is the whole update process, in order. It is the process every version since 2.6 was released with. The script `release.py` in this folder does each step and runs every check. Each check guards against a mistake that was made and fixed in an earlier release.

## Where the files are

The update process is part of the mod's Git repository. This file, `release.py` and `fixes.txt` are in the repository's `release` folder. A change to the process is committed and pushed like any other change to the mod, so GitHub always has the process that the last release used.

Three folders lie side by side in the work folder, and the script finds them from its own place:

- **`kjk-movie-duels-mod`** is this repository. It holds the installers, the README players see on GitHub, and this `release` folder.
- **`kjk-rc3`** is the engine, on the branch `movie-duels-v026-rc3`. It is never pushed.
- **`releases`** holds one `v*` folder for each version, with its zip, `kjk.exe`, README, release notes, Discord post and commit message. It is not part of the repository, because the zips and `kjk.exe` are too large for Git. The older release folders hold the files that `release.py prepare` copies into a new release. Clean-ups of disk space must leave the whole `releases` folder in place.

The examples use mod version 2.8 on KJK v0.25.0. Put in the real numbers. Every command is run in this `release` folder.

## 1. Make the version's folder

```
python release.py prepare 2.8 0.25.0
```

This makes the folder `releases/v2.8` in the work folder. It copies the license files from the last release. It starts the README, the release notes, the Discord post and the commit message from the last release's. It also sets the launcher version and today's date in the mod repository's `install.ps1`.

## 2. Start the release build

Commit the engine's changes in `kjk-rc4` on the branch `force-crush` first. It is built on KJK v0.26.0. The branch `movie-duels-v026` in the same folder holds version 3.9. The branch `movie-duels-v026-rc4` in the same folder holds versions 3.7 and 3.8, on KJK v0.26.0-rc.4. The folder `kjk-rc3` and its branch `movie-duels-v026-rc3` hold the versions up to 3.6.1, on KJK v0.26.0-rc.3. The build still uses the target folder of `kjk-rc3`. The folder `kjk-v0260` and its branch `movie-duels-v0260` hold version 3.1, on KJK v0.26.0-rc.1. The folder `kjk-v0250` and its branch `movie-duels-v0250` hold versions 2.9 and 3.0. The older `kjk-v025` folder and its branch `movie-duels-v025` hold the versions up to 2.8.

Since KJK v0.26.0 the combat modes are features of their own. The release build turns on real-time combat, the classic KOTOR combat mode, the relay for online play, WebAssembly mods and the level editor's tools. The check step refuses a kjk.exe without real-time combat. Then:

```
python release.py build 2.8 0.25.0
```

The build takes about 60 minutes, so run it in the background and write the texts while it runs. It runs at normal priority. A game or another heavy program that runs at the same time makes it slower. It refuses to start if the engine is not on KJK v0.25.0, has changes that are not committed, or has lost one of the fixes in `fixes.txt`. The build makes four things: `kjk.exe`, `kjk-save-editor.exe` and a page of licences for each of them. It always builds without KJK's Steam feature. Otherwise `kjk.exe` would ask for `steam_api64.dll` and not start for players.

To see how far the build is:

```
python release.py status 2.8 0.25.0
```

## 3. Write the texts

- **`releases/v2.8/KJK-Movie-Duels/README.txt`.** Change the version numbers, and describe what is new. Keep it plain ASCII, with lines of at most 79 characters. Keep the Steam Deck path `Z:\home\deck\.local\...` with its backslash before `.local`.
- **`releases/v2.8/RELEASE-NOTES-2.8.md`.** Write the highlights, "New in version 2.8" and "Fixed in version 2.8". Keep the "How to update" ending and the `SHA_PLACEHOLDER` line.
- **`releases/v2.8/discord-post-v2.8.md`.** Write the Discord post. Only the user posts it.
- **`releases/v2.8/commit-message-2.8.txt`.** Its first line is "Version 2.8 on KJK v0.25.0". A short body follows.
- **The mod repository's `README.md`.** Add the new and fixed sections, change the KJK version, and add any new screenshots.

Follow the writing rules in `kjk-src/CLAUDE.md`. Titles are short names without colons, and every sentence says who does what.

When a new fix or feature was made for this release, add a line for it to `fixes.txt` in this folder. Then every later release checks that it is still there. The new lines are committed with the release.

## 4. Check while the build runs

```
python release.py check 2.8 0.25.0
```

Until the build is done, the only problem it reports is the missing `kjk.exe`. Fix everything else it lists.

## 5. Pack

When the build has finished:

```
python release.py pack 2.8 0.25.0
```

It copies `kjk.exe`, `kjk-save-editor.exe` and both pages of licences from the build and the installers from the mod repository, and runs every check. If anything is wrong, it packs nothing. Otherwise it builds `KJK-Movie-Duels-Mod.zip`, writes the zip's SHA-256 into the release notes and copies the zip into the mod repository.

Then start the program once from an empty folder and open Lightsaber Creation, to see that the game really starts.

## 6. Install on this PC

```
python release.py install 2.8 0.25.0
```

It never closes the game. If the game is running, it stops and changes nothing. The installer adds the version to the kjk launcher beside the older ones. The user selects it on the launcher's Versions page.

## 7. Publish

```
python release.py publish 2.8 0.25.0
```

This only checks and lists what would happen. It checks that the zip, the release notes and the mod repository agree. It also checks that the repository is the mod's own on its main branch, and that the release does not exist yet. Then it prints the commands and the files that would be committed.

Only with the user's go-ahead, run it again with `--confirmed`. It commits every change in the repository, including any change to this `release` folder, as `philippberk3l-ops` with the GitHub no-reply address, adds the Co-Authored-By line, pushes `main` and creates the GitHub release with the zip as its only file. It never pushes to KJK's own repository or the engine branch.

## What the checks cover

- The engine is on the right KJK version, on the mod's branch, with every change committed.
- Every fix and feature in `fixes.txt` is still in the code.
- The zip holds exactly the 10 files of a release, in their order.
- The installers are byte for byte the mod repository's.
- The batch files end their lines with CRLF. Every other file ends its lines with LF only, so `install.sh` runs on the Steam Deck. No file holds a stray carriage return.
- `install.sh` has no syntax errors.
- `install.ps1` names the right launcher version and a release date.
- `README.txt` is plain ASCII with lines of at most 79 characters. It names this version, the KJK version and the launcher version, and it keeps the Steam Deck path with its backslash.
- A save that the last published version of the mod wrote loads exactly, not only its story. Test this with `kjk.exe save migrate --out NEW.kjkv OLD.kjkv` before the final build. If it fails, add the published version to `PRERELEASES` in `crates/sim/src/snapshot.rs`.
- `kjk.exe` is the one the last build made. It does not name `steam_api64.dll`, and run from an empty folder, it reports the right KJK version.
- The release notes and the Discord post have no titles with colons and no leftover TODO. The notes name the KJK version, and the post links to this release.
- The mod repository's README names the KJK version.
