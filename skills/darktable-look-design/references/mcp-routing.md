# Running the grade on the two Darktable MCPs

On this installation the registry names are `darktable` and `darktable-personal`. The host may render the latter as `darktable_personal`. Both use a native engine based on commit `a670177b18`. Keep one server responsible for each working RAW and its sidecars. Prefer personal when a local grade or module opacity is likely. A global job can stay on either server. Image IDs belong to the current catalog. To transfer a finished edit, copy the working RAW and its adjacent sidecars together and import them into the other catalog. Use the matching bundled editor for newer blend histories. The separately installed 5.6.2 GUI has rendered such an edit differently. [Upstream MCP interface](https://github.com/darktable-org/darktable/blob/a670177b18/src/mcp/README.md) · [Personal module blend interface](https://github.com/utsav1232002/darktable-mcp)

## Choose the available controls

| Capability | Native | Personal | Restricted host fallback |
|---|---|---|---|
| Preview and statistics | `render`, `image_stats` | Same | Use supported preview. Record which checks are available. |
| Placement and instances | `before` **or** `after` a named operation. `multi_priority` targets an instance already in the pipe. | Same relative placement. On supported modules, the next consecutive priority creates an additional instance. | Keep the image's native order and apply one global instance per operation where that's the exposed limit. |
| Blending | Stack has no `blend` field | `blend_capabilities`, stack-entry `blend`, `get_blend` | Work with naturally separated hues or global tone. Omit optical glow and local finish when they depend on unavailable isolation. |
| Persistent edit and delivery | `import_images`, `get_history`, `export_images` | Same | Label a transient preview as a draft when saving or exporting is unavailable. |

On either server, the native engine enforces module fences. The active image's `iop_order` is the processing sequence. History `num` is the order in which edits were made. Retain the default placement unless a named move serves a visible goal and its input/output assumptions hold. `multi_priority: 0` addresses the base instance. For a new instance, choose personal from the beginning. The ordinary server returns “not found in pipe” for a missing priority. User-assigned instance names have no writable stack field. [Upstream stack handler](https://github.com/darktable-org/darktable/blob/a670177b18360696af9c9cb05aeb350cd8df2011/src/mcp/dt_bridge.c#L1018-L1043)

## Preview, branch and commit

**Versioned XMPs.** A path names the RAW, not a particular catalog duplicate. With both `chart.dng.xmp` and `chart_01.dng.xmp` present, a live scratch test rendered the primary sidecar when the intended version was 01. Keep the complete source set intact. In an empty audition folder use the same RAW filename, copy just the selected XMP there under the working RAW's primary name (for example `chart.dng.xmp`), and carry any referenced assets. Start the commit copy from that same isolated state or use the confirmed catalog ID for the intended version. Compare the unmodified fit view and effective history to the chosen version before adding a stack.

1. Establish the baseline on the selected version. Keep an unimported scratch copy available while exploring alternatives.
2. Use `render(input={path: scratch}, width=1200)` as a starting fit view. Each scratch render starts from that file and its imported sidecar state, so repeat the **full candidate stack** each time. An already-catalogued path is refused in this mode. Use a separate copy at a new path for reversible development. Cache the baseline, operation schemas and candidate stacks in the current job. Keep dimensions fixed when comparing variants.
3. Query only the operations and blend capabilities required by the candidate. `module_schema` returns native field names, ranges and enums. Verify unit conversions against the module controls before translating percentages or angles into field values. Out-of-range fields can fail. A partial `params` object patches the current instance. Keep the base render comparable while changing one creative hypothesis per revision. Use a coherent group of operations in one stack.
4. On the selected working copy, call `import_images(paths=[absolute_raw_path])`, then `get_history(imgid=returned_id)`. Use the intended version and check transform, instances and existing edits. A newly imported image can acquire automatic defaults on its first development. Both servers here reported a default sigmoid workflow. Preserve authored history unless changing it serves the requested result. If intentionally replacing the display transform, explicitly handle active alternatives. `disable_tone_mappers` disables the base instances of sigmoid, filmic RGB, AgX, spektrafilm and base curve on this build. Inspect duplicates and existing history.
5. Commit the winner in one `render(input={imgid}, stack=[...])`. Check its pixels against the accepted scratch preview and inspect history. `image_stats` **also commits** a stack on an ID. Query stats on the committed ID with **no stack**, or evaluate alternatives on a scratch path. On an ID, combining a shortened `history_end` with new edits discards the later history. `history_end` alone on a render or export selects a prefix for that request. On an error, re-read history and check the XMP before retrying because development can commit before the preview fails.

**When the stack gives a surprising result.** Read the last effective entry for the operation and priority within the active history prefix. An older enabled entry can coexist with a later disabled one. An omitted `enabled` on a submitted stack entry means true. Send parameters as absolute values in the native units. For example, raising an existing +0.7 EV exposure by 0.3 EV means sending 1.0 to that existing instance. Keep intentional disabled instances disabled when editing their settings. If a listed scalar is rejected, check whether it belongs to a nested structure and test its qualified name on scratch. In this build vignette lists `x` and `y`, while the setter accepts `center.x` and `center.y`. Verify the effect before putting it in a larger stack.

## Open the finished edit in Darkroom

After verifying the committed history and its exact XMP, publish it to the source RAW as a new numbered duplicate and open it for the photographer. Do this once for each final version being delivered. Use the selected baseline and its matching RAW, and keep the referenced assets available at the paths the edit uses. Either MCP can produce the grade for the matching GUI.

```powershell
py -3 .\launch.py --open-editor '<source RAW>' --grade-xmp '<finished XMP>'
```

The launcher chooses the next version number and writes the new history to a separate sidecar. It confirms the matching GUI loaded the duplicate in Darkroom when no editor was running. If an editor is already open, report the saved version and that the launch was deferred. Once darktable is closed, `--open-editor '<source RAW>' --version <saved number>` opens the same duplicate. Use this same command after resolving any launch failure. If the folder is read-only, make a durable editable copy with the RAW and its selected starting sidecar, and use that copy for the handoff. Future edits the photographer makes in Darkroom save to the new version's XMP.

## Isolate and verify a local move

If the desired separation follows position, test a native graduated-density adjustment or vignette when its geometry fits the scene. Choose the control by the shape of the existing falloff. Inspect the subject's intersections and also the large empty surfaces where an artificial band or oval can become visible. This route can work even when the subject shares colors with its surroundings.

Query `blend_capabilities(operation=...)`. On this build, `colorbalancergb` supports both `scene_rgb` and `display_rgb`. Scene-RGB offers luminance, lightness, chroma and hue among its input/output channels. A blend colorspace controls mask and blend calculations. It does not move the module in the pipe. Four sorted mask edges between 0 and 1 are **native slider coordinates**. An RGB input code value, a hue angle in another model and a scene-linear exposure are different measurements. Query the selected space and use the observed edge response.

For example, this **illustrative scratch stack entry** tests a gentle highlight lift. Check that the image lacks an existing `exposure` priority 1 before using it as a new instance. The four edges are only a starting selection.

```json
{
  "operation": "exposure",
  "multi_priority": 1,
  "params": {"exposure": 0.2},
  "blend": {
    "colorspace": "display_rgb",
    "mode": "normal",
    "opacity": 50,
    "mask": {
      "type": "parametric",
      "channels": {"luminance": {"thresholds": [0.4, 0.6, 1.0, 1.0]}}
    }
  }
}
```

Providing `mask` replaces the instance's selection. Omitting it preserves the selection while adjusting opacity or refinement. Preserve existing custom masks when editing other controls. For skin against a similar wall, try intersecting compatible luminance and hue/chroma ranges only when the observed signals offer separation. Inspect the intended region and adjacent wall, hands, hair, lips, clothing and mixed-light boundaries. Compare the global render, each local enabled/disabled and the combined result at fit and 100% from a full-resolution export. If a matching editor overlay is accessible, inspect it and judge the photograph again with it hidden. The headless APIs offer no direct overlay or crop command. Aligned on/off crops and their difference show the *visible effect footprint* and can miss selection on unresponsive pixels. A registered `rasterfile` module alone supplies neither semantic segmentation nor a writable consumer raster-mask link through these stack fields. Hand-drawn geometry is also outside the writer. If skin and wall cannot be separated cleanly, retain the global version or flag the named area for manual finishing.

## Statistics and exports

`image_stats` measures an 8-bit display-profile preview. Set the same width or height on both calls. The default stats preview is 512 px square-bounded and the default image preview is 1024 px square-bounded. Each channel reports `min/max/mean/p1/p50/p99/clip_lo/clip_hi`. The last two fields count pixels at code 0 or 255 on that channel. Divide by the actual returned `width × height` for per-channel fractions. Channel counts overlap. These counts cannot establish sensor clipping, scene-linear exposure, full-resolution banding, skin coverage or the fraction of pixels clipped on *any* RGB channel. Color-managed comparison of the reference needs its actual decoded raster and known encoding. Rendering the reference JPEG through RAW workflow defaults can alter the reference pixels.

Use `export_images(input={imgid}, format="tiff", out_path=absolute_filename)` without width and height for full size. Inspect returned written and skipped paths, open the actual file, verify dimensions, bit depth per channel and embedded ICC description. A fit preview uses the display conversion and can differ from the delivery export. Use a profile-aware viewer or conversion for visual verification of the actual deliverable.

- **Photoshop retouch master.** Keep input profile, technical normalization, intended exposure and practical contrast/color foundation with readable skin and highlight detail. Keep a single intentional display transform when delivering a rendered SDR look. Omit optional halation/glare over retouch detail, added grain, heavy matte toe, texture enhancements and output sharpening. Branch the chosen full look using a distinct working copy/sidecar or export the clean prefix before adding the finish. A secondary XMP plus look preview records local edits and spatial effects. A generic LUT cannot encode them. Preserve the embedded RGB profile when opening in Photoshop. [Adobe profile policies](https://helpx.adobe.com/photoshop/desktop/adjust-color/color-profiles/color-management-policy-options.html)
- **Color-space selection.** Both local launchers currently select TIFF 16 bpc. Check `get_conf("plugins/imageio/format/tiff/bpp")` and `get_conf("plugins/lighttable/export/icctype")` using the tool's `key` argument. When `icctype=-1`, the image's `colorout` governs. Query the live `colorout` schema, set a supported profile on the export branch and confirm the embedded result. In this build `type=2` is Adobe RGB and `type=1` is sRGB. The type 21 profile uses linear ProPhoto RGB primaries with a linear transfer curve. Check the actual encoding with the receiver. Use the requested working or delivery space. A fixed profile override takes precedence. The export tool has no per-call ICC or bit depth argument. [darktable output profile](https://docs.darktable.org/usermanual/development/en/module-reference/processing-modules/output-color-profile/) · [Export module](https://docs.darktable.org/usermanual/development/en/module-reference/utility-modules/shared/export/)
- **Resolve handoff.** Determine whether the downstream job needs the approved display-rendered image or a scene-linear plate for grading. A look-baked SDR TIFF should carry its measured encoding, such as sRGB primaries and sRGB transfer. In Resolve declare that input space/transfer and use the intended display workflow. For a scene-linear plate, make a separate branch, remove the display transform and display finishing, select matching linear output primaries and a floating-point format supported by the receiver (for example EXR), and verify numeric range, channels, primaries and interpretation with a test frame. Linear output encoding alone cannot reverse a baked shoulder. For either path communicate the input characteristics and which look is baked. Avoid a second creative display transform. [Blackmagic Colorist Guide](https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Colorist-Guide.pdf)
- **Direct delivery.** Carry the finish selected for the brief into the export, including grain or output-size sharpening when they aid the picture. Verify the export at its delivery size and intended profile. Preserve an editable RAW/XMP version alongside any requested flattened result. Use a matching editor to review it.
