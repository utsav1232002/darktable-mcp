"""Launch the personal Windows MCP, or open an edited RAW in its matching darktable GUI."""

import argparse
import csv
import errno
import itertools
import msvcrt
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET

from mcp_lighting import run_mcp
from update_runtime import runtime_for


def reserve_catalog(host_dir):
    # darktable locks both library.db and data.db. Simultaneous chats each need a profile.
    for index in itertools.count(1):
        profile = host_dir / f"profile-{index}"
        profile.mkdir(parents=True, exist_ok=True)
        marker = profile / ".in-use"
        try:
            fd = os.open(marker, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_TEMPORARY)
        except FileExistsError:
            continue
        except PermissionError:
            if marker.exists():
                continue
            raise
        return profile, fd


def version_sidecar(photo, version):
    return photo.with_name(f"{photo.stem}_{version:02d}{photo.suffix}.xmp")


def publish_grade(photo, grade):
    data = grade.read_bytes()
    namespace = "{http://darktable.sf.net/}"
    if not any(namespace + "history_end" in entry.attrib for entry in ET.fromstring(data).iter()):
        raise ValueError(f"No darktable history in {grade}")

    pattern = re.compile(rf"{re.escape(photo.stem)}_([0-9]{{2,4}}){re.escape(photo.suffix)}\.xmp", re.IGNORECASE)
    versions = [int(match[1]) for entry in photo.parent.iterdir() if (match := pattern.fullmatch(entry.name))]
    first = max(versions, default=0) + 1
    with tempfile.NamedTemporaryFile(dir=photo.parent, suffix=".tmp", delete=False) as pending:
        temporary = Path(pending.name)
    try:
        temporary.write_bytes(data)
        for version in range(first, 10000):
            try:
                # On Windows, rename is atomic and fails if the destination already exists.
                temporary.rename(version_sidecar(photo, version))
            except FileExistsError:
                continue
            return version
    finally:
        temporary.unlink(missing_ok=True)
    raise ValueError(f"No available darktable version number beside {photo}")


