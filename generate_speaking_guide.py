"""Generate Word doc with slide-by-slide speaking notes for Modules 3, 4, 5."""
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(11)

def heading(text, level=1):
    h = doc.add_heading(text, level=level)
    for r in h.runs: r.font.color.rgb = RGBColor(0x1E,0x40,0xAF)

def say(text):
    p = doc.add_paragraph()
    r = p.add_run("SAY: ")
    r.bold = True; r.font.color.rgb = RGBColor(0xDC,0x26,0x26)
    p.add_run(text)

def point(text):
    doc.add_paragraph(text, style='List Bullet')

# ═══ TITLE ═══
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('\nModules 3, 4 & 5 - Slide-by-Slide Speaking Guide\n')
r.bold = True; r.font.size = Pt(22); r.font.color.rgb = RGBColor(0x1E,0x40,0xAF)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Intelligent Ambulance Routing System')
r.font.size = Pt(14); r.font.color.rgb = RGBColor(0x64,0x74,0x8B)
doc.add_page_break()

# ═══════════════════════════════════════
# MODULE 3
# ═══════════════════════════════════════
heading('MODULE 3 - Constraint Satisfaction Problem (CSP)')
doc.add_paragraph(
    'Module 3 covers how we assign multiple simultaneous emergency calls to hospitals '
    'using CSP techniques. This is spread across 3 slides in the PPT.'
)

# --- SLIDE 5 ---
heading('Slide 5: CSP Engine (MRV + LCV)', 2)
say(
    '"Now let me explain Module 3 - the Constraint Satisfaction Problem. '
    'Imagine 5 emergency calls come in at the same time. Each patient needs to be '
    'sent to a hospital. But we cannot just send everyone to the nearest hospital - '
    'we have constraints to satisfy."'
)
doc.add_paragraph()
heading('What is CSP?', 3)
say(
    '"CSP stands for Constraint Satisfaction Problem. It has three parts: '
    'Variables, Domains, and Constraints. In our system, the Variables are the '
    'emergency calls - E1, E2, E3, E4, E5. The Domain for each variable is the '
    'list of hospitals that emergency can reach. And the Constraints are the rules '
    'that must be satisfied for a valid assignment."'
)
doc.add_paragraph()
heading('The 7 Hard Constraints', 3)
say('"We have 7 hard constraints that MUST be satisfied:"')
point('1. Bed Capacity - The hospital must have available beds')
point('2. ICU Available - Critical patients MUST have ICU beds')
point('3. No-Entry Zones - The route must not pass through construction sites')
point('4. Restricted Zones - Critical patients cannot go through school zones')
point('5. Road Closures - The route must not use blocked roads')
point('6. One-Way Roads - Must respect road direction')
point('7. Maximum Distance - Critical patients must be within 50 cost units, Serious within 80')
say(
    '"If even ONE constraint is violated, that assignment is rejected. '
    'This is what makes it a hard constraint - there is no flexibility."'
)
doc.add_paragraph()
heading('MRV Heuristic (Minimum Remaining Values)', 3)
say(
    '"To solve the CSP efficiently, we use the MRV heuristic. MRV stands for '
    'Minimum Remaining Values. The idea is simple: pick the emergency that has the '
    'FEWEST valid hospital options first. Why? Because if an emergency has only 1 '
    'valid hospital, we should assign it immediately before that option gets taken '
    'by another emergency. This is called the fail-first strategy - by handling the '
    'most constrained variable first, we detect failures early and avoid wasting time."'
)
doc.add_paragraph()
heading('LCV Ordering (Least Constraining Value)', 3)
say(
    '"Once we pick which emergency to assign using MRV, we need to decide which '
    'hospital to try first. LCV - Least Constraining Value - says: try the hospital '
    'that removes the FEWEST options for the remaining emergencies. This maximizes '
    'flexibility for future assignments. For example, if Hospital H1 is the only option '
    'for another emergency, we should NOT assign the current emergency to H1 - we should '
    'try H2 or H3 first."'
)

doc.add_page_break()

