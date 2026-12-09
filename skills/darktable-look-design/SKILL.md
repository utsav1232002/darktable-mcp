---
name: darktable-look-design
description: Develop, reference-match, grade and retouch RAW photographs in Darktable. Read the composition and captured light, establish a corrected subject, then design and verify the look.
---

# Darktable look design

## Photographic strategy

For a new look, inspect a reversible baseline of the selected RAW or editable version and the supplied reference, if any. Read each image separately. For a targeted revision, start from the specified version and apply the relevant decisions to the requested change. A finished-image export or catalog lookup goes straight to the requested operation.

Apply the photographer's personal philosophy only to a portrait or boudoir image the user explicitly identifies as their own. If a photographer's knowledge library supplies the `portrait-philosophy` lesson in the `darktable` domain, fetch it for that image before interpreting the frame. Assess authorship separately for targets and references. For other or unknown authorship, work from the brief and visible evidence. The photographic decisions below apply in either case.

### Frame the subject

In portraits, prioritize skin and judge the whole person together. Read expression, pose, hair, makeup, wardrobe and accessories in the same light. Identify which garment colors, textures and details carry the styling and how they frame the face. Let the brief guide their relative prominence.

At fit size, identify what makes the picture worth looking at and where the eye actually goes. In portrait and boudoir work the person usually leads. Identify what carries the picture within the person, such as a gaze, gesture, silhouette or the turn of a shoulder. Check the frame edges, hands, negative space, tilt and lines through the setting. Decide whether to keep, crop or rotate the frame. Thirds can give a gaze space, a leading line can connect a hand to a face, and a golden spiral can describe an existing curve in a pose. Compare a consequential crop to the original and keep the stronger reading. Use the chosen frame to judge tonal and color proportions.

### Read the light and commit to a direction

Find the source direction, softness, fill and reflected light from visible cues. Read the overall key and dynamic range, then locate the contrast on the subject and between the subject and surroundings. Follow one important surface through light, midtone and shadow. On skin, distinguish a specular glint from the broader diffuse highlight that describes the form. Identify the value you want to hold steady as contrast changes (the pivot), where shadows can merge, and how highlights roll into the brightest values. A high-contrast room can frame a softly modeled face. Bright skin can appear blank well below clipping.

Use the waveform when tonal placement is in question. Locate the bright and dark traces against the image. Where skin and background overlap in the trace, inspect representative patches of both in the same rendered profile. When the scope is unavailable, use the preview and comparable patch readings. Identify which evidence you used. The subject's complexion, light and intended mood determine placement.

Decide which tonal relationship will carry the mood and which cue must survive. With a reference, compare the two subjects in their own light before comparing backgrounds. Identify which parts of the look depend on the set, materials or illumination. If matching the room or reference would flatten the person, bleach skin or break a shadow, protect the subject and adapt that part of the match. Preserve captured direction and softness unless the brief calls for relighting. For intentional relighting, plan the source, surfaces and falloff together.

### Correct the subject and establish the foundation

On a reversible working version, establish the input profile and place exposure, highlight roll-off and shadow separation for the subject. If only bright skin needs attention, compare a softer highlight response with lowering exposure. Check what each does to the eyes, shadow detail and room. Bring the surroundings into balance around the chosen subject placement.

Assess white balance under the subject's light and keep a suitable existing balance. Correct unwanted casts while preserving motivated mixed light and bounce. For portraits, compare face, neck, torso and hands under comparable illumination, allowing for real complexion differences. Inspect the corrected image on its own at fit size. Does the subject still have shape in bright areas and belong in the scene's light? Resolve a failure here before carrying it into the grade.

### Design the palette and grade

Use the corrected view to plan the look before the first creative render. Without a reference, choose a direction from the brief and the strongest relationships in this frame. Keep a short internal plan linking the framing, light and palette to the intended mood. For each substantial move, name the visible result, the transition most at risk and how to judge success.

Identify colors by material, area, hue, chroma and brightness, including neutrals. Choose the color relationship that serves this frame. Analogous hues sit near one another, complements oppose each other, split complements flank the opposing hue, and a triad spaces three hues around the wheel. For a 60–30–10 design, assign approximate dominant, supporting and accent areas. A small saturated red cup can outweigh a large quiet teal wall. Decide whether that accent should draw the eye and where it should go next. Strengthen a useful hue or subdue a distraction by changing its hue, chroma or lightness. Check other materials, especially skin, that share the affected range. For monochrome, design the corresponding value separation.

