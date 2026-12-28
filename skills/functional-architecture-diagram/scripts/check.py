#!/usr/bin/env python3
"""Check a functional architecture model against the drawing rules.

Usage: python3 check.py <model.json>

Prints one ERROR, WARN or NOTE line per finding, then a summary; exits 1 on any error.
build.py imports load(), resolve() and check() from here.
"""

import json
import math
import os
import re
import sys
from pathlib import Path

KINDS = {"strat", "tact", "oper", "supp", "ext", "prod"}
SMALL_WORDS = {"and", "of", "the", "to", "for", "in", "on", "per", "with"}
FUNCTION_KINDS = {"strat", "tact", "oper", "supp"}
BOX_FLAGS = {"sim", "build", "ctx", "plan"}
FLOW_KINDS = {"", "trig", "plan"}
FLOW_FLAGS = {"sim", "build"}
SCENARIO_TYPES = {"chain", "normal", "start", "error", "build"}
STATUSES = {"own", "spread", "shared", "partial"}
FINDING_TYPES = {"dependency", "interface"}
READING = "skill functional-architecture-diagram, references/reading.md"
LABEL_SIDES = {"a", "b", "l", "r"}

# Text size estimate: 6.2 px per character of an 11.5 px label, scaled to other sizes.
CHAR_W = 6.2
LABEL_PX = 11.5
LINE_H = 14
MONO_W = 0.6 * 10.5

REQUIRED = {
    "model": ["meta", "level0", "level1", "details", "scenarios"],
    "meta": ["service", "product", "title", "intro", "purpose", "viewpoint", "source"],
    "level0": ["lead", "W", "H", "boxes", "flows"],
    "control": ["title", "lead", "W", "H", "boxes", "flows"],
    "level1": ["lead", "W", "H", "scope", "bands", "boxes", "flows"],
    "level2": ["of", "title", "lead", "W", "H", "scope", "boxes", "flows"],
    "scope": ["x", "y", "w", "h", "name"],
    "band": ["y0", "y1", "kind", "label"],
    "box": ["x", "y", "w", "h", "name", "kind"],
    "flow": ["id", "from", "to", "label", "pts"],
    "note": ["x", "y", "text"],
    "detail": ["text"],
    "scenario": ["id", "name", "type", "intro", "steps"],
    "step": ["flows", "text"],
    "code": ["functions", "findings"],
    "function": ["status", "unit", "text"],
    "finding": ["ids", "text"],
    "hidden": ["label", "flags"],
    "openEnd": ["end", "status", "where"],
    "concept": ["term", "meaning", "where", "glossary"],
    "table": ["title", "columns", "rows"],
}


class Report:
    def __init__(self):
        self.lines = []
        self.errors = 0
        self.warnings = 0
        self.notes = 0

    def error(self, where, msg):
        self.errors += 1
        self.lines.append(f"ERROR {where}: {msg}")

    def warn(self, where, msg):
        self.warnings += 1
        self.lines.append(f"WARN  {where}: {msg}")

    def note(self, where, msg):
        self.notes += 1
        self.lines.append(f"NOTE  {where}: {msg}")

    def summary(self):
        return f"check: {self.errors} errors, {self.warnings} warnings, {self.notes} notes"


def load(path, rep):
    """Read the model; a key that occurs twice in one object is an error."""

    def no_duplicates(pairs):
        seen = {}
        for k, v in pairs:
            if k in seen:
                rep.error("model", f"key {k!r} occurs twice in one object")
            seen[k] = v
        return seen

    return json.loads(Path(path).read_text(encoding="utf8"), object_pairs_hook=no_duplicates)


def figures(model):
    """Every figure as (key, title, figure dict); key is the template's ?fig= value."""
    out = []
    for key, title, part in (("l0", "level 0", "level0"), ("control", "control", "control"), ("l1", "level 1", "level1")):
        if isinstance(model.get(part), dict):
            out.append((key, title, model[part]))
    for n, f in enumerate(model.get("level2") or []):
        if isinstance(f, dict):
            out.append((f"l2-{n}", f"level 2 [{n}] ({f.get('of')})", f))
    return out


def boxes_of(fig):
    b = fig.get("boxes")
    return {k: v for k, v in b.items() if isinstance(v, dict)} if isinstance(b, dict) else {}


def flows_of(fig):
    f = fig.get("flows")
    return [x for x in f if isinstance(x, dict)] if isinstance(f, list) else []


def rect(o):
    try:
        return (float(o["x"]), float(o["y"]), float(o["w"]), float(o["h"]))
    except (KeyError, TypeError, ValueError):
        return None


def end_rects(fig):
    """Rectangles a flow may start or end on: the boxes, and on level 2 the scope (id = of)."""
    r = {k: rect(b) for k, b in boxes_of(fig).items()}
    if "of" in fig and isinstance(fig.get("scope"), dict):
        r[fig["of"]] = rect(fig["scope"])
    return {k: v for k, v in r.items() if v}


def num(v):
    v = round(float(v), 3)
    return int(v) if v == int(v) else v