# --- SLIDE 6 ---
heading('Slide 6: Backtracking & Forward Checking', 2)
say(
    '"Now let me explain how the CSP solver actually works step by step."'
)
doc.add_paragraph()
heading('Algorithm Steps', 3)
say('"The algorithm follows these steps:"')
point('Step 1: Check if all emergencies are assigned. If yes, we have a SOLUTION.')
point('Step 2: Use MRV to pick the most constrained emergency (fewest valid hospitals).')
point('Step 3: Use LCV to order the hospitals for that emergency.')
point('Step 4: For each hospital in LCV order:')
point('   - Check ALL 7 constraints')
point('   - If valid: assign it and do FORWARD CHECKING')
point('   - If fails: BACKTRACK - undo the assignment and try next hospital')
doc.add_paragraph()
heading('What is Forward Checking?', 3)
say(
    '"Forward checking is a pruning technique. After we assign an emergency to a hospital, '
    'we immediately check what happens to the other emergencies. We reduce the bed count '
    'and ICU count of that hospital. If any other emergency now has ZERO valid hospitals '
    'left, we know this assignment will fail - so we backtrack immediately instead of '
    'continuing. This saves a lot of time."'
)
doc.add_paragraph()
heading('What is Backtracking?', 3)
say(
    '"Backtracking means: if we reach a dead end where no hospital works for an emergency, '
    'we go BACK to the previous assignment and try a different hospital. We restore the '
    'hospital capacity that was used and try the next option. In our example with 5 '
    'emergencies, the solver found a solution with 0 backtracks - meaning MRV and LCV '
    'were so effective that the first attempt worked!"'
)
doc.add_paragraph()
heading('Constraint Log', 3)
say(
    '"Every time a constraint is violated, we log it. For example: '
    'E1 x H2 rejected because of ICU_CAPACITY - the ICU is full. '
    'E3 x H1 rejected because of NO_ENTRY - the route passes through a construction zone. '
    'This makes our system fully explainable - we can tell exactly WHY a hospital was rejected."'
)

doc.add_page_break()

# --- SLIDE 7 ---
heading('Slide 7: Local Search CSP & SAT', 2)
say(
    '"Besides backtracking, we also implemented two alternative CSP solving methods: '
    'Local Search with Min-Conflicts, and SAT - Boolean Satisfiability."'
)
doc.add_paragraph()
heading('Local Search with Min-Conflicts', 3)
say(
    '"Local Search works differently from backtracking. Instead of building a solution '
    'one variable at a time, we start with a RANDOM complete assignment - just randomly '
    'assign every emergency to some hospital. Then we look for constraint violations. '
    'If emergency E1 is assigned to a hospital that is over capacity, that is a conflict."'
)
say(
    '"We then use the Min-Conflicts heuristic: pick a conflicted variable, and reassign it '
    'to the value that causes the FEWEST conflicts. This is like hill climbing - we keep '
    'improving until there are no conflicts left. The advantage is that it is very fast '
    'for large problems with 100+ emergencies. The disadvantage is that it is not complete - '
    'it might get stuck in a local minimum and never find a solution."'
)
doc.add_paragraph()
heading('SAT (Boolean Satisfiability)', 3)
say(
    '"SAT converts our CSP into a Boolean logic problem. Each possible assignment - '
    'like E1 to H1 - becomes a Boolean variable that is either True or False. '
    'Then we create logical clauses in CNF form - Conjunctive Normal Form."'
)
say('"We have three types of clauses:"')
point('At-Least-One: Each emergency must be assigned to at least one hospital. This is a clause like: x(E1,H1) OR x(E1,H2) OR x(E1,H3)')
point('At-Most-One: Each emergency goes to at most one hospital. This means: NOT x(E1,H1) OR NOT x(E1,H2) - they cannot both be true')
point('Capacity: A hospital cannot take more patients than it has beds. If H1 has 2 beds, we add clauses preventing 3+ assignments to H1')
say(
    '"We then check if the formula is SATISFIABLE - meaning all clauses can be true simultaneously. '
    'If yes, a valid assignment exists. If UNSATISFIABLE, no valid assignment is possible. '
    'We use a DPLL-like approach to find the satisfying assignment."'
)

doc.add_page_break()

# ═══════════════════════════════════════
# MODULE 4
# ═══════════════════════════════════════
heading('MODULE 4 - Decision Making in Adversarial Search')
doc.add_paragraph(
    'Module 4 frames the ambulance routing problem as a two-player game '
    'and applies game-theoretic AI techniques.'
)

