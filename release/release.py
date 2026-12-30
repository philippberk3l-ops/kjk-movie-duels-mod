"""Builds, checks, packs, installs and publishes a release of the KJK
Movie Duels Mod.

Do not delete this file. Every update of the mod is released with it, and
RELEASING.md depends on it. It lives in the mod's Git repository, in the
folder "release", so every change to the update process is committed with
the mod. Clean-ups of disk space must leave the work folder's "releases"
folder in place, because it holds the files of every earlier release.

Run it from any folder with Python 3. The first number is the mod's
version, and the second is the KJK version it is built on, without the "v":

    python release.py prepare 2.8 0.25.0   make the version's folder
    python release.py build 2.8 0.25.0     run the release build
    python release.py status 2.8 0.25.0    show how far the build is
    python release.py check 2.8 0.25.0     run every check, change nothing
    python release.py pack 2.8 0.25.0      check, then build the zip
    python release.py install 2.8 0.25.0   install on this PC
    python release.py publish 2.8 0.25.0   check that publishing is safe

RELEASING.md beside this script describes each step.

"publish" only checks and prints the commands. With --confirmed, given
only after the user's go-ahead, it commits and pushes the mod repository
and creates the GitHub release. "install" never closes the game. It stops
if the game is running.
"""

import datetime
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

# This script is in the mod repository's "release" folder. The mod
# repository, the engine and the "releases" folder lie side by side in one
# work folder. The "releases" folder holds each version's files, the zips
# and kjk.exe among them, and is not part of the repository, because those
# files are too large for Git.
MOD_REPO = Path(__file__).resolve().parent.parent
WORK = MOD_REPO.parent
RELEASES = WORK / "releases"
INSTALLERS = MOD_REPO / "installer"
# Each KJK version gets an engine folder and branch of its own, so the older
# folders keep their branches. Version 2.9 moved to KJK v0.25.0, and the
# release after 3.0 moves to KJK v0.26.0. Version 3.1 was built on
# v0.26.0-rc.1, versions up to 3.6.1 on v0.26.0-rc.3, and versions 3.7 and
# 3.8 on v0.26.0-rc.4. Version 3.9 is on the final v0.26.0. It has a branch
# of its own in the folder kjk-rc4, and still builds into kjk-rc3's target
# folder. Version 4.0 is on the same KJK version, on the branch force-crush.
ENGINE = WORK / "kjk-rc4"
BRANCH = "force-crush"
# The release build has a target folder of its own, so builds that other
# work starts in kjk-v023's target folder never overwrite its kjk.exe.
TARGET = WORK / "kjk-rc3" / "target"
DIST_EXE = TARGET / "dist" / "kjk.exe"
# KJK's save editor, built from the same code with KJK's own profile for it.
EDITOR_EXE = TARGET / "dist-editor" / "kjk-save-editor.exe"
EDITOR_PAGE = "THIRD-PARTY-LICENSES-save-editor.html"
BUILD_LOG = RELEASES / "build.log"
FIXES = MOD_REPO / "release" / "fixes.txt"
# Without --no-default-features, kjk.exe asks for steam_api64.dll. Since KJK
# v0.26.0 the combat modes are features of their own, so the build names
# them. These are the features of KJK's own players' build without Steam:
# combat-action is the real-time combat, combat-rtwp the classic KOTOR
# combat mode, relay the online play through KJK's relay, wasm-mods the mods
# KJK loads as WebAssembly, and editor_tools the level editor's bake and try
# buttons. Without combat-action, kjk.exe has no real-time combat at all.
FEATURES = ["fsr", "combat-action", "combat-rtwp", "relay", "wasm-mods", "editor_tools"]
BUILD = ["cargo", "build", "--profile", "dist", "-p", "launcher", "--no-default-features", "--features", ",".join(FEATURES)]
# The save editor is a cargo run of its own, as in KJK's own release, so its
# features never touch kjk.exe. It is built first, because it is quick.
BUILD_EDITOR = ["cargo", "build", "--profile", "dist-editor", "-p", "save_editor"]
# Each program has a page with the licences of the code it is built from.
LICENCES = ["cargo", "about", "generate", "--locked", "--fail", "-c", "about.toml", "-m"]
GAME_PAGE = "THIRD-PARTY-LICENSES.html"
PAGES = [
    LICENCES + ["crates/save_editor/Cargo.toml", "about.hbs", "-o", str(TARGET / "dist-editor" / EDITOR_PAGE)],
    LICENCES + ["crates/launcher/Cargo.toml", "--no-default-features", "--features", ",".join(FEATURES), "about.hbs", "-o", str(TARGET / "dist-editor" / GAME_PAGE)],
]
# About how long a release build takes, for "status".
BUILD_MINUTES = 60

