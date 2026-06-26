"""Morph-style PPT: dark cards, red accents, smooth transitions."""
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor
from ppt_helpers import *

prs = init()
TOTAL = 14

# ═══ SLIDE 1: HERO ═══
s = prs.slides.add_slide(prs.slide_layouts[6])
slide_bg(s, OFF_WHITE)
dark_card(s, Inches(0.6), Inches(0.5), Inches(12.1), Inches(6.5), "hero_card")
red_accent_bar(s, Inches(0.6), Inches(0.5), Inches(12.1), Inches(0.07), "hero_bar")
txt(s, Inches(1.4), Inches(1.2), Inches(5), Inches(0.9), "INTELLIGENT", 52, RED, True)
txt(s, Inches(1.4), Inches(2.1), Inches(6), Inches(0.8), "AMBULANCE ROUTING", 44, TEXT_WHITE, True)
txt(s, Inches(1.4), Inches(2.9), Inches(6), Inches(0.7), "SYSTEM", 44, TEXT_WHITE, True)
red_accent_bar(s, Inches(1.4), Inches(3.7), Inches(3), Inches(0.05))
txt(s, Inches(1.4), Inches(4.0), Inches(5.5), Inches(0.5), "AI-Powered Emergency Route Optimization", 18, TEXT_GREY)
txt(s, Inches(1.4), Inches(4.5), Inches(5.5), Inches(0.4), "Search  |  CSP with MRV  |  Heuristic Algorithms", 14, TEXT_GREY)
px = 1.4
for label in ["5 Algorithms", "CSP Engine", "HMM Reasoning", "Real-time GUI", "12 Modules"]:
    red_tab(s, Inches(px), Inches(5.2), Inches(1.5), Inches(0.38), label, 10)
    px += 1.65
img(s, IMG_DIR + r"\img_hero.png", Inches(7.5), Inches(1.0), Inches(4.8), Inches(4.8), "hero_img")
footer_bar(s, prs, 1, TOTAL)

# ═══ SLIDE 2: PEAS ═══
s = prs.slides.add_slide(prs.slide_layouts[6])
set_morph_transition(s)
slide_bg(s, OFF_WHITE)
section_title(s, "PEAS Analysis", 0.3, TEXT_DARK, 38, "sec_title")
txt(s, Inches(0.8), Inches(0.9), Inches(8), Inches(0.4), "Agent Design Framework  |  Module 1", 15, TEXT_LIGHT)
peas = [
    ("Performance", RED, ["Minimize route cost & response time", "Maximize patient survival rate", "Satisfy all 7 constraints (100%)", "Minimize search nodes explored"]),
    ("Environment", CARD_BG, ["27-node city graph, 43 edges", "7 node types, dynamic traffic", "Road blockages & one-way roads", "5 hospitals with bed/ICU capacity"]),
    ("Actuators", CARD_BG, ["Route Planner (optimal paths)", "Hospital Dispatcher (CSP)", "GUI Map (interactive display)", "Simulation Engine (7 scenarios)"]),
    ("Sensors", RED, ["Traffic levels (1-5 congestion)", "Road condition (0.0 - 1.0)", "Hospital capacity tracker", "Emergency severity receiver"]),
]
for i, (title, bg, items) in enumerate(peas):
    col = i % 2; row = i // 2
    px = 0.5 + col * 6.3; py = 1.5 + row * 2.9
    clr = bg if bg == RED else CARD_BG
    tclr = TEXT_WHITE if bg == RED else RED
    dark_card(s, Inches(px), Inches(py), Inches(6.0), Inches(2.7), f"peas_{i}", clr)
    dark_bullets(s, Inches(px+0.3), Inches(py+0.2), Inches(5.4), Inches(2.3), items, 13, TEXT_WHITE if bg == RED else TEXT_WHITE, title, tclr, 17)
footer_bar(s, prs, 2, TOTAL)

