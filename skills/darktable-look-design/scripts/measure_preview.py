"""Measure opaque SDR RGB preview files and optional oriented, normalized rectangles."""

import argparse
import io
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageCms, ImageOps


def load_srgb(path, assume_srgb):
    with Image.open(path) as image:
        if image.format not in {"JPEG", "PNG"} or image.mode not in {"RGB", "RGBA"}:
            raise ValueError("Use an 8-bit RGB SDR JPEG or PNG preview.")
        if getattr(image, "n_frames", 1) != 1:
            raise ValueError("Choose a single SDR frame.")
        tagged_srgb = image.format == "PNG" and "srgb" in image.info
        if image.format == "PNG":
            with path.open("rb") as stream:
                header = stream.read(33)
            if len(header) < 25 or header[24] != 8:
                raise ValueError("Use an 8-bit SDR preview for this measurement.")
            # cICP may describe HDR or a different transfer curve even on 8-bit files.
            with path.open("rb") as stream:
                stream.seek(8)
                while chunk := stream.read(8):
                    if len(chunk) != 8:
                        raise ValueError("Incomplete PNG.")
                    size = int.from_bytes(chunk[:4], "big")
                    if chunk[4:] == b"cICP":
                        if size != 4 or stream.read(4) != bytes([1, 13, 0, 1]):
                            raise ValueError("Convert non-sRGB cICP data to a known SDR sRGB preview.")
                        tagged_srgb = True
                        stream.seek(4, 1)
                        continue
                    if chunk[4:] == b"IEND":
                        break
                    stream.seek(size + 4, 1)
        elif getattr(image, "bits", 8) != 8:
            raise ValueError("Choose an 8-bit JPEG preview.")
        if image.mode == "RGBA" or "transparency" in image.info:
            if image.convert("RGBA").getchannel("A").getextrema()[0] != 255:
                raise ValueError("Composite transparency against the intended background first.")
        icc = image.info.get("icc_profile")
        rgb = ImageOps.exif_transpose(image).convert("RGB")
        if icc:
            profile = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            converted = ImageCms.profileToProfile(
                rgb, profile, ImageCms.createProfile("sRGB"),
                renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC, outputMode="RGB"
            )
            return converted, "embedded_icc", ImageCms.getProfileDescription(profile).strip()
        if tagged_srgb:
            return rgb, "png_srgb", "sRGB"
        if assume_srgb:
            return rgb, "assumed_srgb", None
        raise ValueError("Missing ICC or PNG sRGB tag. Use --assume-srgb only for a known SDR sRGB rendering.")


def read_roi(arg):
    try:
        name, values = arg.split("=", 1)
        box = [float(item) for item in values.split(",")]
        left, top, right, bottom = box
        if not name.strip() or not (0 <= left < right <= 1 and 0 <= top < bottom <= 1):
            raise ValueError
    except ValueError:
        raise argparse.ArgumentTypeError("Expected name=left,top,right,bottom with increasing normalized edges.") from None
    return name, box


def measure_region(rgb, box):
    width, height = rgb.size
    left, top, right, bottom = box
    region = rgb.crop((math.floor(left * width), math.floor(top * height),
                       math.ceil(right * width), math.ceil(bottom * height)))
    step = max(1, math.ceil(math.sqrt(region.width * region.height / 262144)))
    # Sample pixel centers on a fixed grid. Resizing would alter endpoint counts.
    start_x = min(region.width - 1, step // 2)
    start_y = min(region.height - 1, step // 2)
    codes = np.asarray(region)[start_y::step, start_x::step].reshape(-1, 3)
    encoded = codes.astype(np.float64) / 255.0
    linear = np.where(encoded <= 0.04045, encoded / 12.92, ((encoded + 0.055) / 1.055) ** 2.4)
    xyz = linear @ np.array([[0.4124564, 0.2126729, 0.0193339],
                             [0.3575761, 0.7151522, 0.1191920],
                             [0.1804375, 0.0721750, 0.9503041]])
    y_quantiles = np.quantile(xyz[:, 1], [0.05, 0.5, 0.95])
    ratio = xyz / [0.95047, 1.0, 1.08883]
    delta = 6 / 29
    fx, fy, fz = np.where(ratio > delta**3, np.cbrt(ratio),
                          ratio / (3 * delta**2) + 4 / 29).T
    lab = np.column_stack([116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)])
    return {
        "box": box, "stride": step, "samples": len(codes),
        "y_p05_p50_p95": np.round(y_quantiles, 6).tolist(),
        "lab_d65_median": np.round(np.median(lab, axis=0), 3).tolist(),
        "endpoint_fraction": {
            "low_rgb": np.mean(codes == 0, axis=0).round(6).tolist(),
            "high_rgb": np.mean(codes == 255, axis=0).round(6).tolist(),
            "any_low": round(float((codes == 0).any(axis=1).mean()), 6),
            "any_high": round(float((codes == 255).any(axis=1).mean()), 6),
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preview", type=Path)
    parser.add_argument("--assume-srgb", action="store_true")
    parser.add_argument("--roi", action="append", type=read_roi, default=[])
    args = parser.parse_args()
    regions = {"frame": [0, 0, 1, 1]}
    for name, box in args.roi:
        if name in regions:
            parser.error(f"Duplicate region name: {name}")
        regions[name] = box
    try:
        rgb, origin, description = load_srgb(args.preview, args.assume_srgb)
        result = {
            "file": args.preview.name, "domain": "8bit_srgb_sdr",
            "profile_basis": origin, "source_profile": description, "size": list(rgb.size),
            "regions": {name: measure_region(rgb, box) for name, box in regions.items()},
        }
    except (OSError, ValueError, ImageCms.PyCMSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