# The mod's own GitHub repository. Nothing is ever pushed anywhere else.
REPO = "philippberk3l-ops/kjk-movie-duels-mod"
AUTHOR = ("philippberk3l-ops", "philippberk3l-ops@users.noreply.github.com")
CO_AUTHOR = "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"

ZIP_NAME = "KJK-Movie-Duels-Mod.zip"
FOLDER_NAME = "KJK-Movie-Duels"
PLACEHOLDER = "SHA_PLACEHOLDER"

# The files in the zip, in this order.
FILES = [
    "Install.bat",
    "install.ps1",
    "install.sh",
    "kjk-save-editor.exe",
    "kjk.exe",
    "LICENSE.txt",
    "NOTICE.txt",
    "README.txt",
    EDITOR_PAGE,
    "THIRD-PARTY-LICENSES.html",
    "Uninstall.bat",
    "uninstall.ps1",
]
# The installers, copied from the mod repository so that the zip and the
# repository never differ.
FROM_REPO = ["Install.bat", "install.ps1", "install.sh", "Uninstall.bat", "uninstall.ps1"]
# Files copied unchanged from the last release by "prepare".
CARRIED = ["LICENSE.txt", "NOTICE.txt"]


def folder_of(version):
    return RELEASES / f"v{version}"


def notes_of(version):
    return folder_of(version) / f"RELEASE-NOTES-{version}.md"


def discord_of(version):
    return folder_of(version) / f"discord-post-v{version}.md"


def message_of(version):
    return folder_of(version) / f"commit-message-{version}.txt"


def launcher_version(version, kjk):
    """The version name the kjk launcher shows, such as
    0.25.0-movie-duels.2.7. It is KJK's version without its pre-release
    part, and the mod's version."""
    return f"{kjk.split('-')[0]}-movie-duels.{version}"


def run(args, cwd=None, check=True):
    # Windows tools answer in the system's language and code page, so bytes
    # that are not UTF-8 are replaced rather than failing the read.
    done = subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and done.returncode:
        sys.exit(f"{' '.join(map(str, args))} failed:\n{done.stdout}{done.stderr}")
    return done


def version_key(path):
    return tuple(int(part) for part in path.name[1:].split("."))


def last_release(version):
    """The newest release folder before `version` that holds a zip."""
    older = [
        p
        for p in RELEASES.glob("v*")
        if p.is_dir() and (p / ZIP_NAME).exists() and version_key(p) < version_key(folder_of(version))
    ]
    if not older:
        sys.exit("No earlier release with a zip was found in the releases folder.")
    return max(older, key=version_key)


def prepare(version, kjk):
    folder = folder_of(version) / FOLDER_NAME
    if folder.exists():
        sys.exit(f"{folder} already exists. Nothing was changed.")
    last = last_release(version)
    print(f"Starting v{version} from {last.name}.")
    folder.mkdir(parents=True)
    for name in CARRIED + ["README.txt"]:
        shutil.copy2(last / FOLDER_NAME / name, folder / name)
    for old, new in [
        (next(last.glob("RELEASE-NOTES-*.md"), None), notes_of(version)),
        (next(last.glob("discord-post-*.md"), None), discord_of(version)),
        (next(last.glob("commit-message-*.txt"), None), message_of(version)),
    ]:
        if old:
            text = old.read_text(encoding="utf-8")
            text = re.sub(r"`[0-9a-f]{64}`", f"`{PLACEHOLDER}`", text)
            new.write_text(text, encoding="utf-8", newline="\n")
    # The two lines of install.ps1 that name this release for the launcher.
    script = INSTALLERS / "install.ps1"
    text = script.read_bytes().decode("utf-8")
    today = datetime.date.today().isoformat()
    text, n1 = re.subn(
        r"\$launcherVersion = '[^']*'",
        f"$launcherVersion = '{launcher_version(version, kjk)}'",
        text,
    )
    text, n2 = re.subn(r"\$released = '[^']*'", f"$released = '{today}T12:00:00Z'", text)
    if n1 != 1 or n2 != 1:
        sys.exit("install.ps1 no longer has one $launcherVersion line and one $released line.")
    script.write_bytes(text.encode("utf-8"))
    print(f"install.ps1 now names launcher version {launcher_version(version, kjk)}.")
    print("Start the build now (step 2 of RELEASING.md), then rewrite the texts while it runs.")


