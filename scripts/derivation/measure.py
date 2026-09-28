"""Medidas de peso: rasteriza a 1 unidade = 1 px e mede corridas de tinta."""
import numpy as np
from PIL import Image, ImageDraw
from matplotlib.path import Path as MplPath
from study import segs_to_mpl

OFF_X, OFF_Y, W, H = 300, 350, 1500, 1100


def raster(item):
    w, segs = item
    v, c = segs_to_mpl(segs, dx=OFF_X, dy=OFF_Y)
    path = MplPath(v, c)
    polys = path.to_polygons(closed_only=True)
    # regra nonzero: rasteriza cada polígono com sinal via acumulação
    acc = np.zeros((H, W), np.int32)
    for poly in polys:
        img = Image.new("L", (W, H), 0)
        ImageDraw.Draw(img).polygon([(x, H - y) for x, y in poly], fill=1)
        arr = np.array(img, np.int32)
        area = 0.5 * np.sum(poly[:-1, 0] * poly[1:, 1] - poly[1:, 0] * poly[:-1, 1])
        acc += arr if area > 0 else -arr
    return acc != 0


def runs(line):
    out, start = [], None
    for i, v in enumerate(line):
        if v and start is None:
            start = i
        elif not v and start is not None:
            out.append((start, i)); start = None
    if start is not None:
        out.append((start, len(line)))
    return out


def hruns(mask, y):
    """Corridas horizontais na altura y (unidades da fonte)."""
    row = mask[H - (y + OFF_Y)]
    return [(a - OFF_X, b - a) for a, b in runs(row)]


def vruns(mask, x):
    col = mask[:, x + OFF_X][::-1]
    return [(a - OFF_Y, b - a) for a, b in runs(col)]


def extent(mask):
    ys, xs = np.where(mask)
    return (xs.min() - OFF_X, xs.max() - OFF_X, (H - ys.max()) - OFF_Y, (H - ys.min()) - OFF_Y)