def resolve(model, rep):
    """Replace the point shorthands in every flow's pts with absolute [x, y]."""
    for _, title, fig in figures(model):
        rects = end_rects(fig)
        for fl in flows_of(fig):
            pts, bad = [], None
            for p in fl.get("pts") or []:
                prev = pts[-1] if pts else None
                try:
                    if isinstance(p, str):
                        bid, side, frac = p.rsplit(":", 2)
                        x, y, w, h = rects[bid]
                        f = float(frac)
                        if side not in ("l", "r", "t", "b") or not 0 <= f <= 1:
                            raise ValueError
                        q = {"l": (x, y + f * h), "r": (x + w, y + f * h), "t": (x + f * w, y), "b": (x + f * w, y + h)}[side]
                    elif isinstance(p, list) and len(p) == 2 and p[0] == "=" and prev:
                        q = (prev[0], p[1])
                    elif isinstance(p, list) and len(p) == 2 and p[1] == "=" and prev:
                        q = (p[0], prev[1])
                    elif isinstance(p, list) and len(p) == 2:
                        q = (p[0], p[1])
                    else:
                        raise ValueError
                    pts.append([num(q[0]), num(q[1])])
                except (KeyError, ValueError, TypeError):
                    bad = p
                    break
            if bad is not None:
                rep.error(title, f"flow {fl.get('id')}: cannot resolve point {json.dumps(bad)}")
                pts = []
            fl["pts"] = pts


# ---------- text estimates, as the template draws them ----------


def wrap(s, w, px):
    """The template's wrap(): greedy, at most floor(w / (px * .56)) characters a line."""
    mx = math.floor(w / (px * 0.56))
    out, line = [], ""
    for word in s.split(" "):
        if len((line + " " + word).strip()) > mx and line:
            out.append(line)
            line = word
        else:
            line = (line + " " + word).strip()
    if line:
        out.append(line)
    return out


def longest(p):
    s, best = 0, -1
    for i in range(len(p) - 1):
        n = abs(p[i + 1][0] - p[i][0]) + abs(p[i + 1][1] - p[i][1])
        if n > best:
            best, s = n, i
    return s


def label_rect(fl):
    """Estimated box (x0, y0, x1, y1) of a flow's label, placed as the template's labelAt does."""
    p, lab, text = fl["pts"], fl.get("lab") or {}, fl.get("label") or ""
    s = lab.get("s")
    s = longest(p) if s is None else s
    if not 0 <= s < len(p) - 1:
        return None
    a, b = p[s], p[s + 1]
    t = lab.get("t")
    t = 0.5 if t is None else t
    x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
    side = lab.get("side") or ("r" if a[0] == b[0] else "a")
    if side == "r":
        x, y, anchor = x + 7, y + 4, "start"
    elif side == "l":
        x, y, anchor = x - 7, y + 4, "end"
    elif side == "b":
        y, anchor = y + 15, "middle"
    else:
        y, anchor = y - 6, "middle"
    x += lab.get("dx") or 0
    y += lab.get("dy") or 0
    lines = wrap(text, lab["wrap"], LABEL_PX) if lab.get("wrap") else [text]
    y -= (len(lines) - 1) * (0 if side == "b" else 14 if side == "a" else 7)
    w = max(len(ln) for ln in lines) * CHAR_W
    x0 = x if anchor == "start" else x - w if anchor == "end" else x - w / 2
    return (x0, y - 10, x0 + w, y - 10 + LINE_H * len(lines))


# ---------- geometry ----------


def segments(p):
    return [(p[i], p[i + 1]) for i in range(len(p) - 1)]


def overlap(a0, a1, b0, b1):
    return min(max(a0, a1), max(b0, b1)) - max(min(a0, a1), min(b0, b1))


def seg_in_rect(seg, r, margin=0.5):
    """Does an orthogonal segment pass through the open interior of r = (x0, y0, x1, y1)?"""
    (ax, ay), (bx, by) = seg
    x0, y0, x1, y1 = r
    if ax == bx:
        return x0 + margin < ax < x1 - margin and overlap(ay, by, y0, y1) > margin
    if ay == by:
        return y0 + margin < ay < y1 - margin and overlap(ax, bx, x0, x1) > margin
    return False


def rects_overlap(a, b):
    return overlap(a[0], a[2], b[0], b[2]) > 0.5 and overlap(a[1], a[3], b[1], b[3]) > 0.5


def corners(r):
    x, y, w, h = r
    return (x, y, x + w, y + h)


def on_edge(pt, r):
    x0, y0, x1, y1 = corners(r)
    px, py = pt
    near_v = (abs(px - x0) <= 1 or abs(px - x1) <= 1) and y0 - 1 <= py <= y1 + 1
    near_h = (abs(py - y0) <= 1 or abs(py - y1) <= 1) and x0 - 1 <= px <= x1 + 1
    return near_v or near_h


def crossings(p, q):
    """Points where a segment of p crosses one of q, both in their interiors."""
    out = []
    for s in segments(p):
        for t in segments(q):
            for h, v in ((s, t), (t, s)):
                (hx0, hy), (hx1, hy1) = h
                (vx, vy0), (vx1, vy1) = v
                if hy == hy1 and vx == vx1 and min(hx0, hx1) < vx < max(hx0, hx1) and min(vy0, vy1) < hy < max(vy0, vy1):
                    out.append((vx, hy))
    return sorted(set(out))


def fmt_pt(p):
    return f"({num(p[0])},{num(p[1])})"


def fmt_rect(r):
    return f"[{num(r[0])},{num(r[1])} {num(r[2])}x{num(r[3])}]"


# ---------- checks ----------


def required(rep, where, obj, kind):
    if not isinstance(obj, dict):
        rep.error(where, f"{kind} must be an object")
        return False
    missing = [k for k in REQUIRED[kind] if k not in obj]
    if missing:
        rep.error(where, f"{kind} misses {', '.join(missing)}")
    return not missing


