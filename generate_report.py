"""
Generate the Capstone Project Report - All Times New Roman, theory paragraphs (no tables).
"""
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

TEMPLATE = r'Y25 Capstone Project Report - Template.docx'
OUTPUT   = r'Capstone_Project_Report_FILLED_v2.docx'
SCREENSHOTS_DIR = r'screenshots'

doc = Document(TEMPLATE)

style = doc.styles['Normal']
style.font.name = 'Times New Roman'
style.font.size = Pt(12)

HEADING_SIZES = {1: Pt(16), 2: Pt(14), 3: Pt(13)}

def add_heading(text, level=1):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = HEADING_SIZES.get(level, Pt(14))
    r.font.name = 'Times New Roman'
    r.font.color.rgb = RGBColor(0, 0, 0)
    if level == 1:
        p.space_before = Pt(18); p.space_after = Pt(10)
    else:
        p.space_before = Pt(12); p.space_after = Pt(6)
    return p

def add_para(text, bold=False, align='justify'):
    p = doc.add_paragraph()
    if align == 'center':
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == 'justify':
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(12)
    r.font.name = 'Times New Roman'
    return p

def add_bullet(text, bold_prefix=None):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.5)
    pr = p.add_run('- ')
    pr.font.name = 'Times New Roman'; pr.font.size = Pt(12)
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.bold = True; r.font.size = Pt(12); r.font.name = 'Times New Roman'
        r2 = p.add_run(text)
        r2.font.size = Pt(12); r2.font.name = 'Times New Roman'
    else:
        r = p.add_run(text)
        r.font.size = Pt(12); r.font.name = 'Times New Roman'

def add_screenshot(filename, caption='', width=5.5):
    path = os.path.join(SCREENSHOTS_DIR, filename)
    if os.path.exists(path):
        doc.add_picture(path, width=Inches(width))
        if caption:
            p = doc.add_paragraph(caption)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.italic = True; r.font.name = 'Times New Roman'; r.font.size = Pt(11)
    else:
        add_para(f'[Screenshot: {filename} -- not found]')

# ================================================================
#  CHAPTER 1: INTRODUCTION
# ================================================================
doc.add_page_break()
add_heading('CHAPTER 1: INTRODUCTION', level=1)

add_heading('1.1 Project Overview', level=2)
add_para(
    'The Intelligent Ambulance Routing System is an AI-based application that finds the '
    'fastest and safest route for ambulances to reach hospitals during emergencies. '
    'It employs multiple AI techniques including graph search algorithms, heuristic functions, '
    'constraint satisfaction problems, adversarial search, and Hidden Markov Models to make '
    'intelligent routing decisions in real time.')

add_heading('1.2 Problem Statement', level=2)
add_para(
    'In urban environments, emergency vehicles face significant challenges such as traffic '
    'congestion, road closures, and the need for rapid hospital selection based on patient '
    'condition. Traditional routing methods fail to account for dynamic traffic, obstacle '
    'avoidance, multi-ambulance coordination, and uncertainty in delay causes. This project '
    'addresses these challenges using AI-driven techniques.')

add_heading('1.3 Objectives', level=2)
objectives = [
    'Find optimal ambulance routes using AI search algorithms (BFS, DFS, UCS, A*)',
    'Design admissible heuristics that factor in traffic, road quality, and emergency priority',
    'Classify emergency severity and select the best hospital using weighted scoring',
    'Handle real-time road obstacles with automatic rerouting',
    'Dispatch multiple ambulances using CSP with MRV heuristic and backtracking',
    'Model adversarial routing decisions using Minimax and Alpha-Beta Pruning',
    'Diagnose route delay causes using Hidden Markov Models and Bayesian reasoning',
    'Provide an interactive GUI with city map visualization and route animation',
]
for obj in objectives:
    add_bullet(obj)