# ═══ SLIDE 3: ENVIRONMENT ═══
s = prs.slides.add_slide(prs.slide_layouts[6])
set_morph_transition(s)
slide_bg(s, OFF_WHITE)
section_title(s, "Environment & State Space", 0.3, TEXT_DARK, 38, "sec_title")
txt(s, Inches(0.8), Inches(0.9), Inches(10), Inches(0.4), "Module 1  |  City Graph with Dynamic Properties", 15, TEXT_LIGHT)
dark_card(s, Inches(0.5), Inches(1.5), Inches(6.0), Inches(5.2), "env_card")
dark_bullets(s, Inches(0.9), Inches(1.7), Inches(5.2), Inches(4.8), [
    "Weighted directed graph model", "27 Nodes  -  7 types:",
    ">>Intersection, Hospital, Ambulance", ">>TrafficSignal, Emergency/Restricted/NoEntry",
    "43 Edges with 7 properties:", ">>Distance, Time, Traffic (1-5)",
    ">>Condition (0-1), Priority Lane", "", "Edge Weight Formula:", ">>w = dist × traffic × condition",
], 14, TEXT_WHITE, "City Graph", RED)
img(s, IMG_DIR + r"\img_graph.png", Inches(6.8), Inches(1.5), Inches(6.0), Inches(3.8), "graph_img")
dark_card(s, Inches(6.8), Inches(5.6), Inches(6.0), Inches(1.2), "state_card", RED)
txt(s, Inches(7.1), Inches(5.75), Inches(5.4), Inches(0.35), "STATE(t) = (Location, Traffic, Roads, Hospitals)", 14, TEXT_WHITE, True)
txt(s, Inches(7.1), Inches(6.15), Inches(5.4), Inches(0.3), "Fully dynamic: conditions change in real-time", 12, RGBColor(0xFF,0xCC,0xCC))
footer_bar(s, prs, 3, TOTAL)

# ═══ SLIDE 4: SEARCH ═══
s = prs.slides.add_slide(prs.slide_layouts[6])
set_morph_transition(s)
slide_bg(s, OFF_WHITE)
section_title(s, "Search Engine", 0.3, TEXT_DARK, 38, "sec_title")
txt(s, Inches(0.8), Inches(0.9), Inches(8), Inches(0.4), "Module 2  |  5 Pathfinding Algorithms", 15, TEXT_LIGHT)
algos = [("BFS","Breadth-First","Queue FIFO | Complete | O(V+E)"),("DFS","Depth-First","Stack LIFO | NOT complete"),("UCS","Uniform Cost","Priority Q | OPTIMAL | O(E log V)"),("GBFS","Greedy Best","h(n) only | Fast"),("A*","A* Search","f=g+h | OPTIMAL + FAST")]
x = 0.3
for i,(nm,full,desc) in enumerate(algos):
    bg = RED if nm == "A*" else CARD_BG
    dark_card(s, Inches(x), Inches(1.5), Inches(2.45), Inches(1.8), f"algo_{i}", bg)
    txt(s, Inches(x+0.15), Inches(1.65), Inches(2.1), Inches(0.4), nm, 24, TEXT_WHITE, True)
    txt(s, Inches(x+0.15), Inches(2.1), Inches(2.1), Inches(0.3), full, 12, TEXT_GREY if bg!=RED else RGBColor(0xFF,0xCC,0xCC), True)
    txt(s, Inches(x+0.15), Inches(2.45), Inches(2.1), Inches(0.6), desc, 10, TEXT_GREY if bg!=RED else RGBColor(0xFF,0xDD,0xDD))
    x += 2.58
