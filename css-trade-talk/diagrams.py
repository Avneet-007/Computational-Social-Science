"""
Builds the project diagrams from one layout each:
  - .drawio files (open and edit at app.diagrams.net, File > Open)
  - matching .png images for the paper and slides
Usage: python diagrams.py OUT_DIR
"""
import sys
import os
from xml.sax.saxutils import escape

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = sys.argv[1] if len(sys.argv) > 1 else "diagrams"
os.makedirs(OUT, exist_ok=True)

STY = {  # fill, stroke, text
    "words":   ("#dbe8f6", "#2f6fb3", "#13263f"),
    "actions": ("#f8ead4", "#b7791f", "#3d2a0b"),
    "compare": ("#e6e9ee", "#4a5563", "#1f2328"),
    "output":  ("#1f3b57", "#1f3b57", "#ffffff"),
    "band":    ("#f6f7f9", "#9aa3ae", "#3b434d"),
    "group":   ("#ffffff", "#c3cad3", "#3b434d"),
    "rq":      ("#ffffff", "#1f3b57", "#1f3b57"),
}


def drawio(nodes, edges, W, H, name):
    cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
    for nid, (x, y, w, h, text, kind, *opt) in nodes.items():
        f, s, t = STY[kind]
        dashed = "dashed=1;" if kind in ("group",) else ""
        valign = "verticalAlign=top;" if kind == "group" else ""
        bold = "fontStyle=1;" if (opt and opt[0] == "bold") or kind in ("output",) else ""
        style = (f"rounded=1;whiteSpace=wrap;html=1;arcSize=8;fillColor={f};strokeColor={s};"
                 f"fontColor={t};fontSize=12;fontFamily=Helvetica;{dashed}{valign}{bold}")
        val = escape(text).replace("\n", "&lt;br&gt;")
        cells.append(f'<mxCell id="{nid}" value="{val}" style="{style}" vertex="1" parent="1">'
                     f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    for i, (a, b, label, *opt) in enumerate(edges):
        both = opt and opt[0] == "both"
        style = ("edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;strokeColor=#4a5563;strokeWidth=2;"
                 "endArrow=block;endFill=1;fontSize=11;fontColor=#1f3b57;labelBackgroundColor=#ffffff;"
                 + ("startArrow=block;startFill=1;" if both else ""))
        cells.append(f'<mxCell id="e{i}" value="{escape(label)}" style="{style}" edge="1" parent="1" '
                     f'source="{a}" target="{b}"><mxGeometry relative="1" as="geometry"/></mxCell>')
    xml = (f'<mxfile host="app.diagrams.net"><diagram name="{escape(name)}" id="{name}">'
           f'<mxGraphModel dx="{W}" dy="{H}" grid="1" gridSize="10" page="1" pageWidth="{W}" '
           f'pageHeight="{H}" math="0" shadow="0"><root>' + "".join(cells) +
           '</root></mxGraphModel></diagram></mxfile>')
    with open(os.path.join(OUT, name + ".drawio"), "w") as f:
        f.write(xml)


def png(nodes, edges, W, H, name, scale=0.01):
    fig = plt.figure(figsize=(W * scale, H * scale), dpi=220)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
    order = sorted(nodes.items(), key=lambda kv: 0 if kv[1][5] == "group" else 1)
    for nid, (x, y, w, h, text, kind, *opt) in order:
        f, s, t = STY[kind]
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=8",
                                    fc=f, ec=s, lw=1.4, ls="--" if kind == "group" else "-", zorder=1))
        bold = (opt and opt[0] == "bold") or kind == "output"
        if kind == "group":
            ax.text(x + w / 2, y + 12, text, ha="center", va="top", color=t, fontsize=8.2,
                    fontweight="bold", zorder=3)
        else:
            ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color=t, fontsize=7.4,
                    fontweight="bold" if bold else "normal", zorder=3, linespacing=1.35)
    def side(n, other):
        x, y, w, h = nodes[n][:4]; ox, oy, ow, oh = nodes[other][:4]
        cx, cy, ocx, ocy = x + w / 2, y + h / 2, ox + ow / 2, oy + oh / 2
        if ox >= x + w:  return (x + w, cy), "h"
        if ox + ow <= x: return (x, cy), "h"
        if oy >= y + h:  return (cx, y + h), "v"
        return (cx, y), "v"
    for a, b, label, *opt in edges:
        (x1, y1), m = side(a, b); (x2, y2), _ = side(b, a)
        if m == "h" and abs(y1 - y2) > 1:
            xm = (x1 + x2) / 2; pts = [(x1, y1), (xm, y1), (xm, y2), (x2, y2)]
        elif m == "v" and abs(x1 - x2) > 1:
            ym = (y1 + y2) / 2; pts = [(x1, y1), (x1, ym), (x2, ym), (x2, y2)]
        else:
            pts = [(x1, y1), (x2, y2)]
        xs, ys = zip(*pts)
        ax.plot(xs[:-1] + (xs[-1],), ys[:-1] + (ys[-1],), color="#4a5563", lw=1.6, zorder=2,
                solid_capstyle="round")
        ax.annotate("", xy=pts[-1], xytext=pts[-2],
                    arrowprops=dict(arrowstyle="-|>", color="#4a5563", lw=1.6, mutation_scale=11), zorder=2)
        if opt and opt[0] == "both":
            ax.annotate("", xy=pts[0], xytext=pts[1],
                        arrowprops=dict(arrowstyle="-|>", color="#4a5563", lw=1.6, mutation_scale=11), zorder=2)
        if label:
            mx, my = (pts[len(pts) // 2 - 1][0] + pts[len(pts) // 2][0]) / 2, (pts[len(pts) // 2 - 1][1] + pts[len(pts) // 2][1]) / 2
            ax.text(mx, my - 9, label, ha="center", va="bottom", fontsize=7, color="#1f3b57",
                    fontweight="bold", zorder=4,
                    bbox=dict(fc="white", ec="none", pad=1.5))
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=220, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- 1. PIPELINE FLOWCHART
W1, H1 = 1180, 600
n1 = {
    "gA": (10, 10, 690, 150, "WHAT COUNTRIES DO", "group"),
    "gW": (10, 200, 690, 300, "WHAT COUNTRIES SAY", "group"),
    "A1": (25, 50, 200, 95, "Global Trade Alert export\n51,802 measures\n2015 to Oct 2026", "actions"),
    "A2": (255, 50, 200, 95, "Filter: national level,\nsingle country, 16 countries,\nannounced 2015-2025\n29,350 measures", "actions"),
    "A3": (485, 50, 200, 95, "Openness score per country-year\n1 - restrictive / all\n(Red+Amber vs Green)\n176 country-years", "actions"),
    "W1": (25, 290, 200, 95, "UN General Debate Corpus v14\n176 speeches\n(16 countries x 11 years)", "words"),
    "W2": (255, 290, 200, 95, "Keyword sentence extraction\n(trade, tariffs, WTO, ...;\n'arms trade' etc. excluded)\n369 trade sentences", "words"),
    "W3": (485, 240, 200, 95, "Talk volume\ntrade sentences\nper 1,000 words", "words"),
    "W4": (485, 375, 200, 110, "Labeling: AI suggestion,\nauthor review (codebook)\nopen / restrictive / neutral\n+ theme -> stance score", "words"),
    "C":  (740, 190, 190, 150, "Comparison\nSpearman rank correlation\ncountry and country-year\nrank-based z-scores\n+ robustness checks", "compare"),
    "O":  (965, 130, 205, 270, "RQ1  Talk volume vs\nnumber of measures\n\nRQ2  Trade stance vs\nopenness\n\nRQ3  Divergence ranking\nand themes over time", "output"),
    "P":  (10, 525, 1160, 60, "Analysis rules written in a dated protocol and frozen before any comparison (Part A 30 Nov, Part B 5 Dec 2026); later changes logged with reasons", "band"),
}
e1 = [("A1", "A2", ""), ("A2", "A3", ""), ("A3", "C", ""), ("W1", "W2", ""), ("W2", "W3", ""),
      ("W2", "W4", ""), ("W3", "C", ""), ("W4", "C", ""), ("C", "O", "")]
drawio(n1, e1, W1, H1, "fig_pipeline"); png(n1, e1, W1, H1, "fig_pipeline")

# ---------------------------------------------------------------- 2. RESEARCH FRAMEWORK
W2_, H2 = 1000, 560
n2 = {
    "T":  (20, 10, 960, 55, "Theory: states' talk and action can diverge ('organized hypocrisy', Krasner 1999); speeches are cheap signals, measures are costly (Fearon 1997)", "band"),
    "gS": (20, 90, 300, 330, "SAY: UN General Debate speeches", "group"),
    "gD": (680, 90, 300, 330, "DO: Global Trade Alert measures", "group"),
    "S1": (45, 140, 250, 90, "Talk volume\ntrade sentences per 1,000 words", "words"),
    "S2": (45, 300, 250, 100, "Trade stance\n(open - restrictive) / coded sentences\nrange -1 to +1", "words"),
    "D1": (705, 140, 250, 90, "Action volume\nnumber of announced measures", "actions"),
    "D2": (705, 300, 250, 100, "Openness score\nshare of measures that liberalise\nrange 0 to 1", "actions"),
    "R3": (340, 440, 320, 95, "RQ3  Divergence: combines both RQ2 measures\nD = rz(stance) - rz(openness)\nwhich countries talk more openly than they act?\n+ what they talk about (themes over time)", "rq"),
    "K":  (20, 440, 300, 95, "Robustness\nRed-only and border-only openness\nsanctions sentences removed\nflagged years removed, speech level", "band"),
    "Q":  (680, 440, 300, 95, "Data checks\n2020 jump flagged (UK, AUS, KOR, US)\nChina 2025 drop flagged\n2024-25 transcription check", "band"),
}
e2 = [("S1", "D1", "RQ1: does talk volume track action volume?", "both"),
      ("S2", "D2", "RQ2: does trade stance match openness?", "both"),
      ]
drawio(n2, e2, W2_, H2, "fig_framework"); png(n2, e2, W2_, H2, "fig_framework")
print("written to", OUT)