add_heading('1.4 PEAS Description', level=2)
add_para(
    'The ambulance routing agent is defined using the PEAS framework. The Performance measure '
    'evaluates the agent based on minimizing travel time and route cost, maximizing patient survival '
    'probability, selecting the optimal hospital, avoiding obstacles, and handling multiple emergencies '
    'simultaneously. The Environment consists of a city road network modelled as a weighted graph with '
    'over 20 intersections and 4 hospitals, dynamic traffic across 7 scenarios, road obstacles, '
    'restricted and no-entry zones, and varying weather conditions. The Actuators include route selection, '
    'hospital assignment, speed adjustment, rerouting capability, traffic signal preemption, '
    'multi-ambulance dispatch, and hospital alerts. The Sensors encompass GPS location data, real-time '
    'traffic data with levels ranging from 1 to 5, road condition ratings from 0.0 to 1.0, obstacle '
    'detection, hospital status information, patient condition input, and weather and time-of-day data.')

add_heading('1.5 Agent Type and Environment Properties', level=2)
add_para(
    'The agent is a Utility-Based Agent that maximizes a utility function considering travel '
    'time, cost, patient priority, hospital suitability, and traffic conditions to find the '
    'BEST route, not just any route.')
add_para(
    'The environment is Partially Observable because traffic and obstacles are dynamic and cannot '
    'be fully known in advance. It is Stochastic since traffic patterns change and new obstacles '
    'can appear unpredictably. The environment is Sequential because current routing decisions '
    'affect future options and available paths. It is Dynamic since traffic levels and obstacles '
    'change while the ambulance is en route. The state space is Discrete with a finite set of '
    'intersections and roads. Finally, it is a Multi-agent environment because multiple ambulances '
    'and competing traffic must be considered simultaneously.')

add_heading('1.6 Data Structures Used', level=2)
add_para(
    'The project uses several key data structures. The city road network is represented as a '
    'Graph using an adjacency list where nodes are intersections and edges are roads with weights. '
    'A Search Tree is generated during BFS, DFS, and A* execution, with each node storing its '
    'parent, cumulative cost, and depth. Lists are used to store route paths, explored node orders, '
    'and algorithm comparison results. Dictionaries store node information, heuristic values, traffic '
    'data, hospital details, and HMM probability matrices. Sets track visited nodes during search, '
    'blocked roads, and path edges. A Priority Queue implemented using Python heapq is used by UCS, '
    'Greedy BFS, and A* for efficient frontier expansion based on cost or heuristic value.')

# ================================================================
#  CHAPTER 2: SOFTWARE DETAILS
# ================================================================
doc.add_page_break()
add_heading('CHAPTER 2: SOFTWARE DETAILS', level=1)

add_heading('2.1 Technologies Used', level=2)
add_para(
    'The project is developed entirely in Python 3.x. The graphical user interface is built using '
    'Tkinter, which is the built-in Python GUI library. The graph algorithms implemented include '
    'BFS, DFS, UCS, Greedy Best-First Search, and A* Search. The AI techniques employed are '
    'Heuristic Search, Constraint Satisfaction Problems with MRV, Backtracking, LCV, and Forward '
    'Checking, Adversarial Search using Minimax, Alpha-Beta Pruning, and Expectimax, and '
    'probabilistic reasoning using HMM with the Forward and Viterbi algorithms as well as a '
    'Bayesian Network. The core data structures include Graphs, Priority Queues via heapq, Hash '
    'Maps, Stacks, and Sets. Map data and history are persisted using JSON file storage.')