dark_card(s, Inches(0.4), Inches(3.6), Inches(8.0), Inches(3.4), "exec_card")
dark_bullets(s, Inches(0.8), Inches(3.8), Inches(7.2), Inches(3.0), [
    "A* is primary algorithm, UCS is fallback", "Automatic pruning of blocked/high-traffic edges",
    "PathResult: path, cost, nodes explored, time", "",
    "Example: A -> I1 -> I4 -> I7 -> I10 -> I12 -> H3", ">>Cost: 14.4  |  Nodes explored: 9",
], 14, TEXT_WHITE, "Execution", RED)
img(s, IMG_DIR + r"\img_search.png", Inches(8.7), Inches(3.5), Inches(4.2), Inches(3.5), "search_img")
footer_bar(s, prs, 4, TOTAL)

# ═══ SLIDE 5: HEURISTICS ═══
s = prs.slides.add_slide(prs.slide_layouts[6])
set_morph_transition(s)
slide_bg(s, OFF_WHITE)
section_title(s, "Heuristic Design", 0.3, TEXT_DARK, 38, "sec_title")
txt(s, Inches(0.8), Inches(0.9), Inches(10), Inches(0.4), "Module 2 (cont.)  |  4 Functions Combined for A*", 15, TEXT_LIGHT)
heurs = [("Traffic-Aware","h(n) = dist × traffic_factor","Avoids congested roads"),("Emergency Priority","h(n) = dist × priority_weight","Critical 0.7 | Serious 0.9 | Stable 1.0"),("Road Quality","h(n) = dist × condition_factor","Penalizes damaged roads"),("COMBINED","h(n) = dist × traffic × condition × priority","Active system heuristic")]
y = 1.5
for i,(nm,formula,desc) in enumerate(heurs):
    bg = RED if nm == "COMBINED" else CARD_BG
    dark_card(s, Inches(0.5), Inches(y), Inches(8.0), Inches(1.2), f"heur_{i}", bg)
    txt(s, Inches(0.8), Inches(y+0.15), Inches(2.5), Inches(0.35), nm, 17, TEXT_WHITE, True)
    txt(s, Inches(3.5), Inches(y+0.15), Inches(4.8), Inches(0.35), formula, 13, RGBColor(0xFF,0xCC,0xCC) if bg==RED else TEXT_GREY)
    txt(s, Inches(3.5), Inches(y+0.55), Inches(4.8), Inches(0.35), desc, 11, TEXT_GREY)
    y += 1.4
img(s, IMG_DIR + r"\img_heuristic.png", Inches(8.8), Inches(1.5), Inches(4.1), Inches(5.4), "heur_img")
footer_bar(s, prs, 5, TOTAL)

# ═══ SLIDE 6: CSP ═══
s = prs.slides.add_slide(prs.slide_layouts[6])
set_morph_transition(s)
slide_bg(s, OFF_WHITE)
section_title(s, "CSP Engine", 0.3, TEXT_DARK, 38, "sec_title")
txt(s, Inches(0.8), Inches(0.9), Inches(10), Inches(0.4), "Module 3  |  CSP: MRV + LCV + Local Search + SAT", 15, TEXT_LIGHT)
dark_card(s, Inches(0.5), Inches(1.5), Inches(6.0), Inches(2.4), "csp1")
dark_bullets(s, Inches(0.8), Inches(1.7), Inches(5.4), Inches(2.0), ["Variables: Emergency calls (E1, E2, E3...)","Domains: Reachable hospitals per emergency","Goal: Assign each emergency to one hospital","Satisfy ALL 7 constraints simultaneously"], 14, TEXT_WHITE, "CSP Formulation", RED)
dark_card(s, Inches(6.8), Inches(1.5), Inches(6.1), Inches(2.4), "csp2", RED)
dark_bullets(s, Inches(7.1), Inches(1.7), Inches(5.5), Inches(2.0), ["1. Bed Capacity    2. ICU Available","3. No-Entry Zones  4. Restricted Zones","5. Road Closures   6. One-Way Roads","7. Max Distance (Critical<50km)"], 14, TEXT_WHITE, "7 Hard Constraints", TEXT_WHITE)
dark_card(s, Inches(0.5), Inches(4.2), Inches(4.0), Inches(2.8), "csp3")
dark_bullets(s, Inches(0.8), Inches(4.4), Inches(3.4), Inches(2.4), ["Pick emergency with FEWEST","valid hospitals (fail-first)","Tie-break: Degree Heuristic"], 14, TEXT_WHITE, "MRV Heuristic", RED)
dark_card(s, Inches(4.8), Inches(4.2), Inches(4.0), Inches(2.8), "csp4")
dark_bullets(s, Inches(5.1), Inches(4.4), Inches(3.4), Inches(2.4), ["Try hospital removing FEWEST","options for other emergencies","Maximizes remaining flexibility"], 14, TEXT_WHITE, "LCV Ordering", RED)
img(s, IMG_DIR + r"\img_csp.png", Inches(9.1), Inches(4.1), Inches(3.8), Inches(3.0), "csp_img")
footer_bar(s, prs, 6, TOTAL)

