"""Check shared discovery on both packaged launchers using temporary catalogs."""

import asyncio
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from raw_chart import write_chart
from test_native_blend import preview


async def check_server(root, variant, launcher, work):
    params = StdioServerParameters(command=sys.executable, args=[str(launcher), "local"],
                                   env={**os.environ, "DARKTABLE_MCP_NO_UPDATE": "1",
                                        "DARKTABLE_PERSONAL_STATE_DIR": str(work), "DARKTABLE_MCP_STATE_DIR": str(work)})
    async with stdio_client(params) as io:
        async with ClientSession(*io) as session:
            initialized = await session.initialize()
            catalog = {t.name: t for t in (await session.list_tools()).tools}

            async def query(section="index", **args):
                reply = await session.call_tool("discover", {"section": section, **args})
                if reply.isError:
                    raise AssertionError(reply.content[0].text)
                return json.loads(reply.content[0].text)

            async def rejected(**args):
                reply = await session.call_tool("discover", args)
                assert reply.isError, args

            index = await query()
            routes = await asyncio.gather(*(query("intent", name=n) for n in index["workflow"] + index["photographic"]))
            native = await session.call_tool("list_modules", {})
            modules = json.loads(native.content[0].text)
            names = {m["operation"] for m in modules}
            covered = set().union(*(r.get("modules", []) for r in routes))
            tools = set().union(*(r.get("tools", []) for r in routes))
            assert covered <= names and tools <= catalog.keys()
            assert "toneequal" in (await query("intent", name="lighting"))["modules"]
            assert "discover" in catalog and "export_images" in tools

            found = []
            offset = 0
            while True:
                page = await query("module", offset=offset)
                found.extend(item["operation"] for item in page["items"])
                if "next_offset" not in page:
                    break
                offset = page["next_offset"]
            assert len(found) == len(set(found)) and set(found) == names
            for module in modules:
                op = module["operation"]
                if not module["have_introspection"]:
                    await rejected(section="module", name=op)
                    continue
                native_schema = await session.call_tool("module_schema", {"operation": op})
                expected = [f["name"] for f in json.loads(native_schema.content[0].text)["fields"]]
                seen = []
                while True:
                    result = await query("module", name=op, offset=len(seen))
                    seen.extend(result["items"])
                    if "next_offset" not in result:
                        break
                assert seen == expected, op
            for tool in catalog.values():
                summary = await query("tool", name=tool.name)
                assert set(summary.get("options", [])) == set(tool.inputSchema.get("properties", {}))

            for module in ("exposure", "colorequal", "rgbcurve"):
                native = await session.call_tool("module_schema", {"operation": module})
                fields = json.loads(native.content[0].text)["fields"]
                for field in (fields[0], fields[-1]):
                    result = await query("module", name=module, match=field["name"])
                    assert len(result["items"]) == 1
                    assert all(result["items"][0][k] == v for k, v in field.items())

            full = await session.call_tool("module_schema", {"operation": "colorequal"})
            single = await session.call_tool("discover", {"section": "module", "name": "colorequal", "match": "sat_green"})
            assert len(single.content[0].text) < len(full.content[0].text)
            assert not (await query("module", name="colorequal", match="not_a_slider"))["items"]
            await rejected(section="module", name="unknown_module")
            await rejected(section="tool", name="render", match="unknown_arg")
            if variant == "personal":
                limits = await query("tool", name="render", match="stack.blend.mask.channels.luminance.thresholds")
                assert limits["maxItems"] == limits["minItems"] == 4
                blend = await query("blend", name="colorequal", match="scene_rgb")
                assert "chroma" in blend["channels"] and "normal" in blend["modes"]
                await rejected(section="blend", name="colorequal", match="bad_space")
            else:
                await rejected(section="blend", name="colorequal")
            guide_names = (await query("guide"))["guides"]
            assert set(index["guides"]) == set(guide_names)
            assert {"look-design", "lighting", "delivery"} <= set(guide_names)
            assert "look-design" in initialized.instructions
            skill_file = root / "skills" / "darktable-look-design" / "SKILL.md"
            skill = skill_file.read_text(encoding="utf-8")
            start = skill.index("## Photographic strategy\n")
            end = skill.index("## Resources and execution\n", start)
            for name in guide_names:
                guide = await session.call_tool("discover", {"section": "guide", "name": name})
                assert not guide.isError and len(guide.content[0].text) > 200
                if name == "look-design":
                    # Catch a section cut short by an accidental subheading change.
                    assert guide.content[0].text == skill[start:end].strip()
            await rejected(section="guide", name="unknown_guide")

            raw = work / "chart.dng"
            write_chart(raw)
            await asyncio.gather(preview(session, {"path": raw.as_posix()}), query("tool", name="get_history"))
            print(f"{variant}: {len(covered)}/{len(names)} modules routed, {len(tools)}/{len(catalog)-1} native tools routed; "
                  f"Color Equalizer full schema {len(full.content[0].text)} chars, single green saturation slider "
                  f"{len(single.content[0].text)} chars.")


class Discovery(unittest.TestCase):
    def test_both_launchers(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory(prefix="darktable-discovery-test-") as tmp:
            launchers = {"official": root / "official" / "launch.py", "personal": root / "launch.py"}
            for variant, launcher in launchers.items():
                with self.subTest(variant=variant):
                    work = Path(tmp) / variant
                    work.mkdir()
                    asyncio.run(check_server(root, variant, launcher, work))


if __name__ == "__main__":
    unittest.main()