# --- SLIDE 8 ---
heading('Slide 8: Adversarial Search', 2)
say(
    '"Module 4 is about Adversarial Search - treating routing as a GAME between two players. '
    'The MAX player is the Ambulance Dispatcher who wants to MINIMIZE travel cost. '
    'The MIN player is the Environment - traffic, weather, accidents - that wants to '
    'MAXIMIZE cost and cause delays."'
)
doc.add_paragraph()
heading('Minimax Algorithm', 3)
say(
    '"Minimax builds a game tree. At each level, the players alternate: '
    'the ambulance chooses which road to take (MAX), then the environment '
    'decides whether to increase traffic (MIN). The ambulance assumes the WORST case - '
    'that the environment will always pick the action that hurts the ambulance the most. '
    'At the leaves of the tree, we use an Evaluation Function that scores the state - '
    'how close to the hospital, how much traffic, road quality, total cost so far. '
    'Higher score is better for the ambulance."'
)
say(
    '"We use a Depth Limit because we cannot search the entire tree - it would be too large. '
    'We search 3-4 levels deep and use the evaluation function to estimate the rest."'
)
doc.add_paragraph()
heading('Alpha-Beta Pruning', 3)
say(
    '"Alpha-Beta Pruning is an optimization of Minimax. It gives the SAME answer but '
    'explores FEWER nodes. Alpha is the best score the MAX player can guarantee. '
    'Beta is the best score the MIN player can guarantee. If at any point alpha becomes '
    'greater than or equal to beta, we PRUNE that branch - we stop exploring because '
    'we know it cannot affect the final decision. In our tests, Alpha-Beta explores '
    '40 to 60 percent fewer nodes than plain Minimax while getting the exact same result."'
)
doc.add_paragraph()
heading('Expectimax (Stochastic Decision)', 3)
say(
    '"Expectimax is a variant where instead of a MIN player making adversarial moves, '
    'we have CHANCE nodes. Traffic changes are probabilistic: 70 percent chance of no change, '
    '20 percent chance of traffic increasing by 1, 10 percent chance of increasing by 2 '
    'due to an accident. Instead of taking the minimum at chance nodes, we compute the '
    'EXPECTED VALUE - the weighted average based on probabilities. This is more realistic '
    'than Minimax because traffic is not truly adversarial - it is random."'
)
doc.add_paragraph()
heading('Multi-Agent Reasoning', 3)
say(
    '"When multiple ambulances are active simultaneously, each ambulance is a separate '
    'MAX agent trying to optimize its own route. But they affect each other - when '
    'Ambulance 1 takes a road, it increases traffic on that road, affecting Ambulance 2. '
    'Critical patients get an aggressive evaluation function that prioritizes speed even more. '
    'We solve this by having agents take turns, and each agent uses Alpha-Beta to decide its move."'
)

doc.add_page_break()

# ═══════════════════════════════════════
# MODULE 5
# ═══════════════════════════════════════
heading('MODULE 5 - Reasoning Under Uncertainty')
doc.add_paragraph(
    'Module 5 handles situations where we do not have complete information. '
    'We use three techniques: HMM, Bayes Rule, and Bayesian Networks.'
)

# --- SLIDE 9 ---
heading('Slide 9: Hidden Markov Model', 2)
say(
    '"Module 5 is about reasoning under uncertainty. The key question is: '
    'WHY did a delay occur on the ambulance route? We can observe things like traffic level '
    'and weather, but the REAL cause is hidden - it could be peak hour, an accident, '
    'or bad weather. We use a Hidden Markov Model to figure out the hidden cause."'
)
doc.add_paragraph()
heading('HMM Structure', 3)
say('"Our HMM has two layers:"')
point('Hidden States (causes we CANNOT directly see): Peak Hour, Bad Weather, Delay in Route, Traffic Congestion, Patient Condition, Accident')
point('Observations (things we CAN see): Time of Day (Morning/Afternoon/Evening/Night), Day Type (Weekday/Weekend), Traffic Level (Low/Medium/High/Severe), Weather (Clear/Cloudy/Rain/Storm)')
say(
    '"The idea is: the hidden cause GENERATES the observations. If the hidden cause is '
    'Peak Hour, we are more likely to observe Morning time and High traffic. If the cause '
    'is Bad Weather, we are more likely to observe Rain and Severe traffic."'
)
doc.add_paragraph()
heading('Three HMM Algorithms', 3)
say('"We implemented three algorithms:"')
point('Forward Algorithm: Computes P(state | observations) - the probability of each hidden state given what we observed. Uses dynamic programming - at each time step, it sums over all possible previous states.')
point('Viterbi Algorithm: Finds the single MOST LIKELY sequence of hidden states. Instead of summing like Forward, it takes the MAXIMUM at each step and uses backpointers to trace back the best path.')
point('Posterior Decoding: Uses the Forward algorithm output to compute the final probability of each cause at the last time step.')

doc.add_paragraph()
heading('Diagnosis Example', 3)
say(
    '"Let me show an example. Observations: Morning, Weekday, High traffic, Clear weather. '
    'The Forward algorithm processes these 4 observations and gives posterior probabilities: '
    'Traffic Congestion 31.8 percent, Peak Hour 28.8 percent, Delay in Route 16.3 percent. '
    'Recommendation: Use ambulance priority lanes and avoid main arterial roads during rush hour."'
)