# ═══ SLIDE 7: BACKTRACKING ═══
s = prs.slides.add_slide(prs.slide_layouts[6])
set_morph_transition(s)
slide_bg(s, OFF_WHITE)
section_title(s, "Backtracking & Filtering", 0.3, TEXT_DARK, 38, "sec_title")
txt(s, Inches(0.8), Inches(0.9), Inches(10), Inches(0.4), "Module 3 (cont.)  |  Backtracking + Local Search CSP + SAT", 15, TEXT_LIGHT)
dark_card(s, Inches(0.5), Inches(1.5), Inches(6.0), Inches(5.4), "bt_card")
dark_bullets(s, Inches(0.9), Inches(1.7), Inches(5.2), Inches(5.0), [
    "1. All assigned? -> SOLUTION", "2. MRV picks most constrained",
    "3. LCV orders hospitals", "4. For each hospital:",
    ">>Check ALL 7 constraints", ">>Valid: assign + forward check",
    ">>Fails: BACKTRACK + restore", "",
    "Example Run:", ">>E1 -> Trauma Center (14.4)",
    ">>E3 -> Trauma Center (11.5)", ">>All 5 assigned, 0 backtracks!",
], 13, TEXT_WHITE, "Algorithm Steps", RED)
dark_card(s, Inches(6.8), Inches(1.5), Inches(6.1), Inches(2.5), "bt_log", RED)
dark_bullets(s, Inches(7.1), Inches(1.7), Inches(5.5), Inches(2.1), [
    "E1 × H2  [ICU_CAPACITY] - full", "E3 × H1  [NO_ENTRY] - blocked path",
    "E1 × H4  [RESTRICTED] - school zone", "Every rejection logged with reason",
], 13, TEXT_WHITE, "Constraint Log", TEXT_WHITE)
img(s, IMG_DIR + r"\img_backtrack.png", Inches(6.8), Inches(4.2), Inches(6.1), Inches(2.8), "bt_img")
footer_bar(s, prs, 7, TOTAL)

