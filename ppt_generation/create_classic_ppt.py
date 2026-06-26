"""Classic light-theme PPT — white bg, blue accents, clean professional look."""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
import os

IMG = os.path.dirname(os.path.abspath(__file__))
W = RGBColor(0xFF,0xFF,0xFF); BG = RGBColor(0xF8,0xFA,0xFC)
BLUE = RGBColor(0x1E,0x40,0xAF); LBLUE = RGBColor(0x25,0x63,0xEB)
DARK = RGBColor(0x1E,0x29,0x3B); GREY = RGBColor(0x64,0x74,0x8B)
NAVY = RGBColor(0x0F,0x17,0x2A); TEAL = RGBColor(0x0D,0x94,0x88)
RED = RGBColor(0xDC,0x26,0x26); GREEN = RGBColor(0x05,0x96,0x69)

prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
T = 14

def bg(s,c=BG):
    f=s.background.fill; f.solid(); f.fore_color.rgb=c
def tx(s,l,t,w,h,txt,sz=14,c=DARK,b=False,a=PP_ALIGN.LEFT):
    tb=s.shapes.add_textbox(Inches(l),Inches(t),Inches(w),Inches(h)); tf=tb.text_frame; tf.word_wrap=True
    p=tf.paragraphs[0]; p.text=txt; p.font.size=Pt(sz); p.font.color.rgb=c; p.font.bold=b; p.alignment=a; return tb
def card(s,l,t,w,h,c=W):
    sh=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(l),Inches(t),Inches(w),Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb=c; sh.line.color.rgb=RGBColor(0xE2,0xE8,0xF0); return sh
def bar(s,l,t,w,h=0.06,c=BLUE):
    sh=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(l),Inches(t),Inches(w),Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb=c; sh.line.fill.background(); return sh
def bul(s,l,t,w,h,items,sz=13,c=DARK,title=None,tc=BLUE,tsz=17):
    tb=s.shapes.add_textbox(Inches(l),Inches(t),Inches(w),Inches(h)); tf=tb.text_frame; tf.word_wrap=True
    if title:
        p=tf.paragraphs[0]; p.text=title; p.font.size=Pt(tsz); p.font.color.rgb=tc; p.font.bold=True; p.space_after=Pt(10)
    for i,item in enumerate(items):
        p=tf.add_paragraph() if (i>0 or title) else tf.paragraphs[0]
        if item.startswith(">>"):
            p.text="    "+item[2:]; p.font.size=Pt(sz-1); p.font.color.rgb=GREY
        elif item=="": p.text=""; p.font.size=Pt(4)
        else: p.text=item; p.font.size=Pt(sz); p.font.color.rgb=c
        p.space_after=Pt(4)
    return tb
def im(s,name,l,t,w,h):
    p=os.path.join(IMG,name)
    try: s.shapes.add_picture(p,Inches(l),Inches(t),Inches(w),Inches(h))
    except: pass
def foot(s,n):
    bar(s,0,7.4,13.333*n/T,0.1,BLUE); tx(s,11.5,7.0,1.5,0.4,f"{n}/{T}",11,GREY,False,PP_ALIGN.RIGHT)
def head(s,title,sub,n):
    bg(s); bar(s,0,0,13.333,0.08); tx(s,0.8,0.25,10,0.6,title,36,NAVY,True); tx(s,0.8,0.85,10,0.4,sub,14,GREY); foot(s,n)

# S1: HERO
s=prs.slides.add_slide(prs.slide_layouts[6]); bg(s,NAVY)
tx(s,1.2,1.5,7,0.8,"INTELLIGENT",52,W,True)
tx(s,1.2,2.4,7,0.7,"AMBULANCE ROUTING SYSTEM",40,RGBColor(0x93,0xC5,0xFD),True)
bar(s,1.2,3.3,3.5,0.06,RGBColor(0x93,0xC5,0xFD))
tx(s,1.2,3.6,6,0.5,"AI-Powered Emergency Route Optimization",18,RGBColor(0xCB,0xD5,0xE1))
tx(s,1.2,4.2,6,0.4,"Search | CSP with MRV | Adversarial | HMM | Bayesian",13,RGBColor(0x94,0xA3,0xB8))
im(s,"img_hero.png",7.8,1.0,5.0,5.0); foot(s,1)