def check_fields(model, rep):
    required(rep, "model", model, "model")
    if isinstance(model.get("meta"), dict):
        required(rep, "meta", model["meta"], "meta")
    for key, title, fig in figures(model):
        part = {"l0": "level0", "control": "control", "l1": "level1"}.get(key, "level2")
        required(rep, title, fig, part)
        if "scope" in fig:
            required(rep, title, fig["scope"], "scope")
        for b in fig.get("bands") or []:
            required(rep, title, b, "band")
        for bid, b in boxes_of(fig).items():
            if required(rep, f"{title} box {bid}", b, "box"):
                if b["kind"] not in KINDS:
                    rep.error(title, f"box {bid}: kind {b['kind']!r} is not one of {sorted(KINDS)}")
                if set(b.get("flags") or []) - BOX_FLAGS:
                    rep.error(title, f"box {bid}: unknown flags {sorted(set(b['flags']) - BOX_FLAGS)}")
        for fl in flows_of(fig):
            if required(rep, f"{title} flow {fl.get('id')}", fl, "flow"):
                if fl.get("kind") == "mech":
                    rep.error(title, f"flow {fl['id']}: mechanism lines are no longer drawn: a supportive function has no "
                                     "arrows for what it carries; name the functions that run on it in its details")
                elif (fl.get("kind") or "") not in FLOW_KINDS:
                    rep.error(title, f"flow {fl['id']}: kind {fl['kind']!r} is not one of {sorted(FLOW_KINDS)}")
                if set(fl.get("flags") or []) - FLOW_FLAGS:
                    rep.error(title, f"flow {fl['id']}: unknown flags {sorted(set(fl['flags']) - FLOW_FLAGS)}")
                side = (fl.get("lab") or {}).get("side")
                if side and side not in LABEL_SIDES:
                    rep.error(title, f"flow {fl['id']}: lab.side {side!r} is not one of a, b, l, r")
        for n in fig.get("notes") or []:
            required(rep, f"{title} note", n, "note")
    for did, d in (model.get("details") or {}).items():
        required(rep, f"details {did}", d, "detail")
    for sc in model.get("scenarios") or []:
        if required(rep, f"scenario {sc.get('id') if isinstance(sc, dict) else '?'}", sc, "scenario"):
            if sc["type"] not in SCENARIO_TYPES:
                rep.error(f"scenario {sc['id']}", f"type {sc['type']!r} is not one of {sorted(SCENARIO_TYPES)}")
            for st in sc["steps"]:
                required(rep, f"scenario {sc['id']} step", st, "step")
            for n in sc.get("notes") or []:
                required(rep, f"scenario {sc['id']} note", n, "note")
    code = model.get("code")
    if code is not None and required(rep, "code", code, "code"):
        for fid, f in code["functions"].items():
            if required(rep, f"code function {fid}", f, "function") and f["status"] not in STATUSES:
                rep.error("code", f"function {fid}: status {f['status']!r} is not one of {sorted(STATUSES)}")
            elif isinstance(f, dict) and f.get("status") in ("spread", "shared") and not citations(str(f.get("text", ""))):
                rep.warn("code", f"function {fid} is {f['status']} but its text cites no file:line: name the function's own logic and where it sits")
        for n, f in enumerate(code["findings"]):
            if required(rep, "code finding", f, "finding") and f.get("type") is not None and f["type"] not in FINDING_TYPES:
                rep.error("code", f"finding {n + 1}: type {f['type']!r} is not one of {sorted(FINDING_TYPES)}")
        if "reading.md" not in str(code.get("reading", "")):
            rep.warn("code", f"`reading` does not name the reading guide: set it to {READING!r}, so a reader finds what the records imply")
    if model.get("hidden") is not None:
        required(rep, "hidden", model["hidden"], "hidden")
    for kind, part in (("openEnd", "openEnds"), ("concept", "concepts"), ("table", "tables")):
        for row in model.get(part) or []:
            required(rep, part, row, kind)


def check_ids(model, rep):
    figs = figures(model)
    l1 = model.get("level1") if isinstance(model.get("level1"), dict) else {}
    l1_boxes, l1_flows = boxes_of(l1), {f.get("id"): f for f in flows_of(l1)}
    names, all_boxes, flow_seen = {}, set(), set()
    for _, title, fig in figs:
        rects = end_rects(fig)
        for bid, b in boxes_of(fig).items():
            all_boxes.add(bid)
            names.setdefault(bid, {}).setdefault(b.get("name"), []).append(title)
            if "ctx" in (b.get("flags") or []) and bid not in l1_boxes:
                rep.error(title, f"context box {bid} is not a level-1 box")
        if "of" in fig:
            if fig["of"] not in l1_boxes:
                rep.error(title, f"of {fig['of']!r} is not a level-1 box")
            names.setdefault(fig["of"], {}).setdefault((fig.get("scope") or {}).get("name"), []).append(title + " scope")
        for fl in flows_of(fig):
            fid = fl.get("id")
            if fid in flow_seen:
                rep.error(title, f"duplicate flow id {fid}")
            flow_seen.add(fid)
            for end in ("from", "to"):
                if fl.get(end) not in rects:
                    rep.error(title, f"flow {fid}: {end} {fl.get(end)!r} is not a box in this figure")
    for bid, by_name in names.items():
        if len(by_name) > 1:
            rep.error("model", f"box {bid} has different names: " + "; ".join(f"{n!r} in {', '.join(t)}" for n, t in by_name.items()))
    for both in sorted(all_boxes & flow_seen):
        rep.error("model", f"id {both} names both a box and a flow")
    for did in model.get("details") or {}:
        if did not in all_boxes:
            rep.error("details", f"{did} is not a box")
    known = set(l1_boxes) | set(l1_flows)
    sids = set()
    for sc in model.get("scenarios") or []:
        if not isinstance(sc, dict):
            continue
        if sc.get("id") in sids:
            rep.error("scenarios", f"duplicate scenario id {sc.get('id')}")
        sids.add(sc.get("id"))
        for n, st in enumerate(sc.get("steps") or []):
            for i in (st.get("flows") or []) if isinstance(st, dict) else []:
                if i not in known:
                    rep.error(f"scenario {sc.get('id')}", f"step {n + 1} names {i!r}, not a level-1 flow or box")
    code = model.get("code")
    if isinstance(code, dict):
        if "code" in sids:
            rep.error("scenarios", "scenario id 'code' is taken by the code overlay")
        for fid in code.get("functions") or {}:
            if fid not in l1_boxes:
                rep.error("code", f"function {fid} is not a level-1 box")
        for n, f in enumerate(code.get("findings") or []):
            for i in f.get("ids") or []:
                if i not in known:
                    rep.error("code", f"finding {n + 1} names {i!r}, not a level-1 flow or box")