# ═══ SLIDE 8: ADVERSARIAL SEARCH ═══
s = prs.slides.add_slide(prs.slide_layouts[6])
set_morph_transition(s)
slide_bg(s, OFF_WHITE)
section_title(s, "Adversarial Search", 0.3, TEXT_DARK, 38, "sec_title")
txt(s, Inches(0.8), Inches(0.9), Inches(12), Inches(0.4), "Module 4  |  Minimax, Alpha-Beta Pruning, Expectimax, Multi-Agent", 15, TEXT_LIGHT)
dark_card(s, Inches(0.5), Inches(1.5), Inches(4.0), Inches(2.5), "adv1")
dark_bullets(s, Inches(0.8), Inches(1.7), Inches(3.4), Inches(2.1), [
    "MAX = Ambulance (minimize cost)",
    "MIN = Traffic (maximize delay)",
    "Game tree with depth limit",
    "Evaluation function at leaves",
], 13, TEXT_WHITE, "Minimax", RED)
dark_card(s, Inches(4.7), Inches(1.5), Inches(4.0), Inches(2.5), "adv2", RED)
dark_bullets(s, Inches(5.0), Inches(1.7), Inches(3.4), Inches(2.1), [
    "Prunes branches: alpha >= beta",
    "Same result, fewer nodes",
    "40-60% node reduction",
    "Alpha=best MAX, Beta=best MIN",
], 13, TEXT_WHITE, "Alpha-Beta Pruning", TEXT_WHITE)
dark_card(s, Inches(8.9), Inches(1.5), Inches(4.0), Inches(2.5), "adv3")
dark_bullets(s, Inches(9.2), Inches(1.7), Inches(3.4), Inches(2.1), [
    "MIN replaced by CHANCE node",
    "Expected value (probabilistic)",
    "70% no change, 20% +1, 10% +2",
    "More realistic than Minimax",
], 13, TEXT_WHITE, "Expectimax", RED)
dark_card(s, Inches(0.5), Inches(4.3), Inches(6.0), Inches(2.7), "adv4")
dark_bullets(s, Inches(0.8), Inches(4.5), Inches(5.4), Inches(2.3), [
    "Multiple ambulances compete for routes",
    "Each agent = MAX player with own goal",
    "Agent 1's move increases traffic for Agent 2",
    "Critical patients get aggressive eval function",
    "Depth-limited comparison: depth 2,3,4,5",
], 13, TEXT_WHITE, "Multi-Agent & Depth-Limited", RED)
img(s, IMG_DIR + r"\img_adversarial.png", Inches(6.8), Inches(4.2), Inches(6.1), Inches(2.8), "adv_img")
footer_bar(s, prs, 8, TOTAL)

# ═══ SLIDE 9: HMM ═══
s = prs.slides.add_slide(prs.slide_layouts[6])
set_morph_transition(s)
slide_bg(s, OFF_WHITE)
section_title(s, "Reasoning Under Uncertainty", 0.3, TEXT_DARK, 38, "sec_title")
txt(s, Inches(0.8), Inches(0.9), Inches(12), Inches(0.4), "Module 5  |  HMM Bottleneck Diagnosis — Why Did Delay Occur?", 15, TEXT_LIGHT)
dark_card(s, Inches(0.5), Inches(1.5), Inches(6.0), Inches(2.4), "hmm1")
dark_bullets(s, Inches(0.8), Inches(1.7), Inches(5.4), Inches(2.0), [
    "6 Hidden States (delay causes):", ">>Peak Hour, Bad Weather, Delay in Route",
    ">>Traffic Congestion, Patient Condition, Accident", "4 Observation types: Time, Day, Traffic, Weather",
], 14, TEXT_WHITE, "Hidden Markov Model", RED)
dark_card(s, Inches(6.8), Inches(1.5), Inches(6.1), Inches(2.4), "hmm2", RED)
dark_bullets(s, Inches(7.1), Inches(1.7), Inches(5.5), Inches(2.0), [
    "Forward Algorithm: P(state | observations)", "Viterbi Algorithm: most-likely state sequence",
    "Posterior Decoding: marginal probabilities", "Route Delay Probability per road segment",
], 13, TEXT_WHITE, "3 HMM Algorithms", TEXT_WHITE)
dark_card(s, Inches(0.5), Inches(4.2), Inches(6.0), Inches(2.8), "hmm3")
dark_bullets(s, Inches(0.8), Inches(4.4), Inches(5.4), Inches(2.4), [
    "Example: Morning + Weekday + High + Clear",
    ">>Traffic Congestion: 31.8%", ">>Peak Hour: 28.8%", ">>Delay in Route: 16.3%",
    "Recommendation: Use priority lanes",
], 13, TEXT_WHITE, "Diagnosis Example", RED)
img(s, IMG_DIR + r"\img_hmm.png", Inches(6.8), Inches(4.1), Inches(6.1), Inches(2.9), "hmm_img")
footer_bar(s, prs, 9, TOTAL)