def build(version, kjk):
    """Runs the release build at normal priority, and writes its
    output into build.log."""
    problems = engine_problems(kjk)
    if problems:
        sys.exit("The build was not started:\n" + "\n".join(f"- {p}" for p in problems))
    env = dict(os.environ, CARGO_TARGET_DIR=str(TARGET))
    (TARGET / "dist-editor").mkdir(parents=True, exist_ok=True)
    started = time.time()
    with open(BUILD_LOG, "w", encoding="utf-8") as log:
        log.write(f"started {datetime.datetime.now():%H:%M:%S}\n")
        log.flush()
        flags = 0x20 if os.name == "nt" else 0  # NORMAL_PRIORITY_CLASS
        code = 0
        for command in (*PAGES, BUILD_EDITOR, BUILD):
            code = subprocess.call(command, cwd=ENGINE, env=env, stdout=log, stderr=subprocess.STDOUT, creationflags=flags)
            if code:
                break
        log.write(f"finished {datetime.datetime.now():%H:%M:%S} with exit code {code}\n")
    print(f"The build ended with exit code {code} after {(time.time() - started) / 60:.0f} minutes.")
    sys.exit(code)


def status(version, kjk):
    """How far the release build is, from build.log and the running
    compilers."""
    if not BUILD_LOG.exists():
        sys.exit("No build has been started with release.py build.")
    lines = BUILD_LOG.read_text(encoding="utf-8", errors="replace").splitlines()
    started = next((l.split()[1] for l in lines if l.startswith("started ")), None)
    finished = next((l for l in lines if l.startswith("finished ")), None)
    crates = [l.split()[1] for l in lines if l.strip().startswith("Compiling ")]
    print(f"Started at {started}. {len(crates)} crates compiled so far.")
    if crates:
        print(f"Last crate started: {crates[-1]}.")
    if finished:
        print(f"The build {finished}.")
        return
    if started:
        begun = datetime.datetime.combine(datetime.date.today(), datetime.time.fromisoformat(started))
        minutes = (datetime.datetime.now() - begun).total_seconds() / 60
        share = min(0.95, minutes / BUILD_MINUTES)
        bar = "#" * int(share * 30) + "-" * (30 - int(share * 30))
        print(f"Running for {minutes:.0f} minutes, of about {BUILD_MINUTES}. [{bar}]")
    if os.name == "nt":
        tasks = run(["tasklist", "/FI", "IMAGENAME eq rustc.exe", "/FO", "CSV", "/NH"], check=False).stdout
        for row in tasks.strip().splitlines():
            if "rustc" in row:
                print(f"Compiler running, memory {row.split(',')[-1].strip('\"')}.")


def engine_problems(kjk):
    """Whether the engine checkout is the one the release names."""
    problems = []
    described = run(["git", "describe", "--tags"], cwd=ENGINE, check=False).stdout.strip()
    if not described.startswith(f"v{kjk}"):
        problems.append(f"{ENGINE.name} is at {described}, not on KJK v{kjk}.")
    changed = run(["git", "status", "--short", "--untracked-files=no"], cwd=ENGINE, check=False).stdout.strip()
    if changed:
        problems.append(f"{ENGINE.name} has changes that are not committed. Commit them before the build.")
    branch = run(["git", "branch", "--show-current"], cwd=ENGINE, check=False).stdout.strip()
    if branch != BRANCH:
        problems.append(f"{ENGINE.name} is on branch {branch}, not on the mod's branch {BRANCH}.")
    # Every fix and feature in fixes.txt must still be in the code.
    for line in FIXES.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        path, word, what = (part.strip() for part in line.split("|", 2))
        source = ENGINE / path
        if not source.exists() or word not in source.read_text(encoding="utf-8", errors="replace"):
            problems.append(f"The code lost a fix: {what} ({word} in {path}).")
    return problems


