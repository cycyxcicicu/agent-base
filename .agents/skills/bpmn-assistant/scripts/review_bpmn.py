#!/usr/bin/env python3
"""
review_bpmn.py: kiểm tra một file .bpmn theo chuẩn OMG BPMN 2.0 và sinh trang HTML
để người dùng xem sơ đồ cùng kết quả kiểm tra.

    python review_bpmn.py diagram.bpmn review.html [--xsd THU_MUC | --download-xsd]

Hai lớp kiểm tra:
  1. Cấu trúc XML theo XSD của OMG (cần lxml và bộ XSD).
  2. Một tập luật mô hình hóa của BPMN 2.0 (không cần thư viện ngoài).

(c) 2026 Phúc NT · BA Zone. BA Zone Community License.
"""
import argparse
import hashlib
import io
import json
import os
import sys
import urllib.request
import xml.etree.ElementTree as ET  # nosec B405
import zipfile

M = "{http://www.omg.org/spec/BPMN/20100524/MODEL}"
DI = "{http://www.omg.org/spec/BPMN/20100524/DI}"
DC = "{http://www.omg.org/spec/DD/20100524/DC}"
WP = "{http://www.omg.org/spec/DD/20100524/DI}"
XSD_JAR = ("https://repo1.maven.org/maven2/org/camunda/bpm/model/camunda-bpmn-model/"
           "7.21.0/camunda-bpmn-model-7.21.0.jar")
XSD_SHA256 = "bdfb278ad948b33347779fcdf457da049b1617b65e2abb4ba46548a29cf206c2"
XSD_FILES = ["BPMN20.xsd", "Semantic.xsd", "BPMNDI.xsd", "DI.xsd", "DC.xsd"]

ACTIVITIES = {"task", "userTask", "serviceTask", "sendTask", "receiveTask", "manualTask",
              "businessRuleTask", "scriptTask", "callActivity", "subProcess",
              "transaction", "adHocSubProcess"}
GATEWAYS = {"exclusiveGateway", "parallelGateway", "inclusiveGateway",
            "eventBasedGateway", "complexGateway"}
EVENTS = {"startEvent", "endEvent", "intermediateCatchEvent",
          "intermediateThrowEvent", "boundaryEvent"}
CONTAINERS = {"subProcess", "transaction", "adHocSubProcess"}
ALLOWED = {
    "startEvent": {None, "message", "timer", "conditional", "signal"},
    "endEvent": {None, "message", "error", "escalation", "cancel", "compensate",
                 "signal", "terminate"},
    "intermediateCatchEvent": {"message", "timer", "conditional", "link", "signal"},
    "intermediateThrowEvent": {None, "message", "escalation", "link", "compensate", "signal"},
    "boundaryEvent": {"message", "timer", "error", "escalation", "cancel",
                      "compensate", "conditional", "signal"},
}


def tag(e):
    return e.tag.split("}")[-1]


def definitions_of(e):
    return [tag(c)[:-len("EventDefinition")] for c in e if tag(c).endswith("EventDefinition")]