add_heading('2.2 Project File Structure', level=2)
add_para(
    'The project is organized into multiple Python modules. The city_graph.py file defines the '
    'city map as a weighted graph with nodes and edges. The pathfinding.py module implements BFS, '
    'DFS, UCS, Greedy BFS, and A* algorithms. The heuristics.py module provides Euclidean, '
    'Manhattan, Traffic, Emergency, and Combined heuristic functions. The traffic_manager.py file '
    'handles traffic simulation and dynamic routing. The emergency_decision.py module implements '
    'the emergency priority classification engine. The obstacle_handler.py module manages obstacle '
    'detection and alternative routing. The hospital_selector.py file performs multi-constraint '
    'hospital ranking and selection. The csp_solver.py module implements CSP with MRV, Backtracking, '
    'LCV, Local Search, and SAT checking. The adversarial_search.py module provides Minimax, '
    'Alpha-Beta Pruning, Expectimax, and Multi-Agent search. The hmm_reasoning.py module implements '
    'HMM-based bottleneck diagnosis using the Forward and Viterbi algorithms. The bayesian_network.py '
    'module provides Bayes Rule and Bayesian Network inference. The peas.py file contains PEAS '
    'definitions and data structure demonstrations. The simulation.py file runs scenario-based '
    'simulations. The gui.py file provides the Tkinter interactive GUI with map visualization. '
    'The map_manager.py handles map generation and persistence, and main.py serves as the entry point.')

add_heading('2.3 System Requirements', level=2)
add_bullet('Python 3.8 or higher')
add_bullet('python-docx library (for report generation)')
add_bullet('Tkinter (included with standard Python installation)')
add_bullet('Operating System: Windows / Linux / macOS')

# ================================================================
#  CHAPTER 3: DESIGN & IMPLEMENTATION
# ================================================================
doc.add_page_break()
add_heading('CHAPTER 3: DESIGN & IMPLEMENTATION', level=1)

add_heading('3.1 City Graph Representation', level=2)
add_para(
    'The city is represented as a weighted directed graph where nodes represent locations '
    'such as intersections, hospitals, the ambulance base, traffic signals, and emergency zones. '
    'Edges represent roads with properties including distance, travel time, traffic level on a '
    'scale of 1 to 5, road condition rated from 0.0 to 1.0, and availability status.')
add_para(
    'The graph contains several types of nodes. Intersection nodes (I1 through I16) represent '
    'regular road junctions. Hospital nodes include H1 City General, H2 Heart Care Center, '
    'H3 Trauma Center, and H4 Children\'s Hospital. The Ambulance node (A) marks the starting '
    'location. TrafficSignal nodes (T1, T2) represent intersections with signal delays. The '
    'EmergencyZone node (E1) marks accident-prone areas. RestrictedZone nodes (R1, R2) represent '
    'school zones and pedestrian areas that are penalized in routing. The NoEntryZone node (N1) '
    'marks construction sites that are completely blocked.')
add_para('Edge Weight Formula:', bold=True)
add_bullet('weight = distance x traffic_factor x condition_factor')
add_bullet('traffic_factor = 1 + (traffic_level - 1) x 0.3')
add_bullet('condition_factor = 1 + (1 - road_condition) x 0.5')

doc.add_page_break()
add_heading('ALGORITHMS', level=1)

add_heading('3.2 Search Algorithms (pathfinding.py)', level=2)
add_para(
    'Five search algorithms are implemented to find the ambulance route. Breadth-First Search '
    '(BFS) explores the graph level by level using a queue data structure, with O(V+E) time '
    'complexity, but it is not optimal for weighted graphs since it does not consider edge costs. '
    'Depth-First Search (DFS) explores deep paths first using a stack with O(V+E) time complexity, '
    'but it does not guarantee finding the optimal path. Uniform Cost Search (UCS) expands the node '
    'with the lowest cumulative path cost using a priority queue, achieving O(E log V) time '
    'complexity, and it is guaranteed to find the optimal path. Greedy Best-First Search uses only '
    'the heuristic function h(n) to select the next node for expansion, running in O(E log V) time, '
    'but it is not optimal because it ignores actual path cost. A* Search combines actual path cost '
    'g(n) with the heuristic estimate h(n) using f(n) = g(n) + h(n), runs in O(E log V) time, and '
    'is guaranteed to find the optimal path when the heuristic is admissible and consistent.')

