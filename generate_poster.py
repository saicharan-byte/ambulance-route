"""
Generate a professional academic poster as a high-resolution PNG image.
Uses Pillow to draw all sections, text, diagrams, and visual elements.
Output: poster_output.png (A1-ish landscape, 300 DPI quality)
"""
from PIL import Image, ImageDraw, ImageFont
import os, sys

# --- Canvas Setup (A1 landscape approx at 150 DPI) ---
W, H = 3508, 2480
img = Image.new("RGB", (W, H), "#FFFFFF")
draw = ImageDraw.Draw(img)

# --- Fonts ---
def get_font(size, bold=False):
    names = ["arialbd.ttf","arial.ttf","calibrib.ttf","calibri.ttf","segoeui.ttf"] if bold else ["arial.ttf","calibri.ttf","segoeui.ttf"]
    for n in names:
        for d in ["C:/Windows/Fonts/", ""]:
            try: return ImageFont.truetype(d+n, size)
            except: pass
    return ImageFont.load_default()

F_TITLE = get_font(72, True)
F_SUB = get_font(32, False)
F_SEC = get_font(30, True)
F_BODY = get_font(22, False)
F_BODY_B = get_font(22, True)
F_SMALL = get_font(19, False)
F_SMALL_B = get_font(19, True)
F_TINY = get_font(16, False)
F_ICON = get_font(40, True)
F_NUM = get_font(24, True)

# --- Colors ---
NAVY = "#0f3460"; DARK = "#16213e"; RED = "#e94560"; WHITE = "#ffffff"
BLUE = "#2563eb"; PURPLE = "#7c3aed"; GREEN = "#059669"; CYAN = "#0891b2"
LGRAY = "#f1f5f9"; GRAY = "#64748b"; BORDER = "#cbd5e1"
GOLD = "#f59e0b"; ORANGE = "#f97316"; TEAL = "#14b8a6"

# --- Helpers ---
def rect(x, y, w, h, fill=None, outline=None, width=1):
    draw.rectangle([x, y, x+w, y+h], fill=fill, outline=outline, width=width)

def rrect(x, y, w, h, r, fill=None, outline=None, width=1):
    draw.rounded_rectangle([x, y, x+w, y+h], r, fill=fill, outline=outline, width=width)

def text(x, y, t, font=F_BODY, fill="#1e293b", anchor="lt"):
    draw.text((x, y), t, font=font, fill=fill, anchor=anchor)

def wrap_text(t, font, max_w):
    words = t.split(); lines = []; line = ""
    for w in words:
        test = f"{line} {w}".strip()
        if draw.textlength(test, font) <= max_w: line = test
        else:
            if line: lines.append(line)
            line = w
    if line: lines.append(line)
    return lines

def draw_wrapped(x, y, t, font, fill, max_w, spacing=4):
    for line in wrap_text(t, font, max_w):
        draw.text((x, y), line, font=font, fill=fill)
        y += font.size + spacing
    return y

def section_header(x, y, w, num, title):
    rrect(x, y, w, 42, 6, fill=NAVY)
    draw.ellipse([x+8, y+6, x+38, y+36], fill=RED)
    text(x+23, y+21, str(num), F_NUM, WHITE, "mm")
    text(x+48, y+8, title, F_SEC, WHITE)
    return y + 46

def draw_box(x, y, w, h, color, title, body_lines):
    rrect(x, y, w, h, 5, outline=color, width=2)
    rrect(x, y, w, 34, 5, fill=color)
    rect(x+1, y+20, w-2, 15, fill=color)
    text(x+10, y+5, title, F_SMALL_B, WHITE)
    cy = y + 40
    for line in body_lines:
        if line.startswith("**"):
            parts = line[2:].split("**", 1)
            text(x+10, cy, parts[0], F_SMALL_B, "#1e293b")
            if len(parts) > 1:
                bw = draw.textlength(parts[0], F_SMALL_B)
                text(x+10+bw, cy, parts[1], F_SMALL, GRAY)
        else:
            text(x+10, cy, line, F_SMALL, "#334155")
        cy += 24
    return cy