def is_hidden(o, hidden):
    return bool(set(o.get("flags") or []) & set(hidden))


def check_geometry(model, rep):
    hidden = set((model.get("hidden") or {}).get("flags") or [])
    for key, title, fig in figures(model):
        W, H = fig.get("W", 0), fig.get("H", 0)
        boxes = {k: r for k, b in boxes_of(fig).items() if (r := rect(b))}
        rects = end_rects(fig)
        flows = [f for f in flows_of(fig) if len(f.get("pts") or []) >= 2]
        for f in flows_of(fig):
            if len(f.get("pts") or []) < 2 and f.get("pts") != []:
                rep.error(title, f"flow {f.get('id')} has fewer than 2 points")
        # boxes
        ids = list(boxes)
        for i, a in enumerate(ids):
            for b in ids[i + 1:]:
                if rects_overlap(corners(boxes[a]), corners(boxes[b])):
                    rep.error(title, f"boxes {a} {fmt_rect(boxes[a])} and {b} {fmt_rect(boxes[b])} overlap")
        outside = dict(boxes)
        if scope := rect(fig.get("scope") or {}):
            outside["scope"] = scope
        for bid, (x, y, w, h) in outside.items():
            if x < 0 or y < 0 or x + w > W or y + h > H:
                rep.error(title, f"box {bid} {fmt_rect((x, y, w, h))} is outside the figure {W}x{H}")
        if key == "l1":
            for bid, b in boxes_of(fig).items():
                if b.get("kind") in FUNCTION_KINDS and bid in boxes:
                    cy = boxes[bid][1] + boxes[bid][3] / 2
                    bands = [bd for bd in fig.get("bands") or [] if isinstance(bd, dict) and bd.get("kind") == b["kind"]]
                    if not any(bd.get("y0", 0) <= cy <= bd.get("y1", 0) for bd in bands):
                        rep.error(title, f"box {bid} ({b['kind']}) has its centre y {num(cy)} outside the {b['kind']} band")
        # flows
        for f in flows:
            fid, p = f["id"], f["pts"]
            for s in segments(p):
                if s[0][0] != s[1][0] and s[0][1] != s[1][1]:
                    rep.error(title, f"flow {fid}: segment {fmt_pt(s[0])}-{fmt_pt(s[1])} is not horizontal or vertical")
            for which, seg in (("first", (p[0], p[1])), ("last", (p[-2], p[-1]))):
                n = abs(seg[1][0] - seg[0][0]) + abs(seg[1][1] - seg[0][1])
                if n < 12:
                    rep.warn(title, f"flow {fid}: {which} segment {fmt_pt(seg[0])}-{fmt_pt(seg[1])} is only {num(n)}px long (less than 12)")
            for end, pt in (("from", p[0]), ("to", p[-1])):
                r = rects.get(f.get(end))
                if r and not on_edge(pt, r):
                    rep.error(title, f"flow {fid}: {end} end {fmt_pt(pt)} is not on the edge of {f[end]} {fmt_rect(r)}")
            for s in segments(p):
                for bid, r in boxes.items():
                    if seg_in_rect(s, corners(r)):
                        rep.error(title, f"flow {fid}: segment {fmt_pt(s[0])}-{fmt_pt(s[1])} passes through box {bid} {fmt_rect(r)}")
        for i, a in enumerate(flows):
            for b in flows[i + 1:]:
                for s in segments(a["pts"]):
                    for t in segments(b["pts"]):
                        same_h = s[0][1] == s[1][1] == t[0][1] == t[1][1] and s[0][0] != s[1][0] and t[0][0] != t[1][0]
                        same_v = s[0][0] == s[1][0] == t[0][0] == t[1][0] and s[0][1] != s[1][1] and t[0][1] != t[1][1]
                        n = overlap(s[0][0], s[1][0], t[0][0], t[1][0]) if same_h else overlap(s[0][1], s[1][1], t[0][1], t[1][1]) if same_v else 0
                        if n > 4:
                            rep.error(title, f"flows {a['id']} and {b['id']} run together for {num(n)}px along {fmt_pt(s[0])}-{fmt_pt(s[1])}")
        default_crossings = 0
        for i, a in enumerate(flows):
            for b in flows[i + 1:]:
                pts = crossings(a["pts"], b["pts"])
                if pts:
                    shown = not is_hidden(a, hidden) and not is_hidden(b, hidden)
                    say = rep.warn if shown else rep.note
                    say(title, f"flows {a['id']} and {b['id']} cross at {' '.join(fmt_pt(q) for q in pts)}" + ("" if shown else " (outside the default view)"))
                    if shown:
                        default_crossings += len(pts)
        if key == "l1" and default_crossings > 2:
            rep.warn(title, f"{default_crossings} crossings in the default view (more than 2)")
        # labels
        labs = {}
        for f in flows:
            if f.get("label"):
                r = label_rect(f)
                if r is None:
                    rep.error(title, f"flow {f['id']}: lab.s is not a segment of the flow")
                else:
                    labs[f["id"]] = r
        lab_ids = list(labs)
        for i, fid in enumerate(lab_ids):
            r = labs[fid]
            desc = f"label of {fid} ({num(r[0])},{num(r[1])} {num(r[2] - r[0])}x{num(r[3] - r[1])})"
            for bid, b in boxes.items():
                if rects_overlap(r, corners(b)):
                    rep.warn(title, f"{desc} overlaps box {bid} {fmt_rect(b)}")
            for other in lab_ids[i + 1:]:
                if rects_overlap(r, labs[other]):
                    rep.warn(title, f"{desc} overlaps the label of {other}")
            for f in flows:
                if f["id"] != fid and any(seg_in_rect(s, r, 0) for s in segments(f["pts"])):
                    rep.warn(title, f"{desc} is crossed by flow {f['id']}")
        # box texts
        for bid, b in boxes_of(fig).items():
            if bid not in boxes:
                continue
            w = boxes[bid][2]
            name_px = 22 if b.get("kind") == "prod" else 14.5
            texts = [(ln, len(ln) * CHAR_W / LABEL_PX * name_px) for ln in wrap(str(b.get("name", "")), w - 16, 14.5)]
            if b.get("sub"):
                texts.append((b["sub"], len(b["sub"]) * CHAR_W))
            if b.get("mono"):
                texts.append((b["mono"], len(b["mono"]) * MONO_W))
            for text, px in texts:
                if px > w:
                    rep.warn(title, f"box {bid}: text {text!r} is about {num(px)}px wide, the box {num(w)}px")