# ═══ SLIDE 10: HMM TABLES ═══
s = prs.slides.add_slide(prs.slide_layouts[6])
set_morph_transition(s)
slide_bg(s, OFF_WHITE)
section_title(s, "HMM Probability Tables", 0.3, TEXT_DARK, 38, "sec_title")
txt(s, Inches(0.8), Inches(0.9), Inches(12), Inches(0.4), "Module 5 (cont.)  |  Transition & Emission Matrices", 15, TEXT_LIGHT)
dark_card(s, Inches(0.5), Inches(1.5), Inches(6.0), Inches(2.8), "tbl1", RED)
dark_bullets(s, Inches(0.8), Inches(1.7), Inches(5.4), Inches(2.4), [
    "π (Initial): TrafficCong=0.30, Peak=0.25", "A (Transition): self-loops 0.45-0.60",
    ">>PeakHour -> PeakHour: 0.50", ">>PeakHour -> TrafficCong: 0.25", ">>Accident -> TrafficCong: 0.20",
], 13, TEXT_WHITE, "HMM Parameters (π, A)", TEXT_WHITE)
dark_card(s, Inches(6.8), Inches(1.5), Inches(6.1), Inches(2.8), "tbl2")
dark_bullets(s, Inches(7.1), Inches(1.7), Inches(5.5), Inches(2.4), [
    "B (Emission): P(observation | state)",
    ">>PeakHour emits Evening: 0.40", ">>PeakHour emits High traffic: 0.50",
    ">>BadWeather emits Rain: 0.45", ">>Accident emits Severe: 0.50",
], 13, TEXT_WHITE, "Emission Probabilities (B)", RED)
dark_card(s, Inches(0.5), Inches(4.6), Inches(12.4), Inches(2.3), "tbl3")
dark_bullets(s, Inches(0.8), Inches(4.8), Inches(11.8), Inches(1.9), [
    "Route Delay Analysis: per-segment delay probability using edge traffic + road condition",
    ">>Maps edge properties to HMM observations, runs posterior decoding",
    ">>Risk levels: LOW (<40%), MEDIUM (40-70%), HIGH (>70%)",
    "Actionable recommendations generated for each diagnosed cause",
], 13, TEXT_WHITE, "Algorithmic Inference & Explainability", RED)
footer_bar(s, prs, 10, TOTAL)

# ═══ SLIDE 11: BAYES RULE ═══
s = prs.slides.add_slide(prs.slide_layouts[6])
set_morph_transition(s)
slide_bg(s, OFF_WHITE)
section_title(s, "Bayesian Reasoning", 0.3, TEXT_DARK, 38, "sec_title")
txt(s, Inches(0.8), Inches(0.9), Inches(12), Inches(0.4), "Module 5 (cont.)  |  Bayes Rule + Bayesian Network", 15, TEXT_LIGHT)
dark_card(s, Inches(0.5), Inches(1.5), Inches(6.0), Inches(2.8), "bay1")
dark_bullets(s, Inches(0.8), Inches(1.7), Inches(5.4), Inches(2.4), [
    "P(A|B) = P(B|A) * P(A) / P(B)",
    "6 delay causes as hypotheses",
    "3 evidence types: traffic, rain, time",
    "Posterior = normalized likelihood x prior",
    "Example: High traffic + Morning",
    ">>Result: Peak Hour (42%)",
], 13, TEXT_WHITE, "Bayes' Rule", RED)
dark_card(s, Inches(6.8), Inches(1.5), Inches(6.1), Inches(2.8), "bay2", RED)
dark_bullets(s, Inches(7.1), Inches(1.7), Inches(5.5), Inches(2.4), [
    "DAG: Weather -> Traffic <- TimeOfDay",
    "Traffic + Accident -> DelayCause",
    "CPT (Conditional Probability Tables)",
    "Marginalization over hidden variables",
    "Example: Rain + Morning + No Accident",
    ">>Result: Traffic Congestion (35%)",
], 13, TEXT_WHITE, "Bayesian Network", TEXT_WHITE)
img(s, IMG_DIR + r"\img_bayesian.png", Inches(0.5), Inches(4.6), Inches(5.5), Inches(2.4), "bay_img")
dark_card(s, Inches(6.3), Inches(4.6), Inches(6.6), Inches(2.4), "bay3")
dark_bullets(s, Inches(6.6), Inches(4.8), Inches(6.0), Inches(2.0), [
    "Bayes Rule: direct posterior computation",
    "Bayesian Net: structured probabilistic model",
    "Both complement HMM for full Module 5",
    "All 3 handle uncertainty in routing",
], 13, TEXT_WHITE, "Why Both?", RED)
footer_bar(s, prs, 11, TOTAL)

