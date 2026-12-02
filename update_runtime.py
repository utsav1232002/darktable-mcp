"""Check and stage a newer stable darktable runtime for the two local MCPs."""

import argparse
import errno
import json
import msvcrt
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile


HERE = Path(__file__).resolve().parent
PERSONAL = HERE
STATE = HERE / ".runtime-updates"
RELEASE_API = "https://api.github.com/repos/darktable-org/darktable/releases/latest"
RELEASE_DOWNLOADS = "https://github.com/darktable-org/darktable/releases/download"
UNPACKER_URL = "https://github.com/UserUnknownFactor/innoextract_win/releases/download/670/innoextract670.zip"
UNPACKER_SHA256 = "79b69b9b1fcd98f42ccd4b245efdf6a03bcfb674ba6af482f5a46891c9ed4d14"
BASE_VERSION = (5, 7, 0)
CHECK_INTERVAL = 24 * 60 * 60
PACK_NAME = re.compile(r"\d+\.\d+\.\d+-[a-f0-9]{12}")
PACK_FILES = ("official/bin/darktable-mcp.exe", "official/share/darktable/mcp_tools.json",
              "personal/bin/darktable-personal.exe", "personal/bin/darktable.exe", "personal/bin/SDL3.dll",
              "personal/share/darktable/mcp_tools.json")


def read_json(path):
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError):
        return {}


def write_json(path, value):
    with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False, mode="w", encoding="utf-8") as file:
        pending = Path(file.name)
        json.dump(value, file, indent=2)
    try:
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)


def active_pack():
    name = read_json(STATE / "active.json").get("pack")
    if not isinstance(name, str) or not PACK_NAME.fullmatch(name):
        return None
    pack = STATE / "versions" / name
    return pack if all((pack / item).is_file() for item in PACK_FILES) else None


