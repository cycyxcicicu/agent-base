#!/usr/bin/env python3
"""
build_bpmn.py: sinh sơ đồ BPMN 2.0 (kèm DI), draw.io hoặc SVG từ một file JSON.

Cách dùng:
    python build_bpmn.py spec.json out.bpmn [--flavor omg|camunda]
                                            [--orientation horizontal|vertical]
                                            [--format bpmn|drawio|svg]
                                            [--no-message-flows]

Script tự tính bố cục, người viết spec chỉ cần mô tả nghiệp vụ.
Hợp đồng JSON nằm ở references/spec-schema.md.

(c) 2026 Phúc NT · BA Zone. BA Zone Community License.
"""
import argparse
import heapq
import html
import json
import re
import sys

# ---------- hằng số hình học ----------
LANE_T = {True: 180, False: 180}   # bề dày lane (True = sơ đồ ngang)
STEP = {True: 170, False: 140}     # khoảng cách giữa hai node liên tiếp
HEADER = 30                        # dải nhãn của pool / lane
MARGIN = 80                        # từ dải nhãn tới tâm node đầu tiên
GAP_POOLS = 60
BLACK_BOX_T = 70
STUB = 20                          # đoạn thẳng tối thiểu khi ra/vào một ký hiệu
ORIGIN = 40

TASK_TYPES = {
    "task", "userTask", "serviceTask", "sendTask", "receiveTask",
    "manualTask", "businessRuleTask", "scriptTask", "callActivity",
    "subProcess",
}
EVENT_TYPES = {"startEvent", "intermediateCatchEvent", "intermediateThrowEvent",
               "endEvent", "boundaryEvent"}
GATEWAY_TYPES = {"exclusiveGateway", "parallelGateway", "inclusiveGateway",
                 "eventBasedGateway", "complexGateway"}
EVENT_DEFS = {
    "message": "messageEventDefinition",
    "timer": "timerEventDefinition",
    "error": "errorEventDefinition",
    "signal": "signalEventDefinition",
    "escalation": "escalationEventDefinition",
    "conditional": "conditionalEventDefinition",
    "compensation": "compensateEventDefinition",
    "cancel": "cancelEventDefinition",
    "terminate": "terminateEventDefinition",
    "link": "linkEventDefinition",
}
EVENT_MARKS = {"message": "\u2709", "timer": "\u23F1", "error": "\u26A1",
               "signal": "\u25B2", "escalation": "\u2191", "conditional": "\u2261",
               "compensation": "\u25C0\u25C0", "cancel": "\u2715",
               "terminate": "\u25CF", "link": "\u2192"}
GATEWAY_MARKS = {"exclusiveGateway": "\u00D7", "parallelGateway": "+",
                 "inclusiveGateway": "\u25CB", "eventBasedGateway": "\u2B20",
                 "complexGateway": "*"}
TASK_MARKS = {
    "serviceTask": "\u2699",
    "sendTask": "\u2709",
    "receiveTask": "\u2709",
    "businessRuleTask": "\u25A6",
    "scriptTask": "\u2261",
    "manualTask": "\u270E",
}
ID_RE = re.compile(r"^[^\W\d][\w.\-]*$")


class SpecError(Exception):
    pass


def esc(s):
    return html.escape(str(s), quote=True) if s is not None else ""


def node_size(t):
    if t in EVENT_TYPES:
        return 36, 36
    if t in GATEWAY_TYPES:
        return 50, 50
    return 100, 80


# ---------- kiểm tra spec ----------
def validate(spec):
    errors, ids = [], set()

    def claim(i, what):
        if not isinstance(i, str) or not ID_RE.match(i):
            errors.append(f"{what}: id '{i}' không hợp lệ (bắt đầu bằng chữ, không có khoảng trắng)")
        elif i in ids:
            errors.append(f"{what}: id '{i}' bị trùng")
        ids.add(i)

    pools = spec.get("pools")
    if not pools:
        raise SpecError("Spec phải có ít nhất một pool.")
    node_pool, pool_ids = {}, set()
    for p in pools:
        claim(p.get("id"), "pool")
        pool_ids.add(p.get("id"))
        lane_ids = [l.get("id") for l in p.get("lanes") or []]
        for l in lane_ids:
            claim(l, "lane")
        for n in p.get("nodes", []):
            claim(n.get("id"), "node")
            node_pool[n.get("id")] = p.get("id")
            if n.get("type") not in TASK_TYPES | EVENT_TYPES | GATEWAY_TYPES:
                errors.append(f"node {n.get('id')}: type '{n.get('type')}' không được hỗ trợ")
            if "lane" in n and n["lane"] not in lane_ids:
                errors.append(f"node {n.get('id')}: lane '{n['lane']}' không thuộc pool {p.get('id')}")
        by_id = {n.get("id"): n for n in p.get("nodes", [])}
        for n in p.get("nodes", []):
            if n.get("type") == "boundaryEvent":
                host = by_id.get(n.get("attachedTo"))
                if not host or host.get("type") not in TASK_TYPES:
                    errors.append(f"boundaryEvent {n.get('id')}: cần 'attachedTo' là một task cùng pool")
    for f in spec.get("flows", []):
        s, t = f.get("source"), f.get("target")
        if s not in node_pool or t not in node_pool:
            errors.append(f"flow {s} -> {t}: node không tồn tại")
        elif node_pool[s] != node_pool[t]:
            errors.append(f"flow {s} -> {t}: sequence flow không được cắt ngang pool")
    for m in spec.get("message_flows", []):
        s, t = m.get("source"), m.get("target")
        ps = node_pool.get(s, s if s in pool_ids else None)
        pt = node_pool.get(t, t if t in pool_ids else None)
        if ps is None or pt is None:
            errors.append(f"message flow {s} -> {t}: đầu nối không tồn tại")
        elif ps == pt:
            errors.append(f"message flow {s} -> {t}: phải nối hai pool khác nhau")
    if errors:
        raise SpecError("\n".join(errors))