# ═══ SLIDE 12: LOCAL SEARCH + SAT ═══
s = prs.slides.add_slide(prs.slide_layouts[6])
set_morph_transition(s)
slide_bg(s, OFF_WHITE)
section_title(s, "Local Search CSP & SAT", 0.3, TEXT_DARK, 38, "sec_title")
txt(s, Inches(0.8), Inches(0.9), Inches(12), Inches(0.4), "Module 3 (cont.)  |  Alternative CSP Solving Methods", 15, TEXT_LIGHT)
dark_card(s, Inches(0.5), Inches(1.5), Inches(6.0), Inches(5.4), "ls1")
dark_bullets(s, Inches(0.8), Inches(1.7), Inches(5.4), Inches(5.0), [
    "Start with random complete assignment",
    "Find variables with constraint violations",
    "Min-Conflicts: reassign to value with",
    ">>fewest conflicts (hill climbing)",
    "Repeat until no conflicts remain",
    "",
    "Pros: Very fast for large problems",
    "Cons: Not complete (may get stuck)",
    "Faster than backtracking for 100+ calls",
], 13, TEXT_WHITE, "Local Search (Min-Conflicts)", RED)
dark_card(s, Inches(6.8), Inches(1.5), Inches(6.1), Inches(5.4), "sat1", RED)
dark_bullets(s, Inches(7.1), Inches(1.7), Inches(5.5), Inches(5.0), [
    "Convert CSP to Boolean Satisfiability",
    "Variables: x(emergency, hospital) = T/F",
    "",
    "Clause Types (CNF form):",
    ">>At-Least-One: each call -> 1+ hospital",
    ">>At-Most-One: each call -> max 1 hospital",
    ">>Capacity: hospital bed/ICU limits",
    "",
    "DPLL-like satisfiability check",
    "Result: SATISFIABLE or UNSATISFIABLE",
], 13, TEXT_WHITE, "SAT (Satisfiability)", TEXT_WHITE)
footer_bar(s, prs, 12, TOTAL)

