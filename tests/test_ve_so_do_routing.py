"""Test nâng cấp định tuyến sơ đồ trong scripts/ve-so-do.py: Port Allocation & Channel Spacing."""
import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("ve_so_do", ROOT / "scripts" / "ve-so-do.py")
ve_so_do = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ve_so_do)


class TestVeSoDoRouting(unittest.TestCase):
    def test_port_allocation_spreads_multiple_edges_from_same_side(self):
        doc = ve_so_do.Doc({"title": "Test Routing"}, 1000, 800)
        ra = (100, 100, 260, 180)
        rb1 = (50, 300, 210, 380)
        rb2 = (180, 300, 340, 380)
        rb3 = (310, 300, 470, 380)
        src = doc.vertex(100, 100, 160, 80, "Hub", "rounded=1;", vid="n1")
        d1 = doc.vertex(50, 300, 160, 80, "D1", "rounded=1;", vid="d1")
        d2 = doc.vertex(180, 300, 160, 80, "D2", "rounded=1;", vid="d2")
        d3 = doc.vertex(310, 300, 160, 80, "D3", "rounded=1;", vid="d3")

        doc.edge([(180, 180), (180, 240), (130, 240), (130, 300)], src=src, dst=d1, ra=ra, rb=rb1)
        doc.edge([(180, 180), (180, 240), (260, 240), (260, 300)], src=src, dst=d2, ra=ra, rb=rb2)
        doc.edge([(180, 180), (180, 240), (390, 240), (390, 300)], src=src, dst=d3, ra=ra, rb=rb3)

        edges = [c for c in doc.root.findall("mxCell") if c.get("edge") == "1"]
        self.assertEqual(len(edges), 3)
        exit_xs = [re.search(r"exitX=([0-9.]+)", e.get("style", "")).group(1) for e in edges]
        self.assertEqual(len(set(exit_xs)), 3, f"exitX phải được rải đều không trùng: {exit_xs}")

        mid_ys = []
        for e in edges:
            pts = e.findall(".//mxPoint")
            mid_ys.append(tuple(p.get("y") for p in pts))
        self.assertEqual(len(set(mid_ys)), 3, f"Kênh hành lang ngang phải tách 14px giữa các dây: {mid_ys}")


if __name__ == "__main__":
    unittest.main()
