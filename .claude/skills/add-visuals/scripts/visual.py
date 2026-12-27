#!/usr/bin/env python3
"""Draw diagrams for the notes. Needs Pillow (python3 -m pip install Pillow).

  visual.py render SPEC.json OUT.png|OUT.gif   draw one visual
  visual.py preview IN.gif OUT.png             contact sheet: one picture per step
  visual.py pending [FOLDER]                   notes that have no image yet
  visual.py check [FOLDER]                     check images linked from the notes

The spec format is documented in ../SKILL.md, with samples in ../examples.
"""
import json
import math
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[4]
SCALE = 2                       # draw large, then shrink, for smooth edges
NODE_W, COL_GAP, ROW_GAP, MARGIN = 190, 130, 84, 36
MAX_COLS, MAX_ROWS, MAX_STEPS = 5, 6, 10
MAX_BYTES = 2_000_000
INK, MUTED, LINE, ACTIVE, PAPER = "#1f2937", "#4b5563", "#64748b", "#c2410c", "#ffffff"
COLORS = {                      # fill, border
    "blue": ("#dbeafe", "#2563eb"), "green": ("#dcfce7", "#15803d"),
    "orange": ("#ffedd5", "#c2410c"), "purple": ("#ede9fe", "#6d28d9"),
    "red": ("#fee2e2", "#b91c1c"), "gray": ("#f1f5f9", "#475569"),
}
FONTS = {
    "regular": ["Arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf",
                "DejaVuSans.ttf", "LiberationSans-Regular.ttf"],
    "bold": ["Arial Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
             "arialbd.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"],
    "mono": ["Menlo.ttc", "/System/Library/Fonts/Menlo.ttc", "consola.ttf",
             "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf"],
}
_fonts = {}


def fail(message):
    sys.exit(f"error: {message}")


def pillow():
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        fail("Pillow is not installed; run: python3 -m pip install Pillow")
    return Image, ImageDraw, ImageFont


def font(kind, size):
    if (kind, size) not in _fonts:
        _, _, image_font = pillow()
        for name in FONTS[kind]:
            try:
                _fonts[kind, size] = image_font.truetype(name, size * SCALE)
                break
            except OSError:
                continue
        else:
            fail(f"no {kind} font found; install DejaVu fonts or extend FONTS")
    return _fonts[kind, size]


def width(text, face):
    return face.getlength(text) / SCALE


def wrap(text, face, limit):
    lines = []
    for paragraph in str(text).split("\n"):
        current = ""
        for word in paragraph.split():
            trial = f"{current} {word}".strip()
            if current and width(trial, face) > limit:
                lines.append(current)
                current = word
            else:
                current = trial
            if width(current, face) > limit:
                fail(f"{word!r} is too long to fit; shorten it or break it with \\n")
        lines.append(current)
    return lines


def check_text(value):
    """Reject characters the fonts cannot draw; they would show as empty boxes."""
    if isinstance(value, str):
        for char in value:
            code = ord(char)
            if code >= 0x250 and not 0x2010 <= code <= 0x2026 and char not in "₹←↑→↓≈≤≥":
                fail(f"cannot draw {char!r} in {value!r}; use plain text, without emoji")
    elif isinstance(value, dict):
        for item in value.values():
            check_text(item)
    elif isinstance(value, list):
        for item in value:
            check_text(item)


def overlap(a, b, gap=0):
    return (a[0] < b[2] + gap and b[0] < a[2] + gap
            and a[1] < b[3] + gap and b[1] < a[3] + gap)


def crosses(p, q, box):
    """True if segment p-q passes through box (Liang-Barsky clipping)."""
    low, high = 0.0, 1.0
    for axis in (0, 1):
        delta = q[axis] - p[axis]
        for sign, edge in ((-1, box[axis]), (1, box[axis + 2])):
            room = sign * (edge - p[axis])
            step = sign * delta
            if step == 0:
                if room < 0:
                    return False
            elif step > 0:
                high = min(high, room / step)
            else:
                low = max(low, room / step)
    return low < high