add_heading('3.3 Heuristic Functions (heuristics.py)', level=2)
add_para(
    'Heuristics are estimation functions that guide A* and Greedy BFS toward the goal. A good '
    'heuristic must be admissible, meaning it never overestimates the true cost, and consistent. '
    'The Euclidean Distance heuristic computes the straight-line distance between two nodes and is '
    'always admissible. The Manhattan Distance heuristic calculates the sum of horizontal and '
    'vertical distances, which works well for grid-like layouts. The Traffic-Based heuristic scales '
    'the Euclidean distance by the average traffic level near each node. The Emergency Priority '
    'heuristic adjusts the estimate based on severity, using factors of 0.75 for Critical, 0.90 for '
    'Serious, and 1.0 for Stable cases. The Road Quality heuristic penalizes routes passing through '
    'nodes with poor road conditions. The Combined heuristic, which is the primary one used, '
    'multiplies the Euclidean distance by the traffic factor, condition factor, and priority factor '
    'to produce the most informed estimate.')

add_heading('3.4 Emergency Decision and Hospital Selection', level=2)
add_para(
    'The emergency decision engine classifies patient conditions into three priority levels. '
    'Critical (Level 1) includes conditions like cardiac arrest, stroke, and severe trauma, and '
    'uses a MINIMUM_TIME route strategy targeting the NEAREST_ICU hospital with a speed multiplier '
    'of 1.5x. Serious (Level 2) covers fractures, heavy bleeding, and chest pain, using a BALANCED '
    'route strategy targeting the NEAREST_EMERGENCY hospital with a speed multiplier of 1.2x. '
    'Stable (Level 3) handles minor injuries and mild headaches, using a FUEL_EFFICIENT route '
    'strategy targeting the BEST_AVAILABLE hospital with normal speed.')
add_para(
    'Hospital selection uses multi-constraint weighted scoring with the following weights: '
    'Distance at 30%, Travel Time at 25%, ICU Availability at 15%, Bed Availability at 10%, '
    'Emergency Facility at 10%, and Specialty Match at 10%.')

add_heading('3.5 CSP Solver - Multi-Ambulance Dispatch (csp_solver.py)', level=2)
add_para(
    'When multiple emergencies occur simultaneously, the system models the assignment problem '
    'as a Constraint Satisfaction Problem (CSP). The variables are each emergency call (E1 through '
    'E5). The domain for each variable is the list of reachable hospitals. The constraints include '
    'bed and ICU capacity limits, distance thresholds, emergency facility requirements, and zone '
    'restrictions.')
add_para(
    'The solving strategy uses several techniques. MRV (Minimum Remaining Values) selects the '
    'emergency with the fewest valid hospital options first. LCV (Least Constraining Value) tries '
    'the hospital that eliminates the fewest options for other emergencies. Forward Checking prunes '
    'remaining domains after each assignment to detect failures early. Backtracking undoes the last '
    'assignment and tries another option if no valid hospital exists for an emergency. Additional '
    'approaches include Local Search CSP using Min-Conflicts and Hill Climbing, as well as SAT '
    'Constraint Satisfiability checking.')

add_heading('3.6 Adversarial Search (adversarial_search.py)', level=2)
add_para(
    'Ambulance routing is framed as a two-player game where MAX (the Ambulance Dispatcher) wants '
    'to minimize route cost, while MIN (the Environment and Traffic) wants to maximize it. The '
    'Minimax algorithm has MAX pick the move that maximizes its evaluation while MIN picks the move '
    'that minimizes it, producing optimal decisions against an adversarial opponent. Alpha-Beta '
    'Pruning enhances Minimax by skipping branches that cannot affect the final result, achieving '
    'the same optimal outcome while exploring significantly fewer nodes. Expectimax replaces the MIN '
    'player with a CHANCE node that computes expected values over traffic probabilities, modelling '
    'traffic as 70% no change, 20% increase by 1, and 10% increase by 2. The Multi-Agent variant '
    'handles multiple ambulances taking turns, where each agent\'s routing choice affects traffic '
    'conditions for the others.')