def runtime_for(variant, fallback):
    """Read the published pair and request a background check without waiting for it."""
    pack = active_pack()
    try:
        if os.environ.get("DARKTABLE_MCP_NO_UPDATE") != "1" and check_due():
            STATE.mkdir(exist_ok=True)
            with (STATE / "update.log").open("ab") as log:
                subprocess.Popen([sys.executable, str(Path(__file__).resolve())], stdin=subprocess.DEVNULL,
                                 stdout=log, stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
    except OSError as exc:
        print(f"Darktable update check could not start: {exc}", file=sys.stderr)
    return pack / variant if pack else fallback


def check_due():
    stamp = read_json(STATE / "status.json").get("checked_at", 0)
    return not isinstance(stamp, (int, float)) or not 0 <= time.time() - stamp < CHECK_INTERVAL


def latest_stable():
    request = urllib.request.Request(RELEASE_API, headers={
        "Accept": "application/vnd.github+json", "User-Agent": "darktable-local-mcp-updater",
    })
    with urllib.request.urlopen(request, timeout=15) as response:
        release = json.load(response)
    tag = release.get("tag_name", "")
    match = re.fullmatch(r"release-(\d+\.\d+\.\d+)", tag)
    if not match or release.get("draft") or release.get("prerelease"):
        raise ValueError("Expected a stable darktable release from GitHub")
    return match[1], release


def release_asset(release, name):
    assets = [item for item in release["assets"] if item["name"] == name]
    if len(assets) != 1:
        raise ValueError(f"Expected exactly one official release asset named {name}")
    asset = assets[0]
    url = f"{RELEASE_DOWNLOADS}/{release['tag_name']}/{name}"
    checksum = asset.get("digest") or ""
    if asset["browser_download_url"] != url or not re.fullmatch(r"sha256:[a-f0-9]{64}", checksum):
        raise ValueError(f"No verified SHA-256 asset URL for {name}")
    return url, checksum.removeprefix("sha256:")


def prepare_pair(stage, installer, archive, unpacker, build):
    subprocess.run([str(unpacker), "--silent", "--output-dir", str(stage / "extracted"), str(installer)],
                   check=True, timeout=180)
    pair = stage / "pair"
    pair.mkdir()
    official = pair / "official"
    personal = pair / "personal"
    (stage / "extracted/app").rename(official)
    for required in ("bin/darktable.exe", "bin/darktable-mcp.exe", "bin/.debug/darktable-mcp.exe.dbg",
                     "share/darktable/mcp_tools.json"):
        if not (official / required).is_file():
            raise ValueError(f"The official installer is missing {required}")
    shutil.copytree(official, personal)
    source = stage / "source"
    build.extract_source(archive, source)
    if not (build.SDK / "bin/gcc.exe").is_file():
        build.prepare_sdk()
    build.build_frontend(source, personal, stage)
    return pair


def test_pair(pair):
    tests = PERSONAL / "tests"
    subprocess.run([sys.executable, str(tests / "check_official_runtime.py"),
                    str(pair / "official/bin/darktable-mcp.exe"), str(pair / "personal")], check=True, timeout=150)
    env = {**os.environ, "DARKTABLE_PERSONAL_QA_ENGINE": str(pair / "personal/bin/darktable-personal.exe")}
    subprocess.run([sys.executable, str(tests / "test_native_blend.py")], env=env, check=True, timeout=150)


def install_pair(version, release):
    sys.path.insert(0, str(PERSONAL / "native"))
    import build

    installer_name = f"darktable-{version}-win64.exe"
    source_name = f"darktable-{version}.tar.xz"
    installer_url, installer_digest = release_asset(release, installer_name)
    source_url, source_digest = release_asset(release, source_name)
    name = f"{version}-{installer_digest[:12]}"
    versions = STATE / "versions"
    versions.mkdir(exist_ok=True)
    destination = versions / name
    if not destination.exists():
        with tempfile.TemporaryDirectory(dir=STATE, prefix="stage-") as directory:
            stage = Path(directory)
            print(f"Staging darktable {version}", flush=True)
            downloads = STATE / "downloads"
            installer = downloads / f"{installer_digest[:12]}-{installer_name}"
            archive = downloads / f"{source_digest[:12]}-{source_name}"
            unpacker = downloads / "innoextract670.zip"
            build.download(installer_url, installer, installer_digest)
            build.download(source_url, archive, source_digest)
            build.download(UNPACKER_URL, unpacker, UNPACKER_SHA256)
            with zipfile.ZipFile(unpacker) as files:
                files.extractall(stage / "unpacker", ["innoextract.exe", "libbz2-1.dll"])
            pair = prepare_pair(stage, installer, archive, stage / "unpacker/innoextract.exe", build)
            test_pair(pair)
            pair.rename(destination)
    if not all((destination / item).is_file() for item in PACK_FILES):
        raise ValueError(f"The staged runtime is incomplete at {destination}")
    write_json(STATE / "active.json", {"pack": name})
    print(f"Activated darktable {version} for future MCP launches", flush=True)


def check(force):
    STATE.mkdir(exist_ok=True)
    with (STATE / "update.lock").open("a+b") as lock:
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as exc:
            if exc.errno != errno.EACCES:
                raise
            print("A darktable update check is in progress", flush=True)
            return 0
        if not force and not check_due():
            return 0
        status = {"checked_at": time.time(), "result": "checking"}
        write_json(STATE / "status.json", status)
        try:
            version, release = latest_stable()
            status["latest_stable"] = version
            pack = active_pack()
            current = tuple(map(int, pack.name.split("-")[0].split("."))) if pack else BASE_VERSION
            if tuple(map(int, version.split("."))) <= current:
                status["result"] = "no newer stable release"
            else:
                install_pair(version, release)
                status["result"] = "activated"
        except Exception as exc:
            status.update(result="kept existing runtime", error=str(exc))
            print(f"Darktable update deferred: {exc}", flush=True)
            return 1
        finally:
            write_json(STATE / "status.json", status)
        print(json.dumps(status), flush=True)
        return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="check immediately instead of using the daily interval")
    mode.add_argument("--status", action="store_true", help="show the active runtime and latest check")
    args = parser.parse_args()
    if args.status:
        pack = active_pack()
        status = read_json(STATE / "status.json")
        print(json.dumps({"active": pack.name if pack else "bundled 5.7.0+2285", **status}, indent=2))
        return 0
    return check(args.check)


if __name__ == "__main__":
    sys.exit(main())
