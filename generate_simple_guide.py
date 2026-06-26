"""Generate Word doc with WHAT, WHY, and HOW speaking notes for Modules 3, 4, 5."""
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(12)

def heading(text, level=1):
    h = doc.add_heading(text, level=level)
    for r in h.runs: r.font.color.rgb = RGBColor(0x1E,0x40,0xAF)

def section_label(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.color.rgb = RGBColor(0xDC,0x26,0x26) # Red

def say(text):
    p = doc.add_paragraph()
    p.add_run(text)

# ═══ TITLE ═══
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('\nModules 3, 4 & 5 - Simplified Explanation Guide\n')
r.bold = True; r.font.size = Pt(20); r.font.color.rgb = RGBColor(0x1E,0x40,0xAF)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('(Focus on WHAT it is, WHY we used it, and HOW we built it)')
r.font.size = Pt(12); r.font.color.rgb = RGBColor(0x64,0x74,0x8B)
doc.add_page_break()

# ═══════════════════════════════════════
# MODULE 3
# ═══════════════════════════════════════
heading('MODULE 3: Constraint Satisfaction Problem (CSP)')

section_label("WHAT IS IT?")
say("CSP is a mathematical approach to finding a solution that satisfies a strict set of rules. Instead of just finding a path from A to B, we are assigning multiple variables to multiple targets at the exact same time, making sure no rules are broken.")

section_label("WHY DID WE USE IT?")
say("In the real world, emergencies don't happen one at a time. If 5 emergencies happen at once, we can't just send everyone to the nearest hospital. That hospital might run out of beds or ICU units! We used CSP because we needed a way to dispatch multiple ambulances simultaneously while respecting hard limits, like hospital capacities and critical patient distance limits.")

section_label("HOW DID WE IMPLEMENT IT?")
say("We built three different ways to solve this:")
say("1. Backtracking with Heuristics: We framed emergencies as 'Variables' and hospitals as 'Domains'. To solve it fast, we used MRV (pick the emergency with the fewest hospital options first so we don't get stuck later) and LCV (assign the hospital that leaves the most options open for other patients).")
say("2. Local Search (Min-Conflicts): For huge scenarios (like 100+ emergencies), backtracking is too slow. So we implemented Local Search. It randomly assigns everyone, finds out who is breaking a rule, and fixes them one by one. It's incredibly fast.")
say("3. SAT (Boolean Satisfiability): We also converted our dispatch rules into True/False logic gates (like 'Emergency 1 MUST go to exactly ONE hospital'). This lets us use a SAT solver to instantly mathematically prove if a safe dispatch plan is even possible before we waste time trying to find it.")

doc.add_page_break()

# ═══════════════════════════════════════
# MODULE 4
# ═══════════════════════════════════════
heading('MODULE 4: Adversarial Search (Game Theory)')

section_label("WHAT IS IT?")
say("Adversarial search treats our routing problem like a board game played against an opponent. We try to make the best moves to win, while the opponent tries to make the best moves to make us lose.")

section_label("WHY DID WE USE IT?")
say("When an ambulance is on the road, the environment isn't static. Traffic jams form, accidents happen, and roads close. By treating the 'Environment' as an opponent that is actively trying to delay the ambulance, our routing system learns to make highly robust, defensive routing choices. It prepares for the worst-case scenario.")

section_label("HOW DID WE IMPLEMENT IT?")
say("We used three main Game Theory algorithms:")
say("1. Minimax: The Ambulance is the 'MAX' player trying to minimize travel time. The Traffic/Environment is the 'MIN' player trying to maximize delay. The algorithm looks ahead several moves and picks the route that survives the worst possible traffic conditions.")
say("2. Alpha-Beta Pruning: Minimax looks at too many impossible futures, making it slow. We added Alpha-Beta pruning, which acts like a smart shortcut. If it sees a path is definitely worse than one we already found, it completely ignores it. This cut our search time in half without changing the final route.")
say("3. Expectimax & Multi-Agent: Since traffic isn't actually 'evil'—it's just random—we used Expectimax to replace the enemy with 'Chance nodes' (probabilities). We also added Multi-Agent reasoning, so if two ambulances are dispatched, they realize that taking the same road will cause a traffic jam, and they naturally choose different routes.")

doc.add_page_break()

# ═══════════════════════════════════════
# MODULE 5
# ═══════════════════════════════════════
heading('MODULE 5: Reasoning Under Uncertainty')

section_label("WHAT IS IT?")
say("This module is about dealing with incomplete information. It uses probability to guess what is happening in the real world when we can't see the full picture.")

section_label("WHY DID WE USE IT?")
say("If an ambulance hits unexpected severe traffic, we need to know WHY. Is it just normal rush hour? Did it start raining? Or is there a major car crash ahead? If it's just rush hour, we might stay on the road. If it's a crash, the road might be blocked for hours, and we need to reroute immediately. We used these models to diagnose the hidden causes of delays based only on the clues we have.")

section_label("HOW DID WE IMPLEMENT IT?")
say("We used three probabilistic models:")
say("1. Hidden Markov Models (HMM): We built an HMM where the 'Hidden States' are the real causes (like an Accident) and the 'Observations' are the clues (like time of day, or slow traffic). The HMM tracks how these causes evolve over time, predicting if a delay will get worse or clear up.")
say("2. Bayesian Network: We built a visual graph (a DAG) showing cause and effect. 'Weather' affects 'Traffic', and 'Traffic' causes 'Delay'. We use conditional probability tables to calculate the exact percentage risk of a delay on any given road.")
say("3. Bayes' Rule: We implemented the core Bayes mathematical formula. If we observe high traffic, it lets us take our initial guess (the prior) and update it based on the new evidence, instantly giving us the probability that a specific event, like a road closure, has occurred.")

# ═══ SAVE ═══
out = r'c:\PYTHON\AmbulanceRoutingSystem\Modules_3_4_5_Simple_Explanation.docx'
doc.save(out)
print(f'Document saved: {out}')