add_para(
    'The evaluation function considers distance to goal using the heuristic, average traffic around '
    'the current position, road condition quality, cost accumulated so far, and progress toward '
    'the goal node.')

add_heading('3.7 HMM Reasoning Under Uncertainty (hmm_reasoning.py)', level=2)
add_para(
    'This module answers the question "WHY did a delay occur?" using a Hidden Markov Model to infer '
    'the most probable hidden cause of route delays from observable evidence. The hidden states '
    'representing delay causes include Peak Hour, Bad Weather, Delay in Route, Traffic Congestion, '
    'Patient Condition, and Accident.')
add_para(
    'The observable evidence includes Time of Day (Morning, Afternoon, Evening, or Night), Day Type '
    '(Weekday or Weekend), Traffic Level (Low, Medium, High, or Severe), and Weather (Clear, Cloudy, '
    'Rain, or Storm).')
add_para(
    'The HMM uses three probability structures. The Initial distribution (pi) gives the prior '
    'probability of each delay cause. The Transition matrix (A) defines P(next_state | current_state) '
    'showing how causes evolve over time. The Emission matrix (B) defines P(observation | hidden_state) '
    'representing the likelihood of observable evidence given a particular cause.')
add_para(
    'Three algorithms are implemented. The Forward Algorithm computes P(state | observations) using '
    'dynamic programming with scaling to avoid numerical underflow. The Viterbi Algorithm finds the '
    'single most likely sequence of hidden states using maximization and backpointers. Posterior '
    'Decoding computes marginal state probabilities at the final time step.')

add_heading('3.8 Bayesian Reasoning (bayesian_network.py)', level=2)
add_para(
    'This module complements the HMM with Bayes\' Rule, computed as P(A|B) = P(B|A) x P(A) / P(B), '
    'and a Bayesian Network structured as a directed acyclic graph with conditional probability '
    'tables for delay cause inference based on observed evidence.')

# ---- PSEUDO CODE ----
doc.add_page_break()
add_heading('PSEUDO CODE', level=1)

add_heading('A* Search Algorithm', level=2)
add_para('''function A_STAR(graph, start, goal, heuristic_fn):
    pq <- priority queue with (f=0, g=0, start)
    came_from <- {start: None}
    g_score <- {start: 0}

    while pq is not empty:
        f, g, current <- pop minimum from pq

        if g > g_score[current]:
            continue                     // skip stale entries

        if current == goal:
            path <- reconstruct_path(came_from, start, goal)
            return path, g               // optimal path found

        for each (neighbor_id, edge) in graph.getNeighbors(current):
            new_g <- g + edge.weight
            if new_g < g_score.get(neighbor_id, INFINITY):
                g_score[neighbor_id] <- new_g
                came_from[neighbor_id] <- current
                h <- heuristic_fn(graph, neighbor_id, goal)
                push (new_g + h, new_g, neighbor_id) to pq

    return empty_path, INFINITY          // no path exists''')

add_heading('CSP Backtracking with MRV and LCV', level=2)
add_para('''function BACKTRACK(assignment, unassigned, domains, capacity_tracker):
    if unassigned is empty:
        return assignment                // all emergencies assigned

    var <- SELECT_MRV(unassigned, domains)
        // pick emergency with fewest valid hospital options
        // tie-break by degree heuristic, then priority level

    ordered_options <- ORDER_LCV(var, unassigned, domains)
        // sort hospitals: least constraining value first

    for each option in ordered_options:
        (consistent, reason) <- IS_CONSISTENT(var, option, assignment, capacity_tracker)
            // check: bed capacity, ICU capacity, no-entry zones,
            //        restricted zones for critical, road closures

        if consistent:
            assignment[var] <- option
            old_tracker <- deep_copy(capacity_tracker)
            capacity_tracker[option.hospital_id].beds += 1
            if var.priority == CRITICAL:
                capacity_tracker[option.hospital_id].icu += 1

            new_unassigned <- unassigned - {var}
            saved_domains <- deep_copy(domains)

            if FORWARD_CHECK(option.hospital_id, new_unassigned, domains, capacity_tracker):
                result <- BACKTRACK(assignment, new_unassigned, domains, capacity_tracker)
                if result is not None:
                    return result

            // BACKTRACK: undo assignment and restore state
            delete assignment[var]
            capacity_tracker <- old_tracker
            domains <- saved_domains

    return None                          // no valid assignment for this variable''')

