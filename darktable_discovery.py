"""Read-only progressive discovery shared by the two local darktable launchers."""

import json
import os
from pathlib import Path
import subprocess
import sys
from threading import Lock, Thread


# These photographic distinctions are curated. Runtime metadata owns availability and fields.
INTENTS = {
    "light": ("Place the whole scene with exposure. Shape broad regions in toneequal while retaining texture. Use graduatednd for directional falloff.", "exposure toneequal graduatednd vignette relight shadhi lowlight"),
    "contrast": ("Place specific slopes and anchors with rgbcurve or tonecurve. Use toneequal for exposure bands, levels for endpoints and contrastntexture for local detail.", "toneequal rgbcurve tonecurve rgblevels levels contrastntexture colisa zonesystem"),
    "hue": ("Correct a shared illuminant with color calibration (channelmixerrgb). Use primaries for coordinated shifts, colorequal for one hue family or colorzones to select by hue, saturation or lightness.", "channelmixerrgb primaries colorequal colorzones temperature colorchecker colorharmonizer colorcontrast channelmixer"),
    "saturation": ("Use colorbalancergb across the frame or tonal ranges, colorequal for one hue family and colorzones for changes keyed to existing saturation. Check other materials sharing the selection.", "colorbalancergb colorequal colorzones satcurvergb vibrance velvia basicadj"),
    "grade": ("Give different tonal ranges color with colorbalancergb. Use colorbalance for a lift/gamma/gain or slope/offset/power response. A LUT needs a matching input space.", "colorbalancergb colorbalance lut3d monochrome colorize splittoning colorcorrection colormapping colortransfer"),
    "display": ("Choose a scene-to-display response for highlights and shadows. Inspect the active mapper and image order before changing it.", "sigmoid agx filmicrgb spektrafilm filmic basecurve profile_gamma globaltonemap tonemap colorin colorout gamma"),
    "detail": ("Use profiled denoising for sensor noise, contrast equalizer (atrous) for detail by scale and diffuse for diffusion or sharpening. Check texture at output size.", "denoiseprofile diffuse atrous contrastntexture sharpen highpass lowpass blurs bloom soften grain rawdenoise bilateral bilat nlmeans equalizer clahe dither hazeremoval"),
    "capture": ("Start at RAW reconstruction for sensor clipping or hot pixels. Distinguish lens defects from color introduced downstream.", "rawprepare demosaic demosaicscale highlights hotpixels cacorrect cacorrectrgb defringe lens colorreconstruct negadoctor invert overexposed rawoverexposed"),
    "geometry": ("Choose crop for framing, ashift for perspective or lens for optical corrections. Inspect edges and the retained frame.", "crop ashift lens flip clipping rotatepixels scalepixels finalscale enlargecanvas liquify"),
    "retouch": ("Inspect the available retouch, compositing or mask operation. Hand-drawn brush and path creation require an editor. For parametric isolation on personal, use blend with the operation name.", "retouch spots censorize overlay borders watermark rasterfile mask_manager"),
}
TOOL_GROUPS = {
    "catalog": "list_film_rolls list_images import_images get_metadata set_rating set_color_label",
    "develop": "get_history list_modules module_schema encode_params decode_params render image_stats reset_history",
    "mask": "blend_capabilities get_blend",
    "styles": "list_styles apply_style save_style import_style",
    "delivery": "export_images",
    "settings": "get_conf list_conf",
}
TOOL = {
    "name": "discover",
    "description": "Read the photographic strategy with guide/look-design, or find a control by intent, module, field, tool argument or blend space.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "section": {"type": "string", "enum": ["index", "intent", "module", "tool", "blend", "guide"]},
            "name": {"type": "string", "description": "Intent, exact module/tool, or guide (look-design, lighting, delivery)."},
            "match": {"type": "string", "description": "Module/field filter, dotted tool argument, or blend colorspace."},
            "offset": {"type": "integer", "minimum": 0, "description": "Start of next field or name page."},
        },
        "additionalProperties": False,
    },
}
INSTRUCTIONS = (
    'For a new look, follow the Darktable look design skill or read discover(section="guide", name="look-design") '
    'before creative edits. Choose the framing, correct the subject in its captured light, then grade and review. '
    'Use discover for individual controls and deliver a numbered editable RAW.'
)
SKILL_PATH = Path(__file__).resolve().parent / "skills" / "darktable-look-design" / "SKILL.md"
PAGE = 12