def check_level1(model, rep):
    l1 = model.get("level1") if isinstance(model.get("level1"), dict) else {}
    hidden = set((model.get("hidden") or {}).get("flags") or [])
    boxes = {k: b for k, b in boxes_of(l1).items() if not is_hidden(b, hidden)}
    flows = [f for f in flows_of(l1) if not is_hidden(f, hidden)]
    count = len(boxes) + 1 + len(l1.get("bands") or []) + len(flows)
    count += sum(1 for f in flows if f.get("label")) + sum(bool(b.get("sub")) + bool(b.get("mono")) for b in boxes.values())
    if count > 65:
        rep.warn("level 1", f"{count} elements in the default view (more than 65)")
    functions = sum(1 for b in boxes.values() if b.get("kind") in FUNCTION_KINDS)
    if functions > 12:
        rep.warn("level 1", f"{functions} function boxes in the default view (more than 12)")
    used = {i for sc in model.get("scenarios") or [] if isinstance(sc, dict) for st in sc.get("steps") or [] if isinstance(st, dict) for i in st.get("flows") or []}
    for f in flows_of(l1):
        if (f.get("kind") or "") in ("", "trig") and f.get("id") not in used:
            rep.error("level 1", f"flow {f.get('id')} ({f.get('label')!r}) appears in no scenario")
    real = [f for f in flows_of(l1) if (f.get("kind") or "") in ("", "trig")]
    for bid, b in boxes_of(l1).items():
        if b.get("kind") not in FUNCTION_KINDS - {"supp"} or "plan" in (b.get("flags") or []):
            continue
        for end, what, ask in (("from", "outgoing", "who uses its result?"), ("to", "incoming", "what starts or feeds it?")):
            if not any(f.get(end) == bid for f in real):
                rep.note("level 1", f"function {bid} ({b.get('name')}) has no {what} flow: {ask} Look in the code before calling it an open end")
    l0 = model.get("level0") if isinstance(model.get("level0"), dict) else {}
    if len(boxes_of(l0)) > 9:
        rep.warn("level 0", f"{len(boxes_of(l0))} boxes (more than 9)")


def coded(flows, fid):
    out = set()
    for f in flows:
        m = re.match(r"([CIO]\d+)", f.get("label") or "")
        if m and f.get("to") == fid:
            out.add(f"{m[1]} in")
        elif m and f.get("from") == fid:
            out.add(f"{m[1]} out")
    return out


def check_level2(model, rep):
    l1 = model.get("level1") if isinstance(model.get("level1"), dict) else {}
    for _, title, fig in figures(model):
        if "of" not in fig:
            continue
        up, down = coded(flows_of(l1), fig["of"]), coded(flows_of(fig), fig["of"])
        if up != down:
            parts = []
            if up - down:
                parts.append("only on level 1: " + ", ".join(sorted(up - down)))
            if down - up:
                parts.append("only on level 2: " + ", ".join(sorted(down - up)))
            rep.error(title, "coded boundary flows differ from level 1's flows of " + f"{fig['of']} ({'; '.join(parts)})")


