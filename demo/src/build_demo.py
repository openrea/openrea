#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Assemble the openREA demo page: embed the bundled documents into src/app.html.

Writes demo/openrea-demo.html (standalone page). Reads the repository checkout this
script lives in: examples/, tests/conformance/, and demo/harborlight-august-2026.openrea.json.

Usage:
  python3 demo/src/build_demo.py                  # -> demo/openrea-demo.html
  python3 demo/src/build_demo.py --fragment PATH  # also write the body-only fragment (no html/head/body),
                                                  # for hosts that wrap content in their own skeleton
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent          # demo/src
DEMO = HERE.parent                              # demo/
REPO = DEMO.parent                              # repository root

DOCS = [
    ("scenario", "Harborlight Advisory — August 2026 (demo scenario)",
     "extends the canonical stablecoin example into a month of activity: reciprocal commitments, partial receipts across a "
     "period end, opening positions from a bank statement and a wallet snapshot, an agent mis-read corrected by supersession, "
     "all three assertion kinds, a system agent, seven policies in two frameworks (56 records).",
     "tests/conformance/validate.py", DEMO / "harborlight-august-2026.openrea.json"),
    ("canonical", "Canonical example — stablecoin settlement (repository)",
     "examples/stablecoin-settlement.openrea.json, verbatim.", "repository suite (expect-valid)",
     REPO / "examples" / "stablecoin-settlement.openrea.json"),
    ("minimal", "Fixture — minimal (repository)",
     "tests/conformance/valid/minimal.json: one observed cash receipt with evidence. No policies, so no books.",
     "repository suite (expect-valid)", REPO / "tests" / "conformance" / "valid" / "minimal.json"),
    ("duality", "Fixture — duality exchange, McCarthy 1982 Fig. 6 (repository)",
     "tests/conformance/valid/duality-exchange.json: two event legs of one exchange paired by a duality relationship.",
     "repository suite (expect-valid)", REPO / "tests" / "conformance" / "valid" / "duality-exchange.json"),
    ("reciprocal", "Fixture — reciprocal commitments, Geerts & McCarthy 2002 (repository)",
     "tests/conformance/valid/reciprocal-commitments.json: a purchase order's delivery and payment obligations paired by a "
     "reciprocal relationship. No assertions, so everything stays proposed.",
     "repository suite (expect-valid)", REPO / "tests" / "conformance" / "valid" / "reciprocal-commitments.json"),
    ("dangling", "Fixture — dangling reference, must fail (repository)",
     "tests/conformance/invalid/dangling-ref.json: an event settles a commitment that does not exist. Shows the checks failing.",
     "", REPO / "tests" / "conformance" / "invalid" / "dangling-ref.json"),
]


def main(argv):
    fragment_path = None
    if "--fragment" in argv:
        fragment_path = Path(argv[argv.index("--fragment") + 1])
    payload = {}
    for key, label, about, validated, path in DOCS:
        payload[key] = {"label": label, "about": about, "validated": validated,
                        "doc": json.loads(path.read_text(encoding="utf-8"))}
    blob = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    app = (HERE / "app.html").read_text(encoding="utf-8")
    assert "<!--DOCS-->" in app, "app.html must contain the <!--DOCS--> marker"
    fragment = app.replace("<!--DOCS-->", '<script id="openrea-docs" type="application/json">' + blob + "</script>")
    m = re.search(r"<title>(.*?)</title>\s*", fragment)
    title, body = m.group(1), fragment.replace(m.group(0), "", 1)
    standalone = ("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
                  "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
                  f"<title>{title}</title>\n</head>\n<body>\n{body}\n</body>\n</html>\n")
    out = DEMO / "openrea-demo.html"
    out.write_text(standalone, encoding="utf-8")
    print("wrote", out.relative_to(REPO), len(standalone), "bytes")
    if fragment_path:
        fragment_path.write_text(fragment, encoding="utf-8")
        print("wrote", fragment_path, len(fragment), "bytes")


if __name__ == "__main__":
    main(sys.argv[1:])