def label_size(text):
    lines = wrap(text, 14)
    return min(90, max(len(l) for l in lines) * 6 + 6), 14 * len(lines)


def area(a, b):
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))


def touches(r, line):
    """line là đoạn ngang hoặc dọc (x1, y1, x2, y2)."""
    return line[0] < r[2] and line[2] > r[0] and line[1] < r[3] and line[3] > r[1]


def rect(s):
    return (s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"])


def simplify(pts):
    """Bỏ các điểm thẳng hàng."""
    out = [pts[0]]
    for p in pts[1:]:
        if p == out[-1]:
            continue
        if len(out) > 1 and ((out[-2][0] == out[-1][0] == p[0]) or (out[-2][1] == out[-1][1] == p[1])):
            out[-1] = p
        else:
            out.append(p)
    return out


def wrap(text, limit=15):
    lines = [""]
    for word in str(text).split():
        if lines[-1] and len(lines[-1]) + 1 + len(word) > limit:
            lines.append(word)
        else:
            lines[-1] = f"{lines[-1]} {word}".strip()
    return lines


# ---------- bố cục ----------
# Mọi phép tính dùng hệ (f, c): f chạy dọc theo luồng, c vuông góc với luồng.
# Sơ đồ ngang: (x, y) = (f, c). Sơ đồ dọc: (x, y) = (c, f).
class Layout:
    def __init__(self, spec, orientation, gen_msg_flows):
        self.spec = spec
        self.horiz = orientation != "vertical"
        self.shapes = []   # pool, lane, node
        self.edges = []
        self.box = {}      # id -> (f giữa, c giữa, nửa f, nửa c)
        self.pool_of = {}
        self.empty_pools = {p["id"] for p in spec["pools"]
                            if not p.get("nodes") and not p.get("lanes")}
        self._place()
        self._route(gen_msg_flows)
        self._label()

    def xy(self, f, c):
        return (int(f), int(c)) if self.horiz else (int(c), int(f))

    def _add(self, kind, i, f, c, lf, lc, **extra):
        x, y = self.xy(f, c)
        w, h = (lf, lc) if self.horiz else (lc, lf)
        self.shapes.append(dict(kind=kind, id=i, x=x, y=y, w=int(w), h=int(h), **extra))
        self.box[i] = (f + lf / 2, c + lc / 2, lf / 2, lc / 2)

    def _place(self):
        pools = self.spec["pools"]
        step = STEP[self.horiz]
        columns = max([sum(n["type"] != "boundaryEvent" for n in p.get("nodes", []))
                       for p in pools] + [1])
        length = 2 * HEADER + 2 * MARGIN + (columns - 1) * step
        c = ORIGIN
        for p in pools:
            pid = p["id"]
            lanes = p.get("lanes") or []
            nodes = p.get("nodes", [])
            empty = not nodes and not lanes
            thick = BLACK_BOX_T if empty else max(1, len(lanes)) * LANE_T[self.horiz]
            self._add("pool", pid, ORIGIN, c, length, thick,
                      name=p.get("name", ""), parent=None)
            self.pool_of[pid] = pid
            lane_start = {}
            for li, lane in enumerate(lanes):
                lc = c + li * LANE_T[self.horiz]
                lane_start[lane["id"]] = lc
                self._add("lane", lane["id"], ORIGIN + HEADER, lc,
                          length - HEADER, LANE_T[self.horiz],
                          name=lane.get("name", ""), parent=pid)
            col = 0
            by_id = {n["id"]: n for n in nodes}
            ordered = sorted(nodes, key=lambda n: n["type"] == "boundaryEvent")
            for n in ordered:
                w, h = node_size(n["type"])
                lf, lc = (w, h) if self.horiz else (h, w)
                if n["type"] == "boundaryEvent":
                    host = by_id[n["attachedTo"]]
                    hf, hc, hhf, hhc = self.box[host["id"]]
                    cf, cc = hf + hhf / 2, hc + hhc
                    lane = self._lane_of(host, lanes)
                else:
                    lane = self._lane_of(n, lanes)
                    cf = ORIGIN + 2 * HEADER + MARGIN + col * step
                    cc = lane_start.get(lane, c) + LANE_T[self.horiz] / 2
                    col += 1
                self._add("node", n["id"], cf - lf / 2, cc - lc / 2, lf, lc,
                          name=n.get("name", ""), parent=lane or pid, node=n)
                self.pool_of[n["id"]] = pid
            c += thick + GAP_POOLS

    @staticmethod
    def _lane_of(n, lanes):
        return n.get("lane", lanes[0]["id"]) if lanes else None

    # ----- đi dây -----
    # Tìm đường vuông góc trên một lưới thưa (A*). Quy tắc theo thứ tự ưu tiên:
    # không xuyên qua ký hiệu, không chạy đè lên đường khác, ít cắt nhau, ít gấp khúc.
    DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))   # +f, -f, +c, -c

    def _is_pool(self, i):
        return self.pool_of[i] == i

    def _grid(self):
        fs, cs = set(), set()
        for s in self.shapes:
            f, c, hf, hc = self.box[s["id"]]
            if s["kind"] == "node":
                fs.update((f, f - hf - STUB, f + hf + STUB, f - STEP[self.horiz] / 2,
                           f + STEP[self.horiz] / 2, f - 15, f + 15))
                cs.update((c, c - hc - STUB, c + hc + STUB, c - hc - STUB - 14, c + hc + STUB + 14))
            else:
                cs.update((c - hc + 14, c + hc - 14))
                if s["kind"] == "pool":
                    fs.update((f - hf + HEADER * 2 + 12, f + hf - 14))
                    cs.update((c - hc - STUB, c + hc + STUB))
                    cs.update((c - hc - GAP_POOLS / 2, c + hc + GAP_POOLS / 2,
                               c - hc - GAP_POOLS / 2 - 12, c + hc + GAP_POOLS / 2 + 12))
        low = ORIGIN - GAP_POOLS / 2 - 12
        return (sorted({round(v) for v in fs if v >= low}),
                sorted({round(v) for v in cs if v >= low}))

    def _obstacles(self):
        boxes, lane_lines = [], set()
        for s in self.shapes:
            f, c, hf, hc = self.box[s["id"]]
            if s["kind"] == "node":
                boxes.append((f - hf - 8, c - hc - 8, f + hf + 8, c + hc + 8))
                continue
            lane_lines.update((round(c - hc), round(c + hc)))
            if s["kind"] == "lane" or s["parent"] is None:
                boxes.append((f - hf, c - hc, f - hf + HEADER, c + hc))   # dải nhãn
        return boxes, lane_lines

    def _ports(self, i, other, fs):
        """Các điểm có thể nối vào phần tử i: (điểm trên viền, điểm chờ, hướng đi ra)."""
        f, c, hf, hc = self.box[i]
        if self._is_pool(i):
            d = 2 if self.box[other][1] > c else 3
            edge = c + self.DIRS[d][1] * hc
            return [((x, edge), (x, round(edge + self.DIRS[d][1] * STUB)), d)
                    for x in fs if f - hf + HEADER < x < f + hf
                    # pool rỗng ghi tên ở giữa nên tránh nối vào đó
                    and not (i in self.empty_pools and abs(x - f) < 60)]
        sides = [2] if self.types.get(i) == "boundaryEvent" else range(4)
        ports = []
        for d in sides:
            df, dc = self.DIRS[d]
            ports.append(((f + df * hf, c + dc * hc),
                          (round(f + df * (hf + STUB)), round(c + dc * (hc + STUB))), d))
        return ports

    def _path(self, src, tgt, grid, boxes, lane_lines, segments, used_ports, kind):
        fs, cs = grid
        fi, ci = {v: k for k, v in enumerate(fs)}, {v: k for k, v in enumerate(cs)}
        cache = {}

        def step_cost(a, b):
            if (a, b) in cache:
                return cache[(a, b)]
            x1, x2 = sorted((a[0], b[0]))
            y1, y2 = sorted((a[1], b[1]))
            if any(x1 < r and x2 > l and y1 < bt and y2 > tp for l, tp, r, bt in boxes):
                cache[(a, b)] = None
                return None
            flat = y1 == y2
            length = (x2 - x1) + (y2 - y1)
            cost = length
            if flat and any(abs(y1 - l) < 8 for l in lane_lines):
                cost += length
            for p, q in segments:
                px1, px2 = sorted((p[0], q[0]))
                py1, py2 = sorted((p[1], q[1]))
                if flat == (py1 == py2):
                    near = abs(y1 - py1) < 9 if flat else abs(x1 - px1) < 9
                    over = min(x2, px2) - max(x1, px1) if flat else min(y2, py2) - max(y1, py1)
                    if near and over > 0:
                        cost += 8 * over
                elif flat:
                    if x1 < px1 <= x2 and py1 < y1 < py2:
                        cost += 90
                elif px1 < x1 < px2 and y1 < py1 <= y2:
                    cost += 90
            cache[(a, b)] = cost
            return cost

        def port_penalty(i, d, role):
            if self._is_pool(i):
                return 0
            roles = used_ports.get((i, d), set())
            return 0 if not roles else (60 if roles == {role} else 300)

        starts, goals = self._ports(src, tgt, fs), self._ports(tgt, src, fs)
        goal = {}
        for border, stub, d in goals:
            if stub[0] in fi and stub[1] in ci:
                goal[stub] = (border, d, port_penalty(tgt, d, "in") + (STUB if d != 1 else 0))
        heap, best, tick = [], {}, 0
        for border, stub, d in starts:
            if stub[0] in fi and stub[1] in ci:
                cost = STUB + port_penalty(src, d, "out") + (0 if d == 0 else STUB)
                heapq.heappush(heap, (cost, tick, stub, d, [border, stub], d, False))
                tick += 1
        while heap:
            cost, _, at, heading, path, start_dir, done = heapq.heappop(heap)
            if done:
                border, end_dir, _ = goal[at]
                used_ports.setdefault((src, start_dir), set()).add("out")
                used_ports.setdefault((tgt, end_dir), set()).add("in")
                return simplify(path + [border])
            if best.get((at, heading), 1e18) <= cost:
                continue
            best[(at, heading)] = cost
            if at in goal:
                border, end_dir, extra = goal[at]
                turn = 0 if heading == (end_dir ^ 1) else 40
                if heading != end_dir:      # không quay đầu ngược lại
                    heapq.heappush(heap, (cost + STUB + extra + turn, tick, at, heading,
                                          path, start_dir, True))
                    tick += 1
            x, y = fi[at[0]], ci[at[1]]
            for d, (df, dc) in enumerate(self.DIRS):
                if d == (heading ^ 1) or not (0 <= x + df < len(fs) and 0 <= y + dc < len(cs)):
                    continue
                nxt = (fs[x + df], cs[y + dc])
                step = step_cost(at, nxt)
                if step is None:
                    continue
                heapq.heappush(heap, (cost + step + (40 if d != heading else 0), tick, nxt, d,
                                      path + [nxt], start_dir, False))
                tick += 1
        # không tìm được đường (hiếm): nối gấp khúc đơn giản
        a, b = self.box[src], self.box[tgt]
        return [(a[0], a[1]), (b[0], a[1]), (b[0], b[1])]

    def _route(self, gen_msg_flows):
        used = set()

        def unique(base):
            i, k = base, 2
            while i in used:
                i, k = f"{base}_{k}", k + 1
            used.add(i)
            return i

        self.types = {s["id"]: s["node"]["type"] for s in self.shapes if s["kind"] == "node"}
        wanted = [("seq", f) for f in self.spec.get("flows", [])]
        if gen_msg_flows:
            wanted += [("msg", m) for m in self.spec.get("message_flows", [])]
        for kind, f in wanted:
            prefix = "Flow" if kind == "seq" else "MsgFlow"
            self.edges.append(dict(kind=kind, id=unique(f"{prefix}_{f['source']}_{f['target']}"),
                                   src=f["source"], tgt=f["target"],
                                   name=f.get("name", ""), flow=f))
        grid, (boxes, lane_lines) = self._grid(), self._obstacles()
        segments, used_ports = [], {}

        def span(e):
            a, b = self.box[e["src"]], self.box[e["tgt"]]
            return (e["kind"] == "msg", abs(a[0] - b[0]) + abs(a[1] - b[1]))

        for e in sorted(self.edges, key=span):   # đường ngắn được chọn lối trước
            pts = self._path(e["src"], e["tgt"], grid, boxes, lane_lines,
                             segments, used_ports, e["kind"])
            segments += list(zip(pts, pts[1:]))
            e["pts"] = [self.xy(*p) for p in pts]

    # ----- đặt nhãn -----
    def _label(self):
        """Chọn chỗ trống cho nhãn của event, gateway và đường nối."""
        nodes = [rect(s) for s in self.shapes if s["kind"] == "node"]
        strips, borders = [], []
        for s in self.shapes:
            if s["kind"] == "node":
                continue
            x, y, w, h = s["x"], s["y"], s["w"], s["h"]
            strips.append((x, y, x + HEADER, y + h) if self.horiz else (x, y, x + w, y + HEADER))
            borders += [(x, y, x + w, y), (x, y + h, x + w, y + h),
                        (x, y, x, y + h), (x + w, y, x + w, y + h)]
        lines = [(min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))
                 for e in self.edges for a, b in zip(e["pts"], e["pts"][1:])]
        placed = []

        def score(r):
            return (sum(1000 + area(r, o) for o in nodes if area(r, o))
                    + sum(800 for o in placed if area(r, o))
                    + sum(300 for o in lines if touches(r, o))
                    + sum(200 for o in strips if area(r, o))
                    + sum(50 for o in borders if touches(r, o))
                    + (1000 if r[0] < 0 or r[1] < 0 else 0))

        def choose(candidates):
            best = min(candidates, key=score)   # hòa điểm thì lấy vị trí ưu tiên trước
            placed.append(best)
            return (int(best[0]), int(best[1]), int(best[2] - best[0]), int(best[3] - best[1]))

        def at(cx, cy, w, h):
            return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)

        for s in self.shapes:
            if s["kind"] != "node" or not s["name"] or s["node"]["type"] in TASK_TYPES:
                continue
            w, h = label_size(s["name"])
            cx, cy = s["x"] + s["w"] / 2, s["y"] + s["h"] / 2
            candidates = []
            for gap in (4, 14, 28):
                dx, dy = s["w"] / 2 + w / 2 + gap, s["h"] / 2 + h / 2 + gap
                below, above = at(cx, cy + dy, w, h), at(cx, cy - dy, w, h)
                first = [above, below] if s["node"]["type"] in GATEWAY_TYPES else [below, above]
                candidates += first + [at(cx + dx, cy, w, h), at(cx - dx, cy, w, h)]
                candidates += [at(cx + i * (w / 2 + 6), cy + j * dy, w, h)
                               for i in (1, -1) for j in (1, -1)]
            s["label"] = choose(candidates)
        for e in self.edges:
            if not e["name"]:
                continue
            w, h = label_size(e["name"])
            candidates = []
            for (x1, y1), (x2, y2) in zip(e["pts"], e["pts"][1:]):
                for t in (0.5, 0.3, 0.7, 0.15, 0.85):
                    x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
                    for gap in (4, 14):
                        if y1 == y2:
                            candidates += [at(x, y - h / 2 - gap, w, h), at(x, y + h / 2 + gap, w, h)]
                        else:
                            candidates += [at(x + w / 2 + gap, y, w, h), at(x - w / 2 - gap, y, w, h)]
            e["label"] = choose(candidates)


