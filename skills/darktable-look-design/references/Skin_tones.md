# Skin tone reference bank

Use this collection when planning a portrait grade. Each entry describes a skin rendering the photographer likes and the conditions in which it can look natural. Choose an entry by the subject’s complexion, the color and direction of the light, and the brief. The measurements describe finished SDR images. Compare them with skin patches in an sRGB proof of the candidate grade.

## Honey-gold light and bronze shadows

Approved visual preference, 29 November 2026. Two close body studies share a soft honey-gold on the illuminated skin. Across the turning plane, the skin becomes a richer amber-brown and then a deep bronze. Most of the change comes from brightness and saturation. The two references offer different ways for hue to travel through the shadows.

### Measured skin colors

HSB uses conventional HSV on encoded sRGB. Hue is in degrees. Saturation and brightness (value) are percentages. Brightness is the largest of the three encoded RGB channels. Each cell gives the median across patches followed by the observed patch range in parentheses. Values are rounded to one decimal place.

| Skin region | Patches | Hue ° | Saturation % | Brightness % |
|---|---:|---:|---:|---:|
| Diffuse highlight, both studies | 10 | 29.6 (28.6–31.2) | 47.4 (37.3–51.9) | 66.7 (63.5–72.5) |
| Turning midtone, both studies | 10 | 28.2 (26.1–29.4) | 62.5 (60.1–70.0) | 53.5 (47.5–60.0) |
| Skin in shade, redder bronze variation | 5 | 22.1 (20.4–25.2) | 85.0 (80.5–87.6) | 25.3 (22.7–30.2) |
| Skin in shade, golden bronze variation | 5 | 28.5 (26.8–29.2) | 82.3 (81.2–83.3) | 22.0 (18.4–31.0) |
| Lighter arm and hand, separate check | 4 | 26.0 (22.9–28.9) | 29.9 (27.5–36.4) | 73.1 (70.2–75.7) |

**Two measured paths through the same look.** Each triplet below is H° / S% / B%, rounded to whole units. Read left to right from diffuse highlight through midtone into shade.

- **Redder bronze, across the thigh.** 30 / 44 / 69 → 27 / 63 / 54 → 22 / 85 / 25. The shadow moves toward red-orange as the thigh turns away from the light.
- **Golden bronze, across the torso.** 30 / 50 / 66 → 29 / 68 / 51 → 29 / 82 / 22. The hue stays close to 29° while brightness falls and saturation rises.

### Applying the look in darktable

Use this look when the capture supports warm diffuse light, textured skin and a gradual turn into shade. Start with the source exposure and white balance. Follow one continuous area of skin from light into shadow and decide which of the two paths fits its existing color. Adjust tonal placement first. Keep the lit plane relatively soft in color, then use Color Balance RGB or the Color Equalizer for the residual hue and chroma differences. HSB values are output checks. Darktable’s grading wheel angles, saturation sliders and exposure controls use different scales.

The high shadow saturation belongs to very dark **skin**. At roughly 22–25% brightness it reads as brown. Applying the same saturation to a bright cheek, the whole shadow range or neutral clothing would change the look substantially. Let the darkest contact shadows follow the photograph. On lighter skin or under cooler fill, start with the relationship between the lit and shaded patches and scale the strength to preserve the complexion and the light. The lighter hand and arm in the first study show how much variation can belong in one frame. For a face, judge the forehead, cheek, jaw and neck in comparable light and preserve the subject’s natural variation through the lips and cheeks.

### Sampling basis

Both JPEGs were 1080 × 1350, 8-bit RGB with no embedded ICC profile. sRGB was assumed. Each study supplied five separate 64 × 64 pixel patches in each of three regions selected by visible illumination. Four further 64 × 64 patches sampled the arm and hand in the thigh study. All 34 patches were visually checked for placement within skin and clear of fruit, cloth and contact edges. Diffuse highlights describe the broad lit surface. The wet torso contains small glints, which the patch median suppresses.