# ═══ SLIDE 13: ARCHITECTURE ═══
s = prs.slides.add_slide(prs.slide_layouts[6])
set_morph_transition(s)
slide_bg(s, OFF_WHITE)
section_title(s, "System Architecture", 0.3, TEXT_DARK, 38, "sec_title")
txt(s, Inches(0.8), Inches(0.9), Inches(10), Inches(0.4), "15 Python Modules  |  Complete Implementation", 15, TEXT_LIGHT)
modules = [
    ("city_graph.py","27 nodes, 43 edges"),("pathfinding.py","BFS DFS UCS GBFS A*"),
    ("heuristics.py","4 combined heuristics"),("traffic_manager.py","7 traffic scenarios"),
    ("emergency_decision.py","3 priority triage"),("obstacle_handler.py","5 obstacle types"),
    ("hospital_selector.py","Weighted scoring"),("csp_solver.py","MRV+LCV+LocalSearch+SAT"),
    ("hmm_reasoning.py","HMM bottleneck"),("adversarial_search.py","Minimax/AlphaBeta"),
    ("bayesian_network.py","Bayes+BayesNet"),("peas.py","PEAS+DataStructures"),
    ("simulation.py","Console animation"),("gui.py","Tkinter interactive"),
    ("performance.py","Benchmarking"),("map_manager.py","Map persistence"),
    ("main.py","Entry point"),
]
for i,(nm,desc) in enumerate(modules):
    col = i % 4; row = i // 4
    px = 0.5 + col * 3.15; py = 1.5 + row * 1.7
    bg = RED if i in [1, 7, 8, 10, 11] else CARD_BG
    dark_card(s, Inches(px), Inches(py), Inches(2.95), Inches(1.5), f"mod_{i}", bg)
    txt(s, Inches(px+0.15), Inches(py+0.15), Inches(2.65), Inches(0.3), nm, 12, TEXT_WHITE, True)
    txt(s, Inches(px+0.15), Inches(py+0.55), Inches(2.65), Inches(0.7), desc, 11, TEXT_GREY if bg!=RED else RGBColor(0xFF,0xCC,0xCC))
footer_bar(s, prs, 13, TOTAL)

# ═══ SLIDE 14: RESULTS ═══
s = prs.slides.add_slide(prs.slide_layouts[6])
set_morph_transition(s)
slide_bg(s, OFF_WHITE)
section_title(s, "Results & Performance", 0.3, TEXT_DARK, 38, "sec_title")
txt(s, Inches(0.8), Inches(0.9), Inches(10), Inches(0.4), "Algorithm Comparison & CSP Dispatch Results", 15, TEXT_LIGHT)
dark_card(s, Inches(0.5), Inches(1.5), Inches(6.0), Inches(5.4), "res1")
dark_bullets(s, Inches(0.9), Inches(1.7), Inches(5.2), Inches(5.0), [
    "Route: Ambulance -> Trauma Center", "",
    "BFS    Cost=19.4  Nodes=15  NOT optimal", "DFS    Cost=25.1  Nodes=8   NOT optimal",
    "UCS    Cost=14.4  Nodes=12  OPTIMAL", "GBFS   Cost=17.5  Nodes=8   NOT optimal",
    "A*     Cost=14.4  Nodes=9   OPTIMAL", "",
    "A* explores 40% fewer nodes than BFS", "while finding optimal path.",
], 14, TEXT_WHITE, "Algorithm Comparison", RED)
dark_card(s, Inches(6.8), Inches(1.5), Inches(6.1), Inches(2.5), "res2", RED)
dark_bullets(s, Inches(7.1), Inches(1.7), Inches(5.5), Inches(2.1), [
    "E1 CRITICAL -> Trauma    14.4", "E2 SERIOUS  -> Trauma     8.8",
    "E3 CRITICAL -> Trauma    11.5", "E4 STABLE   -> Children   9.7", "E5 SERIOUS  -> Trauma     7.5",
], 13, TEXT_WHITE, "CSP Multi-Dispatch (5 Emergencies)", TEXT_WHITE)
dark_card(s, Inches(6.8), Inches(4.2), Inches(6.1), Inches(2.8), "res3")
dark_bullets(s, Inches(7.1), Inches(4.4), Inches(5.5), Inches(2.4), [
    "Nodes explored: 5", "Backtracks: 0", "All 7 constraints satisfied!", "MRV + LCV: instant solution",
], 14, TEXT_WHITE, "CSP Performance", RED)
footer_bar(s, prs, 14, TOTAL)

# ═══ SAVE ═══
out = r"c:\PYTHON\AmbulanceRoutingSystem\Ambulance_Routing_PPT_v5.pptx"
prs.save(out)
print(f"\n[OK] Morph-style PPT saved: {out}")
print(f"     {TOTAL} slides | Dark cards + Red accents | Morph transitions")
print(f"     TIP: In PowerPoint, select all slides -> Transitions -> Morph for smooth animations!")