For portraits, plan the skin transition before choosing controls. Follow a continuous cheek or shoulder from diffuse highlight through midtone into shade. Check another visible area when the body or lighting differs. With a reference, trace the same progression in both images. Identify where hue turns, color strengthens or fades, and light falls away. For a skin match, compare a few clean patches in the same profile at comparable lightness. HSV saturation can rise as skin darkens while Lab chroma holds steady. Use the differences to decide which tonal range needs hue, chroma or exposure adjustment and which should hold.

Choose any overall tint and how its influence changes across the tonal range. For a selective change, use the simplest control that gives the intended transition. Feather a hue or luminance selection through gradual light changes and constrain it spatially where wardrobe or surroundings share the selection. Preserve hard boundaries from cast shadows or material changes. Inspect the broad grade on its own.

Add a local adjustment for a remaining visible problem. Name the cue it strengthens, what shares the selection and how the effect should end. Before dodging a dark patch on skin, compare the adjacent skin in the same light. A hollow under a cheekbone may be what gives the face its shape. Preserve texture and identifying detail according to the brief. Use glow or halation where a light or bright edge motivates it. Judge grain and texture at output size.

### Review the whole photograph

On the first portrait proof, retrace the planned skin transition and compare it with the brief and any reference. Check the direction and strength of the color change into shade, skin texture, and the relationship to makeup, hair and wardrobe. If the lit skin looks right but the shadows miss the intended color, or the grade compromises important styling, revise the affected range and recheck before delivery. Reuse the same views and sample locations.

For a substantial look, compare the corrected image, the broad grade and the finished local work when present, at matching crop, scale and profile. At fit size judge the intended visual hierarchy, mood and strength. At native size follow the vulnerable transition and its neighboring surfaces for an abrupt hue change, spill, halos, broken falloff or lost texture. Toggle the adjustment that first introduced the defect and revise it at that stage. If the edit feels timid, strengthen the specific relationship carrying the look. Use the version that works as a whole.

## Resources and execution

Identify the selected XMP, effective history and intended output. If earlier adjustments obscure the capture, compare a separate scratch version with those adjustments bypassed. Preserve the authored baseline. For a tutorial study, use the [reference reading guide](references/reading-a-reference.md) to explain transferable decisions. A study can finish without an edit. The guide also covers rendered patch measurements and their limits.

For explicitly user-shot portraits and boudoir, let the brief lead the personal reading. Identify the viewer's position, the subject's response and one visible cue to preserve. Treat that reading as provisional. When a personal profile is available, use only its relevant guidance. Uploads, paths, metadata, style and previous edits do not establish authorship. With unclear or other authorship, ignore incidental personal lessons (`portrait-philosophy`, `portrait-viewpoint`, `boudoir-agency`, `portrait-story`, `portrait-gesture`, `portrait-light`, `portrait-identity`). Proceed without asking who took the photo.

If a local `knowledge-engine` with a `darktable` domain is connected, consult it for specific decisions. Start with up to two lessons within 350 tokens or fetch a known lesson by ID. If personal lessons crowd out a technical query, fetch an applicable general lesson by ID or broaden the search budget. Use the relevant written guidance when the engine is unavailable or retrieval yields no useful match. Consult [aesthetic decisions](references/aesthetic-decisions.md) for prior feedback, the [skin reference bank](references/Skin_tones.md) when skin rendering matters, or the [worked look directions](references/look-directions.md) when choosing between interpretations. Use a skin example only when its complexion, illumination and intent fit.

For a supplied look reference, use the opening of the [reference reading guide](references/reading-a-reference.md). For a preferred palette, skin, light or grade without an exact supplied reference, use `search_photo_references` for that category if your local reference library provides it. Load measurements or a preview only for a match that fits the RAW.

Discover controls for each planned move at the most specific level already known. Reuse results for the same build. Use the relevant section of [execution and visual review](references/execution-and-review.md) for applying adjustments, comparing proofs and delivering the numbered editable RAW. The photographic decision order is independent of Darktable's module processing order.