add_heading('Minimax with Alpha-Beta Pruning', level=2)
add_para('''function ALPHA_BETA(state, depth, alpha, beta, is_max_turn):
    if depth == 0 or state.isTerminal():
        return evaluate(state), None

    if is_max_turn:                      // Ambulance (MAX) turn
        best_score <- -INFINITY
        best_move <- None
        moves <- state.getAmbulanceMoves()

        if moves is empty:
            return evaluate(state), None

        for each (neighbor_id, edge) in moves:
            child <- state.applyAmbulanceMove(neighbor_id, edge)
            score, _ <- ALPHA_BETA(child, depth-1, alpha, beta, False)
            if score > best_score:
                best_score <- score
                best_move <- (neighbor_id, edge)
            alpha <- max(alpha, best_score)
            if alpha >= beta:            // Beta cutoff
                break                    // prune remaining branches
        return best_score, best_move

    else:                                // Environment (MIN) turn
        worst_score <- +INFINITY
        worst_action <- None
        actions <- state.getEnvironmentActions()

        for each (action_type, src, dst) in actions:
            child <- state.applyEnvironmentAction(action_type, src, dst)
            score, _ <- ALPHA_BETA(child, depth-1, alpha, beta, True)
            if score < worst_score:
                worst_score <- score
                worst_action <- (action_type, src, dst)
            beta <- min(beta, worst_score)
            if alpha >= beta:            // Alpha cutoff
                break                    // prune remaining branches
        return worst_score, worst_action''')

add_heading('HMM Forward Algorithm', level=2)
add_para('''function FORWARD(observations):
    states <- [PeakHour, BadWeather, DelayInRoute,
               TrafficCongestion, PatientCondition, Accident]

    // Initialization (t = 0)
    for each state s in states:
        alpha[0][s] <- initial_prob[s] * emission_prob(s, observations[0])
    c0 <- sum of all alpha[0] values
    if c0 > 0:
        alpha[0][s] <- alpha[0][s] / c0  for all s     // scale to prevent underflow

    // Recursion (t = 1 to T-1)
    for t = 1 to length(observations) - 1:
        for each state s in states:
            alpha[t][s] <- SUM over all prev states (alpha[t-1][prev] * transition[prev][s])
            alpha[t][s] <- alpha[t][s] * emission_prob(s, observations[t])
        ct <- sum of all alpha[t] values
        if ct > 0:
            alpha[t][s] <- alpha[t][s] / ct  for all s  // normalize

    return alpha                         // posterior state probabilities at each time step''')

# ================================================================
#  CHAPTER 4: OUTPUT SCREENS
# ================================================================
doc.add_page_break()
add_heading('CHAPTER 4: OUTPUT SCREENS', level=1)

screenshots = [
    ('01_main_gui.png', 'Figure 1: City Graph - Adjacency List Representation of the Road Network'),
    ('02_route_found.png', 'Figure 2: Route Found - A* Optimal Path with Algorithm Comparison'),
    ('03_algorithm_compare.png', 'Figure 3: Algorithm Comparison (BFS, DFS, UCS, Greedy, A*) with Heuristics'),
    ('04_traffic_applied.png', 'Figure 4: Traffic Simulation with Obstacle Detection and Rerouting'),
    ('05_csp_dispatch.png', 'Figure 5: CSP Multi-Ambulance Dispatch with MRV and Backtracking'),
    ('07_adversarial.png', 'Figure 6: Adversarial Search - Minimax vs Alpha-Beta vs Expectimax'),
    ('09_peas.png', 'Figure 7: PEAS Description and HMM Delay Diagnosis Results'),
    ('10_hospital_ranking.png', 'Figure 8: Hospital Ranking with Bayesian Network Inference'),
]
for fname, caption in screenshots:
    add_screenshot(fname, caption)
    doc.add_paragraph('')