doc.add_page_break()

# --- SLIDE 10 ---
heading('Slide 10: HMM Probability Tables', 2)
say(
    '"The HMM works using three probability tables."'
)
doc.add_paragraph()
heading('Pi - Initial Probabilities', 3)
say(
    '"Pi gives the prior probability of each cause before seeing any evidence. '
    'Traffic Congestion has the highest prior at 0.30, meaning 30 percent of delays '
    'are typically caused by traffic congestion. Peak Hour is 0.25, Bad Weather is 0.10, '
    'and so on. These are our initial beliefs."'
)
doc.add_paragraph()
heading('A - Transition Matrix', 3)
say(
    '"The transition matrix A tells us how causes evolve over time. '
    'P(PeakHour -> PeakHour) = 0.50 means if the current cause is Peak Hour, '
    'there is a 50 percent chance it stays Peak Hour at the next time step. '
    'P(PeakHour -> TrafficCongestion) = 0.25 means Peak Hour can transition '
    'to general Traffic Congestion with 25 percent probability."'
)
doc.add_paragraph()
heading('B - Emission Matrix', 3)
say(
    '"The emission matrix B gives P(observation | hidden state). '
    'If the hidden cause is Peak Hour, the probability of observing Evening is 0.40 '
    'and High traffic is 0.50. If the cause is Bad Weather, the probability of '
    'observing Rain is 0.45 and Severe traffic is 0.40. These probabilities are what '
    'connect the hidden causes to the observable evidence."'
)
doc.add_paragraph()
heading('Route Delay Analysis', 3)
say(
    '"We also analyze delay probability for each road segment in a route. '
    'For each edge, we map its traffic level and road condition to HMM observations '
    'and compute the delay probability. We then classify each segment as LOW risk '
    'below 40 percent, MEDIUM risk between 40 and 70 percent, or HIGH risk above 70 percent."'
)

doc.add_page_break()

# --- SLIDE 11 ---
heading('Slide 11: Bayesian Reasoning', 2)
say(
    '"In addition to HMM, we also implemented Bayes Rule and Bayesian Networks '
    'to reason about uncertainty."'
)
doc.add_paragraph()
heading("Bayes' Rule", 3)
say(
    '"Bayes Rule is the foundation of probabilistic reasoning. The formula is: '
    'P(A given B) equals P(B given A) times P(A) divided by P(B). '
    'In our system, A is the delay cause like Peak Hour, and B is the observed evidence '
    'like high traffic. P(A) is the prior - our initial belief about how likely Peak Hour is. '
    'P(B given A) is the likelihood - how likely is high traffic IF the cause is Peak Hour. '
    'P(A given B) is the posterior - our updated belief after seeing the evidence."'
)
say(
    '"Example: We observe high traffic, no rain, and it is morning. Bayes Rule computes: '
    'Peak Hour has posterior 42 percent, Traffic Congestion 28 percent, Construction 12 percent. '
    'So the most likely cause is Peak Hour."'
)
doc.add_paragraph()
heading('Bayesian Network', 3)
say(
    '"A Bayesian Network is a directed acyclic graph - a DAG - where each node '
    'is a random variable and edges represent probabilistic dependencies. '
    'Our network structure is: Weather and TimeOfDay both affect TrafficLevel. '
    'TrafficLevel and Accident together determine the DelayCause. '
    'Each node has a CPT - Conditional Probability Table - that defines '
    'P(node | its parents)."'
)
say(
    '"For inference, given evidence like Weather=Rain, TimeOfDay=Morning, Accident=No, '
    'we compute P(DelayCause | evidence) by marginalizing over the hidden TrafficLevel variable. '
    'We sum over all possible traffic levels, weighted by their probability given the weather '
    'and time. The result tells us: Traffic Congestion 35 percent, Peak Hour 20 percent, '
    'Bad Weather 18 percent."'
)
doc.add_paragraph()
heading('Why All Three Techniques?', 3)
say(
    '"Each technique has a different strength. Bayes Rule is the simplest - direct computation '
    'for a single time step. The Bayesian Network adds structure with a DAG and CPTs, '
    'modeling how variables depend on each other. The HMM adds the time dimension - it '
    'processes a SEQUENCE of observations over time. Together, they give us a complete toolkit '
    'for reasoning under uncertainty in ambulance routing."'
)

# ═══ SAVE ═══
out = r'c:\PYTHON\AmbulanceRoutingSystem\Modules_3_4_5_Speaking_Guide.docx'
doc.save(out)
print(f'Document saved: {out}')
