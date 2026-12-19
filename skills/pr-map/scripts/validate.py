#!/usr/bin/env python3
"""Zero-dependency structural, SVG geometry, and anti-bloat validator for pr-map HTML files."""
from html.parser import HTMLParser
import json
import re
import sys
from pathlib import Path


class _TextCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

    def text(self):
        return " ".join("".join(self.parts).split())


def strip_tags(fragment: str) -> str:
    p = _TextCollector()
    p.feed(fragment)
    return p.text()


class _PrMapParser(HTMLParser):
    """Lightweight HTML/SVG structure extractor for pr-map validation."""

    def __init__(self):
        super().__init__()
        self.stack = []
        self.views = []
        self._cur_view = None
        self._cur_svg = None
        self._cur_node = None
        self._cur_article = None
        self._cur_section_kind = None
        self._in_code_block = False
        self._code_lines = 0
        self._in_text_cls = None
        self._text_buf = []
        self.sections = {}  # data-section -> counts

    def _attr(self, attrs, key, default=None):
        for k, v in attrs:
            if k == key:
                return v
        return default

    def _classes(self, attrs):
        c = self._attr(attrs, "class", "") or ""
        return set(c.split())

    def handle_starttag(self, tag, attrs):
        self.stack.append(tag)
        cls = self._classes(attrs)

        if tag == "section" and "view" in cls:
            v_idx = self._attr(attrs, "data-view")
            self._cur_view = {
                "view": int(v_idx) if v_idx and v_idx.isdigit() else v_idx,
                "svgs": [],
                "details": [],
                "invariants": 0,
            }
            self.views.append(self._cur_view)
            return

        data_sec = self._attr(attrs, "data-section")
        if data_sec:
            self._cur_section_kind = data_sec
            self.sections.setdefault(data_sec, {"cards": 0, "rows": 0, "items": 0})

        if self._cur_section_kind:
            if "dec-card" in cls:
                self.sections[self._cur_section_kind]["cards"] += 1
            elif tag == "tr" and "tbody" in self.stack:
                self.sections[self._cur_section_kind]["rows"] += 1
            elif tag == "li":
                self.sections[self._cur_section_kind]["items"] += 1

        if self._cur_view is not None and tag == "li" and "slice-invariants" in " ".join(
            self._cur_view.get("_open_cls", [])
        ):
            self._cur_view["invariants"] += 1

        if self._cur_view is not None and "slice-invariants" in cls:
            self._cur_view.setdefault("_open_cls", []).append("slice-invariants")

        if tag == "article" and "node-detail" in cls and self._cur_view is not None:
            self._cur_article = {
                "for": self._attr(attrs, "data-for"),
                "snippets": [],
            }
            self._cur_view["details"].append(self._cur_article)
            return

        if self._cur_article is not None:
            if "code-block" in cls:
                self._in_code_block = True
                self._code_lines = 0
            elif self._in_code_block and tag == "span" and "cl" in cls:
                self._code_lines += 1

        if tag == "svg" and "diagram" in cls and self._cur_view is not None:
            vb_str = self._attr(attrs, "viewbox", "") or self._attr(attrs, "viewBox", "")
            vb = None
            if vb_str:
                try:
                    vb = [float(x) for x in vb_str.split()]
                except ValueError:
                    vb = None
            self._cur_svg = {
                "viewBox": vb,
                "markers": [],
                "nodes": [],
                "edges": [],
                "labels": [],
                "ors": [],
                "starts": 0,
            }
            self._cur_view["svgs"].append(self._cur_svg)
            return

        if self._cur_svg is not None:
            if tag == "marker":
                mid = self._attr(attrs, "id")
                if mid:
                    self._cur_svg["markers"].append(mid)
            elif tag == "g" and "node" in cls:
                self._cur_node = {
                    "id": self._attr(attrs, "data-id"),
                    "classes": cls,
                    "step": self._attr(attrs, "data-step"),
                    "kind": self._attr(attrs, "data-kind"),
                    "cond": self._attr(attrs, "data-cond"),
                    "role": self._attr(attrs, "data-role"),
                    "goto": self._attr(attrs, "data-goto"),
                    "rect": None,
                    "has_badge": False,
                    "title": "",
                    "sub": "",
                    "_depth": len(self.stack),
                }
                self._cur_svg["nodes"].append(self._cur_node)
            elif tag == "g" and "badge" in cls and self._cur_node is not None:
                self._cur_node["has_badge"] = True
            elif tag == "g" and "or" in cls:
                self._cur_svg["ors"].append(self._attr(attrs, "data-step"))
            elif tag == "g" and "start" in cls:
                self._cur_svg["starts"] += 1
            elif tag == "rect" and self._cur_node is not None and self._cur_node["rect"] is None:
                try:
                    self._cur_node["rect"] = (
                        float(self._attr(attrs, "x", "0")),
                        float(self._attr(attrs, "y", "0")),
                        float(self._attr(attrs, "width", "0")),
                        float(self._attr(attrs, "height", "0")),
                    )
                except ValueError:
                    pass
            elif tag == "text" and self._cur_node is not None:
                if "n-title" in cls:
                    self._in_text_cls = "title"
                    self._text_buf = []
                elif "n-sub" in cls:
                    self._in_text_cls = "sub"
                    self._text_buf = []
            elif tag in ("path", "line") and "e" in cls:
                self._cur_svg["edges"].append(
                    (self._attr(attrs, "data-from"), self._attr(attrs, "data-to"))
                )
            elif tag == "text" and "lbl" in cls:
                self._cur_svg["labels"].append(
                    (self._attr(attrs, "data-from"), self._attr(attrs, "data-to"))
                )

    def handle_data(self, data):
        if self._in_text_cls:
            self._text_buf.append(data)

    def handle_endtag(self, tag):
        if self._in_text_cls and tag == "text" and self._cur_node is not None:
            self._cur_node[self._in_text_cls] = " ".join("".join(self._text_buf).split())
            self._in_text_cls = None
            self._text_buf = []

        if self._cur_node is not None and tag == "g" and len(self.stack) == self._cur_node["_depth"]:
            self._cur_node = None

        if tag == "svg" and self._cur_svg is not None:
            self._cur_svg = None

        if tag == "div" and self._in_code_block and self._cur_article is not None:
            # Close code-block when its outer div ends (only if we saw lines or pre)
            if self._code_lines > 0:
                self._cur_article["snippets"].append(self._code_lines)
                self._in_code_block = False
                self._code_lines = 0

        if tag == "article" and self._cur_article is not None:
            if self._in_code_block:
                if self._code_lines > 0:
                    self._cur_article["snippets"].append(self._code_lines)
                self._in_code_block = False
                self._code_lines = 0
            self._cur_article = None

        if tag == "section":
            if self._cur_section_kind is not None:
                self._cur_section_kind = None
            elif self._cur_view is not None and self.stack.count("section") == 1:
                self._cur_view = None

        if tag == "div" and self._cur_view is not None and self._cur_view.get("_open_cls"):
            # Best-effort pop when slice-invariants div closes
            pass

        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        elif tag in self.stack:
            while self.stack and self.stack[-1] != tag:
                self.stack.pop()
            if self.stack:
                self.stack.pop()