# S2: PEAS
s=prs.slides.add_slide(prs.slide_layouts[6]); head(s,"PEAS Analysis","Module 1 | Agent Design Framework",2)
peas=[("Performance",BLUE,["Minimize route cost & response time","Maximize patient survival rate","Satisfy all constraints","Minimize nodes explored"]),
      ("Environment",TEAL,["27-node city graph, 43 edges","7 node types, dynamic traffic","Road blockages & one-way roads","5 hospitals with bed/ICU"]),
      ("Actuators",GREEN,["Route Planner (optimal paths)","Hospital Dispatcher (CSP)","Speed adjustment by priority","Rerouting on obstacles"]),
      ("Sensors",RED,["Traffic levels (1-5)","Road condition (0.0-1.0)","Hospital capacity tracker","Patient condition classifier"])]
for i,(title,clr,items) in enumerate(peas):
    col=i%2; row=i//2; px=0.5+col*6.3; py=1.4+row*2.9
    card(s,px,py,6.0,2.7); bar(s,px,py,6.0,0.06,clr); bul(s,px+0.3,py+0.2,5.4,2.3,items,13,DARK,title,clr)

# S3: SEARCH
s=prs.slides.add_slide(prs.slide_layouts[6]); head(s,"Search Algorithms","Module 2 | 5 Pathfinding Algorithms",3)
algos=[("BFS","Queue FIFO | Complete",GREY),("DFS","Stack LIFO | Fast",GREY),("UCS","Priority Q | OPTIMAL",TEAL),("Greedy","h(n) only | Fast",GREY),("A*","f=g+h | OPTIMAL+FAST",BLUE)]
x=0.3
for nm,desc,clr in algos:
    c=NAVY if nm=="A*" else W; tc=W if nm=="A*" else DARK
    card(s,x,1.4,2.45,1.6,c); tx(s,x+0.15,1.5,2.1,0.4,nm,24,tc,True); tx(s,x+0.15,2.0,2.1,0.6,desc,11,RGBColor(0xBF,0xDB,0xFE) if nm=="A*" else GREY)
    x+=2.58
card(s,0.4,3.3,8.0,3.8); bul(s,0.8,3.5,7.2,3.4,["A* is primary algorithm, UCS is fallback","Automatic pruning of blocked/high-traffic edges","PathResult: path, cost, nodes explored, time","","Example: A -> I1 -> I4 -> I7 -> I10 -> H3",">>Cost: 14.4 | Nodes explored: 9"],13,DARK,"Execution",BLUE)
im(s,"img_search.png",8.7,3.2,4.2,3.8)

# S4: HEURISTICS
s=prs.slides.add_slide(prs.slide_layouts[6]); head(s,"Heuristic Design","Module 2 (cont.) | 4 Functions Combined for A*",4)
heurs=[("Traffic-Aware","h = dist x traffic_factor",GREY),("Emergency Priority","h = dist x priority_weight",GREY),("Road Quality","h = dist x condition_factor",GREY),("COMBINED","h = dist x traffic x condition x priority",BLUE)]
y=1.4
for nm,formula,clr in heurs:
    c=NAVY if nm=="COMBINED" else W; tc=W if nm=="COMBINED" else DARK
    card(s,0.5,y,8.0,1.1,c); tx(s,0.8,y+0.15,2.5,0.35,nm,16,tc,True); tx(s,3.5,y+0.15,4.5,0.35,formula,12,RGBColor(0xBF,0xDB,0xFE) if nm=="COMBINED" else GREY)
    y+=1.3
im(s,"img_heuristic.png",8.8,1.4,4.1,5.4)

# S5: CSP
s=prs.slides.add_slide(prs.slide_layouts[6]); head(s,"CSP Engine","Module 3 | MRV + LCV + Local Search + SAT",5)
card(s,0.5,1.4,6.0,2.4); bul(s,0.8,1.6,5.4,2.0,["Variables: Emergency calls (E1-E5)","Domains: Reachable hospitals per emergency","Goal: Assign each to one hospital","Satisfy ALL 7 constraints"],13,DARK,"CSP Formulation",BLUE)
card(s,6.8,1.4,6.1,2.4); bar(s,6.8,1.4,6.1,0.06,RED); bul(s,7.1,1.6,5.5,2.0,["1. Bed Capacity  2. ICU Available","3. No-Entry Zones  4. Restricted","5. Road Closures  6. One-Way Roads","7. Max Distance (Critical<50)"],13,DARK,"7 Hard Constraints",RED)
card(s,0.5,4.1,4.0,3.0); bul(s,0.8,4.3,3.4,2.6,["Pick emergency with FEWEST","valid hospitals (fail-first)","Tie-break: Degree Heuristic"],13,DARK,"MRV Heuristic",BLUE)
card(s,4.8,4.1,4.0,3.0); bul(s,5.1,4.3,3.4,2.6,["Try hospital removing FEWEST","options for others","Max remaining flexibility"],13,DARK,"LCV Ordering",TEAL)
im(s,"img_csp.png",9.1,4.0,3.8,3.1)