def check_rules(root):
    findings = []

    def add(level, element, message):
        findings.append({"level": level, "id": element.get("id", ""),
                         "name": element.get("name", ""), "message": message})

    every = {e.get("id"): e for e in root.iter() if e.get("id") and e.tag.startswith(M)}
    process_of = {}

    def walk(container, process):
        nodes = {c.get("id"): c for c in container if tag(c) in ACTIVITIES | GATEWAYS | EVENTS}
        flows = [c for c in container if tag(c) == "sequenceFlow"]
        incoming = {i: [] for i in nodes}
        outgoing = {i: [] for i in nodes}
        for f in flows:
            s, t = f.get("sourceRef"), f.get("targetRef")
            if s not in nodes or t not in nodes:
                add("error", f, "Sequence flow phải nối hai phần tử trong cùng một process.")
                continue
            outgoing[s].append(f)
            incoming[t].append(f)
        kinds = {tag(n) for n in nodes.values()}
        if "startEvent" in kinds and "endEvent" not in kinds:
            add("error", container, "Đã có start event thì phải có end event.")
        if "endEvent" in kinds and "startEvent" not in kinds:
            add("error", container, "Đã có end event thì phải có start event.")
        if nodes and "startEvent" not in kinds:
            add("warning", container, "Nên vẽ rõ start event.")
        strict = "startEvent" in kinds and tag(container) != "adHocSubProcess"
        for i, n in nodes.items():
            process_of[i] = process
            t, defs = tag(n), definitions_of(n)
            free = n.get("isForCompensation") == "true" or n.get("triggeredByEvent") == "true"
            if t == "startEvent" and incoming[i]:
                add("error", n, "Start event không được có luồng đi vào.")
            if t == "endEvent" and outgoing[i]:
                add("error", n, "End event không được có luồng đi ra.")
            if t == "boundaryEvent":
                if incoming[i]:
                    add("error", n, "Boundary event không được có luồng đi vào.")
                host = nodes.get(n.get("attachedToRef"))
                if host is None or tag(host) not in ACTIVITIES:
                    add("error", n, "Boundary event phải gắn vào một activity.")
                if not outgoing[i] and "compensate" not in defs:
                    add("error", n, "Boundary event phải có luồng đi ra.")
                if "error" in defs and n.get("cancelActivity") == "false":
                    add("error", n, "Error boundary event bắt buộc là loại ngắt (interrupting).")
            elif strict and not free:
                is_link = "link" in defs
                if (t != "startEvent" and not incoming[i]
                        and not (is_link and t == "intermediateCatchEvent")):
                    add("error", n, "Phần tử chưa có luồng đi vào.")
                if (t != "endEvent" and not outgoing[i]
                        and not (is_link and t == "intermediateThrowEvent")):
                    add("error", n, "Phần tử chưa có luồng đi ra.")
            if t in EVENTS:
                for d in defs or [None]:
                    if d not in ALLOWED[t]:
                        add("error", n, f"{t} không được dùng loại '{d or 'none'}'.")
                if "cancel" in defs:
                    host = every.get(n.get("attachedToRef")) if t == "boundaryEvent" else container
                    if host is None or tag(host) != "transaction":
                        add("error", n, "Cancel event chỉ dùng với transaction.")
            if t == "eventBasedGateway":
                targets = [nodes[f.get("targetRef")] for f in outgoing[i]]
                if len(targets) < 2:
                    add("error", n, "Event-based gateway cần ít nhất hai nhánh ra.")
                if any(tag(x) not in ("intermediateCatchEvent", "receiveTask") for x in targets):
                    add("error", n, "Sau event-based gateway chỉ được là catch event hoặc receive task.")
            if t == "parallelGateway" and any(
                    f.find(f"{M}conditionExpression") is not None for f in outgoing[i]):
                add("error", n, "Luồng ra từ parallel gateway không được có điều kiện.")
            if t in ("exclusiveGateway", "inclusiveGateway") and len(outgoing[i]) > 1:
                if any(not f.get("name") and f.get("id") != n.get("default") for f in outgoing[i]):
                    add("warning", n, "Nên đặt nhãn cho mọi nhánh ra của gateway.")
            if not n.get("name") and not (t in GATEWAYS and len(outgoing[i]) <= 1):
                add("warning", n, "Phần tử chưa có tên.")
            if t in CONTAINERS:
                walk(n, process)

    for p in root.findall(f"{M}process"):
        walk(p, p.get("id"))

    for flow in root.iter(f"{M}messageFlow"):
        ends = []
        for side, attr in (("nguồn", "sourceRef"), ("đích", "targetRef")):
            e = every.get(flow.get(attr))
            if e is None:
                add("error", flow, f"Message flow thiếu đầu {side}.")
                continue
            t = tag(e)
            ends.append(process_of.get(e.get("id"), e.get("processRef") or e.get("id")))
            bad = {"startEvent", "intermediateCatchEvent", "boundaryEvent"} if side == "nguồn" \
                else {"endEvent", "intermediateThrowEvent"}
            if t in GATEWAYS or t in bad:
                add("error", flow, f"{t} không được làm đầu {side} của message flow.")
            elif t in EVENTS and "message" not in definitions_of(e):
                add("error", flow, f"Event ở đầu {side} của message flow phải là loại message.")
        if len(ends) == 2 and ends[0] == ends[1]:
            add("error", flow, "Message flow phải nối hai pool khác nhau.")
    return findings


