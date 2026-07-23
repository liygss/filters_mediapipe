import cv2
import numpy as np


def filtro_grid(roi: np.ndarray) -> np.ndarray:
    out = roi.copy()
    h, w = out.shape[:2]
    step = 22
    color = (235, 235, 235)

    overlay = out.copy()
    for x in range(0, w, step):
        cv2.line(overlay, (x, 0), (x, h), color, 1)
    for y in range(0, h, step):
        cv2.line(overlay, (0, y), (w, y), color, 1)

    out = cv2.addWeighted(overlay, 0.75, out, 0.25, 0)
    return out


def filtro_1(roi: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    out = np.zeros_like(roi)
    out[gray < 60] = (15, 8, 10)
    out[(gray >= 60) & (gray < 130)] = (118, 30, 214)
    out[(gray >= 130) & (gray < 195)] = (35, 140, 235)
    out[gray >= 195] = (235, 240, 240)
    return out


def filtro_2(roi: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape
    cell = 6
    yy, xx = np.meshgrid(np.arange(h), np.arange(w), indexing="ij")
    cx = (xx % cell) - cell / 2
    cy = (yy % cell) - cell / 2
    dist_center = np.sqrt(cx ** 2 + cy ** 2)
    radius = (1 - gray / 255.0) * (cell / 1.4)
    dot_mask = dist_center < radius
    out = np.full_like(roi, 245)
    out[dot_mask] = (15, 15, 15)
    return out


def filtro_3(roi: np.ndarray) -> np.ndarray:
    shift = 6
    b, g, r = cv2.split(roi)
    r_shift = np.roll(r, -shift, axis=1)
    b_shift = np.roll(b, shift, axis=1)
    out = cv2.merge([b_shift, g, r_shift])
    out[::3, :, :] = (out[::3, :, :] * 0.72).astype(np.uint8)
    return out


def filtro_5(roi: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    return cv2.applyColorMap(gray, cv2.COLORMAP_JET)


def filtro_6(roi: np.ndarray) -> np.ndarray:
    h, w = roi.shape[:2]
    sepia_kernel = np.array(
        [
            [0.272, 0.534, 0.131],
            [0.349, 0.686, 0.168],
            [0.393, 0.769, 0.189],
        ]
    )
    sepia = cv2.transform(roi, sepia_kernel)
    sepia = np.clip(sepia, 0, 255).astype(np.uint8)

    yy, xx = np.meshgrid(np.arange(h), np.arange(w), indexing="ij")
    cy, cx = h / 2, w / 2
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    max_dist = np.sqrt(cx ** 2 + cy ** 2) or 1.0
    vignette = np.clip(1 - 0.5 * (dist / max_dist), 0, 1)[..., None]

    out = (sepia * vignette).astype(np.uint8)
    noise = np.random.randint(0, 25, out.shape, dtype=np.uint8)
    out = cv2.add(out, noise)
    return out


def filtro_blanco(roi: np.ndarray) -> np.ndarray:
    blurred = cv2.GaussianBlur(roi, (35, 35), 0)
    white = np.full_like(roi, 255)
    out = cv2.addWeighted(blurred, 0.55, white, 0.45, 0)
    return out


def filtro_rosa(roi: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape
    cell = 5
    yy, xx = np.meshgrid(np.arange(h), np.arange(w), indexing="ij")
    cx = (xx % cell) - cell / 2
    cy = (yy % cell) - cell / 2
    dist_center = np.sqrt(cx ** 2 + cy ** 2)
    radius = (1 - gray / 255.0) * (cell / 1.3)
    dot_mask = dist_center < radius

    out = np.full_like(roi, (215, 190, 245))
    out[dot_mask] = (55, 20, 130)
    return out


def filtro_neon(roi: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 50, 150)
    edges = cv2.GaussianBlur(edges, (5, 5), 0)
    neon_map = cv2.applyColorMap(edges, cv2.COLORMAP_HOT)
    bg = np.zeros_like(roi)
    mask = edges > 0
    out = bg.copy()
    out[mask] = neon_map[mask]
    glow = cv2.GaussianBlur(out, (15, 15), 0)
    out = cv2.add(out, glow)
    return out


def filtro_glitch(roi: np.ndarray) -> np.ndarray:
    h, w = roi.shape[:2]
    out = roi.copy()
    num_slices = np.random.randint(4, 10)
    for _ in range(num_slices):
        y = np.random.randint(0, h)
        slice_h = np.random.randint(2, max(3, h // 15))
        shift = np.random.randint(-w // 8, w // 8)
        y_end = min(y + slice_h, h)
        out[y:y_end] = np.roll(out[y:y_end], shift, axis=1)
    b, g, r = cv2.split(out)
    r = np.roll(r, np.random.randint(-4, 4), axis=1)
    b = np.roll(b, np.random.randint(-4, 4), axis=0)
    out = cv2.merge([b, g, r])
    scanlines = np.zeros((h, w, 3), dtype=np.uint8)
    scanlines[::2, :] = 40
    out = cv2.subtract(out, scanlines)
    return out


def filtro_pixel(roi: np.ndarray) -> np.ndarray:
    h, w = roi.shape[:2]
    pixel_size = max(6, min(h, w) // 25)
    small_w = max(1, w // pixel_size)
    small_h = max(1, h // pixel_size)
    small = cv2.resize(roi, (small_w, small_h), interpolation=cv2.INTER_LINEAR)
    out = cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)
    return out


def filtro_oil(roi: np.ndarray) -> np.ndarray:
    out = roi.copy()
    for _ in range(4):
        out = cv2.bilateralFilter(out, 9, 75, 75)
    kernel = np.array([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]], dtype=np.float32)
    out = cv2.filter2D(out, -1, kernel)
    out = np.clip(out, 0, 255).astype(np.uint8)
    return out


FILTROS = [
    filtro_grid,
    filtro_1,
    filtro_2,
    filtro_3,
    filtro_5,
    filtro_6,
    filtro_blanco,
    filtro_rosa,
    filtro_neon,
    filtro_glitch,
    filtro_pixel,
    filtro_oil,
]

FILTER_NAMES = [
    "Grid",
    "Duotone",
    "Halftone",
    "Glitch RGB",
    "Thermal",
    "Vintage",
    "Frosted",
    "Pink Dot",
    "Neon",
    "Glitch",
    "Pixel",
    "Oil Paint",
]