# S6: BACKTRACKING
s=prs.slides.add_slide(prs.slide_layouts[6]); head(s,"Backtracking & Forward Checking","Module 3 (cont.) | Full CSP Solving Pipeline",6)
card(s,0.5,1.4,6.0,5.5); bul(s,0.9,1.6,5.2,5.1,["1. All assigned? -> SOLUTION","2. MRV picks most constrained","3. LCV orders hospitals","4. For each hospital:",">>Check ALL 7 constraints",">>Valid: assign + forward check",">>Fails: BACKTRACK + restore","","Example Run:",">>E1 -> Trauma Center (14.4)",">>E3 -> Trauma Center (11.5)",">>All 5 assigned, 0 backtracks!"],13,DARK,"Algorithm Steps",BLUE)
card(s,6.8,1.4,6.1,2.5); bar(s,6.8,1.4,6.1,0.06,RED); bul(s,7.1,1.6,5.5,2.1,["E1 x H2 [ICU_CAPACITY] - full","E3 x H1 [NO_ENTRY] - blocked","E1 x H4 [RESTRICTED] - school zone","Every rejection logged"],13,DARK,"Constraint Log",RED)
im(s,"img_backtrack.png",6.8,4.1,6.1,2.9)

# S7: LOCAL SEARCH + SAT
s=prs.slides.add_slide(prs.slide_layouts[6]); head(s,"Local Search CSP & SAT","Module 3 (cont.) | Alternative Solving Methods",7)
card(s,0.5,1.4,6.0,5.5); bul(s,0.8,1.6,5.4,5.1,["Start with random complete assignment","Find variables with violations","Min-Conflicts: reassign to value with",">>fewest conflicts (hill climbing)","Repeat until no conflicts remain","","Pros: Very fast for large problems","Cons: Not complete (may get stuck)","Faster than backtracking for 100+ calls"],13,DARK,"Local Search (Min-Conflicts)",BLUE)
card(s,6.8,1.4,6.1,5.5); bar(s,6.8,1.4,6.1,0.06,TEAL); bul(s,7.1,1.6,5.5,5.1,["Convert CSP to Boolean Satisfiability","Variables: x(emergency, hospital) = T/F","","Clause Types (CNF form):",">>At-Least-One: each call -> 1+ hospital",">>At-Most-One: each call -> max 1",">>Capacity: hospital bed/ICU limits","","DPLL-like satisfiability check","Result: SATISFIABLE or UNSATISFIABLE"],13,DARK,"SAT (Satisfiability)",TEAL)

# S8: ADVERSARIAL
s=prs.slides.add_slide(prs.slide_layouts[6]); head(s,"Adversarial Search","Module 4 | Minimax, Alpha-Beta, Expectimax, Multi-Agent",8)
card(s,0.5,1.4,4.0,2.5); bul(s,0.8,1.6,3.4,2.1,["MAX = Ambulance (min cost)","MIN = Traffic (max delay)","Game tree with depth limit","Eval function at leaves"],13,DARK,"Minimax",BLUE)
card(s,4.7,1.4,4.0,2.5); bar(s,4.7,1.4,4.0,0.06,RED); bul(s,5.0,1.6,3.4,2.1,["Prunes: alpha >= beta","Same result, fewer nodes","40-60% node reduction","Alpha=best MAX, Beta=best MIN"],13,DARK,"Alpha-Beta Pruning",RED)
card(s,8.9,1.4,4.0,2.5); bul(s,9.2,1.6,3.4,2.1,["MIN replaced by CHANCE","Expected value (probabilistic)","70% no change, 20% +1, 10% +2","More realistic than Minimax"],13,DARK,"Expectimax",TEAL)
card(s,0.5,4.2,6.0,2.8); bul(s,0.8,4.4,5.4,2.4,["Multiple ambulances compete for routes","Each agent = MAX player with own goal","Agent 1's move affects Agent 2's traffic","Critical patients: aggressive eval fn","Depth-limited comparison: depth 2,3,4,5"],13,DARK,"Multi-Agent & Depth-Limited",BLUE)
im(s,"img_adversarial.png",6.8,4.1,6.1,2.9)