def text_problems(name, text):
    """The writing rules for players' texts: no title with a colon, no
    leftover placeholder words."""
    problems = []
    for line in text.splitlines():
        title = line.startswith("#") or (line.startswith("**") and line.rstrip().endswith("**"))
        if title and ":" in line:
            problems.append(f"{name} has a title with a colon: {line.strip()}")
    for word in ["TODO", "TBD", "XXX"]:
        if word in text:
            problems.append(f"{name} still contains {word}.")
    return problems


def check(version, kjk):
    """Every check, as a list of problems. An empty list means the folder
    is ready to pack."""
    problems = []
    bad = problems.append
    folder = folder_of(version) / FOLDER_NAME
    want = launcher_version(version, kjk)

    problems += engine_problems(kjk)

    on_disk = sorted(p.name for p in folder.iterdir()) if folder.exists() else []
    if sorted(FILES) != on_disk:
        missing = sorted(set(FILES) - set(on_disk))
        extra = sorted(set(on_disk) - set(FILES))
        bad(f"The folder is missing {missing} and has extra {extra}.")
        return problems

    # The installers must be the repository's, byte for byte.
    for name in FROM_REPO:
        if (folder / name).read_bytes() != (INSTALLERS / name).read_bytes():
            bad(f"{name} differs from the mod repository's copy.")

    # Line endings. The batch files need CRLF for cmd.exe. install.sh must
    # be LF only, or bash on the Steam Deck fails on its first line. No
    # file may hold a carriage return without a line feed.
    for name in FILES:
        if name.endswith((".exe", ".html")):
            continue
        data = (folder / name).read_bytes()
        crlf, lf = data.count(b"\r\n"), data.count(b"\n")
        if data.count(b"\r") != crlf:
            bad(f"{name} holds a carriage return without a line feed.")
        if name.endswith(".bat") and crlf != lf:
            bad(f"{name} must end every line with CRLF.")
        if not name.endswith(".bat") and crlf:
            bad(f"{name} must end its lines with LF only.")
    if shutil.which("bash"):
        done = run(["bash", "-n", str(folder / "install.sh")], check=False)
        if done.returncode:
            bad(f"install.sh has a syntax error: {done.stderr.strip()}")

    # The launcher entry: the version the kjk launcher shows, and the date
    # it sorts it by.
    ps1 = (folder / "install.ps1").read_text(encoding="utf-8")
    if f"$launcherVersion = '{want}'" not in ps1:
        bad(f"install.ps1 does not name launcher version {want}.")
    if not re.search(r"\$released = '\d{4}-\d\d-\d\dT12:00:00Z'", ps1):
        bad("install.ps1 has no release date in the form 2026-12-07T12:00:00Z.")

    # The README players read. Plain ASCII, lines of at most 79 characters,
    # this version's numbers, and the Steam Deck path with its backslash
    # before .local, which Wine's folder window needs.
    readme = (folder / "README.txt").read_bytes()
    if any(byte > 127 for byte in readme):
        bad("README.txt holds characters that are not plain ASCII.")
    text = readme.decode("utf-8", "replace")
    for number, line in enumerate(text.split("\n"), 1):
        if len(line) > 79:
            bad(f"README.txt line {number} is {len(line)} characters long. The limit is 79.")
    for needed in [f"v{version}", f"v{kjk}", want, r"Z:\home\deck\.local"]:
        if needed not in text:
            bad(f"README.txt does not mention {needed}.")

    # The program. It must not ask for steam_api64.dll, and its version
    # must be the KJK version the release names. It is run from an empty
    # folder, as on a player's first start.
    exe = folder / "kjk.exe"
    program = exe.read_bytes()
    if b"steam_api64" in program:
        bad("kjk.exe names steam_api64.dll. Build it with --no-default-features.")
    # A build with real-time combat names the combat_action crate's source
    # files in its error messages. A build without it has no real-time
    # combat at all.
    if b"combat_action" not in program:
        bad(f"kjk.exe has no real-time combat. Build it with --features {','.join(FEATURES)}.")
    with tempfile.TemporaryDirectory() as empty:
        try:
            done = subprocess.run([str(exe), "--version"], cwd=empty, capture_output=True, text=True, timeout=60)
            if f"kjk v{kjk} " not in done.stdout + " ":
                bad(f"kjk.exe --version says {done.stdout.strip()!r}, not KJK v{kjk}.")
        except (OSError, subprocess.TimeoutExpired) as error:
            bad(f"kjk.exe --version did not run: {error}")
    for built, name in ((DIST_EXE, "kjk.exe"), (EDITOR_EXE, "kjk-save-editor.exe")):
        if built.exists() and built.read_bytes() != (folder / name).read_bytes():
            bad(f"{name} in the folder is not the one the last release build made.")
    # The save editor must start, and must be the one for this KJK version.
    try:
        done = subprocess.run([str(folder / "kjk-save-editor.exe"), "--help"], capture_output=True, text=True, timeout=60)
        if done.returncode or "kjk-save-editor --import" not in done.stdout:
            bad(f"kjk-save-editor.exe --help did not answer: {done.stdout.strip()[:200]!r}")
    except (OSError, subprocess.TimeoutExpired) as error:
        bad(f"kjk-save-editor.exe did not run: {error}")

    # The texts players read.
    notes = notes_of(version)
    if not notes.exists():
        bad(f"{notes.name} is missing.")
    else:
        notes_text = notes.read_text(encoding="utf-8")
        problems += text_problems(notes.name, notes_text)
        if f"KJK v{kjk}" not in notes_text:
            bad(f"{notes.name} does not name KJK v{kjk}.")
        if PLACEHOLDER not in notes_text and not re.search(r"`[0-9a-f]{64}`", notes_text):
            bad(f"{notes.name} has no line for the zip's SHA-256.")
    post = discord_of(version)
    if not post.exists():
        bad(f"{post.name} is missing. Write the Discord post's text.")
    else:
        post_text = post.read_text(encoding="utf-8")
        problems += text_problems(post.name, post_text)
        if f"/releases/tag/v{version}" not in post_text:
            bad(f"{post.name} does not link to the v{version} release.")
    md = (MOD_REPO / "README.md").read_text(encoding="utf-8")
    if f"v{kjk}" not in md:
        bad(f"The mod repository's README.md does not mention KJK v{kjk}.")
    return problems