# ================================================================
#  CHAPTER 5: CONCLUSION
# ================================================================
doc.add_page_break()
add_heading('CHAPTER 5: CONCLUSION', level=1)

add_heading('5.1 Summary', level=2)
add_para(
    'The Intelligent Ambulance Routing System successfully demonstrates the application of '
    'multiple AI techniques to solve a real-world emergency routing problem. The system '
    'integrates five core AI modules including search algorithms with heuristic design, constraint '
    'satisfaction for multi-ambulance dispatch, adversarial search for robust decision-making, '
    'and probabilistic reasoning for delay diagnosis into a cohesive, interactive application.')

add_heading('5.2 Key Achievements', level=2)
add_bullet('A* with the combined heuristic consistently finds optimal routes while exploring fewer nodes than BFS or UCS')
add_bullet('CSP with MRV + Backtracking + Forward Checking efficiently assigns multiple emergencies to hospitals')
add_bullet('Alpha-Beta Pruning achieves the same optimal decision as Minimax while exploring significantly fewer nodes')
add_bullet('HMM-based diagnosis accurately identifies hidden delay causes from observable evidence')
add_bullet('The interactive GUI provides real-time visualization of all AI techniques in action')

add_heading('5.3 Future Enhancements', level=2)
add_bullet('Integration with real-time GPS and traffic APIs for live routing')
add_bullet('Machine learning-based traffic prediction using historical data')
add_bullet('Mobile application for paramedics with real-time route updates')
add_bullet('Multi-city scalability with hierarchical graph decomposition')

# ================================================================
#  CHAPTER 6: REFERENCES
# ================================================================
doc.add_page_break()
add_heading('CHAPTER 6: REFERENCES', level=1)

refs = [
    'Stuart Russell, Peter Norvig, "Artificial Intelligence: A Modern Approach", 4th Edition, Pearson, 2020.',
    'T.H. Cormen, C.E. Leiserson, R.L. Rivest, C. Stein, "Introduction to Algorithms", 3rd Edition, MIT Press, 2009.',
    'P. Hart, N. Nilsson, B. Raphael, "A Formal Basis for the Heuristic Determination of Minimum Cost Paths", IEEE Transactions on Systems Science and Cybernetics, 1968.',
    'L.R. Rabiner, "A Tutorial on Hidden Markov Models and Selected Applications in Speech Recognition", Proceedings of the IEEE, Vol. 77, No. 2, 1989.',
    'R. Dechter, "Constraint Processing", Morgan Kaufmann, 2003.',
    'D.E. Knuth, R.W. Moore, "An Analysis of Alpha-Beta Pruning", Artificial Intelligence, 1975.',
    'J. Pearl, "Probabilistic Reasoning in Intelligent Systems: Networks of Plausible Inference", Morgan Kaufmann, 1988.',
    'Python Documentation, https://docs.python.org/3/',
    'Tkinter Documentation, https://docs.python.org/3/library/tkinter.html',
]
for i, ref in enumerate(refs, 1):
    add_para(f'[{i}] {ref}')

# -- Post-process: Force Times New Roman on ALL runs --
for paragraph in doc.paragraphs:
    for run in paragraph.runs:
        run.font.name = 'Times New Roman'
for table in doc.tables:
    for row in table.rows:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.name = 'Times New Roman'

doc.save(OUTPUT)
print(f'\n  Report saved to: {OUTPUT}')
print(f'  Template used:   {TEMPLATE}')
print('  Done!')
