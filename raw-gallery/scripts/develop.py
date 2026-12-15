import io

import cv2 as cv
import numpy as np
import rawpy
from PIL import Image


def colorfit(c, ref):
    # Fit global chroma transform. No spatial information from the preview is rendered.
    X = c.reshape(-1, 3)[::7].astype("d")
    Y = ref.reshape(-1, 3)[::7].astype("d")
    q = np.eye(3)
    for _ in range(4):
        d = np.linalg.norm(Y - X @ q, axis=1)
        w = (1 / (1 + (d / 0.075) ** 2))[:, None]
        q = np.linalg.solve(
            X.T @ (X * w) + 1.8 * np.eye(3), X.T @ (Y * w) + 1.8 * np.eye(3)
        )
    return np.clip(q - np.eye(3), -0.48, 0.48).astype("f")


cv.setNumThreads(4)


def preview(raw):
    thumb = raw.extract_thumb()
    im = (
        Image.open(io.BytesIO(thumb.data))
        if thumb.format == rawpy.ThumbFormat.JPEG
        else Image.fromarray(thumb.data)
    )
    im.draft("RGB", (760, 760))
    im = im.convert("RGB").rotate(
        {6: -90, 5: 90, 3: 180}.get(raw.sizes.flip, 0), expand=True
    )
    im.thumbnail((760, 760), Image.Resampling.LANCZOS)
    return im