def report(problems, action):
    if problems:
        print(f"{action}, because of {len(problems)} problems:")
        for problem in problems:
            print(f"- {problem}")
        sys.exit(1)


def pack(version, kjk):
    release = folder_of(version)
    folder = release / FOLDER_NAME
    for built in (DIST_EXE, EDITOR_EXE, EDITOR_EXE.with_name(EDITOR_PAGE), EDITOR_EXE.with_name(GAME_PAGE)):
        if not built.exists():
            sys.exit(f"{built} does not exist. Run the release build first.")
        shutil.copy2(built, folder / built.name)
    for name in FROM_REPO:
        shutil.copy2(INSTALLERS / name, folder / name)
    report(check(version, kjk), "Nothing was packed")

    out = release / ZIP_NAME
    tmp = out.with_suffix(".zip.tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in FILES:
            z.write(folder / name, f"{FOLDER_NAME}/{name}")
    with zipfile.ZipFile(tmp) as z:
        if z.testzip() is not None or [i.filename for i in z.infolist()] != [f"{FOLDER_NAME}/{n}" for n in FILES]:
            sys.exit("The new zip failed its own test. Nothing was replaced.")
    tmp.replace(out)
    digest = hashlib.sha256(out.read_bytes()).hexdigest()

    notes = notes_of(version)
    text = notes.read_text(encoding="utf-8").replace(PLACEHOLDER, digest)
    text = re.sub(r"(SHA-256 of `KJK-Movie-Duels-Mod.zip`: )`[0-9a-f]{64}`", rf"\1`{digest}`", text)
    notes.write_text(text, encoding="utf-8", newline="\n")
    shutil.copy2(out, MOD_REPO / ZIP_NAME)
    print(f"{out} is {out.stat().st_size} bytes.")
    print(f"SHA-256 {digest}, written into {notes.name}.")
    print("The zip is copied into the mod repository. Continue with RELEASING.md, step 6.")


def game_running():
    if os.name != "nt":
        return False
    tasks = run(["tasklist", "/FI", "IMAGENAME eq kjk.exe", "/FO", "CSV", "/NH"], check=False).stdout
    return "kjk.exe" in tasks.lower()


def install(version, kjk):
    """Runs the version's install.ps1 on this PC. It never closes the game.
    If the game is running, it stops and changes nothing."""
    if game_running():
        sys.exit("KJK is running. Close the game first. Nothing was installed.")
    script = folder_of(version) / FOLDER_NAME / "install.ps1"
    code = subprocess.call(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)])
    sys.exit(code)


