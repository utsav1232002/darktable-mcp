"""Exercise the official updater candidate on a disposable RAW and catalog."""

import asyncio
import ctypes
import os
from pathlib import Path
import shutil
import sys
import tempfile

import numpy as np
from PIL import Image

from raw_chart import write_chart
from test_native_blend import call, import_chart, preview, server


def verify_editor(runtime):
    binary = runtime / "bin"
    os.environ["PATH"] = str(binary) + os.pathsep + os.environ["PATH"]
    with os.add_dll_directory(str(binary)):
        sdl = ctypes.CDLL(str(binary / "SDL2.dll"))
        sdl.SDL_GetError.restype = ctypes.c_char_p
        if sdl.SDL_Init(0):
            raise RuntimeError(f"Candidate editor SDL initialization failed: {sdl.SDL_GetError()}")
        try:
            plugin = runtime / "lib/darktable/plugins/lighttable/libgamepad.dll"
            if plugin.is_file():
                ctypes.WinDLL(str(plugin))
        finally:
            sdl.SDL_Quit()


async def verify(engine, work):
    raw = work / "chart.dng"
    write_chart(raw)
    stack = [{"operation": "exposure", "params": {"exposure": 1.1}}]
    async with server(work / "author", engine) as session:
        tools = {tool.name for tool in (await session.list_tools()).tools}
        required = {"render", "get_history", "import_images", "export_images", "module_schema", "image_stats"}
        if not required <= tools:
            raise ValueError(f"Missing official tools {sorted(required - tools)}")
        image = {"imgid": await import_chart(session, raw)}
        baseline = await preview(session, image)
        await call(session, "render", {"input": image, "stack": stack, "width": 128})
        committed = await preview(session, image)
        if np.array_equal(baseline, committed):
            raise ValueError("Official exposure adjustment did not affect the RAW preview")
        out = work / "test.tif"
        await call(session, "export_images", {"input": image, "format": "tiff", "out_path": out.as_posix()})
        with Image.open(out) as exported:
            if tuple(exported.tag_v2[258]) != (16, 16, 16):
                raise ValueError("Official export was not a 16-bit RGB TIFF")

    clone = work / "clone.dng"
    shutil.copyfile(raw, clone)
    shutil.copyfile(raw.with_suffix(".dng.xmp"), clone.with_suffix(".dng.xmp"))
    async with server(work / "reader", engine) as session:
        imgid = await import_chart(session, clone)
        np.testing.assert_array_equal(await preview(session, {"imgid": imgid}), committed)
    print("Official RAW adjustment, 16-bit export and XMP replay passed", flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="darktable-official-qa-") as temp:
        asyncio.run(verify(Path(sys.argv[1]), Path(temp)))
    if len(sys.argv) > 2:
        verify_editor(Path(sys.argv[2]))
        print("Bundled editor SDL and gamepad dependency check passed", flush=True)
