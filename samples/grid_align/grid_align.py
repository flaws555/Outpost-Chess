"""Snap a rough, hand-drawn selection of a chess board on screen onto the
board's real grid.

When a user drags a box around a board in another window, they are usually a
few pixels off. Every later step (cutting the image into 64 squares, reading
pieces, clicking moves) depends on the grid being exact, so Outpost corrects
the selection automatically.

Idea: light and dark squares change colour exactly on the grid lines. For every
candidate (x, y, size) near the user's box, add up the colour change along the
9 vertical and 9 horizontal lines that grid would have. The true grid scores far
higher than any shifted or resized one. Cumulative sums make each candidate's
score O(1) per line, so all ~2,000 candidates are scored in one vectorised NumPy
pass (tens of milliseconds).
"""
import numpy as np


def refine_region(img, approx, search=None):
    """Snap a roughly selected board onto the real grid.

    img     PIL image containing the board plus some margin around it
    approx  (x, y, size) of the user's selection inside `img`
    Returns (x, y, size) inside `img` where the grid lines best match the
    colour edges between squares. Light/dark squares change colour exactly on
    the grid lines, so the summed colour change along the 9 vertical and 9
    horizontal lines peaks sharply at the true position and size."""
    a = np.asarray(img.convert("RGB"), np.float32)
    H, W = a.shape[:2]
    x0, y0, s0 = (int(round(v)) for v in approx)
    if search is None:
        search = max(6, int(s0 * 0.025))
    # colour change between neighbouring columns / rows
    gx = np.abs(np.diff(a, axis=1)).sum(-1)                # (H, W-1): edge between x and x+1
    gy = np.abs(np.diff(a, axis=0)).sum(-1)                # (H-1, W)
    cx = np.vstack([np.zeros((1, gx.shape[1]), np.float64), gx.cumsum(0)])   # sums down a column
    cy = np.hstack([np.zeros((gy.shape[0], 1), np.float64), gy.cumsum(1)])   # sums along a row

    ds = np.arange(-search, search + 1)
    xs, ys, ss = np.meshgrid(x0 + ds, y0 + ds, s0 + ds, indexing="ij")
    xs, ys, ss = xs.ravel(), ys.ravel(), ss.ravel()
    ok = (xs >= 2) & (ys >= 2) & (xs + ss <= W - 2) & (ys + ss <= H - 2) & (ss >= 64)
    xs, ys, ss = xs[ok], ys[ok], ss[ok]
    if xs.size == 0:
        return approx
    k = np.arange(9)[None, :]
    q = ss[:, None] / 8.0
    X = np.round(xs[:, None] + k * q).astype(int)          # x of each vertical grid line
    Y = np.round(ys[:, None] + k * q).astype(int)
    top, bot = ys[:, None], (ys + ss)[:, None]
    lef, rig = xs[:, None], (xs + ss)[:, None]

    def vline(xi):                                         # edge strength along x = xi, over the board's height
        return (cx[bot, xi] - cx[top, xi]) / ss[:, None]

    def hline(yi):
        return (cy[yi, rig] - cy[yi, lef]) / ss[:, None]

    # the edge sits between pixels X-1 and X; allow half a pixel of anti-aliasing either side
    v = vline(X - 1) + 0.5 * (vline(X - 2) + vline(X))
    h = hline(Y - 1) + 0.5 * (hline(Y - 2) + hline(Y))
    w = np.array([0.5, 1, 1, 1, 1, 1, 1, 1, 0.5])[None, :]  # outer border counts less (depends on the page)
    score = (v * w).sum(1) + (h * w).sum(1)
    best = int(np.argmax(score))
    return int(xs[best]), int(ys[best]), int(ss[best])