# ---------- BPMN 2.0 XML ----------
def participant_id(layout, i):
    return f"Participant_{i}" if layout.pool_of.get(i) == i else i


def di_label(item):
    if "label" not in item:
        return ""
    x, y, w, h = item["label"]
    return ('        <bpmndi:BPMNLabel>\n'
            f'          <dc:Bounds x="{x}" y="{y}" width="{w}" height="{h}" />\n'
            '        </bpmndi:BPMNLabel>\n')


def to_bpmn(spec, layout, flavor):
    ns = ('xmlns="http://www.omg.org/spec/BPMN/20100524/MODEL" '
          'xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI" '
          'xmlns:dc="http://www.omg.org/spec/DD/20100524/DC" '
          'xmlns:di="http://www.omg.org/spec/DD/20100524/DI" '
          'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"')
    if flavor == "camunda":
        ns += (' xmlns:zeebe="http://camunda.org/schema/zeebe/1.0"'
               ' xmlns:modeler="http://camunda.org/schema/modeler/1.0"'
               ' modeler:executionPlatform="Camunda Cloud"'
               ' modeler:executionPlatformVersion="8.0.0"')
    seq = [e for e in layout.edges if e["kind"] == "seq"]
    collab, procs = [], []
    for p in spec["pools"]:
        pid, lanes, nodes = p["id"], p.get("lanes") or [], p.get("nodes", [])
        name = esc(p.get("name", ""))
        if not nodes and not lanes:
            collab.append(f'    <participant id="Participant_{pid}" name="{name}" />')
            continue
        collab.append(f'    <participant id="Participant_{pid}" name="{name}" '
                      f'processRef="Process_{pid}" />')
        x = [f'  <process id="Process_{pid}" isExecutable="false">']
        if lanes:
            x.append(f'    <laneSet id="LaneSet_{pid}">')
            owner = {s["id"]: s["parent"] for s in layout.shapes if s["kind"] == "node"}
            for l in lanes:
                x.append(f'      <lane id="{l["id"]}" name="{esc(l.get("name", ""))}">')
                x += [f'        <flowNodeRef>{n["id"]}</flowNodeRef>'
                      for n in nodes if owner[n["id"]] == l["id"]]
                x.append('      </lane>')
            x.append('    </laneSet>')
        for n in nodes:
            t = n["type"]
            attrs = f'id="{n["id"]}" name="{esc(n.get("name", ""))}"'
            if t == "boundaryEvent":
                attrs += f' attachedToRef="{n["attachedTo"]}"'
                if n.get("interrupting") is False:
                    attrs += ' cancelActivity="false"'
            x.append(f'    <{t} {attrs}>')
            x += [f'      <incoming>{e["id"]}</incoming>' for e in seq if e["tgt"] == n["id"]]
            x += [f'      <outgoing>{e["id"]}</outgoing>' for e in seq if e["src"] == n["id"]]
            if t in EVENT_TYPES and n.get("event") in EVENT_DEFS:
                x.append(f'      <{EVENT_DEFS[n["event"]]} />')
            if n.get("multiInstance"):
                is_seq = "true" if n.get("sequential") else "false"
                x.append(f'      <multiInstanceLoopCharacteristics isSequential="{is_seq}" />')
            elif n.get("loop"):
                x.append('      <standardLoopCharacteristics />')
            x.append(f'    </{t}>')
        for e in seq:
            if layout.pool_of[e["src"]] != pid:
                continue
            x.append(f'    <sequenceFlow id="{e["id"]}" name="{esc(e["name"])}" '
                     f'sourceRef="{e["src"]}" targetRef="{e["tgt"]}">')
            if e["flow"].get("condition_expr"):
                x.append('      <conditionExpression xsi:type="tFormalExpression">'
                         f'{esc(e["flow"]["condition_expr"])}</conditionExpression>')
            x.append('    </sequenceFlow>')
        x.append('  </process>')
        procs.append("\n".join(x))
    for e in layout.edges:
        if e["kind"] == "msg":
            collab.append(f'    <messageFlow id="{e["id"]}" name="{esc(e["name"])}" '
                          f'sourceRef="{participant_id(layout, e["src"])}" '
                          f'targetRef="{participant_id(layout, e["tgt"])}" />')
    di = []
    for s in layout.shapes:
        ref = participant_id(layout, s["id"])
        attrs = f'bpmnElement="{ref}"'
        if s["kind"] in ("pool", "lane"):
            attrs += f' isHorizontal="{"true" if layout.horiz else "false"}"'
        elif s["node"]["type"] == "exclusiveGateway":
            attrs += ' isMarkerVisible="true"'
        di.append(f'      <bpmndi:BPMNShape id="{ref}_di" {attrs}>\n'
                  f'        <dc:Bounds x="{s["x"]}" y="{s["y"]}" width="{s["w"]}" height="{s["h"]}" />\n'
                  f'{di_label(s)}      </bpmndi:BPMNShape>')
    for e in layout.edges:
        wp = "".join(f'        <di:waypoint x="{x}" y="{y}" />\n' for x, y in e["pts"])
        di.append(f'      <bpmndi:BPMNEdge id="{e["id"]}_di" bpmnElement="{e["id"]}">\n'
                  f'{wp}{di_label(e)}      </bpmndi:BPMNEdge>')
    return "\n".join(
        ['<?xml version="1.0" encoding="UTF-8"?>',
         f'<definitions {ns} id="Definitions_1" '
         'targetNamespace="http://bpmn.io/schema/bpmn" '
         'exporter="BPMN Assistant" exporterVersion="1.1">',
         '  <collaboration id="Collaboration_1">', *collab, '  </collaboration>',
         *procs,
         '  <bpmndi:BPMNDiagram id="BPMNDiagram_1">',
         '    <bpmndi:BPMNPlane id="BPMNPlane_1" bpmnElement="Collaboration_1">',
         *di,
         '    </bpmndi:BPMNPlane>', '  </bpmndi:BPMNDiagram>', '</definitions>', ''])


