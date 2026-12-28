"""Offline test of detect_color_and_target() from python/main.py.

No arm, Arduino or camera needed. The function is extracted from main.py
unchanged and run on computer-generated scenes, so the scores describe the
detection logic only, NOT real camera accuracy or pick-and-place success.

Run:  python tests/evaluate_detection.py
"""
import ast
import time
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
N = 500            # scenes per condition
W, H = 640, 480

tree = ast.parse((ROOT / "python/main.py").read_text(encoding="utf-8"))
func = next(n for n in tree.body
            if isinstance(n, ast.FunctionDef) and n.name == "detect_color_and_target")
ns = {"cv2": cv2, "np": np}
exec(compile(ast.Module([func], []), "main.py", "exec"), ns)
detect = ns["detect_color_and_target"]

HUES = {"green": (48, 72), "blue": (104, 120), "red": (0, 6), "yellow": (24, 30)}


def scene(rng, blocks, gain=1.0, noise=6, cast=(1, 1, 1)):
    """blocks: list of (colour, side); side 1 = left half, 2 = right half."""
    img = np.full((H, W, 3), rng.integers(110, 200), np.float32)
    img += cv2.resize(rng.normal(0, 12, (12, 16, 3)).astype(np.float32), (W, H))
    for colour, side in blocks:
        size = int(rng.integers(50, 110))
        half = size * 0.75
        lo, hi = (half, W / 2 - half) if side == 1 else (W / 2 + half, W - half)
        centre = (float(rng.uniform(lo, hi)), float(rng.uniform(half, H - half)))
        hsv = np.uint8([[[rng.integers(*HUES[colour]), rng.integers(150, 235),
                          rng.integers(120, 225)]]])
        bgr = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)[0, 0].tolist()
        box = cv2.boxPoints((centre, (size, size), float(rng.uniform(0, 90))))
        cv2.fillPoly(img, [box.astype(np.int32)], bgr)
    img = img * gain * np.array(cast, np.float32) + rng.normal(0, noise, img.shape)
    img = np.clip(img, 0, 255).astype(np.uint8)
    cv2.line(img, (W // 2, 0), (W // 2, H), (255, 255, 255), 2)  # as main.py does
    return img


CONDITIONS = {
    "Normal light": {},
    "Dim (45% brightness)": {"gain": 0.45},
    "Bright (140%, clipped)": {"gain": 1.4},
    "Warm colour cast": {"cast": (0.7, 0.95, 1.15)},
    "Heavy sensor noise": {"noise": 30},
}


def main():
    rng = np.random.default_rng(42)
    print(f"{N} scenes per row, seed 42")
    print(f"{'Condition':26s}{'Green':>8s}{'Blue':>8s}")
    for name, kw in CONDITIONS.items():
        score = {}
        for colour, other in (("green", "blue"), ("blue", "green")):
            ok = 0
            for _ in range(N):
                side = int(rng.integers(1, 3))
                f = scene(rng, [(colour, side)], **kw)
                # correct = right side found AND other colour not reported
                ok += detect(f, colour) == side and detect(f, other) is None
            score[colour] = ok
        print(f"{name:26s}{score['green']/N:8.1%}{score['blue']/N:8.1%}")

    false = 0
    for _ in range(N):
        f = scene(rng, [("red", 1), ("yellow", 2)])
        false += detect(f, "green") is not None or detect(f, "blue") is not None
    print(f"False detections, red + yellow blocks only: {false}/{N}")

    both = 0
    for _ in range(N):
        s = int(rng.integers(1, 3))
        f = scene(rng, [("green", s), ("blue", 3 - s)])
        both += detect(f, "green") == s and detect(f, "blue") == 3 - s
    print(f"Green and blue together, both located: {both}/{N}")

    f = scene(rng, [("green", 1), ("blue", 2)])
    t = time.perf_counter()
    for _ in range(300):
        detect(f, "green"), detect(f, "blue")
    print(f"Time per {W}x{H} frame, both colours: "
          f"{(time.perf_counter() - t) / 300 * 1000:.1f} ms")

    tiles = []
    for blocks, kw in (([("green", 1)], {}), ([("blue", 2)], {}),
                       ([("green", 2), ("blue", 1)], {}),
                       ([("green", 1)], CONDITIONS["Dim (45% brightness)"])):
        f = scene(rng, blocks, **kw)
        text = [f"{c}: target {detect(f, c)}" if detect(f, c) else f"{c}: none"
                for c in ("green", "blue")]
        cv2.rectangle(f, (0, 0), (W, 44), (30, 30, 30), -1)
        cv2.putText(f, "   ".join(text), (12, 31), cv2.FONT_HERSHEY_SIMPLEX,
                    0.9, (255, 255, 255), 2, cv2.LINE_AA)
        tiles.append(f)
    out = ROOT / "docs/detection_samples.png"
    out.parent.mkdir(exist_ok=True)
    cv2.imwrite(str(out), np.vstack([np.hstack(tiles[:2]), np.hstack(tiles[2:])]))


if __name__ == "__main__":
    main()