def check_words(model, rep):
    meta = model.get("meta") if isinstance(model.get("meta"), dict) else {}
    allow = meta.get("allowUpper") or []
    banned = [(w, re.compile(r"(?<!\w)" + re.escape(w) + r"(?!\w)", re.I)) for w in meta.get("banned") or []]
    texts = []  # (where, text)
    for _, title, fig in figures(model):
        if isinstance(fig.get("scope"), dict):
            texts.append((f"{title} scope", fig["scope"].get("name", "")))
        for bd in fig.get("bands") or []:
            texts.append((f"{title} band", bd.get("label", "")))
        for n in fig.get("notes") or []:
            texts.append((f"{title} note", n.get("text", "")))
        for bid, b in boxes_of(fig).items():
            name = str(b.get("name", ""))
            texts += [(f"{title} box {bid}", name), (f"{title} box {bid}", b.get("sub", ""))]
            if b.get("kind") in FUNCTION_KINDS and any(w[:1].isalpha() and not w[:1].isupper() and w not in SMALL_WORDS for w in name.split()):
                rep.warn(title, f"box {bid}: name {name!r} is not capitalised words")
            if b.get("kind") in FUNCTION_KINDS and bid not in (model.get("details") or {}):
                rep.warn(title, f"function box {bid} has no details entry")
        for f in flows_of(fig):
            label = f.get("label") or ""
            texts += [(f"{title} flow {f.get('id')}", label), (f"{title} flow {f.get('id')}", f.get("full", ""))]
            rest = re.sub(r"^[CIO]\d+\s*", "", label)
            for tok in allow:
                rest = re.sub(r"(?<!\w)" + re.escape(tok) + r"(?!\w)", "", rest)
            if any(c.isupper() for c in rest):
                rep.warn(title, f"flow {f.get('id')}: label {label!r} has an upper-case letter")
    for did, d in (model.get("details") or {}).items():
        texts.append((f"details {did}", d.get("text", "") if isinstance(d, dict) else ""))
    for sc in model.get("scenarios") or []:
        if not isinstance(sc, dict):
            continue
        where = f"scenario {sc.get('id')}"
        texts += [(where, sc.get("name", "")), (where, sc.get("intro", ""))]
        texts += [(where + " note", n.get("text", "")) for n in sc.get("notes") or []]
        texts += [(f"{where} step {n + 1}", st.get("text", "")) for n, st in enumerate(sc.get("steps") or []) if isinstance(st, dict)]
    for where, text in texts:
        for word, rx in banned:
            if text and rx.search(str(text)):
                rep.warn(where, f"uses {word!r}, which the glossary says to avoid: {str(text)[:80]!r}")
    scen = [sc for sc in model.get("scenarios") or [] if isinstance(sc, dict)]
    types = {sc.get("type") for sc in scen}
    for t in ("start", "error"):
        if t not in types:
            rep.warn("scenarios", f"no scenario of type {t!r}")
    if len(scen) < 3:
        rep.warn("scenarios", f"only {len(scen)} scenarios (fewer than 3)")


# ---------- what the page draws over the figures: scope name, code units, badges, pills ----------


def text_rect(x, y, width, px, anchor):
    """Box of one line of text at baseline y: as for labels (10 above, 4 below at 11.5px), scaled to px."""
    x0 = x if anchor == "start" else x - width if anchor == "end" else x - width / 2
    return (x0, y - 10 / LABEL_PX * px, x0 + width, y + 4 / LABEL_PX * px)


def text_w(text, px):
    return len(str(text)) * CHAR_W / LABEL_PX * px


def fmt_box(r):
    return f"({num(r[0])},{num(r[1])} {num(r[2] - r[0])}x{num(r[3] - r[1])})"


class Drawn:
    """The boxes, labels and flows of a figure that are on screen (hidden ones left out)."""

    def __init__(self, fig, hidden=()):
        self.boxes = {k: corners(r) for k, b in boxes_of(fig).items() if not is_hidden(b, hidden) and (r := rect(b))}
        self.flows = [f for f in flows_of(fig) if len(f.get("pts") or []) >= 2 and not is_hidden(f, hidden)]
        self.labels = {f["id"]: r for f in self.flows if f.get("label") and (r := label_rect(f))}

    def hits(self, r, own_box=None):
        """What lies over the rectangle r: boxes (but own_box), labels, and flows crossing it."""
        out = [f"overlaps box {b}" for b, br in self.boxes.items() if b != own_box and rects_overlap(r, br)]
        out += [f"overlaps the label of {f}" for f, lr in self.labels.items() if rects_overlap(r, lr)]
        out += [f"is crossed by flow {f['id']}" for f in self.flows if any(seg_in_rect(s, r, 0) for s in segments(f["pts"]))]
        return out


def badge_rect(c, ns):
    w = 20 if len(ns) == 1 else len("·".join(map(str, ns))) * 6.5 + 12
    return (c[0] - w / 2, c[1] - 10, c[0] + w / 2, c[1] + 10)


def badge_spot(f, ns, avoid):
    """The page's spot for a flow badge: the first clean candidate, else the first candidate."""
    p, t = f["pts"], (f.get("lab") or {}).get("t")
    seglen = [abs(p[i + 1][0] - p[i][0]) + abs(p[i + 1][1] - p[i][1]) for i in range(len(p) - 1)]
    segs = sorted((i for i in range(len(p) - 1) if seglen[i] > 0), key=lambda i: -seglen[i])
    fracs = ([0.2, 0.8] if (0.5 if t is None else t) > 0.5 else [0.8, 0.2]) + [0.65, 0.35, 0.5]
    first = None
    for s in segs:
        for fr in fracs:
            c = (p[s][0] + (p[s + 1][0] - p[s][0]) * fr, p[s][1] + (p[s + 1][1] - p[s][1]) * fr)
            first = first or c
            r = badge_rect(c, ns)
            if math.hypot(c[0] - p[-1][0], c[1] - p[-1][1]) >= 14 and math.hypot(c[0] - p[0][0], c[1] - p[0][1]) >= 10 \
                    and not any(rects_overlap(r, q) for q in avoid):
                return c
    return first or tuple(p[0])