def check_layout(root):
    """Đo trên tọa độ DI: nhãn đè ký hiệu/đường nối, đường xuyên ký hiệu, đường chạy đè nhau."""
    by_id = {e.get("id"): e for e in root.iter() if e.get("id")}

    def bounds(e):
        b = e.find(f"{DC}Bounds")
        x, y, w, h = (float(b.get(k)) for k in ("x", "y", "width", "height"))
        return (x, y, x + w, y + h)

    def hit(a, b):
        return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]

    def title(i):
        e = by_id.get(i)
        return (e.get("name") if e is not None else None) or i

    nodes, edges, labels = {}, {}, {}
    for s in root.iter(f"{DI}BPMNShape"):
        i = s.get("bpmnElement")
        if i in by_id and tag(by_id[i]) in ACTIVITIES | GATEWAYS | EVENTS:
            nodes[i] = bounds(s)
    for s in list(root.iter(f"{DI}BPMNShape")) + list(root.iter(f"{DI}BPMNEdge")):
        lab = s.find(f"{DI}BPMNLabel")
        if lab is not None and lab.find(f"{DC}Bounds") is not None:
            labels[s.get("bpmnElement")] = bounds(lab)
    for e in root.iter(f"{DI}BPMNEdge"):
        pts = [(float(p.get("x")), float(p.get("y"))) for p in e.findall(f"{WP}waypoint")]
        edges[e.get("bpmnElement")] = [
            (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))
            for a, b in zip(pts, pts[1:])]
    out = []

    def add(element, message):
        out.append({"level": "warning", "id": element, "name": title(element), "message": message})

    for i, box in labels.items():
        if any(hit(box, n) for n in nodes.values()):
            add(i, "Nhãn đè lên ký hiệu.")
        if any(hit(box, s) for segs in edges.values() for s in segs):
            add(i, "Nhãn đè lên đường nối.")
        if any(j != i and hit(box, o) for j, o in labels.items()):
            add(i, "Nhãn đè lên nhãn khác.")
    ends = {i: {by_id[i].get("sourceRef"), by_id[i].get("targetRef")} for i in edges if i in by_id}
    for i, segs in edges.items():
        for n, b in nodes.items():
            inner = (b[0] + 2, b[1] + 2, b[2] - 2, b[3] - 2)
            boundary = tag(by_id[n]) == "boundaryEvent" or any(
                by_id[x].get("attachedToRef") == n for x in ends.get(i, ()) if x in by_id)
            if n not in ends.get(i, ()) and not boundary and any(hit(s, inner) for s in segs):
                add(i, f"Đường nối đi xuyên qua '{title(n)}'.")
    keys = list(edges)
    for k, i in enumerate(keys):
        for j in keys[k + 1:]:
            if ends.get(i, set()) & ends.get(j, set()):
                continue
            for a in edges[i]:
                for b in edges[j]:
                    flat = a[1] == a[3] and b[1] == b[3] and abs(a[1] - b[1]) < 4
                    tall = a[0] == a[2] and b[0] == b[2] and abs(a[0] - b[0]) < 4
                    if (flat and min(a[2], b[2]) - max(a[0], b[0]) > 10) or (
                            tall and min(a[3], b[3]) - max(a[1], b[1]) > 10):
                        add(i, f"Đường nối chạy đè lên đường '{title(j)}'.")
    return [f for n, f in enumerate(out) if f not in out[:n]]


def fetch_xsd():
    folder = os.path.join(os.path.expanduser("~"), ".cache", "bpmn-assistant", "xsd")
    if not all(os.path.exists(os.path.join(folder, f)) for f in XSD_FILES):
        os.makedirs(folder, exist_ok=True)
        # URL https cố định; nội dung được đối chiếu SHA-256 trước khi dùng
        with urllib.request.urlopen(XSD_JAR, timeout=60) as r:  # nosec B310
            data = r.read()
        if hashlib.sha256(data).hexdigest() != XSD_SHA256:
            raise ValueError("checksum mismatch, XSD package rejected")
        jar = zipfile.ZipFile(io.BytesIO(data))
        for f in XSD_FILES:
            with open(os.path.join(folder, f), "wb") as out:
                out.write(jar.read(f"org/camunda/bpm/model/bpmn/schema/{f}"))
    return folder