def develop(path, mode, deg, X, Y, crop, ev, iso):
    with rawpy.imread(str(path)) as raw:
        a = raw.postprocess(
            use_camera_wb=True,
            output_bps=16,
            no_auto_bright=True,
            gamma=(1, 1),
            highlight_mode=rawpy.HighlightMode.Blend,
        )
        ref = preview(raw)
    ref = np.array(ref)
    h, w = a.shape[:2]
    if abs(w / h - ref.shape[1] / ref.shape[0]) > 0.04:
        raise ValueError("Select an uncropped 3:2 camera preview")
    k = 0.006 + abs(np.sin(np.radians(deg))) * max(h / w, w / h) * 0.52
    box = np.clip(np.array(crop) / 100, k, 1 - k)
    if min(box[2:] - box[:2]) < 0.1:
        raise ValueError("Crop must retain at least 10% per axis")

    def align(img):
        h, w = img.shape[:2]
        if deg:
            img = cv.warpAffine(
                img,
                cv.getRotationMatrix2D((w / 2, h / 2), deg, 1),
                (w, h),
                flags=cv.INTER_CUBIC,
            )
        level, t, r, b = np.rint(box * [w, h, w, h]).astype(int)
        return img[t:b, level:r]

    a = align(a)
    ref = align(ref)
    before = Image.fromarray(ref)
    h, w = a.shape[:2]
    H, W = ref.shape[:2]
    a = a.astype("f") / 65535
    ref = ref.astype("f") / 255
    wt = np.array([[0.2126, 0.7152, 0.0722]], np.float32)

    def lum(q):
        return cv.transform(q, wt)

    def up(q):
        return cv.resize(q, (w, h), interpolation=cv.INTER_CUBIC)

    def blur(q, s):
        return cv.GaussianBlur(q, (0, 0), s)

    def ramp(v, p, q):
        t = np.clip((v - p) / (q - p), 0, 1)
        return t * t * (3 - 2 * t)

    rx = lum(ref)
    level = lum(a)
    p = np.percentile(level[::6, ::6], [0.5, 50, 94, 99.8])
    black = min(0.012, p[0] * 0.63)
    target = np.clip(np.percentile(rx, 94) * 0.74 + 0.235, 0.58, 0.88)
    exp = float(
        np.clip(
            0.87 * target**2 / ((1 - 0.86 * target**2) * max(0.001, p[2] - black)),
            1.45,
            7.5,
        )
    )
    exp *= 2.0**ev
    v = np.maximum(level - float(black), 0) * exp
    z = np.sqrt(v / (0.87 + 0.86 * v))
    z += 0.5 * z * (1 - z) * (2 * z - 1) + 0.02 * z
    small = cv.resize(z, (W, H), interpolation=cv.INTER_AREA)
    x = np.linspace(0, 1, W, dtype="f")[None, :]
    y = np.linspace(0, 1, H, dtype="f")[:, None]

    def spot(cx, cy, sx, sy):
        return np.exp(-(((x - cx) / sx) ** 2) - ((y - cy) / sy) ** 2)

    X = (X / 100 - box[0]) / (box[2] - box[0])
    Y = (Y / 100 - box[1]) / (box[3] - box[1])
    focus = spot(float(X), float(Y), 0.31, 0.32)
    edge = 1 - spot(0.5, 0.5, 0.64, 0.67)
    mid = 4 * small * (1 - small)
    hi = mid * small
    sh = mid * (1 - small)
    sea = mode in ("surf", "sea")
    sat = 1.06
    mix = 0.52
    warm = 0
    cool = 0
    adj = 0.075 * focus - 0.095 * edge
    if mode in ("sky", "sea", "surf"):
        blue = ramp(
            cv.resize(a[:, :, 2] - a[:, :, 0], (W, H), interpolation=cv.INTER_AREA),
            0.01,
            0.16,
        )
        adj = (
            0.054 * focus
            - 0.068 * edge
            - (0.09 if mode != "surf" else 0.015) * (1 - y) ** 2
        )
        mix = 0.91 if sea else 0.68
        sat = 0.95
        warm = 0.046 * hi * (1 - blue)
        if sea:
            adj -= 0.09 * blue
            cool = 0.065 * blue * mid
            sat = 1.09
    elif mode == "mist":
        adj = 0.09 * focus - 0.105 * y - 0.028 * edge
        warm = 0.115 * hi
        cool = 0.13 * sh
        mix = 0.28
        sat = 0.78
    elif mode == "bloom":
        adj = 0.077 * focus - 0.15 * (1 - focus) * mid - 0.06 * edge
        warm = 0.048 * hi * focus
        cool = 0.064 * sh
        sat = 0.87 + 0.29 * focus
        mix = 0.39
    elif mode == "wood":
        warm = 0.095 * hi
        cool = 0.073 * sh
        mix = 0.62
        sat = 1.12
    elif mode in ("amber", "night", "hall", "food"):
        warm = {"amber": 0.125, "night": 0.088, "hall": 0.076, "food": 0.092}[mode] * hi
        cool = (0.105 if mode == "night" else 0.052) * sh
        mix = 0.39 if mode == "amber" else 0.55
        if mode == "night":
            adj += 0.05 * sh
        if mode == "food":
            adj -= 0.14 * (1 - focus)
            mix = 0.9
            sat = 1.18
            warm = 0.065 * focus * mid
    elif mode == "mono":
        sat = 0
        mix = 0
        adj += 0.17 * (small - 0.5)
    adj = (
        adj * mid
        + np.clip(
            0.085 * (small - cv.bilateralFilter(small, 13, 0.065, 4)), -0.005, 0.005
        )
        + 0.08 * (small - 0.49) * mid
    )
    zz = z + up(adj)
    low = blur(zz, 0.92)
    zz += np.clip((zz - low) * (0.29 if iso < 1000 else 0.13), -0.012, 0.012)
    if iso >= 1600:
        zz = 0.72 * zz + 0.28 * low
    for i in range(3):
        c = (
            (np.sqrt(a[:, :, i] + 0.001) - np.sqrt(level + 0.001))
            * np.sqrt(float(exp)).astype("f")
            / (1 + 0.8 * v)
        )
        c = blur(c, 1.55 if iso >= 1000 else 0.78)
        a[:, :, i] = c
    cm = colorfit(
        cv.resize(a, (W, H), interpolation=cv.INTER_AREA), ref - rx[:, :, None]
    )
    result = np.empty_like(a)
    for i, tint in enumerate(
        [warm - cool, 0.19 * warm + 0.12 * cool, 0.86 * cool - 0.92 * warm]
    ):
        c = a[:, :, i]
        delta = cv.transform(a, cm[:, i].reshape(1, 3))
        u = (
            zz
            + (c + delta * mix) * (up(sat) if isinstance(sat, np.ndarray) else sat)
            + (up(tint) if isinstance(tint, np.ndarray) else 0)
        )
        lo = u < 0.05
        hi2 = u > 0.92
        u[lo] = 0.009 + 0.041 * np.exp((u[lo] - 0.05) / 0.041)
        u[hi2] = 0.92 + 0.077 * (1 - np.exp((0.92 - u[hi2]) / 0.077))
        result[:, :, i] = u
    return before, Image.fromarray(np.clip(result * 255 + 0.5, 0, 255).astype("uint8"))