def validate(html_path: str) -> dict:
    raw = Path(html_path).read_text(encoding="utf-8")
    parser = _PrMapParser()
    parser.feed(raw)

    errors = []
    warnings = []

    if len(parser.views) < 2:
        errors.append(f"Expected >= 2 views, found {len(parser.views)}")

    all_node_ids = set()
    all_marker_ids = set()
    all_detail_ids = set()
    total_snippets = 0
    view_stats = []

    for v in parser.views:
        v_idx = v["view"]
        v_detail_ids = set()
        for d in v["details"]:
            fid = d["for"]
            if not fid:
                errors.append(f"View {v_idx}: <article class='node-detail'> missing data-for")
                continue
            if fid in all_detail_ids:
                errors.append(f"Duplicate node-detail data-for='{fid}'")
            all_detail_ids.add(fid)
            v_detail_ids.add(fid)
            for line_cnt in d["snippets"]:
                total_snippets += 1
                if line_cnt > 18:
                    errors.append(f"View {v_idx} node '{fid}': code snippet has {line_cnt} lines (max 18)")
                elif line_cnt > 15:
                    warnings.append(f"View {v_idx} node '{fid}': code snippet has {line_cnt} lines (target <= 15)")

        for svg in v["svgs"]:
            vb = svg["viewBox"]
            if not vb or len(vb) != 4:
                errors.append(f"View {v_idx}: SVG missing valid viewBox")
                vb = [0, 0, 100000, 100000]

            if svg["starts"] != 1:
                warnings.append(f"View {v_idx}: expected 1 START pill, found {svg['starts']}")

            for mid in svg["markers"]:
                if mid in all_marker_ids:
                    errors.append(f"Duplicate SVG marker id='{mid}' across views")
                all_marker_ids.add(mid)

            v_node_ids = set()
            rects = []
            steps = {}

            for n in svg["nodes"]:
                nid = n["id"]
                if not nid:
                    errors.append(f"View {v_idx}: .node missing data-id")
                    continue
                if nid in all_node_ids:
                    errors.append(f"Duplicate node data-id='{nid}'")
                all_node_ids.add(nid)
                v_node_ids.add(nid)

                is_cont = "n-cont" in n["classes"]
                if not is_cont and nid not in v_detail_ids:
                    errors.append(f"View {v_idx}: node '{nid}' has no matching <article class='node-detail' data-for='{nid}'>")

                if n["step"] is not None:
                    if not n["step"].isdigit():
                        errors.append(f"View {v_idx} node '{nid}': non-numeric data-step='{n['step']}'")
                    else:
                        s = int(n["step"])
                        steps.setdefault(s, []).append(n)
                        if not n["has_badge"]:
                            warnings.append(f"View {v_idx} node '{nid}': numbered step missing nested <g class='badge'>")

                if n["rect"] is None:
                    errors.append(f"View {v_idx} node '{nid}': missing <rect> geometry")
                else:
                    x, y, w, h = n["rect"]
                    rects.append((nid, x, y, w, h))
                    if x < vb[0] - 1 or y < vb[1] - 1 or x + w > vb[0] + vb[2] + 1 or y + h > vb[1] + vb[3] + 1:
                        errors.append(f"View {v_idx} node '{nid}': rect ({x},{y},{w},{h}) overflows viewBox {vb}")

                if len(n["title"]) > 26:
                    warnings.append(f"View {v_idx} node '{nid}': title '{n['title']}' is {len(n['title'])} chars (target <= 22)")
                if len(n["sub"]) > 30:
                    warnings.append(f"View {v_idx} node '{nid}': subtitle '{n['sub']}' is {len(n['sub'])} chars (target <= 26)")

            # Check overlapping rects
            for i in range(len(rects)):
                n1, x1, y1, w1, h1 = rects[i]
                for j in range(i + 1, len(rects)):
                    n2, x2, y2, w2, h2 = rects[j]
                    if x1 < x2 + w2 and x1 + w1 > x2 and y1 < y2 + h2 and y1 + h1 > y2:
                        errors.append(f"View {v_idx}: overlapping nodes '{n1}' and '{n2}'")

            # Check step numbering & kinds
            if steps:
                sorted_steps = sorted(steps.keys())
                if sorted_steps != list(range(1, len(sorted_steps) + 1)):
                    errors.append(f"View {v_idx}: step numbering gaps: {sorted_steps}")
                for s, items in steps.items():
                    kinds = {it["kind"] or "single" for it in items}
                    if len(kinds) > 1:
                        errors.append(f"View {v_idx} step {s}: mixed data-kind {sorted(kinds)}")
                    if len(items) > 1 and "single" in kinds:
                        errors.append(f"View {v_idx} step {s}: multiple nodes marked single")
                    if "one-of" in kinds:
                        conds = {it["cond"] or "" for it in items}
                        if len(conds) > 1 or "" in conds:
                            errors.append(f"View {v_idx} step {s}: one-of needs matching non-empty data-cond")
                        if str(s) not in svg["ors"]:
                            errors.append(f"View {v_idx} step {s}: one-of missing <g class='or' data-step='{s}'>")

            # Check edges & labels reference valid nodes
            for kind_name, pairs in (("edge", svg["edges"]), ("label", svg["labels"])):
                for frm, to in pairs:
                    if not frm or not to:
                        warnings.append(f"View {v_idx}: {kind_name} missing data-from/data-to")
                    else:
                        if frm not in v_node_ids:
                            errors.append(f"View {v_idx}: {kind_name} data-from='{frm}' not in SVG nodes")
                        if to not in v_node_ids:
                            errors.append(f"View {v_idx}: {kind_name} data-to='{to}' not in SVG nodes")

            # Check orphan detail articles in this view
            for fid in v_detail_ids:
                if fid not in v_node_ids:
                    errors.append(f"View {v_idx}: orphan node-detail data-for='{fid}' with no matching SVG node")

            view_stats.append({"view": v_idx, "nodes": len(v_node_ids), "steps": len(steps)})

    # Anti-bloat budget checks
    dec = parser.sections.get("decisions", {}).get("cards", 0)
    if dec > 4:
        errors.append(f"Decisions section has {dec} cards (max 4)")
    contracts = parser.sections.get("contracts", {}).get("rows", 0)
    if contracts > 8:
        errors.append(f"Contract delta table has {contracts} rows (max 8)")
    blast = parser.sections.get("blast-radius", {}).get("rows", 0)
    if blast > 8:
        errors.append(f"Blast radius table has {blast} rows (max 8)")
    gaps = parser.sections.get("gaps", {}).get("items", 0)
    if gaps > 6:
        errors.append(f"Verification gaps list has {gaps} items (max 6)")

    # Check slice-invariants bullet count via regex per view (exact, unaffected by nesting)
    for idx, m in enumerate(re.finditer(r'<div[^>]*class="[^"]*\bslice-invariants\b[^"]*"[^>]*>(.*?)</div>', raw, re.DOTALL)):
        li_cnt = len(re.findall(r"<li\b", m.group(1)))
        if li_cnt > 5:
            errors.append(f"Slice invariants strip #{idx + 1} has {li_cnt} bullets (max 5; target <= 4)")

    return {
        "ok": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "stats": {
            "views": len(parser.views),
            "total_nodes": len(all_node_ids),
            "detail_articles": len(all_detail_ids),
            "code_snippets": total_snippets,
            "decisions": dec,
            "contract_rows": contracts,
            "blast_radius_rows": blast,
            "verification_gaps": gaps,
            "file_bytes": len(raw.encode("utf-8")),
            "diagrams": view_stats,
        },
    }


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 validate.py <path/to/pr-map.html>", file=sys.stderr)
        sys.exit(2)
    result = validate(sys.argv[1])
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["ok"] else 1)