def open_version(args, process_options, scratch, photo, version, sidecar):
    with tempfile.TemporaryDirectory(dir=scratch) as handoff:
        status = Path(handoff) / "status"
        env = {
            **os.environ,
            "DARKTABLE_EDITOR_RAW": photo.as_posix(),
            "DARKTABLE_EDITOR_VERSION": str(version),
            "DARKTABLE_EDITOR_SCRIPT": Path(__file__).with_name("editor.lua").resolve().as_posix(),
            "DARKTABLE_EDITOR_STATUS": status.as_posix(),
        }
        args += ["--conf", "ui_last/grouping=FALSE", "--conf", "plugins/lighttable/act_on=FALSE",
                 "--luacmd", 'dofile(os.getenv("DARKTABLE_EDITOR_SCRIPT"))']
        with (scratch / "editor.log").open("wb") as log:
            editor = subprocess.Popen(args, **process_options, env=env,
                                      stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
        deadline = time.monotonic() + 40
        while time.monotonic() < deadline:
            if status.is_file():
                result = status.read_text(encoding="utf-8").strip()
                if result == "ready":
                    print(f"Opened darktable Darkroom on version {version}: {sidecar}", flush=True)
                    return 0
                if result:
                    raise ValueError(result)
            if editor.poll() is not None:
                raise ValueError(f"darktable exited with code {editor.returncode}; see {scratch / 'editor.log'}")
            time.sleep(0.2)
    raise ValueError(f"darktable did not confirm version {version} within 40 seconds; see {scratch / 'editor.log'}")


def launch_editor(args, process_options, scratch, photo, version, sidecar):
    # Serialize handoffs even when callers use different private catalog roots.
    state_dir = Path(os.environ["LOCALAPPDATA"]) / "darktable-personal"
    state_dir.mkdir(parents=True, exist_ok=True)
    with (state_dir / "editor-launch.lock").open("a+b") as lock:
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as exc:
            if exc.errno != errno.EACCES:
                raise
            print("Darktable launch deferred. Another editor handoff is in progress.", flush=True)
            return 0

        tasklist = Path(os.environ["SystemRoot"]) / "System32" / "tasklist.exe"
        running = subprocess.run(
            [str(tasklist), "/FI", "IMAGENAME eq darktable.exe", "/FO", "CSV", "/NH"],
            check=True, capture_output=True, text=True, errors="replace", timeout=10,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        if any(row and row[0].lower() == "darktable.exe" for row in csv.reader(running.stdout.splitlines())):
            print("Darktable launch deferred. A darktable editor is already open.", flush=True)
            return 0

        if not (Path(args[0]).parent / "SDL3.dll").is_file():
            raise ValueError("The bundled editor needs SDL3.dll. Repair the personal runtime before opening it.")
        if version is None:
            return subprocess.run(args, **process_options).returncode
        return open_version(args, process_options, scratch, photo, version, sidecar)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", nargs="?", choices=("local", "codex", "antigravity"), default="local")
    parser.add_argument("--open-editor", type=Path, metavar="RAW", help="open a RAW in the matching darktable GUI")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--grade-xmp", type=Path, metavar="XMP", help="create and open a new numbered version with this finished grade")
    group.add_argument("--version", type=int, help="open an existing numbered version")
    options = parser.parse_args()
    photo = options.open_editor
    version = options.version
    if not photo and (options.grade_xmp or version is not None):
        parser.error("--grade-xmp and --version require --open-editor RAW")
    if version is not None and not 1 <= version <= 9999:
        parser.error("--version must be from 1 to 9999")
    if photo and not photo.is_file():
        parser.error(f"Cannot find image {photo}")
    host = "editor" if photo else options.host
    binary = "darktable.exe" if photo else "darktable-personal.exe"
    if photo:
        photo = photo.resolve()
    if options.grade_xmp:
        try:
            version = publish_grade(photo, options.grade_xmp)
        except (OSError, ValueError, ET.ParseError) as exc:
            parser.exit(1, f"Could not save the grade beside {photo}: {exc}\n")
        print(f"Saved new darktable version {version}: {version_sidecar(photo, version)}", flush=True)
    sidecar = None
    if version is not None:
        sidecar = version_sidecar(photo, version)
        if not sidecar.is_file():
            parser.exit(1, f"Cannot find version {version} at {sidecar}\n")

    state_root = os.environ.get("DARKTABLE_PERSONAL_STATE_DIR") or Path(os.environ["LOCALAPPDATA"]) / "darktable-personal"
    profile, fd = reserve_catalog(Path(state_root).resolve() / host)
    try:
        runtime = runtime_for("personal", Path(__file__).resolve().parent / "runtime")
        executable = runtime / "bin" / binary
        if not executable.is_file():
            parser.exit(1, f"Missing darktable MCP executable at {executable}\n")
        config, cache, scratch = (profile / name for name in ("config", "cache", "tmp"))
        for directory in (config, cache, scratch):
            directory.mkdir(exist_ok=True)
        # Keep the reservation alive if the client terminates the launcher before darktable.
        handle = msvcrt.get_osfhandle(fd)
        os.set_handle_inheritable(handle, True)
        startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [handle]})
        if photo:
            initial = ["--library", ":memory:"]
            if version is None:
                initial.insert(0, photo.as_posix())
        else:
            initial = ["--core"]
        # The MCP temporarily mutes sidecars during scratch renders. A --conf
        # override would mask that temporary change. Use its native on-import default.
        editor_settings = [
            "--conf", "write_sidecar_files=after edit",
            "--conf", "ui/show_welcome_screen=FALSE",
        ] if photo else []
        args = [
            str(executable), *initial, "--configdir", config.as_posix(), "--cachedir", cache.as_posix(),
            "--tmpdir", scratch.as_posix(), *editor_settings,
            "--conf", "plugins/imageio/format/tiff/bpp=16",
        ]
        process_options = {
            "cwd": executable.parent,
            "startupinfo": startup,
            "creationflags": subprocess.CREATE_NO_WINDOW,
        }
        if photo:
            try:
                return launch_editor(args, process_options, scratch, photo, version, sidecar)
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                saved = f"Version {version} is saved at {sidecar}. " if sidecar else ""
                parser.exit(1, f"{saved}Could not confirm the darktable editor: {exc}\n")
        return run_mcp(args, **process_options)
    finally:
        os.close(fd)


if __name__ == "__main__":
    sys.exit(main())