def check_xsd(path, folder):
    """Trả về (status, danh sách lỗi); status: valid | invalid | skipped."""
    if not folder:
        return "skipped", ["Chưa chỉ định bộ XSD (--xsd hoặc --download-xsd)."]
    try:
        from lxml import etree
    except ImportError:
        return "skipped", ["Chưa cài thư viện lxml (pip install lxml)."]
    schema = etree.XMLSchema(etree.parse(os.path.join(folder, "BPMN20.xsd")))
    safe = etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False)
    if schema.validate(etree.parse(path, safe)):
        return "valid", []
    return "invalid", [f"Dòng {e.line}: {e.message}" for e in list(schema.error_log)[:20]]


PAGE = """<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kiểm tra BPMN</title>
<link rel="stylesheet" href="https://unpkg.com/bpmn-js@17.11.1/dist/assets/diagram-js.css"
  integrity="sha384-2WPRuHNLlqer/8fKQLOMZSWVINTz4vDTnIB1SXm75ubMI3oBGJyfvuOcPPc0Pfjh" crossorigin="anonymous">
<link rel="stylesheet" href="https://unpkg.com/bpmn-js@17.11.1/dist/assets/bpmn-font/css/bpmn.css"
  integrity="sha384-8tty/x85ufSya/WwOVNWRKW8kN5cRZBN72EY7ldimsrm+XdO5m9J3JGDkzv6YFWN" crossorigin="anonymous">
<style>
*{box-sizing:border-box} body{margin:0;font:14px/1.5 Arial,sans-serif;display:flex;height:100vh;color:#1a1a1a}
#canvas{flex:1;min-width:0;height:100%} aside{width:340px;border-left:1px solid #ddd;padding:16px;overflow:auto}
h1{font-size:16px;margin:0 0 4px;word-break:break-all} h2{font-size:14px;margin:18px 0 6px}
.verdict{padding:10px 12px;border-radius:6px;font-weight:bold;margin-top:10px}
.ok{background:#e3f5e6;color:#17662a}.warn{background:#fff3d6;color:#7a5200}.bad{background:#fde5e5;color:#9b1c1c}
li{margin-bottom:6px;cursor:pointer} ul{padding-left:18px;margin:0}
button{padding:6px 12px;margin:10px 6px 0 0;cursor:pointer} small{color:#666}
.highlight .djs-visual>:first-child{stroke:#d32f2f!important;stroke-width:3px!important}
@media(max-width:800px){body{flex-direction:column}aside{width:100%;height:45vh}}
</style></head><body>
<div id="canvas"></div>
<aside>
<h1 id="file"></h1><div id="verdict" class="verdict"></div>
<button id="fit">Vừa khung</button><button id="download">Tải file .bpmn</button>
<h2>1. Cấu trúc XML (XSD của OMG)</h2><div id="xsd"></div>
<h2>2. Luật mô hình BPMN 2.0</h2><div id="rules"></div>
<h2>3. Trình đọc bpmn.io</h2><div id="import">Đang tải...</div>
<h2>4. Bố cục (không thuộc chuẩn OMG)</h2><div id="layout"></div>
<p><small>Trang này kiểm XSD và một tập luật mô hình thường gặp, không phải chứng nhận đầy đủ của OMG.
Sơ đồ đúng chuẩn vẫn có thể sai nghiệp vụ, nên bạn cần tự rà lại nội dung.</small></p>
</aside>
<script src="https://unpkg.com/bpmn-js@17.11.1/dist/bpmn-navigated-viewer.production.min.js"
  integrity="sha384-izUzsqBpTLenW0ylFgbiLMoW5T0/fTAi+oOM/yuwnzOZAc8OFynG1LHJGsCWEP4G" crossorigin="anonymous"></script>
<script>
const D = /*DATA*/null;
const $ = id => document.getElementById(id);
let viewer, marked;
function list(box, items) {
  box.textContent = "";
  const ul = box.appendChild(document.createElement("ul"));
  for (const it of items) {
    const li = ul.appendChild(document.createElement("li"));
    li.textContent = it.text;
    if (it.id) li.onclick = () => {
      if (!viewer || !viewer.get("elementRegistry").get(it.id)) return;
      const canvas = viewer.get("canvas");
      if (marked) canvas.removeMarker(marked, "highlight");
      canvas.addMarker(marked = it.id, "highlight");
    };
  }
}
const errors = D.findings.filter(f => f.level === "error").length;
const warnings = D.findings.length - errors;
$("file").textContent = D.file;
const v = $("verdict");
if (errors || D.xsd === "invalid") { v.className = "verdict bad"; v.textContent = "CHƯA đúng chuẩn: cần sửa lỗi bên dưới."; }
else if (D.xsd === "skipped") { v.className = "verdict warn"; v.textContent = "Đạt luật mô hình, nhưng CHƯA kiểm XSD."; }
else { v.className = "verdict ok"; v.textContent = "Đạt: đúng XSD và các luật đã kiểm." + (warnings ? " Còn " + warnings + " góp ý." : ""); }
if (D.xsd === "valid") $("xsd").textContent = "Hợp lệ.";
else list($("xsd"), D.xsdErrors.map(t => ({text: t})));
if (!D.findings.length) $("rules").textContent = "Không phát hiện lỗi.";
else list($("rules"), D.findings.map(f => ({id: f.id,
  text: (f.level === "error" ? "Lỗi" : "Góp ý") + " · " + (f.name || f.id) + ": " + f.message})));
if (!D.layout.length) $("layout").textContent = "Không có nhãn hay đường nối bị đè.";
else list($("layout"), D.layout.map(f => ({id: f.id, text: (f.name || f.id) + ": " + f.message})));
$("download").onclick = () => {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([D.xml], {type: "application/xml"}));
  a.download = D.file; a.click(); URL.revokeObjectURL(a.href);
};
if (window.BpmnJS) {
  viewer = new BpmnJS({container: "#canvas"});
  const fit = () => viewer.get("canvas").zoom("fit-viewport", "auto");
  $("fit").onclick = fit;
  viewer.importXML(D.xml).then(({warnings}) => {
    fit();
    if (!warnings.length) $("import").textContent = "Mở được, không có cảnh báo.";
    else list($("import"), warnings.map(w => ({text: w.message})));
  }).catch(e => $("import").textContent = "Không mở được: " + e.message);
} else $("import").textContent = "Không tải được bpmn-js. Cần có mạng để xem sơ đồ.";
</script></body></html>
"""