# ========== HEADER ==========
rect(0, 0, W, 130, fill=NAVY)
rect(0, 130, W, 6, fill=RED)
text(W//2, 25, "INTELLIGENT AMBULANCE ROUTING SYSTEM", F_TITLE, WHITE, "mt")
text(W//2, 95, "AI-based Emergency Route Optimization using Search, CSP, Adversarial Search & Probabilistic Reasoning", F_SUB, "#53c0f0", "mt")

# ========== STUDENT / GUIDE INFO BAR ==========
rect(0, 136, W, 100, fill=LGRAY)
rect(0, 236, W, 2, fill=BORDER)
# Student box
rrect(30, 146, W//2-50, 80, 6, fill=WHITE, outline=BORDER)
text(45, 152, "STUDENT DETAILS", F_SMALL_B, NAVY)
for i, n in enumerate(["1","2","3"]):
    text(45, 174+i*20, f"{n}. Name: ________________    ID: ____________", F_TINY, GRAY)
# Guide box
rrect(W//2+10, 146, W//2-50, 80, 6, fill=WHITE, outline=BORDER)
text(W//2+25, 152, "UNDER THE SUPERVISION OF", F_SMALL_B, NAVY)
for i, l in enumerate(["Guide Name: ____________________________", "Department: ____________________________", "Institution:  ____________________________"]):
    text(W//2+25, 174+i*20, l, F_TINY, GRAY)

# ========== MAIN CONTENT ==========
TOP = 248
COL1_X, COL1_W = 20, 860
COL2_X, COL2_W = 900, 1220
COL3_X, COL3_W = 2140, W-2160

# ===== LEFT COLUMN =====
# 1. INTRODUCTION
y = section_header(COL1_X, TOP, COL1_W, 1, "INTRODUCTION")
rrect(COL1_X, y, COL1_W, 190, 5, fill=WHITE, outline=BORDER)
intro = "The Intelligent Ambulance Routing System is an AI-powered application that finds the optimal route for ambulances in emergency situations. It models a city as a weighted graph with 20+ intersections, 4 hospitals, and dynamic traffic. It applies multiple AI techniques — search algorithms (BFS, DFS, UCS, A*), constraint satisfaction (MRV + Backtracking), adversarial reasoning (Minimax, Alpha-Beta), and probabilistic inference (HMM, Bayesian Networks) — to minimize response time and select the best hospital."
draw_wrapped(COL1_X+10, y+8, intro, F_SMALL, "#334155", COL1_W-20)
y += 195

# 2. SYSTEM ARCHITECTURE
y = section_header(COL1_X, y+6, COL1_W, 2, "SYSTEM ARCHITECTURE")
rrect(COL1_X, y, COL1_W, 160, 5, fill="#f0f9ff", outline=BORDER)
boxes = ["PEAS &\nData Struct", "City Graph\n& Map", "Search\nAlgorithms", "CSP\nDispatch"]
bw, bh = 150, 50
bx_start = COL1_X + 30
by = y + 15
for i, label in enumerate(boxes):
    bx = bx_start + i * 200
    rrect(bx, by, bw, bh, 5, fill=NAVY)
    for j, ln in enumerate(label.split("\n")):
        text(bx+bw//2, by+10+j*20, ln, F_TINY, WHITE, "mt")
    if i < len(boxes)-1:
        draw.polygon([(bx+bw+10, by+bh//2-6), (bx+bw+10, by+bh//2+6), (bx+bw+25, by+bh//2)], fill=RED)

boxes2 = ["Adversarial\nSearch", "HMM &\nBayesian", "GUI &\nSimulation", "Decision\nOutput"]
by2 = by + 70
for i, label in enumerate(boxes2):
    bx = bx_start + i * 200
    col = RED if i == 3 else NAVY
    rrect(bx, by2, bw, bh, 5, fill=col)
    for j, ln in enumerate(label.split("\n")):
        text(bx+bw//2, by2+10+j*20, ln, F_TINY, WHITE, "mt")
    if i < len(boxes2)-1:
        draw.polygon([(bx+bw+10, by2+bh//2-6), (bx+bw+10, by2+bh//2+6), (bx+bw+25, by2+bh//2)], fill=RED)
y += 165

# 3. SOFTWARE DETAILS
y = section_header(COL1_X, y+6, COL1_W, 3, "SOFTWARE DETAILS")
rrect(COL1_X, y, COL1_W, 260, 5, fill=WHITE, outline=BORDER)
# Table
headers = [("Component", 320), ("Technology / Tools", 520)]
tx = COL1_X + 10; ty = y + 8
rect(tx, ty, 840, 28, fill=NAVY)
text(tx+10, ty+4, "Component", F_SMALL_B, WHITE)
text(tx+330, ty+4, "Technology / Tools", F_SMALL_B, WHITE)
rows = [
    ("Programming Language", "Python 3.x"),
    ("Graph & Data Structures", "Custom Classes (CityGraph, Node, Edge)"),
    ("Search Algorithms", "BFS, DFS, UCS, Greedy BFS, A* Search"),
    ("CSP Solver", "MRV + Backtracking + LCV + SAT"),
    ("Adversarial Search", "Minimax, Alpha-Beta Pruning, Expectimax"),
    ("Probabilistic Models", "HMM (Viterbi, Forward), Bayesian Network"),
    ("GUI / Front End", "Tkinter (Canvas, ScrolledText)"),
    ("Heuristic Functions", "Euclidean, Manhattan, Traffic, Combined"),
    ("Dev Environment", "VS Code / PyCharm"),
]
for i, (comp, tech) in enumerate(rows):
    ry = ty + 30 + i * 24
    bg = LGRAY if i % 2 == 0 else WHITE
    rect(tx, ry, 840, 24, fill=bg)
    text(tx+10, ry+2, comp, F_SMALL, "#1e293b")
    text(tx+330, ry+2, tech, F_SMALL, "#334155")
y += 265

# 7. CONCLUSION
y = section_header(COL1_X, y+6, COL1_W, 7, "CONCLUSION")
rrect(COL1_X, y, COL1_W, 145, 5, fill=WHITE, outline=BORDER)
conclusion = "The Intelligent Ambulance Routing System integrates search techniques (BFS, DFS, UCS, A*), constraint satisfaction (MRV + Backtracking), adversarial reasoning (Minimax, Alpha-Beta Pruning), and probabilistic models (HMM, Bayesian Networks) to build a robust decision support system. It provides accurate, efficient, and ethical solutions to complex real-world emergency routing problems."
draw_wrapped(COL1_X+10, y+8, conclusion, F_SMALL, "#334155", COL1_W-20)

# ===== CENTER COLUMN =====
# 4. ALGORITHMS & MODULES
y = section_header(COL2_X, TOP, COL2_W, 4, "ALGORITHMS & THEIR USES (ALL MODULES)")
panel_y = y

# Module 1: PEAS
cy = draw_box(COL2_X+5, y+4, COL2_W-10, 130, CYAN,
    "MODULE 1: PEAS & DATA STRUCTURES", [
    "**Framework:** Performance, Environment, Actuators, Sensors",
    "**Agent Type:** Utility-Based Agent (maximizes route utility)",
    "**Environment:** Partially Observable, Stochastic, Dynamic",
    "**Data Structures:** Graphs, Trees, Priority Queues, Sets, Dicts",
])

# Module 2: Search
cy = draw_box(COL2_X+5, cy+10, COL2_W-10, 155, BLUE,
    "MODULE 2: UNINFORMED & INFORMED SEARCH", [
    "**Algorithms:** BFS, DFS, UCS, Greedy BFS, A* Search",
    "**Heuristics:** Euclidean, Manhattan, Traffic-Based, Combined",
    "**Uses:** Path finding, Route optimization, Hospital selection",
    "**Features:** Dynamic traffic (7 scenarios), Obstacle rerouting",
    "**Performance:** Algorithm comparison & complexity analysis",
])

# Module 3: CSP
cy = draw_box(COL2_X+5, cy+10, COL2_W-10, 155, PURPLE,
    "MODULE 3: CONSTRAINT SATISFACTION PROBLEMS (CSP)", [
    "**Algorithms:** MRV, Backtracking, Forward Check, LCV, SAT",
    "**Variables:** Each emergency call needing hospital assignment",
    "**Domains:** Available hospitals for each emergency",
    "**Constraints:** Bed capacity, ICU, max distance, specialty",
    "**Uses:** Multi-ambulance dispatch to hospitals simultaneously",
])

# Module 4: Adversarial
cy = draw_box(COL2_X+5, cy+10, COL2_W-10, 155, "#dc2626",
    "MODULE 4: ADVERSARIAL SEARCH", [
    "**Algorithms:** Minimax, Alpha-Beta Pruning, Expectimax",
    "**Game Model:** MAX=Ambulance vs MIN=Traffic/Environment",
    "**Evaluation:** Distance + Traffic + Road + Cost + Progress",
    "**Multi-Agent:** Multiple ambulances competing for routes",
    "**Stochastic:** 70% no change, 20% traffic+1, 10% traffic+2",
])

# Module 5: Probabilistic
cy = draw_box(COL2_X+5, cy+10, COL2_W-10, 155, GREEN,
    "MODULE 5: REASONING UNDER UNCERTAINTY", [
    "**HMM:** Forward Algorithm, Viterbi, Posterior Decoding",
    "**States:** PeakHour, BadWeather, Congestion, Accident...",
    "**Bayesian Net:** Weather->Traffic<-Time->DelayCause<-Accident",
    "**Bayes Rule:** P(Cause|Evidence) = P(E|C)*P(C) / P(E)",
    "**Uses:** Bottleneck diagnosis, delay prediction, recommendations",
])

# Draw small visual diagrams in center column
# Graph diagram
gx, gy = COL2_X + COL2_W - 180, panel_y + 165
nodes_pos = {"S":(gx,gy), "A":(gx+50,gy-30), "B":(gx+50,gy+30), "C":(gx+100,gy-15), "G":(gx+140,gy+10)}
for n, (nx, ny) in nodes_pos.items():
    c = GREEN if n=="S" else (RED if n=="G" else BLUE)
    draw.ellipse([nx-10, ny-10, nx+10, ny+10], fill=c)
    text(nx, ny, n, F_TINY, WHITE, "mm")
edges = [("S","A"),("S","B"),("A","C"),("B","C"),("C","G")]
for a, b in edges:
    draw.line([nodes_pos[a], nodes_pos[b]], fill=BORDER, width=2)

# Game tree
tx, ty = COL2_X + COL2_W - 180, panel_y + 490
draw.ellipse([tx+60, ty, tx+80, ty+20], fill="#dc2626") # root
text(tx+70, ty+10, "MAX", F_TINY, WHITE, "mm")
for i, dx in enumerate([-30, 30]):
    cx, cy2 = tx+70+dx, ty+35
    draw.line([(tx+70, ty+20), (cx, cy2)], fill=GRAY, width=2)
    draw.ellipse([cx-10, cy2, cx+10, cy2+20], fill=BLUE)
    text(cx, cy2+10, "MIN", F_TINY, WHITE, "mm")

# Bayesian network mini
bx, by = COL2_X + COL2_W - 180, panel_y + 660
for i, (label, lx, ly) in enumerate([("W", bx+20, by), ("T", bx+70, by+30), ("D", bx+70, by+60), ("A", bx+120, by)]):
    draw.ellipse([lx-12, ly-12, lx+12, ly+12], fill=GREEN)
    text(lx, ly, label, F_TINY, WHITE, "mm")
draw.line([(bx+20, by+12), (bx+70, by+18)], fill=GRAY, width=2)
draw.line([(bx+120, by+12), (bx+70, by+18)], fill=GRAY, width=2)
draw.line([(bx+70, by+42), (bx+70, by+48)], fill=GRAY, width=2)

# ===== RIGHT COLUMN =====
# 5. OUTPUT SCREENS
y = section_header(COL3_X, TOP, COL3_W, 5, "OUTPUT SCREENS")
rrect(COL3_X, y, COL3_W, 310, 5, fill=WHITE, outline=BORDER)
screens = [
    ("Route Finding (A*)", ["Path: A -> I1 -> I2 -> I3 -> I13", "     -> I14 -> H1", "Cost: 21.30 | ETA: 3.2 min", "Nodes explored: 8", "Status: OPTIMAL"]),
    ("Algorithm Comparison", ["BFS  | Cost:24.50 | Exp:15", "DFS  | Cost:28.10 | Exp: 9", "UCS  | Cost:21.30 | Exp:12 OK", "A*   | Cost:21.30 | Exp: 8 OK", "Winner: A* (fastest)"]),
    ("CSP Multi-Dispatch", ["EM-1: Cardiac -> City General", "EM-2: Trauma  -> Trauma Center", "EM-3: Fever   -> Heart Care", "Backtracks: 0", "Method: MRV + LCV"]),
    ("HMM Bottleneck Diagnosis", ["Primary: Traffic Congestion 34%", "Secondary: Peak Hour 28%", "Viterbi: [TC, TC, PH, TC]", "Risk: HIGH on I2->I3", "Rec: Use priority lanes"]),
]
for i, (title, lines) in enumerate(screens):
    sx = COL3_X + 8 + (i % 2) * (COL3_W//2)
    sy = y + 8 + (i // 2) * 152
    sw, sh = COL3_W//2 - 16, 144
    rrect(sx, sy, sw, sh, 5, fill="#1e293b")
    text(sx+8, sy+4, title, F_TINY, GOLD)
    for j, line in enumerate(lines):
        text(sx+8, sy+24+j*22, line, F_TINY, "#10b981")
y += 318

# 6. ADVANTAGES
y = section_header(COL3_X, y+6, COL3_W, 6, "ADVANTAGES")
rrect(COL3_X, y, COL3_W, 170, 5, fill=WHITE, outline=BORDER)
advs = [
    ("Efficient", "Problem Solving"), ("Dynamic", "Scenario Handling"), ("Optimal", "Decision Making"),
    ("Reliable &", "Robust System"), ("Probabilistic", "Reasoning"), ("Explainable", "& Ethical AI"),
]
for i, (t1, t2) in enumerate(advs):
    ax = COL3_X + 15 + (i % 3) * (COL3_W // 3)
    ay = y + 10 + (i // 3) * 82
    aw = COL3_W // 3 - 20
    rrect(ax, ay, aw, 74, 5, fill="#f0f9ff", outline="#bae6fd")
    symbols = [">>", "<>", "()", "[]", "##", "OK"]
    draw.ellipse([ax+aw//2-16, ay+6, ax+aw//2+16, ay+38], fill=NAVY)
    text(ax+aw//2, ay+22, symbols[i], F_TINY, WHITE, "mm")
    text(ax+aw//2, ay+44, t1, F_TINY, NAVY, "mt")
    text(ax+aw//2, ay+60, t2, F_TINY, GRAY, "mt")
y += 178

# 8. ACKNOWLEDGEMENT
y = section_header(COL3_X, y+6, COL3_W, 8, "ACKNOWLEDGEMENT")
rrect(COL3_X, y, COL3_W, 80, 5, fill=WHITE, outline=BORDER)
draw_wrapped(COL3_X+10, y+8, "We express our sincere gratitude to our project guide, faculty members, and the department for their valuable guidance, support, and encouragement throughout the development of this project.", F_SMALL, "#334155", COL3_W-20)
y += 88

# 9. REFERENCES
y = section_header(COL3_X, y+6, COL3_W, 9, "REFERENCES")
rrect(COL3_X, y, COL3_W, 115, 5, fill=WHITE, outline=BORDER)
refs = [
    "1. Russell, S. & Norvig, P. Artificial Intelligence: A Modern Approach",
    "2. Poole, D. & Mackworth, A. AI: Foundations of Computational Agents",
    "3. AIMA (AI: A Modern Approach) - Online Resources",
    "4. Research Papers on A*, CSP, Adversarial Search, HMM & Bayesian",
]
for i, r in enumerate(refs):
    text(COL3_X+10, y+8+i*24, r, F_TINY, "#334155")
y += 123

# 10. PROJECT MODULES
y = section_header(COL3_X, y+6, COL3_W, 10, "PROJECT MODULES (Python Files)")
rrect(COL3_X, y, COL3_W, 145, 5, fill=WHITE, outline=BORDER)
files = ["pathfinding.py", "csp_solver.py", "adversarial_search.py", "hmm_reasoning.py",
         "bayesian_network.py", "city_graph.py", "heuristics.py", "traffic_manager.py",
         "hospital_selector.py", "obstacle_handler.py", "gui.py", "simulation.py",
         "peas.py", "main.py"]
for i, f in enumerate(files):
    fx = COL3_X + 10 + (i % 2) * (COL3_W // 2)
    fy = y + 6 + (i // 2) * 19
    text(fx, fy, f"• {f}", F_TINY, "#334155")

# ========== FOOTER ==========
rect(0, H-60, W, 60, fill=NAVY)
rect(0, H-64, W, 4, fill=RED)
text(30, H-45, "Department of _________________", F_SMALL_B, "#94a3b8")
text(W//2, H-45, "Academic Year: 2025 - 2026", F_SMALL_B, WHITE, "mt")
text(W-30, H-45, "Building Intelligent Systems for a Better Tomorrow", F_SMALL_B, "#94a3b8", "rt")

# ========== SAVE ==========
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "poster_output.png")
img.save(out, "PNG", dpi=(150, 150))
print(f"\n  Poster saved to: {out}")
print(f"  Size: {W}x{H} pixels")
print(f"  Ready for printing / xerox!")
