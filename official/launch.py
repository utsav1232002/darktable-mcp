"""Run the upstream Windows darktable MCP binary with an available private catalog."""

import argparse
import itertools
import msvcrt
import os
from pathlib import Path
import subprocess
import sys

# The official launcher and personal launcher share the same MCP guidance.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", nargs="?", choices=("local", "codex", "antigravity"), default="local")
    host = parser.parse_args().host
    state_root = os.environ.get("DARKTABLE_MCP_STATE_DIR") or Path(os.environ["LOCALAPPDATA"]) / "darktable-mcp"
    profile, fd = reserve_catalog(Path(state_root).resolve() / host)
    try:
        runtime = runtime_for("official", Path(__file__).resolve().parent / "runtime")
        executable = runtime / "bin/darktable-mcp.exe"
        if not executable.is_file():
            parser.exit(1, f"Missing darktable MCP executable at {executable}\n")
        config, cache, scratch = (profile / name for name in ("config", "cache", "tmp"))
        for directory in (config, cache, scratch):
            directory.mkdir(exist_ok=True)
        # Keep the reservation alive if the client terminates the launcher before darktable.
        handle = msvcrt.get_osfhandle(fd)
        os.set_handle_inheritable(handle, True)
        startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [handle]})
        args = [
            str(executable), "--core", "--configdir", config.as_posix(), "--cachedir", cache.as_posix(),
            "--tmpdir", scratch.as_posix(),
            "--conf", "plugins/imageio/format/tiff/bpp=16",
        ]
        process_options = {
            "cwd": executable.parent,
            "startupinfo": startup,
            "creationflags": subprocess.CREATE_NO_WINDOW,
        }
        return run_mcp(args, **process_options)
    finally:
        os.close(fd)


if __name__ == "__main__":
    sys.exit(main())
