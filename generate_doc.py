"""Generate a Word document explaining all 5 modules of the Ambulance Routing System."""
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()

# -- Styles --
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(11)

def add_heading_colored(text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

def add_bullet(text, bold_prefix=None):
    p = doc.add_paragraph(style='List Bullet')
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.bold = True
        p.add_run(text)
    else:
        p.add_run(text)

# ============ TITLE PAGE ============
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('\n\n\n\nIntelligent Ambulance Routing System')
r.bold = True; r.font.size = Pt(28); r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('AI-Based Emergency Route Optimizer')
r.font.size = Pt(16); r.font.color.rgb = RGBColor(0x25, 0x63, 0xEB)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('\nModule 1 – Module 5: Complete Project Walkthrough')
r.font.size = Pt(14); r.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('\n\n\nPresentation Guide')
r.font.size = Pt(13); r.bold = True

doc.add_page_break()

# ============ TABLE OF CONTENTS ============
add_heading_colored('Table of Contents', 1)
toc_items = [
    'Project Overview',
    'Module 1 – City Graph & Search Algorithms (BFS, DFS, UCS, Greedy, A*)',
    'Module 2 – Heuristic Design & Traffic Prediction',
    'Module 3 – Emergency Decision, Obstacle Handling & Hospital Selection',
    'Module 4 – CSP Solver (MRV + Backtracking) for Multi-Ambulance Dispatch',
    'Module 5 – HMM Reasoning Under Uncertainty (Bottleneck Diagnosis)',
    'GUI & Simulation',
    'Technologies Used',
    'How to Run the Project',
]
for i, item in enumerate(toc_items, 1):
    doc.add_paragraph(f'{i}.  {item}')
doc.add_page_break()

# ============ PROJECT OVERVIEW ============
add_heading_colored('1. Project Overview', 1)
doc.add_paragraph(
    'The Intelligent Ambulance Routing System is an AI-based application that finds the '
    'fastest and safest route for ambulances to reach hospitals during emergencies. '
    'It uses multiple AI techniques including graph search algorithms, heuristic functions, '
    'constraint satisfaction, and Hidden Markov Models to make smart routing decisions.'
)
doc.add_paragraph('Key Objectives:', style='List Bullet')
add_bullet('Find optimal ambulance routes using AI search algorithms (BFS, DFS, UCS, A*)')
add_bullet('Predict and handle real-time traffic conditions')
add_bullet('Classify emergency severity and select the best hospital')
add_bullet('Handle road obstacles and provide instant rerouting')
add_bullet('Dispatch multiple ambulances simultaneously using CSP with MRV heuristic')
add_bullet('Diagnose route delay causes using Hidden Markov Models (HMM)')
add_bullet('Provide an interactive GUI with city map visualization')

doc.add_paragraph('\nProject Files:')
files = [
    ('city_graph.py', 'City map as a weighted graph (nodes & edges)'),
    ('pathfinding.py', 'BFS, DFS, UCS, Greedy BFS, A* algorithms'),
    ('heuristics.py', 'Euclidean, Manhattan, Traffic, Emergency, Combined heuristics'),
    ('traffic_manager.py', 'Traffic simulation & dynamic routing'),
    ('emergency_decision.py', 'Emergency priority classification engine'),
    ('obstacle_handler.py', 'Obstacle detection & alternative routing'),
    ('hospital_selector.py', 'Multi-constraint hospital ranking & selection'),
    ('csp_solver.py', 'CSP with MRV + Backtracking for multi-dispatch'),
    ('hmm_reasoning.py', 'HMM-based bottleneck diagnosis (Forward + Viterbi)'),
    ('simulation.py', 'Full scenario simulation engine'),
    ('gui.py', 'Tkinter interactive GUI with map visualization'),
    ('map_manager.py', 'Map generation, history & persistence'),
    ('main.py', 'Main entry point (GUI or Console mode)'),
]
table = doc.add_table(rows=1, cols=2, style='Light Shading Accent 1')
table.rows[0].cells[0].text = 'File'
table.rows[0].cells[1].text = 'Purpose'
for fname, purpose in files:
    row = table.add_row()
    row.cells[0].text = fname
    row.cells[1].text = purpose

doc.add_page_break()

# ============ MODULE 1 ============
add_heading_colored('2. Module 1 – City Graph & Search Algorithms', 1)

add_heading_colored('2.1 City Graph (city_graph.py)', 2)
doc.add_paragraph(
    'The city is represented as a weighted directed graph where:'
)
add_bullet('Nodes = Locations: Intersections, Hospitals, Ambulance Base, Traffic Signals, Emergency Zones')
add_bullet('Edges = Roads: Each road has distance, travel time, traffic level (1-5), road condition (0-1), and availability')
add_bullet('The default map has 20+ intersections, 4 hospitals, 1 ambulance base, traffic signals, and special zones')

doc.add_paragraph('\nNode Types in the System:')
node_types = [
    ('Intersection', 'Regular road junctions (I1, I2, ... I16)'),
    ('Hospital', 'H1: City General, H2: Heart Care, H3: Trauma Center, H4: Children\'s Hospital'),
    ('Ambulance', 'Starting location of the ambulance (A)'),
    ('TrafficSignal', 'Intersections with signal delays (T1, T2)'),
    ('EmergencyZone', 'Accident-prone areas (E1)'),
    ('RestrictedZone', 'School zones, pedestrian areas – penalized (R1, R2)'),
    ('NoEntryZone', 'Construction sites – completely blocked (N1)'),
]
t = doc.add_table(rows=1, cols=2, style='Light Shading Accent 1')
t.rows[0].cells[0].text = 'Node Type'
t.rows[0].cells[1].text = 'Description'
for nt, desc in node_types:
    row = t.add_row()
    row.cells[0].text = nt
    row.cells[1].text = desc

doc.add_paragraph('\nEdge Weight Formula:')
doc.add_paragraph('weight = distance × traffic_factor × condition_factor', style='List Bullet')
doc.add_paragraph('traffic_factor = 1 + (traffic_level - 1) × 0.3', style='List Bullet')
doc.add_paragraph('condition_factor = 1 + (1 - road_condition) × 0.5', style='List Bullet')

add_heading_colored('2.2 Search Algorithms (pathfinding.py)', 2)
doc.add_paragraph('We implemented 5 search algorithms to find the ambulance route:')

algos = [
    ('BFS (Breadth-First Search)',
     'Explores level by level. Finds shortest path by number of hops but NOT optimal for weighted graphs.',
     'O(V + E)', 'Complete but not optimal for weighted graphs'),
    ('DFS (Depth-First Search)',
     'Explores deep paths first using a stack. Very fast but may find a long, non-optimal path.',
     'O(V + E)', 'Not complete, not optimal'),
    ('UCS (Uniform Cost Search)',
     'Expands the node with lowest cumulative cost. Guarantees the optimal (cheapest) route.',
     'O(E log V)', 'Complete and optimal'),
    ('Greedy Best-First Search',
     'Uses ONLY the heuristic h(n) to decide which node to expand next. Fast but not guaranteed optimal.',
     'O(E log V)', 'Not optimal'),
    ('A* Search',
     'Uses f(n) = g(n) + h(n) where g(n) is actual cost and h(n) is heuristic estimate. '
     'Finds the optimal path efficiently. This is our PRIMARY algorithm for ambulance routing.',
     'O(E log V)', 'Complete and optimal (with admissible heuristic)'),
]
for name, desc, tc, props in algos:
    p = doc.add_paragraph()
    r = p.add_run(name + ': ')
    r.bold = True
    p.add_run(desc)
    p.add_run(f' [Time: {tc}, {props}]')

doc.add_paragraph(
    '\nWhat to tell classmates: "We compare all 5 algorithms on the same route. '
    'A* with our combined heuristic consistently finds the optimal path while exploring '
    'fewer nodes than BFS or UCS, making it the best choice for emergency routing."'
)

doc.add_page_break()

# ============ MODULE 2 ============
add_heading_colored('3. Module 2 – Heuristic Design & Traffic Prediction', 1)

add_heading_colored('3.1 Heuristic Functions (heuristics.py)', 2)
doc.add_paragraph(
    'Heuristics are estimation functions that guide A* and Greedy BFS toward the goal. '
    'A good heuristic must be admissible (never overestimates) and consistent.'
)

heuristics = [
    ('Euclidean Distance', 'Straight-line distance between current node and goal. Always admissible.'),
    ('Manhattan Distance', 'Sum of horizontal + vertical distances. Good for grid-like city layouts.'),
    ('Traffic-Based', 'Euclidean distance scaled by average traffic level near the node.'),
    ('Emergency Priority', 'Scales the heuristic based on emergency severity. Critical = more aggressive (lower estimate) to find truly optimal path.'),
    ('Road Quality', 'Penalizes routes near nodes with poor road conditions.'),
    ('Combined Heuristic', 'Our PRIMARY heuristic: combines Distance + Traffic + Emergency Priority + Road Quality into a single smart estimate.'),
]
for name, desc in heuristics:
    p = doc.add_paragraph()
    r = p.add_run(name + ': ')
    r.bold = True
    p.add_run(desc)

doc.add_paragraph(
    '\nCombined Heuristic Formula:\n'
    'h(n) = euclidean_distance × traffic_factor × condition_factor × priority_factor\n'
    '• traffic_factor = 1 + (avg_traffic - 1) × 0.12\n'
    '• condition_factor = 1 + (1 - avg_condition) × 0.2\n'
    '• priority_factor = 0.75 (Critical), 0.90 (Serious), 1.0 (Stable)'
)

add_heading_colored('3.2 Traffic Prediction & Dynamic Routing (traffic_manager.py)', 2)
doc.add_paragraph(
    'The Traffic Manager simulates real-time traffic conditions and dynamically updates road weights.'
)
doc.add_paragraph('Traffic Scenarios Supported:')
scenarios = ['Low', 'Medium', 'Heavy', 'Peak Hour', 'Night', 'Rain', 'Accident']
for s in scenarios:
    doc.add_paragraph(s, style='List Bullet')

doc.add_paragraph('Key Features:')
add_bullet('Dynamic traffic generation with 7 different scenarios')
add_bullet('ETA (Estimated Time of Arrival) calculation for any route')
add_bullet('Traffic level prediction using probabilistic model')
add_bullet('Traffic history recording for analysis')

doc.add_paragraph(
    '\nWhat to tell classmates: "Our heuristics are not just simple distance estimates. '
    'They factor in real-time traffic, road quality, and emergency severity. '
    'A critical cardiac arrest patient gets a more aggressive heuristic that pushes A* '
    'to explore more paths and find the truly fastest route."'
)

doc.add_page_break()

# ============ MODULE 3 ============
add_heading_colored('4. Module 3 – Emergency Decision, Obstacles & Hospital Selection', 1)

add_heading_colored('4.1 Emergency Priority Decision (emergency_decision.py)', 2)
doc.add_paragraph(
    'This module uses a rule-based AI engine to classify patient conditions into 3 levels:'
)
levels = [
    ('Level 1 – CRITICAL', 'Cardiac arrest, stroke, severe trauma, gunshot, drowning',
     'MINIMUM_TIME route, NEAREST_ICU hospital, Speed factor: 1.5x, Urgency: 100/100'),
    ('Level 2 – SERIOUS', 'Fractures, heavy bleeding, chest pain, poisoning',
     'BALANCED route, NEAREST_EMERGENCY hospital, Speed factor: 1.2x, Urgency: 70/100'),
    ('Level 3 – STABLE', 'Minor injuries, mild headache, non-urgent transport',
     'FUEL_EFFICIENT route, BEST_AVAILABLE hospital, Speed factor: 1.0x, Urgency: 30/100'),
]
t = doc.add_table(rows=1, cols=3, style='Light Shading Accent 1')
t.rows[0].cells[0].text = 'Level'
t.rows[0].cells[1].text = 'Examples'
t.rows[0].cells[2].text = 'Strategy'
for lev, ex, strat in levels:
    row = t.add_row()
    row.cells[0].text = lev
    row.cells[1].text = ex
    row.cells[2].text = strat

doc.add_paragraph(
    '\nThe engine uses keyword matching: if the patient condition contains words like '
    '"cardiac", "stroke", "unconscious", it classifies as CRITICAL.'
)

add_heading_colored('4.2 Obstacle Detection & Rerouting (obstacle_handler.py)', 2)
doc.add_paragraph('Handles real-time road obstacles:')
add_bullet('Obstacle Types: Roadblock, Construction, Flood, Traffic Jam, Accident')
add_bullet('Severity 0.0 to 1.0 — severity ≥ 0.9 completely blocks the road')
add_bullet('Lower severity degrades road condition and increases traffic level')
add_bullet('Automatic rerouting using A* (primary) with UCS fallback')
add_bullet('Can check if an obstacle affects the current path and reroute only if needed')

add_heading_colored('4.3 Hospital Selection (hospital_selector.py)', 2)
doc.add_paragraph(
    'Uses multi-constraint weighted scoring to rank and select the best hospital:'
)
doc.add_paragraph('Scoring Weights:')
weights = [
    ('Distance (UCS cost)', '30%'),
    ('Travel Time (with traffic)', '25%'),
    ('ICU Availability', '15%'),
    ('Bed Availability', '10%'),
    ('Emergency Facility', '10%'),
    ('Specialty Match', '10%'),
]
t = doc.add_table(rows=1, cols=2, style='Light Shading Accent 1')
t.rows[0].cells[0].text = 'Factor'
t.rows[0].cells[1].text = 'Weight'
for f, w in weights:
    row = t.add_row()
    row.cells[0].text = f
    row.cells[1].text = w

doc.add_paragraph(
    '\nFor CRITICAL patients, travel time and ICU weights are increased. '
    'For STABLE patients, bed availability and specialty match are prioritized.'
)

doc.add_page_break()

# ============ MODULE 4 ============
add_heading_colored('5. Module 4 – CSP Solver (Multi-Ambulance Dispatch)', 1)
doc.add_paragraph(
    'This module solves the problem: "When multiple emergencies happen simultaneously, '
    'how do we assign each emergency to the best hospital?" This is modeled as a '
    'Constraint Satisfaction Problem (CSP).'
)

add_heading_colored('5.1 CSP Formulation', 2)
doc.add_paragraph('Variables: Each emergency call (E1, E2, E3, E4, E5)')
doc.add_paragraph('Domain: List of reachable hospitals for each emergency')
doc.add_paragraph('Constraints (Hard):')
add_bullet('Hospital must have available beds')
add_bullet('Critical patients MUST have ICU availability')
add_bullet('Distance must be within threshold (Critical: 50, Serious: 80, Stable: 150 cost units)')
add_bullet('Critical patients must have emergency facility')
add_bullet('Route must not pass through No-Entry Zones')
add_bullet('Critical patient routes must avoid Restricted Zones')
add_bullet('Hospital capacity cannot be exceeded by multiple assignments')

add_heading_colored('5.2 Solving Strategy: MRV + Backtracking', 2)
doc.add_paragraph('Step-by-step solving process:')

steps = [
    'Build Domains: For each emergency, compute all reachable hospitals that satisfy distance and capacity constraints.',
    'MRV (Minimum Remaining Values): Pick the emergency with the FEWEST valid hospital options first. This is a fail-first strategy — if an emergency has only 1 option, assign it first before it becomes impossible.',
    'LCV (Least Constraining Value): Order hospital options so the one that eliminates the FEWEST options for other emergencies is tried first.',
    'Constraint Check: Verify all hard constraints (beds, ICU, distance, zones) before assigning.',
    'Forward Checking: After each assignment, prune other emergencies\' domains (reduce capacity counts). If any domain becomes empty, fail early.',
    'Backtracking: If no valid hospital exists for an emergency, UNDO the last assignment and try a different option.',
]
for i, step in enumerate(steps, 1):
    p = doc.add_paragraph()
    r = p.add_run(f'Step {i}: ')
    r.bold = True
    p.add_run(step)

doc.add_paragraph('\nSample Emergencies Used:')
emergencies = [
    ('E1', 'A', 'Cardiac arrest', 'CRITICAL'),
    ('E2', 'I3', 'Broken leg with bleeding', 'SERIOUS'),
    ('E3', 'I7', 'Severe trauma', 'CRITICAL'),
    ('E4', 'I16', 'Mild headache', 'STABLE'),
    ('E5', 'I5', 'Chest pain', 'SERIOUS'),
]
t = doc.add_table(rows=1, cols=4, style='Light Shading Accent 1')
for i, h in enumerate(['Call', 'Location', 'Condition', 'Level']):
    t.rows[0].cells[i].text = h
for cid, loc, cond, lev in emergencies:
    row = t.add_row()
    row.cells[0].text = cid
    row.cells[1].text = loc
    row.cells[2].text = cond
    row.cells[3].text = lev

doc.add_paragraph(
    '\nWhat to tell classmates: "CSP with MRV ensures that the most constrained emergency '
    '(e.g., a critical patient with few hospital options) is assigned first. '
    'If we hit a dead end, backtracking undoes assignments and tries alternatives. '
    'Forward checking prunes invalid options early to avoid wasted computation."'
)

doc.add_page_break()

# ============ MODULE 5 ============
add_heading_colored('6. Module 5 – HMM Reasoning Under Uncertainty', 1)
doc.add_paragraph(
    'This module answers: "WHY did a delay occur on the ambulance route?" '
    'We use a Hidden Markov Model (HMM) to infer the most probable hidden cause '
    'of route delays from observable evidence.'
)

add_heading_colored('6.1 HMM Structure', 2)
doc.add_paragraph('Hidden States (Delay Causes):')
states = ['Peak Hour (rush-hour congestion)', 'Bad Weather (rain, fog, storm)',
          'Delay in Route (construction, detour)', 'Traffic Congestion (general heavy traffic)',
          'Patient Condition (requires slower driving)', 'Accident (on route)']
for s in states:
    doc.add_paragraph(s, style='List Bullet')

doc.add_paragraph('\nObservable Evidence:')
obs = [('Time of Day', 'Morning, Afternoon, Evening, Night'),
       ('Day Type', 'Weekday, Weekend'),
       ('Traffic Level', 'Low, Medium, High, Severe'),
       ('Weather', 'Clear, Cloudy, Rain, Storm')]
t = doc.add_table(rows=1, cols=2, style='Light Shading Accent 1')
t.rows[0].cells[0].text = 'Observation'
t.rows[0].cells[1].text = 'Values'
for o, v in obs:
    row = t.add_row()
    row.cells[0].text = o
    row.cells[1].text = v

add_heading_colored('6.2 HMM Probability Tables', 2)
doc.add_paragraph('The HMM has 3 probability tables:')
add_bullet('π (Initial): ', 'Prior probability of each delay cause. E.g., Traffic Congestion = 30%, Peak Hour = 25%')
add_bullet('A (Transition): ', 'P(next_state | current_state). Models how causes evolve over time. E.g., Peak Hour is likely to stay Peak Hour (50%) or transition to Traffic Congestion (25%).')
add_bullet('B (Emission): ', 'P(observation | hidden_state). E.g., if the hidden cause is Peak Hour, the probability of observing "Morning" is 35%, "High traffic" is 50%.')

add_heading_colored('6.3 Algorithms Used', 2)

p = doc.add_paragraph()
r = p.add_run('Forward Algorithm: ')
r.bold = True
p.add_run(
    'Computes P(state | observations) — the probability of each hidden state given the observed evidence. '
    'Uses dynamic programming: at each time step, it sums over all possible previous states. '
    'Includes scaling for numerical stability.'
)

p = doc.add_paragraph()
r = p.add_run('Viterbi Algorithm: ')
r.bold = True
p.add_run(
    'Finds the single MOST LIKELY sequence of hidden states that explains the observations. '
    'Instead of summing (like Forward), it takes the MAX at each step and uses backpointers '
    'to trace back the best path.'
)

p = doc.add_paragraph()
r = p.add_run('Posterior Decoding: ')
r.bold = True
p.add_run(
    'Uses the Forward algorithm output to compute marginal state probabilities at the final time step. '
    'This gives us the final diagnosis: which cause is most probable?'
)

add_heading_colored('6.4 Example Scenario', 2)
doc.add_paragraph(
    'Scenario: Morning, Weekday, High traffic, Clear weather\n\n'
    'Observations → [Morning, Weekday, High, Clear]\n\n'
    'The HMM processes these 4 observations through the Forward algorithm and Viterbi:\n'
    '• Forward gives posterior probabilities for each cause\n'
    '• Viterbi gives the most likely cause sequence\n\n'
    'Result: PRIMARY CAUSE = Peak Hour (~35%) or Traffic Congestion (~30%)\n'
    'RECOMMENDATION: "Use ambulance priority lanes. Avoid main arterial roads during rush hour."'
)

add_heading_colored('6.5 Route Delay Probability Analysis', 2)
doc.add_paragraph(
    'For each road segment in a route, the HMM estimates the delay probability '
    'based on that edge\'s traffic level and road condition. Each segment gets a '
    'risk level: LOW (🟢), MEDIUM (🟡), or HIGH (🔴).'
)

doc.add_paragraph(
    '\nWhat to tell classmates: "HMM lets us reason about HIDDEN causes we cannot directly observe. '
    'We can see traffic level and weather, but the REAL cause (peak hour? accident? bad weather?) '
    'is hidden. The Forward algorithm gives us probabilities, and Viterbi gives us the most likely '
    'cause sequence. This helps dispatchers understand WHY delays happen and take corrective action."'
)

doc.add_page_break()

# ============ GUI & SIMULATION ============
add_heading_colored('7. GUI & Simulation', 1)

add_heading_colored('7.1 Interactive GUI (gui.py)', 2)
doc.add_paragraph('The Tkinter-based GUI provides:')
add_bullet('Interactive city map visualization with color-coded nodes and edges')
add_bullet('Ambulance location and patient condition selection')
add_bullet('Algorithm selection (BFS, DFS, UCS, Greedy BFS, A*)')
add_bullet('Traffic scenario application (7 scenarios)')
add_bullet('Route finding with path highlighting on the map')
add_bullet('Algorithm comparison table')
add_bullet('Hospital ranking display')
add_bullet('Obstacle addition and rerouting')
add_bullet('Route animation (step-by-step ambulance movement)')
add_bullet('CSP Multi-Dispatch button')
add_bullet('HMM Bottleneck Diagnosis button')
add_bullet('Map generation and save/load')
add_bullet('Output console showing all results')

add_heading_colored('7.2 Simulation Engine (simulation.py)', 2)
doc.add_paragraph(
    'Runs complete ambulance routing simulations under 7 scenarios: '
    'normal, heavy_traffic, emergency_roadblock, rain, peak_hour, night, multiple_hospitals. '
    'Each scenario applies traffic, adds obstacles, classifies the emergency, selects a hospital, '
    'finds the route, and simulates ambulance movement.'
)

doc.add_page_break()

# ============ TECHNOLOGIES ============
add_heading_colored('8. Technologies Used', 1)
techs = [
    ('Language', 'Python 3'),
    ('GUI', 'Tkinter (built-in Python GUI library)'),
    ('Graph Algorithms', 'BFS, DFS, UCS, Greedy BFS, A*'),
    ('AI Techniques', 'Heuristic Search, CSP (MRV + Backtracking + LCV + Forward Checking), HMM (Forward + Viterbi)'),
    ('Data Structures', 'Graphs, Priority Queues (heapq), Hash Maps, Stacks'),
    ('Persistence', 'JSON file for map storage'),
]
t = doc.add_table(rows=1, cols=2, style='Light Shading Accent 1')
t.rows[0].cells[0].text = 'Category'
t.rows[0].cells[1].text = 'Technology'
for cat, tech in techs:
    row = t.add_row()
    row.cells[0].text = cat
    row.cells[1].text = tech

# ============ HOW TO RUN ============
add_heading_colored('9. How to Run the Project', 1)
doc.add_paragraph('Step 1: Open terminal in the project folder')
doc.add_paragraph('Step 2: Run the command:')
doc.add_paragraph('    python main.py', style='List Bullet')
doc.add_paragraph('Step 3: Select mode:')
add_bullet('[1] Launch GUI – Opens the interactive map interface')
add_bullet('[2] Console Demo – Runs all 11 modules in the terminal with output')

# ============ SAVE ============
output_path = r'c:\PYTHON\AmbulanceRoutingSystem\Ambulance_Routing_System_Modules_Guide.docx'
doc.save(output_path)
print(f'\nDocument saved to: {output_path}')