def badges(sc, flows, drawn):
    """A scenario's badges in the whole-path view, placed as the page places them: (id, is flow, rect, centre, text)."""
    nums, n = {}, 0
    for st in sc.get("steps") or []:
        if not isinstance(st, dict):
            continue
        n = n if st.get("same") else n + 1
        for i in st.get("flows") or []:
            ns = nums.setdefault(i, [])
            if n not in ns:
                ns.append(n)
    shown = {f["id"]: f for f in drawn.flows}
    out = []
    for i, ns in nums.items():
        if i not in flows and i in drawn.boxes:
            c = drawn.boxes[i][:2]
            out.append((i, False, badge_rect(c, ns), c, "·".join(map(str, ns))))
    for i, ns in nums.items():
        if i in shown:
            avoid = list(drawn.labels.values()) + list(drawn.boxes.values()) + [b[2] for b in out]
            c = badge_spot(shown[i], ns, avoid)
            out.append((i, True, badge_rect(c, ns), c, "·".join(map(str, ns))))
    return out


def check_overlays(model, rep):
    hidden = set((model.get("hidden") or {}).get("flags") or [])
    for key, title, fig in figures(model):
        sc = fig.get("scope")
        if key not in ("l1",) and not key.startswith("l2-") or not isinstance(sc, dict) or not rect(sc) or not sc.get("name"):
            continue
        x, y, w, h = rect(sc) or (0, 0, 0, 0)
        r = text_rect(x + w - 16, y + h - 16, text_w(sc["name"], 26), 26, "end")
        desc = f"scope name {sc['name']!r} {fmt_box(r)}"
        for hit in Drawn(fig).hits(r):
            rep.warn(title, f"{desc} {hit}")
        for n in fig.get("notes") or []:
            if isinstance(n, dict) and rects_overlap(r, text_rect(n.get("x", 0), n.get("y", 0), text_w(n.get("text", ""), 13), 13, n.get("anchor") or "start")):
                rep.warn(title, f"{desc} overlaps the note {str(n.get('text'))[:40]!r}")
        for bd in fig.get("bands") or []:
            if not isinstance(bd, dict) or not bd.get("label"):
                continue
            ly = bd.get("ly", bd.get("y0", 0) + 32)
            br = text_rect(x + w - 12, ly, text_w(bd["label"], 13), 13, "end")
            for hit in Drawn(fig).hits(br):
                rep.warn(title, f"band label {bd['label']!r} {fmt_box(br)} {hit} (set the band's ly)")
    l1 = model.get("level1") if isinstance(model.get("level1"), dict) else {}
    code = model.get("code")
    if isinstance(code, dict):
        drawn = Drawn(l1)
        for fid, fn in (code.get("functions") or {}).items():
            if fid not in drawn.boxes or not isinstance(fn, dict):
                continue
            x0, y0, x1, y1 = drawn.boxes[fid]
            unit = str(fn.get("unit", ""))
            r = text_rect((x0 + x1) / 2, y1 + 13, len(unit) * MONO_W, 10.5, "middle")
            above = text_rect((x0 + x1) / 2, y0 - 6, len(unit) * MONO_W, 10.5, "middle")
            if drawn.hits(r) and not drawn.hits(above):
                continue  # the page puts it above the box
            for hit in drawn.hits(r):
                # A flow under the unit stays readable through the text's halo.
                say = rep.note if "crossed by" in hit else rep.warn
                say("level 1 code view", f"unit {unit!r} of {fid} {fmt_box(r)} {hit}")
    flows = {f.get("id"): f for f in flows_of(l1)}
    boxes = boxes_of(l1)
    for sc in model.get("scenarios") or []:
        if not isinstance(sc, dict):
            continue
        listed = {i for st in sc.get("steps") or [] if isinstance(st, dict) for i in st.get("flows") or []}
        shows_hidden = any(is_hidden(flows[i] if i in flows else boxes.get(i) or {}, hidden) for i in listed)
        drawn = Drawn(l1, set() if shows_hidden else hidden)
        where = f"level 1 scenario {sc.get('id')}"
        bs = badges(sc, flows, drawn)
        for k, (i, is_flow, r, c, text) in enumerate(bs):
            desc = f"badge {text} of {i} at {fmt_pt(c)}"
            for j, _, r2, _, t2 in bs[k + 1:]:
                if rects_overlap(r, r2):
                    rep.warn(where, f"{desc} overlaps badge {t2} of {j}")
            for f, lr in drawn.labels.items():
                if rects_overlap(r, lr):
                    # On its own flow's label the badge still reads as that flow's number.
                    say = rep.note if f == i else rep.warn
                    say(where, f"{desc} overlaps the label of {f}")
            for b, br in drawn.boxes.items():
                if (is_flow or b != i) and rects_overlap(r, br):
                    rep.warn(where, f"{desc} overlaps box {b}")
            if is_flow:
                end = flows[i]["pts"][-1]
                gap = math.hypot(c[0] - end[0], c[1] - end[1])
                if gap < 14:
                    rep.warn(where, f"{desc} is {num(gap)}px from the end of {i}, on its arrowhead (less than 14)")
        for n in sc.get("notes") or []:
            if not isinstance(n, dict):
                continue
            text = str(n.get("text", ""))
            pw = len(text) * 6.3 + 16
            x0 = n.get("x", 0) - pw / 2 if n.get("anchor") == "middle" else n.get("x", 0)
            r = (x0, n.get("y", 0) - 10, x0 + pw, n.get("y", 0) + 10)
            desc = f"note pill {text[:40]!r} {fmt_box(r)}"
            for hit in drawn.hits(r):
                rep.warn(where, f"{desc} {hit}")
            for i, _, r2, _, t2 in bs:
                if rects_overlap(r, r2):
                    rep.warn(where, f"{desc} overlaps badge {t2} of {i}")