class Diagram:
    """Boxes on a grid, joined by arrows, with optional animated steps."""

    def __init__(self, spec):
        self.spec = spec
        self.steps = spec.get("steps", [])
        self.layout_nodes()
        self.layout_groups()
        self.layout_edges()
        self.layout_canvas()

    # Layout -------------------------------------------------------------
    def layout_nodes(self):
        self.nodes = {}
        cells = {}
        for node in self.spec.get("nodes", []):
            key, (col, row) = node["id"], node["at"]
            if key in self.nodes:
                fail(f"node id {key!r} is used twice")
            if (col, row) in cells:
                fail(f"nodes {cells[col, row]!r} and {key!r} share cell {[col, row]}")
            if not 0 <= col < MAX_COLS or not 0 <= row < MAX_ROWS:
                fail(f"node {key!r} is outside {MAX_COLS} columns x {MAX_ROWS} rows; "
                     "split this into two visuals")
            if node.get("color", "blue") not in COLORS:
                fail(f"unknown color {node['color']!r}; use {', '.join(COLORS)}")
            cells[col, row] = key
            title = wrap(node["label"], font("bold", 17), NODE_W - 20)
            note = wrap(node["note"], font("regular", 14), NODE_W - 20) if node.get("note") else []
            self.nodes[key] = {**node, "title": title, "sub": note,
                               "h": max(64, 24 + 21 * len(title) + 18 * len(note))}
        if len(self.nodes) < 2:
            fail("a diagram needs at least two nodes")
        rows = max(r for _, r in cells) + 1
        self.centres_y, top = [], 0
        for row in range(rows):
            tall = max([n["h"] for n in self.nodes.values() if n["at"][1] == row] or [0])
            self.centres_y.append(top + tall / 2)
            top += tall + ROW_GAP
        for node in self.nodes.values():
            x, y = self.point(*node["at"])
            node["box"] = (x - NODE_W / 2, y - node["h"] / 2, x + NODE_W / 2, y + node["h"] / 2)

    def point(self, col, row):
        """Centre of a cell; fractions and values outside the grid are allowed."""
        ys = self.centres_y
        if len(ys) == 1:
            y = ys[0] + row * (64 + ROW_GAP)
        else:
            low = min(max(int(math.floor(row)), 0), len(ys) - 2)
            y = ys[low] + (row - low) * (ys[low + 1] - ys[low])
        return NODE_W / 2 + col * (NODE_W + COL_GAP), y

    def layout_groups(self):
        self.groups = []
        raw = [(g, set(g["nodes"])) for g in self.spec.get("groups", [])]
        for group, members in raw:
            for key in members - set(self.nodes):
                fail(f"group {group['label']!r} uses unknown node {key!r}")

        def depth(members):
            inner = [m for _, m in raw if m < members]
            return 1 + max([depth(m) for m in inner] or [-1])

        for group, members in sorted(raw, key=lambda item: -len(item[1])):
            boxes = [self.nodes[k]["box"] for k in members]
            level = depth(members)
            side, top = 14 + 12 * level, 32 + 28 * level
            box = (min(b[0] for b in boxes) - side, min(b[1] for b in boxes) - top,
                   max(b[2] for b in boxes) + side, max(b[3] for b in boxes) + side)
            for key, node in self.nodes.items():
                if key not in members and overlap(box, node["box"]):
                    fail(f"group {group['label']!r} covers {key!r}, which is not in it; "
                         "move that node")
            if width(group["label"], font("bold", 14)) > box[2] - box[0] - 20:
                fail(f"group label {group['label']!r} is wider than its group; shorten it")
            self.groups.append((group["label"], box))

    def layout_edges(self):
        self.edges = {}
        listed = self.spec.get("edges", [])
        pairs = {(e["from"], e["to"]) for e in listed}
        if len(pairs) != len(listed):
            fail("an arrow is listed twice; reuse it in several steps instead")
        for edge in listed:
            start, end = edge["from"], edge["to"]
            for key in (start, end):
                if key not in self.nodes:
                    fail(f"arrow {start}>{end} uses unknown node {key!r}")
            points = [self.point(*self.nodes[start]["at"]),
                      *[self.point(*via) for via in edge.get("via", [])],
                      self.point(*self.nodes[end]["at"])]
            if (end, start) in pairs and not edge.get("via"):
                dx, dy = points[1][0] - points[0][0], points[1][1] - points[0][1]
                size = math.hypot(dx, dy)
                shift = (dy / size * 13, -dx / size * 13)
                points = [(x + shift[0], y + shift[1]) for x, y in points]
            points[0] = self.leave(points[0], points[1], self.nodes[start]["box"])
            points[-1] = self.leave(points[-1], points[-2], self.nodes[end]["box"])
            for p, q in zip(points, points[1:]):
                for key, node in self.nodes.items():
                    if key not in (start, end) and crosses(p, q, node["box"]):
                        fail(f"arrow {start}>{end} runs through {key!r}; move a node or "
                             'add "via": [[col, row]] to bend it')
            self.edges[f"{start}>{end}"] = {**edge, "points": points}
        labels = []
        for name, edge in self.edges.items():
            if not edge.get("label"):
                continue
            p, q = max(zip(edge["points"], edge["points"][1:]), key=lambda s: math.dist(*s))
            size = math.dist(p, q)
            ux, uy = (q[0] - p[0]) / size, (q[1] - p[1]) / size
            # Leave room for group borders beside the boxes.
            limit = size - 36 if abs(ux) > 0.9 else 84 if abs(uy) > 0.9 else 150
            face = font("regular", 14)
            lines = wrap(edge["label"], face, max(limit, 60))
            w, h = max(width(t, face) for t in lines) + 6, 17 * len(lines) + 2
            away = abs(uy) * w / 2 + abs(ux) * h / 2 + 7
            x, y = (p[0] + q[0]) / 2 + uy * away, (p[1] + q[1]) / 2 - ux * away
            box = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
            for key, node in self.nodes.items():
                if overlap(box, node["box"]):
                    fail(f"label on {name} touches {key!r}; shorten it or move the nodes apart")
            for title, g in self.groups:
                inside = g[0] <= box[0] and box[2] <= g[2] and g[1] <= box[1] and box[3] <= g[3]
                heading = (g[0] + 12, g[1] + 8, g[0] + 12 + width(title, font("bold", 14)), g[1] + 24)
                if (overlap(box, g) and not inside) or overlap(box, heading):
                    fail(f"label on {name} touches the border or title of group {title!r}; "
                         "shorten it or move the nodes apart")
            for other, seen in labels:
                if overlap(box, seen):
                    fail(f"labels on {name} and {other} overlap; shorten or drop one")
            labels.append((name, box))
            edge["text"], edge["text_box"] = lines, box

    @staticmethod
    def leave(inside, toward, box):
        """Point where the line from `inside` to `toward` leaves the box."""
        dx, dy = toward[0] - inside[0], toward[1] - inside[1]
        reach = []
        if dx:
            reach.append(((box[2] if dx > 0 else box[0]) - inside[0]) / dx)
        if dy:
            reach.append(((box[3] if dy > 0 else box[1]) - inside[1]) / dy)
        t = min(r for r in reach if r >= 0)
        return inside[0] + dx * t, inside[1] + dy * t

    def layout_canvas(self):
        boxes = [n["box"] for n in self.nodes.values()] + [b for _, b in self.groups]
        boxes += [e["text_box"] for e in self.edges.values() if e.get("text")]
        boxes += [(x, y, x, y) for e in self.edges.values() for x, y in e["points"]]
        left, right = min(b[0] for b in boxes), max(b[2] for b in boxes)
        top, bottom = min(b[1] for b in boxes), max(b[3] for b in boxes)
        self.w = max(right - left + 2 * MARGIN, 560)
        self.title = wrap(self.spec["title"], font("bold", 22), self.w - 2 * MARGIN)
        head = 24 + 28 * len(self.title) + 16
        self.captions = [wrap(s["text"], font("regular", 17), self.w - 2 * MARGIN - 130)
                         for s in self.steps]
        foot = 34 + 23 * max(len(c) for c in self.captions) if self.steps else 0
        self.h = head + bottom - top + MARGIN + foot
        self.foot_top = self.h - foot
        self.ox, self.oy = (self.w - (right - left)) / 2 - left, head - top
        for number, step in enumerate(self.steps, 1):
            if ("edge" in step) == ("node" in step):
                fail(f'step {number} needs either "edge" or "node"')
            if "edge" in step and step["edge"] not in self.edges:
                fail(f"step {number} uses unknown arrow {step['edge']!r}")
            if "node" in step and step["node"] not in self.nodes:
                fail(f"step {number} uses unknown node {step['node']!r}")

    # Drawing ------------------------------------------------------------
    def at(self, *points):
        return [((x + self.ox) * SCALE, (y + self.oy) * SCALE) for x, y in points]

    def draw(self, step=None):
        image_module, image_draw, _ = pillow()
        image = image_module.new("RGB", (round(self.w * SCALE), round(self.h * SCALE)), PAPER)
        pen = image_draw.Draw(image)
        for i, line in enumerate(self.title):
            pen.text((self.w / 2 * SCALE, (24 + 28 * i) * SCALE), line, INK,
                     font("bold", 22), anchor="ma")
        for label, box in self.groups:
            pen.rounded_rectangle(self.at(box[:2], box[2:]), 12 * SCALE,
                                  "#f8fafc", "#94a3b8", 2 * SCALE)
            pen.text(self.at((box[0] + 12, box[1] + 8))[0], label, MUTED, font("bold", 14))
        active = self.steps[step] if step is not None else {}
        for name, edge in self.edges.items():
            if name != active.get("edge"):
                self.draw_edge(pen, edge, LINE, 2)
        if "edge" in active:
            self.draw_edge(pen, self.edges[active["edge"]], ACTIVE, 4)
        for key, node in self.nodes.items():
            fill, border = COLORS[node.get("color", "blue")]
            on = key == active.get("node") or key in active.get("edge", "").split(">")
            pen.rounded_rectangle(self.at(node["box"][:2], node["box"][2:]), 10 * SCALE, fill,
                                  ACTIVE if on else border, (4 if on else 2) * SCALE)
            x = (node["box"][0] + node["box"][2]) / 2
            y = (node["box"][1] + node["box"][3]) / 2
            y -= (21 * len(node["title"]) + 18 * len(node["sub"])) / 2
            for line in node["title"]:
                pen.text(self.at((x, y + 10.5))[0], line, INK, font("bold", 17), anchor="mm")
                y += 21
            for line in node["sub"]:
                pen.text(self.at((x, y + 9))[0], line, MUTED, font("regular", 14), anchor="mm")
                y += 18
        if self.steps:
            pen.rectangle((0, self.foot_top * SCALE, self.w * SCALE, self.h * SCALE), "#f1f5f9")
            middle = (self.foot_top + self.h) / 2
            head = f"Step {step + 1} of {len(self.steps)}" if step is not None else ""
            lines = self.captions[step] if step is not None else ["Follow the steps"]
            pen.text((MARGIN * SCALE, middle * SCALE), head, ACTIVE, font("bold", 17), anchor="lm")
            for i, line in enumerate(lines):
                y = middle + 23 * (i - (len(lines) - 1) / 2)
                pen.text(((MARGIN + (120 if head else 0)) * SCALE, y * SCALE), line, INK,
                         font("regular", 17), anchor="lm")
        pen.rectangle((0, 0, image.width - 1, image.height - 1), None, "#cbd5e1", SCALE)
        return image

    def draw_edge(self, pen, edge, color, weight):
        points = edge["points"]
        p, tip = points[-2], points[-1]
        size = math.dist(p, tip)
        ux, uy = (tip[0] - p[0]) / size, (tip[1] - p[1]) / size
        base = (tip[0] - ux * 12, tip[1] - uy * 12)
        path = [*points[:-1], base]
        for a, b in zip(path, path[1:]):
            if edge.get("dashed"):
                length = math.dist(a, b)
                for k in range(0, int(length), 13):
                    s, e = k / length, min(k + 7, length) / length
                    pen.line(self.at(*[(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                                       for t in (s, e)]), color, weight * SCALE)
            else:
                pen.line(self.at(a, b), color, weight * SCALE)
        wing = 6 + weight / 2
        pen.polygon(self.at(tip, (base[0] - uy * wing, base[1] + ux * wing),
                            (base[0] + uy * wing, base[1] - ux * wing)), color)
        if edge.get("text"):
            box = edge["text_box"]
            for i, line in enumerate(edge["text"]):
                spot = ((box[0] + box[2]) / 2, box[1] + 1 + 17 * i + 8.5)
                pen.text(self.at(spot)[0], line, color if color == ACTIVE else MUTED,
                         font("regular", 14), anchor="mm")

    def frames(self):
        """Yield (large image, milliseconds): an overview, then each step."""
        _, image_draw, _ = pillow()
        yield self.draw(), 1200
        for index, step in enumerate(self.steps):
            still = self.draw(index)
            if "edge" in step:
                points = self.edges[step["edge"]]["points"]
                lengths = [math.dist(a, b) for a, b in zip(points, points[1:])]
                for k in range(12):
                    left = sum(lengths) * k / 11
                    for a, b, size in zip(points, points[1:], lengths):
                        if left <= size + 1e-6:
                            break
                        left -= size
                    t = min(left / size, 1)
                    x, y = self.at((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))[0]
                    frame = still.copy()
                    r = 9 * SCALE
                    image_draw.Draw(frame).ellipse((x - r, y - r, x + r, y + r), ACTIVE,
                                                   PAPER, 2 * SCALE)
                    yield frame, 70
            words = len(step["text"].split())
            yield still, max(1500, 330 * words + 500)


def draw_tree(spec):
    """Directory structure: [["etc/", "note"], ["  nginx/", "note"], ...]."""
    image_module, image_draw, _ = pillow()
    entries = []
    for item in spec["tree"]:
        name, note = (item, "") if isinstance(item, str) else (item[0], item[1])
        level = (len(name) - len(name.lstrip())) / 2
        if level != int(level) or level > (entries[-1][0] + 1 if entries else 0):
            fail(f"indent {name.strip()!r} by two spaces per level, one level at a time")
        entries.append((int(level), name.strip(), note))
    if not 2 <= len(entries) <= 30:
        fail("a tree needs 2 to 30 entries; show only the paths that matter")
    mono, plain, line_h, indent = font("mono", 16), font("regular", 15), 32, 30
    note_x = max(MARGIN + indent * lv + 30 + width(n, mono) for lv, n, _ in entries) + 36
    right = max([note_x + width(t, plain) for _, _, t in entries if t] or [note_x])
    title_w = width(spec["title"], font("bold", 22))
    total_w = max(right, title_w + MARGIN) + MARGIN
    if total_w > 1200:
        fail("the tree is too wide; shorten the notes")
    top = 78
    total_h = top + line_h * len(entries) + 20
    image = image_module.new("RGB", (round(total_w * SCALE), round(total_h * SCALE)), PAPER)
    pen = image_draw.Draw(image)

    def scaled(*values):
        return tuple(v * SCALE for v in values)

    pen.text(scaled(MARGIN, 24), spec["title"], INK, font("bold", 22))
    for i, (level, name, note) in enumerate(entries):
        x, y = MARGIN + indent * level, top + line_h * i + line_h / 2
        if level:
            parent = max(k for k in range(i) if entries[k][0] == level - 1)
            px = MARGIN + indent * (level - 1) + 10
            pen.line(scaled(px, top + line_h * parent + line_h / 2 + 11, px, y), "#94a3b8", 3)
            pen.line(scaled(px, y, x - 3, y), "#94a3b8", 3)
        if name.endswith("/"):
            pen.rounded_rectangle(scaled(x, y - 9, x + 10, y), 2 * SCALE, "#d97706")
            pen.rounded_rectangle(scaled(x, y - 6, x + 21, y + 9), 2 * SCALE, "#fbbf24", "#d97706", 2)
        else:
            pen.rectangle(scaled(x + 3, y - 10, x + 17, y + 9), "#f8fafc", "#475569", 3)
            for k in (-4, 0, 4):
                pen.line(scaled(x + 6, y + k, x + 14, y + k), "#94a3b8", 2)
        pen.text(scaled(x + 30, y), name, INK, mono, anchor="lm")
        if note:
            pen.text(scaled(note_x, y), note, MUTED, plain, anchor="lm")
    pen.rectangle((0, 0, image.width - 1, image.height - 1), None, "#cbd5e1", SCALE)
    return image


def render(spec_path, out_path):
    try:
        spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as err:
        fail(err)
    check_text(spec)
    out = Path(out_path)
    shows = spec.get("shows")
    if shows not in ("flow", "structure") or not spec.get("title"):
        fail('the spec needs a "title" and "shows": "flow" or "structure"')
    if shows == "flow":
        if out.suffix != ".gif":
            fail("control and data flows must be a .gif")
        if not 2 <= len(spec.get("steps", [])) <= MAX_STEPS:
            fail(f'a flow needs 2 to {MAX_STEPS} "steps"; split longer ones')
    elif out.suffix != ".png" or spec.get("steps"):
        fail('a structure is a .png without "steps"; if order matters, set "shows": "flow"')
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        if "tree" in spec:
            if shows == "flow":
                fail("a tree cannot show a flow")
            draw_tree(spec).save(out, optimize=True)
        else:
            diagram = Diagram(spec)
            if shows == "structure":
                diagram.draw().save(out, optimize=True)
            else:
                save_gif(diagram, out)
    except KeyError as err:
        fail(f"missing field {err} in the spec")
    size = out.stat().st_size
    if size > MAX_BYTES:
        fail(f"{out} is {size // 1000} kB, over {MAX_BYTES // 1000} kB; use fewer steps")
    print(f"wrote {out} ({size // 1000} kB)")


def save_gif(diagram, out):
    image_module, _, _ = pillow()
    size = (round(diagram.w), round(diagram.h))
    frames, times = [], []
    for image, duration in diagram.frames():
        frames.append(image.resize(size, image_module.LANCZOS))
        times.append(duration)
    # One shared palette, so colours do not flicker between frames.
    sample = image_module.new("RGB", (size[0], size[1] * 2))
    sample.paste(frames[0], (0, 0))
    sample.paste(frames[-1], (0, size[1]))
    exact = [INK, MUTED, LINE, ACTIVE, PAPER, "#f8fafc", "#f1f5f9", "#94a3b8", "#cbd5e1",
             *[c for pair in COLORS.values() for c in pair]]
    blends = sample.quantize(256 - len(exact), dither=image_module.Dither.NONE).getpalette()
    values = [int(c[i:i + 2], 16) for c in exact for i in (1, 3, 5)] + blends
    palette = image_module.new("P", (1, 1))
    palette.putpalette(values[:768])
    frames = [f.quantize(palette=palette, dither=image_module.Dither.NONE) for f in frames]
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=times, loop=0,
                   optimize=False)