For each patch, take the per-channel median of all 4,096 native RGB pixels, then convert that representative RGB color to HSB. Give each patch equal weight. Report the median and min–max of patch representatives for each region. These ranges describe the sampled areas and retain their meaning without the source images.

## Muted skin in soft indoor window light

Approved visual preference, 3 December 2026. Broad side light gives the skin a muted peach-brown in the light, a gradual warm turn through the midtones, and deeper brown in shade. Use this for low-key indoor portraits with soft, directional light. For an outdoor adaptation, transfer the restrained warmth and light-to-shadow relationship as the capture allows.

### Measured skin colors

Each cell gives the median and observed range across six patches. HSB is conventional HSV on encoded sRGB. Brightness is the largest encoded RGB channel. L* is CIELAB lightness relative to the sRGB D65 white.

| Skin region | Patches | Hue ° | Saturation % | Brightness % | L* |
| --- | ---: | ---: | ---: | ---: | ---: |
| Diffuse light | 6 | 24.2 (21.8–28.0) | 36.7 (35.4–44.1) | 60.0 (57.3–64.3) | 52.3 (49.7–57.5) |
| Turning midtone | 6 | 25.1 (22.8–26.3) | 43.9 (41.3–52.3) | 50.2 (42.7–56.5) | 43.5 (35.3–48.9) |
| Open shadow | 6 | 23.0 (15.5–26.7) | 62.3 (55.7–69.2) | 25.5 (20.0–38.0) | 17.6 (13.1–31.2) |

### Applying the look in darktable

Correct the source cast first while retaining the direction and color differences of the captured light. Compare diffuse skin, a turning plane and open shade on the same subject in an sRGB proof. The lit cheek is RGB 149/114/94, with subdued chroma. Open shadow can show higher HSB saturation while reading brown at low brightness. Apply that relationship locally to skin and scale it to the subject and lighting. The indoor brightness measurements describe this reference exposure.

### Sampling basis

Source WebP (1440 × 1800, 8-bit RGB). Its embedded uRGB profile was converted to sRGB before sampling. Each value represents the channel medians of a visually checked 32 × 32 native-pixel square. Coordinates are patch centers in the source raster, counted from the top-left starting at zero. Half values are medians between two 8-bit codes.

| Skin region | Patch | Center x, y | Median sRGB |
| --- | --- | --- | --- |
| Diffuse light | Forehead | 664, 126 | 154/119/98 |
| Diffuse light | Outer forehead | 632, 158 | 164/130/106 |
| Diffuse light | Lit cheek | 716, 261 | 149/114/94 |
| Diffuse light | Left chest | 708, 597 | 164/132/104 |
| Diffuse light | Left side waist | 652, 910 | 152/116/85 |
| Diffuse light | Lit thigh | 318, 1175 | 146/111/88.5 |
| Turning midtone | Cheek near jaw | 735, 321 | 118/88/68 |
| Turning midtone | Upper chest | 804, 542 | 144/109/84 |
| Turning midtone | Right ribs | 958, 739 | 138/106/81 |
| Turning midtone | Waist | 669, 993 | 141/104/77 |
| Turning midtone | Abdomen | 641, 1146 | 109/76/52 |
| Turning midtone | Turning thigh | 305, 1300 | 111/77.5/57 |
| Open shadow | Jaw turn | 781, 359 | 65/34/20 |
| Open shadow | Collarbone shade | 1004, 535 | 97/67/43 |
| Open shadow | Side torso | 1020, 848 | 58/36/21 |
| Open shadow | Side waist | 918, 1058 | 65/38/22 |
| Open shadow | Lower abdomen | 695, 1306 | 82/53/34 |
| Open shadow | Shaded thigh | 251, 1530 | 51/28/20 |

Knowledge MCP lesson ID: `skin-muted-indoor-diffused` in the `darktable` domain.

## Adding another preference

Append a named look when the photographer identifies another skin rendering they like. Record its lighting and complexion context, measured highlight-to-shadow path, patch counts and size, color-space assumptions, and meaningful variations within the frame. Keep distinct shadow hues or a paler secondary skin area visible when pooling them would hide a choice that matters in grading.
