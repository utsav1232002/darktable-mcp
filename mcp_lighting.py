"""Expose the same portrait lighting guidance through both native MCP launchers."""

LIGHTING_GUIDANCE = """Preserve captured lighting in reference-guided RAW edits.

Use the source to decide where the light belongs and the reference to guide the look. Preserve the direction, softness, falloff, and relationships between lit and shaded surfaces unless the user explicitly requests relighting. Work from a reversible preview.

1. Inspect a neutral baseline. Trace the existing light across the face, neck, shoulders, arms, and hands, including fingers against hair. Use gradients, cast shadows, and catchlights together. Preserve ambiguous transitions.
2. Translate the reference into compatible qualities such as luminous skin, deep blacks with readable texture, highlight roll-off, or subject separation. Set the global exposure, color or monochrome mix, and tone curve first. Compare lit and shaded areas of the same material and the transition between them. Use linear luminance for any rendered ratio. A processed reference cannot establish the capture lighting ratio.
3. For each dodge or burn, name the existing cue it strengthens and the neighboring surfaces it must protect. Start with the smallest useful change. Follow the existing light across the form. Inspect the mask where a background burn crosses fingers, hair, clothing, or skin.
4. Before committing or delivering, compare the global grade, the finished grade, and the finished grade with each local adjustment toggled off. Inspect at fit view and at 100% around each boundary, including both sides of the mask. Use the overlay to find spill and hide it to judge the photograph. Inspect the combined stack for reinforcing mask edges.
5. Revise or remove any adjustment that introduces a halo, band, isolated bright patch, spill onto a neighboring surface, or abrupt falloff unsupported by a contour or cast shadow. If visual review is unavailable or the correction still fails, deliver the verified global grade or describe the unverified preview as a draft. A histogram and a successful render cannot verify lighting continuity."""


EDITABLE_HANDOFF = """For each finished darktable grade or native retouch, hand off the committed XMP as a new numbered RAW duplicate using the personal launcher's --open-editor RAW --grade-xmp XMP command. Do this as a final delivery step, including when also exporting a rendered file. The launcher opens the exact version in the matching Darkroom when darktable is closed. If an editor is already open, report the saved duplicate and the deferred launch. Follow the Darktable look design operating guide for reopening the saved version or handling a read-only source folder."""


def run_mcp(args, **kwargs):
    """Serve native tools and the shared, read-only discovery lookup."""
    from darktable_discovery import serve

    return serve(args, {"lighting": LIGHTING_GUIDANCE, "delivery": EDITABLE_HANDOFF}, **kwargs)