def preview(gif, out):
    image_module, _, _ = pillow()
    with image_module.open(gif) as image:
        stills = []
        for index in range(getattr(image, "n_frames", 1)):
            image.seek(index)
            if image.info.get("duration", 0) >= 1000:
                stills.append(image.convert("RGB"))
    if not stills:
        fail(f"{gif} is not a GIF made by this script")
    w, h = stills[0].size
    columns = 2 if len(stills) > 1 else 1
    sheet = image_module.new("RGB", (w * columns, h * math.ceil(len(stills) / columns)), "#94a3b8")
    for i, still in enumerate(stills):
        sheet.paste(still, (w * (i % columns), h * (i // columns)))
    sheet.save(out)
    print(f"wrote {out} ({len(stills)} stills)")


IMAGE = re.compile(r"!\[([^\]]*)\]\(\s*<?([^)>\s]+)[^)]*\)|<img\s[^>]*src=[\"']([^\"']+)", re.I)


def notes(folder):
    base = (ROOT / folder).resolve()
    if not base.is_dir() or not (base == ROOT or ROOT in base.parents):
        fail(f"no such folder in the repository: {folder}")
    for path in sorted(base.rglob("*.md")):
        parts = path.relative_to(ROOT).parts
        if len(parts) > 1 and not parts[0].startswith(".") and "Manuscript" not in parts \
                and path.name != "README.md":
            text = path.read_text(encoding="utf-8", errors="replace")
            prose = re.sub(r"^\s*(`{3,}|~{3,}).*?^\s*\1", "", text, flags=re.M | re.S)
            yield path, text, [(a, t or s) for a, t, s in IMAGE.findall(prose)]


def pending(folder):
    todo = [p.relative_to(ROOT) for p, text, images in notes(folder) if text.strip() and not images]
    print(f"NO IMAGE YET ({len(todo)}):")
    for path in todo:
        print(f"  {path}")


def check(folder):
    image_module, _, _ = pillow()
    problems, count = [], 0
    for path, _, images in notes(folder):
        rel = path.relative_to(ROOT)
        for alt, target in images:
            if re.match(r"\w+:", target):
                continue
            count += 1
            image = path.parent / unquote(target)
            if not image.is_file():
                problems.append(f"{rel}: missing image {target}")
                continue
            if len(alt.split()) < 4:
                problems.append(f"{rel}: {target} needs alt text that describes it")
            if image.stat().st_size > MAX_BYTES:
                problems.append(f"{rel}: {target} is over {MAX_BYTES // 1000} kB")
            with image_module.open(image) as opened:
                animated = getattr(opened, "n_frames", 1) > 1
            if animated != (image.suffix == ".gif"):
                problems.append(f"{rel}: {target} should be "
                                f"{'an animated .gif' if image.suffix == '.gif' else 'a still .png'}")
            if not (image.parent / "src" / (image.stem + ".json")).is_file():
                problems.append(f"{rel}: {target} has no spec in src/{image.stem}.json")
    for problem in problems:
        print(problem)
    print(f"{count} local image link(s) checked, {len(problems)} problem(s).")
    return 1 if problems else 0


def main():
    args = sys.argv[1:]
    if len(args) == 3 and args[0] in ("render", "preview"):
        return (render if args[0] == "render" else preview)(args[1], args[2])
    if args and args[0] in ("pending", "check") and len(args) <= 2:
        return (pending if args[0] == "pending" else check)(args[1] if len(args) == 2 else ".")
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main())