# S9: HMM
s=prs.slides.add_slide(prs.slide_layouts[6]); head(s,"Hidden Markov Model","Module 5 | HMM Bottleneck Diagnosis",9)
card(s,0.5,1.4,6.0,2.4); bul(s,0.8,1.6,5.4,2.0,["6 Hidden States (delay causes):",">>Peak Hour, Bad Weather, Delay in Route",">>Traffic Congestion, Patient Condition, Accident","4 Observations: Time, Day, Traffic, Weather"],13,DARK,"HMM Structure",BLUE)
card(s,6.8,1.4,6.1,2.4); bar(s,6.8,1.4,6.1,0.06,TEAL); bul(s,7.1,1.6,5.5,2.0,["Forward Algorithm: P(state | obs)","Viterbi: most-likely state sequence","Posterior Decoding: marginal probs","Route Delay Probability per segment"],13,DARK,"3 HMM Algorithms",TEAL)
card(s,0.5,4.1,6.0,2.9); bul(s,0.8,4.3,5.4,2.5,["Example: Morning + Weekday + High + Clear",">>Traffic Congestion: 31.8%",">>Peak Hour: 28.8%",">>Delay in Route: 16.3%","Recommendation: Use priority lanes"],13,DARK,"Diagnosis Example",BLUE)
im(s,"img_hmm.png",6.8,4.0,6.1,3.0)

# S10: HMM TABLES
s=prs.slides.add_slide(prs.slide_layouts[6]); head(s,"HMM Probability Tables","Module 5 (cont.) | Transition & Emission Matrices",10)
card(s,0.5,1.4,6.0,2.8); bar(s,0.5,1.4,6.0,0.06,BLUE); bul(s,0.8,1.6,5.4,2.4,["pi (Initial): TrafficCong=0.30, Peak=0.25","A (Transition): self-loops 0.45-0.60",">>PeakHour -> PeakHour: 0.50",">>PeakHour -> TrafficCong: 0.25",">>Accident -> TrafficCong: 0.20"],13,DARK,"HMM Parameters",BLUE)
card(s,6.8,1.4,6.1,2.8); bul(s,7.1,1.6,5.5,2.4,["B (Emission): P(obs | state)",">>PeakHour emits Evening: 0.40",">>PeakHour emits High traffic: 0.50",">>BadWeather emits Rain: 0.45",">>Accident emits Severe: 0.50"],13,DARK,"Emission Probs (B)",TEAL)
card(s,0.5,4.5,12.4,2.4); bul(s,0.8,4.7,11.8,2.0,["Route Delay Analysis: per-segment delay probability using edge traffic + road condition",">>Maps edge properties to HMM observations, runs posterior decoding",">>Risk levels: LOW (<40%), MEDIUM (40-70%), HIGH (>70%)","Actionable recommendations generated for each diagnosed cause"],13,DARK,"Inference & Explainability",BLUE)

# S11: BAYES
s=prs.slides.add_slide(prs.slide_layouts[6]); head(s,"Bayesian Reasoning","Module 5 (cont.) | Bayes Rule + Bayesian Network",11)
card(s,0.5,1.4,6.0,2.8); bul(s,0.8,1.6,5.4,2.4,["P(A|B) = P(B|A) * P(A) / P(B)","6 delay causes as hypotheses","3 evidence types: traffic, rain, time","Posterior = normalized likelihood x prior","Example: High traffic + Morning",">>Result: Peak Hour (42%)"],13,DARK,"Bayes' Rule",BLUE)
card(s,6.8,1.4,6.1,2.8); bar(s,6.8,1.4,6.1,0.06,TEAL); bul(s,7.1,1.6,5.5,2.4,["DAG: Weather -> Traffic <- TimeOfDay","Traffic + Accident -> DelayCause","CPT (Conditional Probability Tables)","Marginalization over hidden variables","Example: Rain + Morning + No Accident",">>Result: Traffic Congestion (35%)"],13,DARK,"Bayesian Network",TEAL)
im(s,"img_bayesian.png",0.5,4.5,5.5,2.5)
card(s,6.3,4.5,6.6,2.5); bul(s,6.6,4.7,6.0,2.1,["Bayes Rule: direct posterior computation","Bayesian Net: structured probabilistic DAG","Both complement HMM for full Module 5","All 3 handle uncertainty in routing"],13,DARK,"Why All Three?",BLUE)

