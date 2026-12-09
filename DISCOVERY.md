# Discover darktable controls on demand

Call `discover` on either local MCP. Start directly at the deepest level you already know. The lookup uses the selected server's native metadata and a shared table of photographic choices. It requires only the installed launcher and Python standard library. Discovery runs locally and reads metadata. It has no catalog-edit or export action.

| Need | Arguments |
|---|---|
| See the short list of photographic and workflow topics | `{}` |
| Plan a new look from the photograph and brief when the skill is not already loaded | `{"section":"guide","name":"look-design"}` returns the photographic strategy from the installed skill |
| Compare ways to change lighting, including scene exposure and selective brightness | `{"section":"intent","name":"light"}` |
| Find hue or saturation controls with different degrees of selectivity | `{"section":"intent","name":"hue"}` or `{"section":"intent","name":"saturation"}` |
| Find catalog, mask, style or delivery tools on this server | `{"section":"intent","name":"catalog"}`, substituting the desired topic |
| Find a module by a fragment of its operation name or manual URL | `{"section":"module","match":"denoise"}` |
| List one module's field names | `{"section":"module","name":"colorequal"}` |
| Get a slider's native definition or a related family of fields | `{"section":"module","name":"colorequal","match":"sat_green"}` or use `"sat_"` |
| List one MCP tool's arguments or inspect a nested option | `{"section":"tool","name":"render"}` or add `"match":"stack.after"` |
| Read a mask threshold's shape and limits on personal | `{"section":"tool","name":"render","match":"stack.blend.mask.channels.luminance.thresholds"}` |
| Check mask support, then inspect channels and modes for one supported space | `{"section":"blend","name":"colorequal"}`, then add `"match":"scene_rgb"` on personal |
| Read lighting review or editable handoff guidance | `{"section":"guide","name":"lighting"}` or `"name":"delivery"` |

Module and tool name searches and module fields return up to 12 items per page. Pass the returned `next_offset` as `offset` to continue. A module query uses an exact operation name. Within a module, an exact field match takes priority over case-insensitive substring matches. A tool's dotted option path follows array elements automatically. At a dynamic dictionary key, supply the actual channel or `*`. To filter available tool names, omit `name` and supply `match`.

The intent advice is curated. Availability, field types, ranges, defaults, enum values and blend spaces come from the running server. Field details include a short interpretation where one is maintained and the module manual URL where supplied. An introspected field describes layout. For arrays, units, sensitive pipeline positions or unfamiliar settings, consult that module's guide and verify a scratch render before relying on the edit. A zero-match search is empty. Unknown operations, unsupported introspection, invalid paths and unsupported blend spaces surface errors. Use native `module_schema`, `list_modules` or `blend_capabilities` directly when the entire result is actually needed.

Both launchers share `darktable_discovery.py` from the repository root. After a launcher update, reconnect the MCP client to refresh its tool list. After setup, run `py -3 tests/test_discovery.py` from the repository root with `mcp`, `Pillow` and `numpy` installed. The integration check uses temporary catalogs and a synthetic RAW fixture.
