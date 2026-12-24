"""Letters as shapes and torn paper. A picture on GitHub cannot load a font, so every word becomes a path."""
import io
import random

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont


class Face:
    def __init__(self, path, **axes):
        font = TTFont(path)
        font.flavor = None
        data = io.BytesIO()
        font.save(data)
        self.face = hb.Face(data.getvalue())
        self.font = hb.Font(self.face)
        if axes:
            self.font.set_variations(axes)
        self.em = self.face.upem

    def _shape(self, text):
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        hb.shape(self.font, buffer)
        if any(glyph.codepoint == 0 for glyph in buffer.glyph_infos):
            raise ValueError(f"The font has no letter for something in: {text}")
        return buffer

    def width(self, text, size):
        return sum(p.x_advance for p in self._shape(text).glyph_positions) * size / self.em

    def draw(self, text, x, y, size, fill, anchor="start"):
        if anchor != "start":
            x -= self.width(text, size) * (0.5 if anchor == "middle" else 1)
        scale = size / self.em
        pen = SVGPathPen(None, ntos=lambda n: f"{n:.1f}".rstrip("0").rstrip("."))
        buffer = self._shape(text)
        for glyph, place in zip(buffer.glyph_infos, buffer.glyph_positions):
            at = (scale, 0, 0, -scale, x + place.x_offset * scale, y - place.y_offset * scale)
            self.font.draw_glyph_with_pen(glyph.codepoint, TransformPen(pen, at))
            x += place.x_advance * scale
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def noise(count, waves, seed):
    """Heights of a torn line: long waves with short ones on top."""
    r = random.Random(seed)
    layers = [(size, [r.uniform(-high, high) for _ in range(int(count / size) + 3)]) for size, high in waves]
    out = []
    for i in range(count + 1):
        total = 0
        for size, knots in layers:
            at, part = divmod(i / size, 1)
            total += knots[int(at)] * (1 - part) + knots[int(at) + 1] * part
        out.append(total)
    return out


STEP = 5
TEAR = [(48, 5), (15, 2.4), (5, 1.5), (2, 1)]
FIBRE = [(20, 2), (4, 1.4), (1, 0.9)]


def outline(points):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points) + "z"


def sheet(x0, y0, x1, y1, paper, fibre, seed, torn="trbl", rim=7):
    """One piece of paper. The sides in `torn` (top, right, bottom, left) show the white fibre."""
    sides = {
        "t": ((x0, y0), (x1, y0), (0, 1)),
        "r": ((x1, y0), (x1, y1), (-1, 0)),
        "b": ((x1, y1), (x0, y1), (0, -1)),
        "l": ((x0, y1), (x0, y0), (1, 0)),
    }
    inner, outer = [], []
    for k, (name, (start, end, inward)) in enumerate(sides.items()):
        length = abs(end[0] - start[0]) + abs(end[1] - start[1])
        count = max(2, round(length / STEP))
        cut = noise(count, TEAR, seed * 10 + k)
        rag = noise(count, FIBRE, seed * 10 + k + 5)
        for i in range(count + 1):
            u = i / count
            px, py = start[0] + (end[0] - start[0]) * u, start[1] + (end[1] - start[1]) * u
            deep = 9 + rim + cut[i] if name in torn else 0
            thin = max(0.5, deep - rim - rag[i]) if name in torn else 0
            inner.append((px + inward[0] * deep, py + inward[1] * deep))
            outer.append((px + inward[0] * thin, py + inward[1] * thin))
    # At a corner both sides pull inwards, so the corner belongs to both.
    for points in (inner, outer):
        lengths = [max(2, round((x1 - x0) / STEP)) + 1, max(2, round((y1 - y0) / STEP)) + 1] * 2
        ends = [sum(lengths[: i + 1]) for i in range(4)]
        for k, end in enumerate(ends):
            a, b = end - 1, end % len(points)
            corner = (points[b][0], points[a][1]) if k % 2 == 0 else (points[a][0], points[b][1])
            points[a] = points[b] = corner
            # Drop the noise that runs past the corner.
            for i in range(1, 5):
                p, q = points[a - i], points[(b + i) % len(points)]
                if k % 2 == 0:
                    points[a - i] = (min(p[0], corner[0]), p[1])
                    points[(b + i) % len(points)] = (q[0], max(q[1], corner[1]))
                    if k == 2:
                        points[a - i] = (max(p[0], corner[0]), p[1])
                        points[(b + i) % len(points)] = (q[0], min(q[1], corner[1]))
                else:
                    points[a - i] = (p[0], min(p[1], corner[1]) if k == 1 else max(p[1], corner[1]))
                    points[(b + i) % len(points)] = (min(q[0], corner[0]) if k == 1 else max(q[0], corner[0]), q[1])
    return f'<path fill="{fibre}" d="{outline(outer)}"/><path fill="{paper}" d="{outline(inner)}"/>', outline(inner)