# S12: ARCHITECTURE
s=prs.slides.add_slide(prs.slide_layouts[6]); head(s,"System Architecture","15 Python Modules | Complete Implementation",12)
mods=[("city_graph.py","27 nodes, 43 edges"),("pathfinding.py","BFS DFS UCS GBFS A*"),("heuristics.py","4 combined heuristics"),("traffic_manager.py","7 traffic scenarios"),
      ("emergency_decision.py","3 priority triage"),("obstacle_handler.py","5 obstacle types"),("hospital_selector.py","Weighted scoring"),("csp_solver.py","MRV+LCV+LocalSearch+SAT"),
      ("hmm_reasoning.py","HMM bottleneck"),("adversarial_search.py","Minimax/AlphaBeta"),("bayesian_network.py","Bayes+BayesNet"),("peas.py","PEAS+DataStructures"),
      ("simulation.py","Console animation"),("gui.py","Tkinter interactive"),("main.py","Entry point")]
for i,(nm,desc) in enumerate(mods):
    col=i%5; row=i//5; px=0.4+col*2.55; py=1.4+row*1.9
    c=NAVY if i in[1,7,9,10] else W; tc=W if c==NAVY else DARK
    card(s,px,py,2.4,1.7,c); tx(s,px+0.1,py+0.15,2.2,0.3,nm,11,tc,True); tx(s,px+0.1,py+0.6,2.2,0.8,desc,10,RGBColor(0xBF,0xDB,0xFE) if c==NAVY else GREY)

# S13: RESULTS
s=prs.slides.add_slide(prs.slide_layouts[6]); head(s,"Results & Performance","Algorithm Comparison & CSP Dispatch Results",13)
card(s,0.5,1.4,6.0,5.5); bul(s,0.9,1.6,5.2,5.1,["Route: Ambulance -> Trauma Center","","BFS   Cost=19.4  Nodes=15  NOT optimal","DFS   Cost=25.1  Nodes=8   NOT optimal","UCS   Cost=14.4  Nodes=12  OPTIMAL","GBFS  Cost=17.5  Nodes=8   NOT optimal","A*    Cost=14.4  Nodes=9   OPTIMAL","","A* explores 40% fewer nodes than BFS","while finding optimal path."],13,DARK,"Algorithm Comparison",BLUE)
card(s,6.8,1.4,6.1,2.8); bar(s,6.8,1.4,6.1,0.06,GREEN); bul(s,7.1,1.6,5.5,2.4,["E1 CRITICAL -> Trauma   14.4","E2 SERIOUS  -> Trauma    8.8","E3 CRITICAL -> Trauma   11.5","E4 STABLE   -> Children  9.7","E5 SERIOUS  -> Trauma    7.5"],13,DARK,"CSP Dispatch (5 Emergencies)",GREEN)
card(s,6.8,4.5,6.1,2.4); bul(s,7.1,4.7,5.5,2.0,["Nodes explored: 5","Backtracks: 0","All 7 constraints satisfied!","MRV + LCV: instant solution"],13,DARK,"CSP Performance",BLUE)

# S14: THANK YOU
s=prs.slides.add_slide(prs.slide_layouts[6]); bg(s,NAVY)
tx(s,1,2.5,11,0.8,"Thank You",48,W,True,PP_ALIGN.CENTER)
bar(s,5,3.5,3.333,0.06,RGBColor(0x93,0xC5,0xFD))
tx(s,1,3.8,11,0.5,"Intelligent Ambulance Routing System",18,RGBColor(0xCB,0xD5,0xE1),False,PP_ALIGN.CENTER)
tx(s,1,4.5,11,0.4,"Module 1: PEAS | Module 2: Search | Module 3: CSP | Module 4: Adversarial | Module 5: HMM+Bayes",12,RGBColor(0x94,0xA3,0xB8),False,PP_ALIGN.CENTER)
foot(s,14)

out = r"c:\PYTHON\AmbulanceRoutingSystem\Ambulance_Routing_PPT_v5_classic.pptx"
prs.save(out)
print(f"Classic light PPT saved: {out}")
print(f"{T} slides | Light theme | Blue accents")