# ---------- draw.io ----------
def drawio_style(s, horiz):
    if s["kind"] != "node":
        return (f'swimlane;html=1;whiteSpace=wrap;startSize={HEADER};collapsible=0;'
                f'horizontal={0 if horiz else 1};')
    t = s["node"]["type"]
    base = "html=1;whiteSpace=wrap;"
    if t in EVENT_TYPES:
        shape = "ellipse;"
        if t in ("intermediateCatchEvent", "intermediateThrowEvent", "boundaryEvent"):
            shape = "shape=doubleEllipse;perimeter=ellipsePerimeter;"
        width = "strokeWidth=3;" if t == "endEvent" else ""
        dashed = "dashed=1;" if t == "boundaryEvent" and s["node"].get("interrupting") is False else ""
        return shape + base + width + dashed + "verticalLabelPosition=bottom;verticalAlign=top;"
    if t in GATEWAY_TYPES:
        return "rhombus;" + base + "verticalLabelPosition=top;verticalAlign=bottom;"
    width = "strokeWidth=3;" if t == "callActivity" else ""
    return "rounded=1;" + base + width


def to_drawio(layout):
    by_id = {s["id"]: s for s in layout.shapes}
    label = lambda v: esc(esc(v))   # value được đọc như HTML (html=1)
    cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']

    def text_cell(item):
        x, y, w, h = item["label"]
        return (f'<mxCell id="{item["id"]}__label" value="{label(item["name"])}" '
                'style="text;html=1;whiteSpace=wrap;align=center;verticalAlign=middle;fontSize=11;" '
                f'vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" '
                'as="geometry"/></mxCell>')

    for s in layout.shapes:
        parent = by_id.get(s["parent"])
        x = s["x"] - (parent["x"] if parent else 0)
        y = s["y"] - (parent["y"] if parent else 0)
        cells.append(
            f'<mxCell id="{s["id"]}" value="{"" if "label" in s else label(s["name"])}" '
            f'style="{drawio_style(s, layout.horiz)}" vertex="1" parent="{s["parent"] or 1}">'
            f'<mxGeometry x="{x}" y="{y}" width="{s["w"]}" height="{s["h"]}" as="geometry"/></mxCell>')
        if s["kind"] == "node":
            n = s["node"]
            mark = (EVENT_MARKS.get(n.get("event")) if n["type"] in EVENT_TYPES
                    else GATEWAY_MARKS.get(n["type"]))
            if mark:
                cells.append(
                    f'<mxCell id="{s["id"]}__mark" value="{mark}" '
                    'style="text;html=1;align=center;verticalAlign=middle;fontSize=18;'
                    f'connectable=0;" vertex="1" parent="{s["id"]}">'
                    f'<mxGeometry width="{s["w"]}" height="{s["h"]}" as="geometry"/></mxCell>')
            elif n["type"] == "userTask":
                cells.append(
                    f'<mxCell id="{s["id"]}__tmark" value="" '
                    'style="shape=umlActor;fillColor=none;strokeColor=#333333;'
                    f'connectable=0;" vertex="1" parent="{s["id"]}">'
                    '<mxGeometry x="7" y="5" width="9" height="12" as="geometry"/></mxCell>')
            elif n["type"] in TASK_MARKS:
                bold = "fontStyle=1;" if n["type"] == "sendTask" else ""
                cells.append(
                    f'<mxCell id="{s["id"]}__tmark" value="{TASK_MARKS[n["type"]]}" '
                    f'style="text;html=1;align=left;verticalAlign=top;fontSize=12;{bold}'
                    f'connectable=0;" vertex="1" parent="{s["id"]}">'
                    '<mxGeometry x="5" y="3" width="18" height="16" as="geometry"/></mxCell>')
    for e in layout.edges:
        style = "html=1;rounded=0;"
        for end, key, pt in (("exit", "src", e["pts"][0]), ("entry", "tgt", e["pts"][-1])):
            s = by_id[e[key]]
            style += (f'{end}X={(pt[0] - s["x"]) / s["w"]:.3f};'
                      f'{end}Y={(pt[1] - s["y"]) / s["h"]:.3f};{end}Perimeter=0;')
        style += ("dashed=1;startArrow=oval;startFill=0;endArrow=block;endFill=0;"
                  if e["kind"] == "msg" else "endArrow=block;endFill=1;")
        points = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in e["pts"][1:-1])
        cells.append(
            f'<mxCell id="{e["id"]}" value="" style="{style}" edge="1" '
            f'parent="1" source="{e["src"]}" target="{e["tgt"]}">'
            f'<mxGeometry relative="1" as="geometry"><Array as="points">{points}</Array>'
            '</mxGeometry></mxCell>')
    cells += [text_cell(i) for i in layout.shapes + layout.edges if "label" in i]
    return ('<mxfile host="app.diagrams.net"><diagram id="bpmn-1" name="BPMN">'
            '<mxGraphModel grid="1" gridSize="10" page="0"><root>'
            + "".join(cells) +
            '</root></mxGraphModel></diagram></mxfile>\n')


