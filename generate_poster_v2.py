"""
Generate clean professional academic poster — all drawn with Pillow.
No AI-generated images (they had garbled text). Clean geometric diagrams instead.
Output: poster_output_v2.png
"""
from PIL import Image, ImageDraw
from poster_helpers import *
import os

BASE = os.path.dirname(os.path.abspath(__file__))
W, H = 4200, 2970
M = 30; GAP = 18; HDR = 150; INFO = 95; FTR = 60
img = Image.new("RGB", (W, H), "#f0f4f8")
draw = ImageDraw.Draw(img)
p = PosterDraw(draw)

# Column geometry
CW = (W - 2*M - 2*GAP) // 3
C1 = M; C2 = M+CW+GAP; C3 = M+2*(CW+GAP)
TOP = M+HDR+8+INFO+6; PD = 10

# ============ HEADER ============
p.rect(0,0,W,HDR, fill=NAVY)
p.rect(0,HDR,W,6, fill=RED)
# Ambulance icon (drawn)
ix=M+15; iy=30
p.rrect(ix,iy,90,55,8,fill=WHITE,outline=BDR,width=2)
p.rrect(ix+50,iy+5,35,30,4,fill=RED)
p.txt(ix+67,iy+20,"+",FH,WHITE,"mm")
p.d.ellipse([ix+15,iy+45,ix+35,iy+65],fill=DGRAY)
p.d.ellipse([ix+60,iy+45,ix+80,iy+65],fill=DGRAY)
# AI icon (drawn)
ix2=W-M-100; iy2=35
p.d.ellipse([ix2,iy2,ix2+80,iy2+60],fill=BLUE)
p.txt(ix2+40,iy2+30,"AI",gf(28,True),WHITE,"mm")
# Title
p.txt(W//2, 22, "INTELLIGENT AMBULANCE ROUTING SYSTEM", FT, WHITE, "mt")
p.txt(W//2, 100, "AI-based Emergency Route Optimization using Search, CSP, Adversarial Search & Probabilistic Reasoning", FS, "#6dd5ed", "mt")

# ============ STUDENT / GUIDE BAR ============
sy = M+HDR+8
p.rect(0,sy,W,INFO, fill="#eef2ff")
p.rect(0,sy+INFO,W,2, fill=BDR)
hw = (W-2*M-GAP)//2
# Student
p.rrect(M,sy+6,hw,INFO-12,6,fill=WHITE,outline=BDR,width=2)
p.rrect(M,sy+6,hw,26,6,fill=DBLUE); p.rect(M+1,sy+20,hw-2,13,fill=DBLUE)
p.txt(M+12,sy+9,"STUDENT DETAILS",FSMB,WHITE)
for i in range(3):
    p.txt(M+12, sy+38+i*16, f"{i+1}.  Student Name: _____________________________    Student ID: _____________", FTN, GRAY)
# Guide
gx=M+hw+GAP
p.rrect(gx,sy+6,hw,INFO-12,6,fill=WHITE,outline=BDR,width=2)
p.rrect(gx,sy+6,hw,26,6,fill=DBLUE); p.rect(gx+1,sy+20,hw-2,13,fill=DBLUE)
p.txt(gx+12,sy+9,"UNDER THE SUPERVISION OF",FSMB,WHITE)
for i,l in enumerate(["Guide Name  :  _____________________________________________",
                       "Department  :  _____________________________________________",
                       "Institution   :  _____________________________________________"]):
    p.txt(gx+12, sy+38+i*16, l, FTN, GRAY)

# ============ LEFT COLUMN ============
y = TOP

# 1. INTRODUCTION
y = p.sec_hdr(C1,y,CW,1,"INTRODUCTION")
bh=185
p.rrect(C1,y,CW,bh,5,fill=WHITE,outline=BDR,width=2)
p.dwrap(C1+PD, y+PD, "The Intelligent Ambulance Routing System is an AI-powered application that finds optimal routes for ambulances in emergency situations. It models a city as a weighted graph with 20+ intersections, 4 hospitals, and dynamic traffic conditions. It applies multiple AI techniques — search algorithms (BFS, DFS, UCS, A*), constraint satisfaction (MRV + Backtracking), adversarial reasoning (Minimax, Alpha-Beta), and probabilistic inference (HMM, Bayesian Networks) — to minimize response time and select the best hospital.", FSM, "#334155", CW-2*PD)
y+=bh+6

# 2. SYSTEM ARCHITECTURE
y = p.sec_hdr(C1,y,CW,2,"SYSTEM ARCHITECTURE")
bh=170
p.rrect(C1,y,CW,bh,5,fill="#f0f9ff",outline=BDR,width=2)
r1=["PEAS &\nData Struct","City Graph\n& Map","Search\nAlgorithms","CSP\nDispatch"]
r2=["Adversarial\nSearch","HMM &\nBayesian","GUI &\nSimulation","Decision\nOutput"]
bw2=(CW-70)//4-15; bhb=48; bxs=C1+22
for ri,boxes in enumerate([r1,r2]):
    by=y+14+ri*76
    for i,label in enumerate(boxes):
        bx=bxs+i*((CW-44)//4)
        col=RED if(ri==1 and i==3) else NAVY
        p.rrect(bx,by,bw2,bhb,5,fill=col)
        for j,ln in enumerate(label.split("\n")):
            p.txt(bx+bw2//2,by+8+j*18,ln,FTNB,WHITE,"mt")
        if i<3:
            ax=bx+bw2+3
            draw.polygon([(ax,by+bhb//2-5),(ax,by+bhb//2+5),(ax+12,by+bhb//2)],fill=RED)
    if ri==0:
        for i in range(4):
            mx=bxs+i*((CW-44)//4)+bw2//2
            draw.line([(mx,by+bhb),(mx,by+bhb+24)],fill=GRAY,width=2)
            draw.polygon([(mx-4,by+bhb+20),(mx+4,by+bhb+20),(mx,by+bhb+27)],fill=GRAY)
y+=bh+6

# 3. SOFTWARE DETAILS
y = p.sec_hdr(C1,y,CW,3,"SOFTWARE DETAILS")
rows=[("Programming Language","Python 3.x"),("Graph & Data Structures","Custom Classes (CityGraph, Node, Edge)"),
      ("Search Algorithms","BFS, DFS, UCS, Greedy BFS, A* Search"),("CSP Solver","MRV + Backtracking + LCV + Forward Check"),
      ("Adversarial Search","Minimax, Alpha-Beta Pruning, Expectimax"),("Probabilistic Models","HMM (Viterbi, Forward), Bayesian Network"),
      ("GUI / Front End","Tkinter (Canvas, ScrolledText)"),("Heuristic Functions","Euclidean, Manhattan, Traffic, Combined"),
      ("Dev Environment","VS Code / PyCharm"),("Operating System","Windows / Linux")]
th=36+len(rows)*22
p.rrect(C1,y,CW,th,5,fill=WHITE,outline=BDR,width=2)
tw=CW-2*PD
p.rect(C1+PD,y+6,tw,26,fill=NAVY)
p.txt(C1+PD+8,y+10,"Component",FSMB,WHITE); p.txt(C1+PD+tw//3+8,y+10,"Technology / Tools",FSMB,WHITE)
for i,(c,t) in enumerate(rows):
    ry=y+34+i*22; bg=LGRAY if i%2==0 else WHITE
    p.rect(C1+PD,ry,tw,22,fill=bg)
    p.txt(C1+PD+8,ry+2,c,FSM,"#1e293b"); p.txt(C1+PD+tw//3+8,ry+2,t,FSM,"#334155")
y+=th+6

# 7. CONCLUSION
y = p.sec_hdr(C1,y,CW,7,"CONCLUSION")
bh=130
p.rrect(C1,y,CW,bh,5,fill=WHITE,outline=BDR,width=2)
p.dwrap(C1+PD,y+PD,"The Intelligent Ambulance Routing System integrates search techniques (BFS, DFS, UCS, A*), constraint satisfaction (MRV + Backtracking), adversarial reasoning (Minimax, Alpha-Beta Pruning), and probabilistic models (HMM, Bayesian Networks) to build a robust decision support system. It provides accurate, efficient, and ethical solutions to complex real-world emergency routing problems.",FSM,"#334155",CW-2*PD)
y+=bh+6

# 8. ACKNOWLEDGEMENT
y = p.sec_hdr(C1,y,CW,8,"ACKNOWLEDGEMENT")
bh=75
p.rrect(C1,y,CW,bh,5,fill=WHITE,outline=BDR,width=2)
p.dwrap(C1+PD,y+PD,"We express our sincere gratitude to our project guide, faculty members, and the department for their valuable guidance, support, and encouragement throughout the development of this project.",FSM,"#334155",CW-2*PD)
y+=bh+6

# 9. REFERENCES
y = p.sec_hdr(C1,y,CW,9,"REFERENCES")
refs=["1. Russell, S. & Norvig, P. Artificial Intelligence: A Modern Approach",
      "2. Poole, D. & Mackworth, A. AI: Foundations of Computational Agents",
      "3. AIMA (AI: A Modern Approach) — Online Resources",
      "4. Research Papers on A*, CSP, Adversarial Search, HMM & Bayesian"]
bh=10+len(refs)*22
p.rrect(C1,y,CW,bh,5,fill=WHITE,outline=BDR,width=2)
for i,r in enumerate(refs):
    p.txt(C1+PD,y+PD+i*22,r,FTN,"#334155")

# ============ CENTER COLUMN ============
y = TOP
y = p.sec_hdr(C2,y,CW,4,"ALGORITHMS & THEIR USES")
mw=CW-2*PD; mh=140; mg=8

p.mod_box(C2+PD,y+4,mw,mh,CYAN,"MODULE 1: PEAS & DATA STRUCTURES",["**Framework:** Performance, Environment, Actuators, Sensors","**Agent Type:** Utility-Based Agent (maximizes route utility)","**Environment:** Partially Observable, Stochastic, Dynamic","**Data Structures:** Graphs, Trees, Priority Queues, Sets, Dicts"])
ym=y+4+mh+mg

p.mod_box(C2+PD,ym,mw,mh+18,BLUE,"MODULE 2: UNINFORMED & INFORMED SEARCH",["**Algorithms:** BFS, DFS, UCS, Greedy BFS, A* Search","**Heuristics:** Euclidean, Manhattan, Traffic-Based, Combined","**Uses:** Path finding, Route optimization, Hospital selection","**Features:** Dynamic traffic (7 scenarios), Obstacle rerouting","**Performance:** Algorithm comparison & complexity analysis"])
ym+=mh+18+mg

p.mod_box(C2+PD,ym,mw,mh+18,PURPLE,"MODULE 3: CONSTRAINT SATISFACTION (CSP)",["**Algorithms:** MRV, Backtracking, Forward Check, LCV, SAT","**Variables:** Each emergency call needing hospital assignment","**Domains:** Available hospitals for each emergency","**Constraints:** Bed capacity, ICU availability, max distance","**Uses:** Multi-ambulance dispatch to hospitals simultaneously"])
ym+=mh+18+mg

p.mod_box(C2+PD,ym,mw,mh+18,"#dc2626","MODULE 4: ADVERSARIAL SEARCH",["**Algorithms:** Minimax, Alpha-Beta Pruning, Expectimax","**Game Model:** MAX=Ambulance vs MIN=Traffic/Environment","**Evaluation:** Distance + Traffic + Road + Cost + Progress","**Multi-Agent:** Multiple ambulances competing for routes","**Stochastic:** 70% no change, 20% traffic+1, 10% traffic+2"])
ym+=mh+18+mg

p.mod_box(C2+PD,ym,mw,mh+18,GREEN,"MODULE 5: REASONING UNDER UNCERTAINTY",["**HMM:** Forward Algorithm, Viterbi, Posterior Decoding","**States:** PeakHour, BadWeather, Congestion, Accident...","**Bayesian Net:** Weather->Traffic<-Time->DelayCause<-Accident","**Bayes Rule:** P(Cause|Evidence) = P(E|C)*P(C) / P(E)","**Uses:** Bottleneck diagnosis, delay prediction, recommendations"])
ym+=mh+18+mg

# Icon bar
ibh=70
p.rrect(C2+PD,ym,mw,ibh,5,fill="#f0f9ff",outline=BDR,width=2)
labels=["Search\nTechniques","Constraint\nSatisfaction","Adversarial\nSearch","Probabilistic\nReasoning","Explainable &\nEthical AI"]
cols=[BLUE,PURPLE,"#dc2626",GREEN,TEAL]; syms=["A*","{}","αβ","P()","XAI"]
iw=mw//5
for i in range(5):
    ix=C2+PD+i*iw+iw//2
    draw.ellipse([ix-14,ym+8,ix+14,ym+36],fill=cols[i])
    p.txt(ix,ym+22,syms[i],FTNB,WHITE,"mm")
    for j,ln in enumerate(labels[i].split("\n")):
        p.txt(ix,ym+42+j*14,ln,FTN,DGRAY,"mt")
ym+=ibh+mg

# Drawn diagrams section
p.rrect(C2+PD,ym,mw,210,5,fill=WHITE,outline=BDR,width=2)
p.txt(C2+PD+8,ym+6,"Visual Diagrams",FSMB,NAVY)
# Graph
p.txt(C2+PD+8,ym+28,"Weighted Graph:",FTN,GRAY)
p.draw_graph(C2+PD+60, ym+80, 1.2)
# Game tree
p.txt(C2+PD+mw//2+20,ym+28,"Minimax Tree:",FTN,GRAY)
p.draw_game_tree(C2+PD+mw//2+100, ym+65)
# Bayesian net
p.txt(C2+PD+8,ym+130,"Bayesian Network:",FTN,GRAY)
p.draw_bayesian(C2+PD+100, ym+155)

# ============ RIGHT COLUMN ============
y = TOP

# 5. OUTPUT SCREENS
y = p.sec_hdr(C3,y,CW,5,"OUTPUT SCREENS")
screens=[("Screen 1: Route Finding (A*)",["Path: A → I1 → I2 → I3 → I13 → H1","Cost: 21.30 | ETA: 3.2 min","Nodes Explored: 8","Status: OPTIMAL ✓"]),
         ("Screen 2: Algorithm Comparison",["BFS | Cost:24.50 | Explored:15","DFS | Cost:28.10 | Explored: 9","UCS | Cost:21.30 | Explored:12 ✓","A*  | Cost:21.30 | Explored: 8 ✓"]),
         ("Screen 3: CSP Multi-Dispatch",["EM-1: Cardiac → City General","EM-2: Trauma  → Trauma Center","EM-3: Fever   → Heart Care","Backtracks: 0 | Method: MRV+LCV"]),
         ("Screen 4: HMM Diagnosis",["Primary: Traffic Congestion 34%","Secondary: Peak Hour 28%","Viterbi: [TC, TC, PH, TC]","Risk: HIGH | Rec: Priority lanes"])]
sw=(CW-PD*3)//2; sh=145
obh=PD+2*(sh+PD)
p.rrect(C3,y,CW,obh,5,fill=WHITE,outline=BDR,width=2)
for i,(title,lines) in enumerate(screens):
    sx=C3+PD+(i%2)*(sw+PD); sy2=y+PD+(i//2)*(sh+PD)
    p.rrect(sx,sy2,sw,sh,5,fill="#0f172a")
    p.rrect(sx,sy2,sw,24,5,fill="#1e3a5f"); p.rect(sx+1,sy2+14,sw-2,11,fill="#1e3a5f")
    p.txt(sx+8,sy2+3,title,FTNB,GOLD)
    for j,line in enumerate(lines):
        p.txt(sx+8,sy2+28+j*26,line,FTN,"#10b981")
y+=obh+6

# 6. ADVANTAGES
y = p.sec_hdr(C3,y,CW,6,"ADVANTAGES")
advs=[("Efficient","Problem Solving",BLUE),("Dynamic","Scenario Handling",PURPLE),("Optimal","Decision Making",GREEN),
      ("Reliable &","Robust System","#dc2626"),("Probabilistic","Reasoning",TEAL),("Explainable","& Ethical AI",ORANGE)]
aw=(CW-PD*4)//3; ah=75; abh=PD+2*(ah+PD)
p.rrect(C3,y,CW,abh,5,fill=WHITE,outline=BDR,width=2)
syms2=["⚡","↻","◎","▣","≈","✓"]
for i,(t1,t2,col) in enumerate(advs):
    ax=C3+PD+(i%3)*(aw+PD); ay=y+PD+(i//3)*(ah+PD)
    p.rrect(ax,ay,aw,ah,5,fill="#f0f9ff",outline="#bae6fd",width=2)
    draw.ellipse([ax+aw//2-14,ay+6,ax+aw//2+14,ay+34],fill=col)
    p.txt(ax+aw//2,ay+20,syms2[i],FTNB,WHITE,"mm")
    p.txt(ax+aw//2,ay+42,t1,FSMB,NAVY,"mt")
    p.txt(ax+aw//2,ay+58,t2,FTN,GRAY,"mt")
y+=abh+6

# 10. PROJECT MODULES
y = p.sec_hdr(C3,y,CW,10,"PROJECT MODULES (Python Files)")
files=["pathfinding.py","csp_solver.py","adversarial_search.py","hmm_reasoning.py",
       "bayesian_network.py","city_graph.py","heuristics.py","traffic_manager.py",
       "hospital_selector.py","obstacle_handler.py","gui.py","simulation.py","peas.py","main.py"]
fbh=PD+((len(files)+1)//2)*22
p.rrect(C3,y,CW,fbh,5,fill=WHITE,outline=BDR,width=2)
for i,f in enumerate(files):
    fx=C3+PD+(i%2)*(CW//2); fy=y+PD+(i//2)*22
    p.txt(fx,fy,f"•  {f}",FTN,"#334155")
y+=fbh+6

# 11. PROJECT IMAGE (city map drawn)
y = p.sec_hdr(C3,y,CW,11,"PROJECT VISUALIZATION")
remaining=H-FTR-8-y
p.rrect(C3,y,CW,remaining,5,fill="#0f172a",outline=BDR,width=2)
# Draw a city map visualization
import random; random.seed(42)
nodes_map={}
nx_start=C3+40; ny_start=y+30
grid_cols=6; grid_rows=4
for r in range(grid_rows):
    for c in range(grid_cols):
        nid=f"I{r*grid_cols+c+1}"
        nx2=nx_start+c*(CW-80)//grid_cols+random.randint(-10,10)
        ny2=ny_start+r*(remaining-60)//grid_rows+random.randint(-10,10)
        nodes_map[nid]=(nx2,ny2)
# Draw edges
for r in range(grid_rows):
    for c in range(grid_cols):
        nid=f"I{r*grid_cols+c+1}"
        if c<grid_cols-1:
            nid2=f"I{r*grid_cols+c+2}"
            tc=random.choice(["#22c55e","#eab308","#ef4444","#22c55e"])
            draw.line([nodes_map[nid],nodes_map[nid2]],fill=tc,width=2)
        if r<grid_rows-1:
            nid2=f"I{(r+1)*grid_cols+c+1}"
            tc=random.choice(["#22c55e","#eab308","#ef4444","#22c55e"])
            draw.line([nodes_map[nid],nodes_map[nid2]],fill=tc,width=2)
# Highlight optimal path
path_nodes=["I1","I2","I3","I9","I15","I21"]
for i in range(len(path_nodes)-1):
    if path_nodes[i] in nodes_map and path_nodes[i+1] in nodes_map:
        draw.line([nodes_map[path_nodes[i]],nodes_map[path_nodes[i+1]]],fill="#00ff88",width=4)
# Draw nodes
for nid,(nx2,ny2) in nodes_map.items():
    col="#1e40af"
    if nid in ["I1"]: col="#22c55e"  # start
    elif nid in ["I21","I18"]: col="#ef4444"  # hospitals
    elif nid in path_nodes: col="#06b6d4"
    draw.ellipse([nx2-8,ny2-8,nx2+8,ny2+8],fill=col,outline=WHITE,width=1)
# Labels
p.txt(C3+PD,y+remaining-30,"■ Start  ■ Hospital  ■ Route  ■ Intersection",FTN,"#94a3b8")
p.txt(C3+PD,y+remaining-16,"■ Low Traffic  ■ Medium  ■ High",FTN,"#94a3b8")

# ============ FOOTER ============
p.rect(0,H-FTR,W,FTR,fill=NAVY); p.rect(0,H-FTR-4,W,4,fill=RED)
p.txt(M,H-FTR+16,"Department of  ________________________",FSMB,"#94a3b8")
p.txt(W//2,H-FTR+16,"Academic Year: 2025 — 2026",FSMB,WHITE,"mt")
p.txt(W-M,H-FTR+16,"Building Intelligent Systems for a Better Tomorrow",FSMB,"#94a3b8","rt")

# ============ SAVE ============
out=os.path.join(BASE,"poster_output_v2.png")
img.save(out,"PNG",dpi=(200,200))
print(f"\n  Poster saved to: {out}")
print(f"  Size: {W}x{H} pixels — Clean, all Pillow-drawn!")
print("  Done!")