def pack(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def start_query(args):
    """Rewrite to a single harmless native request. The engine retains the JSON-RPC ID."""
    section = args.get("section", "index")
    name = args.get("name", "")
    if section == "module" and name:
        return "tools/call", {"name": "module_schema", "arguments": {"operation": name}}
    if section == "module" or (section == "intent" and name not in TOOL_GROUPS):
        return "tools/call", {"name": "list_modules", "arguments": {}}
    if section == "blend" and name:
        return "tools/call", {"name": "blend_capabilities", "arguments": {"operation": name}}
    return "tools/list", {}


def page(items, offset):
    result = {"total": len(items), "items": items[offset:offset + PAGE]}
    if offset + PAGE < len(items):
        result["next_offset"] = offset + PAGE
    return result


def matches(items, text):
    text = text.casefold()
    return [item for item in items if text in item.casefold()]


def look_design_guide():
    """Share the installed skill's photographic decisions with clients that only have MCP access."""
    heading = "## Photographic strategy\n"
    body = SKILL_PATH.read_text(encoding="utf-8")
    _, found, remainder = body.partition("\n" + heading)
    section = remainder.partition("\n## ")[0].strip()
    if not found or not section:
        raise ValueError(f"Photographic strategy section missing from {SKILL_PATH}")
    return heading + "\n" + section


def tool_option(schema, path):
    for part in path.split(".") if path else ():
        if schema.get("type") == "array":
            schema = schema.get("items", {})
        children = schema.get("properties", {})
        dynamic = schema.get("additionalProperties")
        if part not in children and isinstance(dynamic, dict):
            schema = dynamic
            continue
        if part not in children:
            raise ValueError(f"Unknown option {part!r}. Options here: {', '.join(children) or '(none)'}.")
        schema = children[part]
    info = {k: v for k, v in schema.items() if k not in ("items", "properties")}
    if isinstance(info.get("additionalProperties"), dict):
        info["additionalProperties"] = "Use .* or a channel name for its options."
    children = schema.get("items", schema)
    if "properties" in children:
        info["options"] = list(children["properties"])
        if children.get("required"):
            info["required"] = children["required"]
    elif "items" in schema:
        info["items"] = children
    return info


def field_hint(operation, field):
    """Explain common slider families; the native schema owns ranges and enums."""
    if operation == "colorequal":
        for prefix, purpose in (("sat_", "Saturation of the selected hue family."),
                                ("bright_", "Brightness of the selected hue family."),
                                ("hue_", "Hue rotation of the selected hue family.")):
            if field.startswith(prefix) and field != "hue_shift":
                return purpose
    if operation == "toneequal" and field in {
        "noise", "ultra_deep_blacks", "deep_blacks", "blacks", "shadows",
        "midtones", "highlights", "whites", "speculars",
    }:
        return "Exposure adjustment in EV for this band of the guided brightness mask."
    if operation == "exposure" and field == "exposure":
        return "Exposure compensation in EV. Patch the existing instance to revise base placement."
    if operation == "colorbalancergb" and field.endswith("_H"):
        return "Grading hue angle in degrees. Its effect also depends on the associated color strength."
    return None


def answer(args, native, guides):
    section = args.get("section", "index")
    name = args.get("name", "")
    match = args.get("match", "")
    offset = args.get("offset", 0)
    if not isinstance(offset, int) or offset < 0:
        raise ValueError("offset must be a nonnegative integer")
    if section == "index":
        return {"photographic": list(INTENTS), "workflow": list(TOOL_GROUPS),
                "guides": ["look-design", *guides],
                "next": "Start a creative edit with guide/look-design. Use intent for control choices, module for fields, tool for options, and blend for masks."}
    if section == "guide":
        if name == "look-design":
            return look_design_guide()
        if not name:
            return {"guides": ["look-design", *guides]}
        if name not in guides:
            raise ValueError("Choose a guide from section=guide.")
        return guides[name]
    if section == "tool" or (section == "intent" and name in TOOL_GROUPS):
        available = {tool["name"]: tool for tool in native["tools"]}
        available[TOOL["name"]] = TOOL
        if section == "intent":
            return {"intent": name, "tools": [n for n in TOOL_GROUPS[name].split() if n in available]}
        if not name:
            return page(matches(sorted(available), match), offset)
        if name not in available:
            raise ValueError(f"Unknown tool {name!r} on this server.")
        tool = available[name]
        result = {"tool": name, **tool_option(tool["inputSchema"], match)}
        if not match:
            result["purpose"] = tool["description"]
        return result
    if section == "intent":
        if name not in INTENTS:
            raise ValueError("Choose an intent from section=index.")
        description, ops = INTENTS[name]
        available = {m["operation"] for m in native}
        return {"intent": name, "decision": description, "modules": [n for n in ops.split() if n in available]}
    if section == "module":
        if not name:
            term = match.strip().lower().replace(" ", "-")
            rows = [m for m in native if matches([m["operation"], m.get("doc_url") or ""], term)]
            return page([{"operation": m["operation"], "fields": m["have_introspection"]} for m in rows], offset)
        fields = native["fields"]
        exact = [field for field in fields if field["name"] == match]
        selected = exact or [field for field in fields if match.casefold() in field["name"].casefold()]
        result = page(selected, offset)
        if match:
            details = []
            for field in result["items"]:
                data = dict(field)
                hint = field_hint(name, field["name"])
                if hint:
                    data["use"] = hint
                details.append(data)
            result["items"] = details
        else:
            result["items"] = [field["name"] for field in result["items"]]
        return {"operation": name, "version": native["params_version"], "manual": native.get("doc_url"), **result}
    if section == "blend":
        if not name:
            raise ValueError("Supply a module name on the personal server.")
        module = next((m for m in native["modules"] if m["operation"] == name), None)
        if module is None:
            raise ValueError(f"No blend metadata for {name!r}.")
        if match and match not in module.get("colorspaces", []):
            raise ValueError(f"Unsupported space {match!r} for {name}.")
        if match:
            return {"operation": name, "space": match, **native["spaces"][match],
                    "threshold_units": native.get("threshold_units")}
        return module
    raise ValueError("Unknown section. Start with section=index.")


def call_result(data, error=False):
    return {"content": [{"type": "text", "text": data if isinstance(data, str) else pack(data)}], "isError": error}


def message(line):
    try:
        obj = json.loads(line)
    except (ValueError, UnicodeDecodeError):
        return {}
    return obj if isinstance(obj, dict) else {}


def route_request(line):
    request = message(line)
    request_id = request.get("id")
    method = request.get("method")
    if not isinstance(request_id, (str, int)):
        return line, None
    if method in ("initialize", "tools/list"):
        return line, (request_id, method, {})
    params = request.get("params")
    if method != "tools/call" or not isinstance(params, dict) or params.get("name") != "discover":
        return line, None

    args = params.get("arguments", {})
    if not isinstance(args, dict) or any(not isinstance(args.get(k, ""), str) for k in ("section", "name", "match")):
        args = {"section": "invalid"}
    elif args.get("section") == "intent":
        aliases = {"lighting": "light", "color": "hue", "colour": "hue", "masking": "mask", "blending": "mask"}
        key = args.get("name", "").strip().lower()
        args = {**args, "name": aliases.get(key, key)}
    request["method"], request["params"] = start_query(args)
    return (pack(request) + "\n").encode(), (request_id, "discover", args)


def finish_reply(reply, mode, args, guides):
    native = reply.get("result")
    if mode == "initialize" and isinstance(native, dict):
        native["instructions"] = "\n".join(filter(None, (native.get("instructions"), INSTRUCTIONS)))
    elif mode == "tools/list" and isinstance(native, dict) and "tools" in native and not native.get("nextCursor"):
        if all(t.get("name") != TOOL["name"] for t in native["tools"]):
            native["tools"].append(TOOL)
    elif mode == "discover":
        if "error" in reply:
            error = reply.pop("error").get("message", "Native discovery error")
            if args.get("section") == "blend":
                error += ". Use the personal server for blend discovery."
            reply["result"] = call_result(error, True)
        elif isinstance(native, dict) and not native.get("isError"):
            try:
                if "content" in native:
                    native = json.loads(native["content"][0]["text"])
                reply["result"] = call_result(answer(args, native, guides))
            except (OSError, ValueError, TypeError, KeyError, IndexError) as exc:
                reply["result"] = call_result(str(exc), True)
    return (pack(reply) + "\n").encode()


def run_proxy(engine, guides):
    """Track discovery/list/initialize by request ID; native image replies pass through."""
    pending = {}
    guard = Lock()

    def forward():
        try:
            # A private reader avoids locking Python's buffered stdin during shutdown.
            with os.fdopen(os.dup(sys.stdin.fileno()), "rb") as lines, engine.stdin as destination:
                for line in lines:
                    line, track = route_request(line)
                    if track:
                        request_id, mode, args = track
                        with guard:
                            pending[request_id] = (mode, args)
                    destination.write(line)
                    destination.flush()
        except (BrokenPipeError, OSError):
            return

    Thread(target=forward, daemon=True).start()
    for line in engine.stdout:
        with guard:
            inspect = bool(pending)
        if inspect:
            reply = message(line)
            if "result" in reply or "error" in reply:
                with guard:
                    track = pending.pop(reply.get("id"), None)
                if track:
                    mode, args = track
                    line = finish_reply(reply, mode, args, guides)
        sys.stdout.buffer.write(line)
        sys.stdout.buffer.flush()


def serve(command, guides, **options):
    with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, **options) as engine:
        try:
            run_proxy(engine, guides)
        except BrokenPipeError:
            engine.terminate()
        except BaseException:
            engine.terminate()
            raise
        return engine.wait()