# ---------- SVG preview ----------
def svg_text(x, y, lines, extra=""):
    top = y - (len(lines) - 1) * 7
    return "".join(f'<text x="{x}" y="{top + i * 14 + 4}" text-anchor="middle"{extra}>{esc(l)}</text>'
                   for i, l in enumerate(lines))


def to_svg(layout):
    width = max(s["x"] + s["w"] for s in layout.shapes) + 2 * ORIGIN
    height = max(s["y"] + s["h"] for s in layout.shapes) + 2 * ORIGIN
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" font-family="Arial" font-size="12">',
           '<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="4" '
           'orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#333"/></marker>'
           '<marker id="open" markerWidth="10" markerHeight="10" refX="8" refY="4" '
           'orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#fff" stroke="#333"/></marker></defs>',
           '<rect width="100%" height="100%" fill="#fff"/>']
    for s in layout.shapes:
        x, y, w, h = s["x"], s["y"], s["w"], s["h"]
        cx, cy = x + w / 2, y + h / 2
        if s["kind"] != "node":
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#333"/>')
            if layout.horiz:
                tx = x + HEADER / 2
                out.append(svg_text(tx, cy, [s["name"]], f' transform="rotate(-90 {tx} {cy})"'))
            else:
                out.append(svg_text(cx, y + HEADER / 2, [s["name"]]))
            continue
        n = s["node"]
        t = n["type"]
        if t in EVENT_TYPES:
            sw = 3 if t == "endEvent" else 1
            dash = ' stroke-dasharray="4 2"' if t == "boundaryEvent" and n.get("interrupting") is False else ""
            out.append(f'<circle cx="{cx}" cy="{cy}" r="{w / 2}" fill="#fff" stroke="#333" stroke-width="{sw}"{dash}/>')
            if t in ("intermediateCatchEvent", "intermediateThrowEvent", "boundaryEvent"):
                out.append(f'<circle cx="{cx}" cy="{cy}" r="{w / 2 - 3}" fill="none" stroke="#333"{dash}/>')
            if n.get("event") in EVENT_MARKS:
                out.append(svg_text(cx, cy, [EVENT_MARKS[n["event"]]], ' font-size="16"'))
        elif t in GATEWAY_TYPES:
            out.append(f'<polygon points="{cx},{y} {x + w},{cy} {cx},{y + h} {x},{cy}" fill="#fff" stroke="#333"/>')
            out.append(svg_text(cx, cy, [GATEWAY_MARKS[t]], ' font-size="20"'))
        else:
            sw = 3 if t == "callActivity" else 1
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#fff" stroke="#333" stroke-width="{sw}"/>')
            if t == "userTask":
                out.append(f'<circle cx="{x + 11}" cy="{y + 9}" r="2.5" fill="none" stroke="#333"/>')
                out.append(f'<path d="M{x + 6},{y + 17} a5,5 0 0 1 10,0" fill="none" stroke="#333"/>')
            elif t in TASK_MARKS:
                fw = ' font-weight="bold"' if t == "sendTask" else ""
                out.append(f'<text x="{x + 7}" y="{y + 15}" font-size="12"{fw}>{TASK_MARKS[t]}</text>')
            out.append(svg_text(cx, cy, wrap(s["name"])))
    for e in layout.edges:
        pts = " ".join(f"{x},{y}" for x, y in e["pts"])
        style = ('stroke-dasharray="6 4" marker-end="url(#open)"' if e["kind"] == "msg"
                 else 'marker-end="url(#arrow)"')
        out.append(f'<polyline points="{pts}" fill="none" stroke="#333" {style}/>')
    for item in layout.shapes + layout.edges:
        if "label" in item:
            x, y, w, h = item["label"]
            out.append(svg_text(x + w / 2, y + h / 2, wrap(item["name"], 14), ' font-size="11"'))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description="Sinh sơ đồ BPMN từ spec JSON.")
    ap.add_argument("spec")
    ap.add_argument("out")
    ap.add_argument("--flavor", choices=["omg", "camunda"], default="omg")
    ap.add_argument("--orientation", choices=["horizontal", "vertical"],
                    help="ghi đè trường 'orientation' trong spec")
    ap.add_argument("--format", choices=["bpmn", "drawio", "svg"], default="bpmn")
    ap.add_argument("--no-message-flows", action="store_true")
    args = ap.parse_args()

    with open(args.spec, encoding="utf-8-sig") as f:
        spec = json.load(f)
    try:
        validate(spec)
    except SpecError as err:
        sys.stderr.buffer.write(f"Spec lỗi:\n{err}\n".encode("utf-8"))
        sys.exit(1)
    orientation = args.orientation or spec.get("orientation", "horizontal")
    layout = Layout(spec, orientation, not args.no_message_flows)

    if args.format == "drawio":
        out = to_drawio(layout)
    elif args.format == "svg":
        out = to_svg(layout)
    else:
        out = to_bpmn(spec, layout, args.flavor)

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(out)
    print(f"Wrote {args.out} ({args.format}, {args.flavor}, {orientation})")


if __name__ == "__main__":
    main()