# `path.ext:12`, `path.ext:12-18`, and a bare ` :30` that follows one and means the same file.
CITED = re.compile(r"(?:(?<![\w/.-])([\w./-]+\.[A-Za-z]{1,5}|[\w./-]*(?:[Jj]ustfile|Dockerfile|Makefile))|(?<=[\s(]))"
                   r":(\d+)(?:-(\d+))?(?!\d)")
SKIP_DIRS = {".git", "node_modules", "target", ".venv", "dist", "__pycache__", ".pnpm-store", ".pytest_cache", ".ruff_cache", ".mypy_cache"}


def strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from strings(v)


def service_files(model_path, service):
    """(service directory, repository directory, the repository's files by name).

    The repository is $FAD_REPO when set, for a model kept outside it; else the first
    directory with .git above the model. It must hold the service directory: `meta.service`
    is its path from the repository root, "." when the repository is the service.
    (None, None, {}) when it does not.
    """
    named = os.environ.get("FAD_REPO")
    for up in [Path(named).resolve()] if named else Path(model_path).resolve().parents:
        root = up / service if service else None
        if root is not None and root.is_dir() and (named or (up / ".git").exists()):
            found: dict[str, list[Path]] = {}
            for top in dict.fromkeys((root, up)):  # a shared package or another service may be cited too
                for dirpath, dirs, names in os.walk(top):
                    dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not (top != root and Path(dirpath) / d == root)]
                    for name in names:
                        found.setdefault(name, []).append(Path(dirpath) / name)
            return root, up, found
    return None, None, {}


def citations(text):
    """(path, first line, last line) for every citation in a text."""
    path = None
    for named, first, last in CITED.findall(text):
        path = named or path
        if path:
            yield path, int(first), int(last or first)


def cited_file(root, repo, files, path):
    """The files a cited path can mean.

    A path starting with "/" is taken from the repository root. Any other path means the
    service's file at that path, else the service's files that end in it, else the file at
    that path from the repository root, else whatever in the repository ends in it.
    """
    if path.startswith("/"):
        return [f for f in [repo / path.lstrip("/")] if f.is_file()]
    if (root / path).is_file():
        return [root / path]
    hits = [f for f in files.get(Path(path).name, []) if f.as_posix().endswith("/" + path.lstrip("./"))]
    own = [f for f in hits if root in f.parents]
    if own:
        return own
    return [repo / path] if (repo / path).is_file() else hits


def check_citations(model, rep, model_path):
    """Every `file:line` in a text names a file of the service and a line it has."""
    meta = model.get("meta") if isinstance(model.get("meta"), dict) else {}
    root, repo, files = service_files(model_path, str(meta.get("service", "")))
    if root is None or repo is None:
        rep.warn("citations", f"no repository above the model holds the service directory {meta.get('service')!r} "
                 "(meta.service is its path from the repository root): the file:line citations were not checked. "
                 "For a model outside the repository, set FAD_REPO to the repository's directory")
        return
    seen = set()
    for text in strings({k: model.get(k) for k in ("details", "code", "scenarios", "openEnds", "tables")}):
        for path, first, line in citations(text):
            if (path, line) in seen:
                continue
            seen.add((path, line))
            hits = cited_file(root, repo, files, path)
            if not hits:
                rep.warn("citations", f"{path}:{first} names no file in the repository (cite paths as they are on disk)")
                continue
            if len(hits) > 1:
                rep.warn("citations", f"{path}:{first} can mean {len(hits)} files "
                         f"({', '.join(f.relative_to(repo).as_posix() for f in hits[:3])}): cite a longer path")
                continue
            length = sum(1 for _ in hits[0].open(errors="replace"))
            if line > length:
                rep.warn("citations", f"{path}:{line} is past the end of {hits[0].relative_to(repo).as_posix()} "
                         f"({length} lines): take line numbers from the file itself, e.g. grep -n, "
                         "and cite a file outside the service by its path from the repository root")


def check(model, rep):
    """All checks on a model whose points are resolved."""
    check_fields(model, rep)
    check_ids(model, rep)
    check_geometry(model, rep)
    check_overlays(model, rep)
    check_level1(model, rep)
    check_level2(model, rep)
    check_words(model, rep)


def run(path):
    """Load, resolve and check a model; print the report. Returns (model, report)."""
    rep = Report()
    model = load(path, rep)
    if not isinstance(model, dict):
        rep.error("model", "the model must be a JSON object")
        model = {}
    resolve(model, rep)
    check(model, rep)
    check_citations(model, rep, path)
    for line in rep.lines:
        print(line)
    print(rep.summary())
    return model, rep


def main(argv):
    if len(argv) != 2:
        print("usage: python3 check.py <model.json>", file=sys.stderr)
        return 2
    _, rep = run(argv[1])
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