def publish_problems(version, kjk):
    problems = check(version, kjk)
    bad = problems.append
    zip_path = folder_of(version) / ZIP_NAME
    if not zip_path.exists():
        bad("The zip has not been packed yet.")
        return problems
    data = zip_path.read_bytes()
    if (MOD_REPO / ZIP_NAME).read_bytes() != data:
        bad("The zip in the mod repository is not this release's zip.")
    digest = hashlib.sha256(data).hexdigest()
    if digest not in notes_of(version).read_text(encoding="utf-8"):
        bad("The release notes do not hold the zip's SHA-256.")
    # Push only to the mod's own repository, from its main branch.
    origin = run(["git", "remote", "get-url", "origin"], cwd=MOD_REPO, check=False).stdout.strip()
    if REPO not in origin:
        bad(f"The mod repository's origin is {origin}, not {REPO}.")
    branch = run(["git", "branch", "--show-current"], cwd=MOD_REPO, check=False).stdout.strip()
    if branch != "main":
        bad(f"The mod repository is on branch {branch}, not main.")
    if not message_of(version).exists():
        bad(f"{message_of(version).name} is missing. Write the commit message.")
    else:
        message = message_of(version).read_text(encoding="utf-8")
        if not message.startswith(f"Version {version} on KJK v{kjk}\n"):
            bad(f"The commit message must start with the title 'Version {version} on KJK v{kjk}'.")
    tag = run(["gh", "release", "view", f"v{version}", "--repo", REPO], check=False)
    if tag.returncode == 0:
        bad(f"The release v{version} already exists on GitHub.")
    return problems


def publish(version, kjk, confirmed):
    report(publish_problems(version, kjk), "Not ready to publish")
    message = message_of(version)
    notes = notes_of(version)
    name, email = AUTHOR
    commands = [
        ["git", "add", "-A"],
        ["git", "-c", f"user.name={name}", "-c", f"user.email={email}", "commit", "-F", str(message)],
        ["git", "push", "origin", "main"],
        ["gh", "release", "create", f"v{version}", ZIP_NAME, "--repo", REPO, "--target", "main",
         "--title", f"KJK Movie Duels Mod v{version}", "--notes-file", str(notes)],
    ]
    if not confirmed:
        print("Every check passed. With the user's go-ahead, run again with --confirmed.")
        print("It would run these commands in the mod repository:")
        for command in commands:
            print("  " + " ".join(command))
        print("\nThese files would be committed:")
        print(run(["git", "status", "--short"], cwd=MOD_REPO).stdout)
        return
    text = message.read_text(encoding="utf-8")
    if CO_AUTHOR not in text:
        message.write_text(text.rstrip("\n") + f"\n\n{CO_AUTHOR}\n", encoding="utf-8", newline="\n")
    for command in commands:
        print("> " + " ".join(command))
        print(run(command, cwd=MOD_REPO).stdout)
    print(f"Published: https://github.com/{REPO}/releases/tag/v{version}")


def main():
    commands = ("prepare", "build", "status", "check", "pack", "install", "publish")
    args = [a for a in sys.argv[1:] if a != "--confirmed"]
    if len(args) != 3 or args[0] not in commands:
        sys.exit(__doc__)
    command, version, kjk = args[0], args[1], args[2].lstrip("v")
    if command == "check":
        problems = check(version, kjk)
        for problem in problems:
            print(f"- {problem}")
        print("Every check passed." if not problems else f"{len(problems)} problems.")
        sys.exit(1 if problems else 0)
    if command == "publish":
        publish(version, kjk, "--confirmed" in sys.argv)
        return
    {"prepare": prepare, "build": build, "status": status, "pack": pack, "install": install}[command](version, kjk)


if __name__ == "__main__":
    main()