def main():
    ap = argparse.ArgumentParser(description="Kiểm tra file BPMN và sinh trang xem HTML.")
    ap.add_argument("bpmn")
    ap.add_argument("out")
    src = ap.add_mutually_exclusive_group()
    src.add_argument("--xsd", help="thư mục chứa BPMN20.xsd và các file đi kèm")
    src.add_argument("--download-xsd", action="store_true",
                     help="tải bộ XSD từ Maven Central rồi lưu vào ~/.cache")
    args = ap.parse_args()

    with open(args.bpmn, encoding="utf-8-sig") as f:
        xml = f.read()
    # BPMN không cần DTD; từ chối để tránh tấn công XXE / entity expansion
    if "<!DOCTYPE" in xml or "<!ENTITY" in xml:
        sys.exit("Rejected: DOCTYPE/ENTITY declarations are not allowed in BPMN files.")
    root = ET.fromstring(xml.encode("utf-8"))  # nosec B314
    if root.tag != f"{M}definitions":
        sys.exit("File is not BPMN 2.0 (root element is not OMG <definitions>).")
    folder = args.xsd
    if args.download_xsd:
        try:
            folder = fetch_xsd()
        except Exception as err:  # mất mạng thì vẫn sinh trang, chỉ bỏ qua XSD
            print(f"Cannot download XSD: {err}", file=sys.stderr)
    status, xsd_errors = check_xsd(args.bpmn, folder)
    findings = check_rules(root)
    layout = check_layout(root)
    data = {"layout": layout, "file": os.path.basename(args.bpmn), "xml": xml, "findings": findings,
            "xsd": status, "xsdErrors": xsd_errors}
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(PAGE.replace("/*DATA*/null", payload))
    errors = sum(x["level"] == "error" for x in findings)
    print(f"Wrote {args.out} | xsd={status} errors={errors} warnings={len(findings) - errors} layout={len(layout)}")


if __name__ == "__main__":
    main()
