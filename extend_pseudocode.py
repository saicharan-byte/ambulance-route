"""
Extend the Capstone Report with additional pseudocode pages to reach ~30 pages.
Run this AFTER generate_report.py to add extra pseudocode into the existing report.
"""
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

INPUT = r'Capstone_Project_Report_FILLED_v2.docx'
OUTPUT = r'Capstone_Project_Report_FILLED_v2.docx'

doc = Document(INPUT)

def add_heading(text, level=1):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = {1: Pt(16), 2: Pt(14), 3: Pt(13)}.get(level, Pt(14))
    r.font.name = 'Times New Roman'
    r.font.color.rgb = RGBColor(0, 0, 0)
    if level == 1:
        p.space_before = Pt(18); p.space_after = Pt(10)
    else:
        p.space_before = Pt(12); p.space_after = Pt(6)

def add_para(text, bold=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(12)
    r.font.name = 'Times New Roman'

def add_code(text):
    """Add pseudocode block with monospace font and preserved indentation."""
    from docx.oxml.ns import qn
    from docx.shared import Inches as In
    lines = text.strip().split('\n')
    for line in lines:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.left_indent = In(0.5)
        p.paragraph_format.line_spacing = Pt(14)
        r = p.add_run(line)
        r.font.name = 'Courier New'
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(0, 0, 0)
        # Set east-asia font too for proper rendering
        rPr = r._element.get_or_add_rPr()
        rFonts = rPr.find(qn('w:rFonts'))
        if rFonts is None:
            rFonts = __import__('lxml.etree', fromlist=['etree']).SubElement(rPr, qn('w:rFonts'))
        rFonts.set(qn('w:ascii'), 'Courier New')
        rFonts.set(qn('w:hAnsi'), 'Courier New')
        rFonts.set(qn('w:cs'), 'Courier New')

def add_bullet(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.5)
    r = p.add_run('- ' + text)
    r.font.name = 'Times New Roman'; r.font.size = Pt(12)

# Find the "CHAPTER 4: OUTPUT SCREENS" heading index to insert BEFORE it
insert_before = None
for i, para in enumerate(doc.paragraphs):
    if 'CHAPTER 4' in para.text and 'OUTPUT' in para.text:
        insert_before = i
        break

# We'll append additional pseudocode pages at the end of the PSEUDO CODE section
# by adding them before Chapter 4. Since python-docx doesn't support insert,
# we'll add page breaks + content at the end and restructure.

# Simpler approach: just add more pseudocode pages AFTER the document's current content
# then move references. But easiest: append before save, the content goes after ch4/ch5.
# 
# BEST approach for user: We add the extra pseudocode at the end of the doc,
# and the user can manually move pages in Word. OR we rebuild the whole doc.
#
# Let's just add extra pages with pseudocode - user can reorder in Word.

doc.add_page_break()
add_heading('ADDITIONAL PSEUDO CODE', level=1)

# 1. BFS
add_heading('Breadth-First Search (BFS)', level=2)
add_para('BFS explores the graph level by level using a FIFO queue. It guarantees finding the shortest path in terms of number of edges (hops), but does not account for edge weights. Time complexity is O(V+E) where V is vertices and E is edges.', bold=False)
add_code('''function BFS(graph, start, goal):
    visited <- empty set
    queue <- FIFO queue with (start, [start])
    visited.add(start)
    explored_order <- empty list

    while queue is not empty:
        current, path <- dequeue from queue
        explored_order.append(current)

        if current == goal:
            cost <- calculatePathCost(graph, path)
            return PathResult("BFS", path, cost, |explored_order|)

        for each (neighbor_id, edge) in graph.getNeighbors(current):
            if neighbor_id not in visited:
                visited.add(neighbor_id)
                enqueue (neighbor_id, path + [neighbor_id]) to queue

    return PathResult("BFS", empty, INFINITY, |explored_order|)''')

# 2. DFS
add_heading('Depth-First Search (DFS)', level=2)
add_para('DFS explores as deep as possible along each branch before backtracking using a LIFO stack. It uses O(V+E) time but does not guarantee the optimal (least-cost) path. It is memory-efficient compared to BFS for deep graphs.', bold=False)
add_code('''function DFS(graph, start, goal):
    visited <- empty set
    stack <- LIFO stack with (start, [start])
    explored_order <- empty list

    while stack is not empty:
        current, path <- pop from stack

        if current in visited:
            continue
        visited.add(current)
        explored_order.append(current)

        if current == goal:
            cost <- calculatePathCost(graph, path)
            return PathResult("DFS", path, cost, |explored_order|)

        for each (neighbor_id, edge) in graph.getNeighbors(current):
            if neighbor_id not in visited:
                push (neighbor_id, path + [neighbor_id]) to stack

    return PathResult("DFS", empty, INFINITY, |explored_order|)''')

doc.add_page_break()

# 3. UCS
add_heading('Uniform Cost Search (UCS)', level=2)
add_para('UCS expands the node with the lowest cumulative path cost using a min-priority queue. It is guaranteed to find the optimal (minimum cost) path in weighted graphs. Time complexity is O(E log V) due to priority queue operations.', bold=False)
add_code('''function UCS(graph, start, goal):
    pq <- priority queue with (cost=0, start)
    came_from <- {start: None}
    cost_so_far <- {start: 0}
    explored_order <- empty list

    while pq is not empty:
        current_cost, current <- pop minimum from pq

        if current_cost > cost_so_far[current]:
            continue                         // skip stale entries

        explored_order.append(current)

        if current == goal:
            path <- reconstruct_path(came_from, start, goal)
            return PathResult("UCS", path, current_cost, |explored_order|)

        for each (neighbor_id, edge) in graph.getNeighbors(current):
            new_cost <- current_cost + edge.weight
            if new_cost < cost_so_far.get(neighbor_id, INFINITY):
                cost_so_far[neighbor_id] <- new_cost
                came_from[neighbor_id] <- current
                push (new_cost, neighbor_id) to pq

    return PathResult("UCS", empty, INFINITY, |explored_order|)''')

# 4. Greedy BFS
add_heading('Greedy Best-First Search', level=2)
add_para('Greedy Best-First Search uses only the heuristic function h(n) to guide exploration. It selects the node estimated to be closest to the goal. While fast, it is not optimal because it ignores actual path cost g(n). Time complexity is O(E log V).', bold=False)
add_code('''function GREEDY_BFS(graph, start, goal, heuristic_fn):
    pq <- priority queue with (h=0, start)
    came_from <- {start: None}
    visited <- empty set
    explored_order <- empty list

    while pq is not empty:
        h, current <- pop minimum from pq

        if current in visited:
            continue
        visited.add(current)
        explored_order.append(current)

        if current == goal:
            path <- reconstruct_path(came_from, start, goal)
            cost <- calculatePathCost(graph, path)
            return PathResult("Greedy BFS", path, cost, |explored_order|)

        for each (neighbor_id, edge) in graph.getNeighbors(current):
            if neighbor_id not in visited:
                came_from[neighbor_id] <- current
                h_val <- heuristic_fn(graph, neighbor_id, goal)
                push (h_val, neighbor_id) to pq

    return PathResult("Greedy BFS", empty, INFINITY, |explored_order|)''')

doc.add_page_break()

# 5. Combined Heuristic
add_heading('Combined Heuristic Function', level=2)
add_para('The combined heuristic integrates Euclidean distance, traffic levels, road conditions, and emergency priority into a single admissible estimate. This is the primary heuristic used by A* in the ambulance routing system. The priority factor ensures critical patients receive more aggressive routing.', bold=False)
add_code('''function COMBINED_HEURISTIC(graph, node_id, goal_id, priority_level):
    // Step 1: Base Euclidean distance
    node <- graph.getNode(node_id)
    goal <- graph.getNode(goal_id)
    dist <- sqrt((node.x - goal.x)^2 + (node.y - goal.y)^2) * SCALE

    // Step 2: Traffic factor from neighboring edges
    neighbors <- graph.getAdjacentEdges(node_id)
    if neighbors is not empty:
        avg_traffic <- mean(edge.traffic_level for edge in neighbors)
        avg_condition <- mean(edge.road_condition for edge in neighbors)
    else:
        avg_traffic <- 1
        avg_condition <- 1.0

    traffic_factor <- 1 + (avg_traffic - 1) * 0.12
    condition_factor <- 1 + (1 - avg_condition) * 0.2

    // Step 3: Emergency priority scaling
    if priority_level == CRITICAL:
        priority_factor <- 0.75
    else if priority_level == SERIOUS:
        priority_factor <- 0.90
    else:
        priority_factor <- 1.0

    return dist * traffic_factor * condition_factor * priority_factor''')

# 6. Hospital Selection
add_heading('Hospital Selection - Weighted Scoring', level=2)
add_para('The hospital selection algorithm ranks all reachable hospitals using a multi-criteria weighted scoring model. Weights are dynamically adjusted based on emergency severity. Critical patients prioritize travel time and ICU availability, while stable patients prioritize specialty match and bed count.', bold=False)
add_code('''function SELECT_HOSPITAL(graph, ambulance_location, emergency_level):
    hospitals <- graph.getHospitalNodes()
    max_dist <- 1;  max_time <- 1

    // Step 1: Compute distances using UCS
    for each hospital h in hospitals:
        result <- UCS(graph, ambulance_location, h.node_id)
        h.distance <- result.cost
        h.travel_time <- estimateTravelTime(result.path)
        max_dist <- max(max_dist, h.distance)
        max_time <- max(max_time, h.travel_time)

    // Step 2: Score each hospital
    for each hospital h in hospitals:
        dist_score <- 1 - (h.distance / max_dist)
        time_score <- 1 - (h.travel_time / max_time)
        bed_score <- min(1.0, h.available_beds / 20)
        icu_score <- min(1.0, h.available_icu / 5)
        emergency_score <- 1.0 if h.has_emergency else 0.0
        specialty_score <- 1.0 if h.specialty matches required else 0.3

        // Adjust weights by emergency level
        w <- getWeights(emergency_level)
        h.score <- w.dist * dist_score + w.time * time_score
                 + w.beds * bed_score + w.icu * icu_score
                 + w.emergency * emergency_score
                 + w.specialty * specialty_score

    // Step 3: Return highest scored hospital
    sort hospitals by score descending
    return hospitals[0]''')

doc.add_page_break()

# 7. Obstacle Detection and Rerouting
add_heading('Obstacle Detection and Alternative Routing', level=2)
add_para('When an obstacle is detected on the current route (accident, flood, construction), the system blocks the affected road segment and computes an alternate path. A* is used as the primary rerouter with UCS as fallback. The severity parameter controls whether the road is fully blocked or just degraded.', bold=False)
add_code('''function DETECT_OBSTACLE(graph, source, destination, type, severity):
    obstacle <- new Obstacle(source, destination, type, severity)
    obstacles.append(obstacle)

    if severity >= 0.9:
        graph.blockRoad(source, destination)     // fully blocked
    else:
        // Degrade road condition proportionally
        new_traffic <- min(5, 3 + int(severity * 3))
        new_condition <- max(0.1, 1.0 - severity)
        graph.updateRoadCondition(source, destination,
                                  new_traffic, new_condition)
    return obstacle

function REROUTE_AROUND_OBSTACLE(current_path, obstacle, heuristic_fn):
    // Check if obstacle affects current path
    affected <- false
    for i = 0 to length(current_path) - 2:
        if current_path[i] == obstacle.source AND
           current_path[i+1] == obstacle.destination:
            affected <- true
            break

    if not affected:
        return null                              // no reroute needed

    start <- current_path[0]
    goal <- current_path[last]

    // Try A* first, then fall back to UCS
    result <- A_STAR(graph, start, goal, heuristic_fn)
    if result.path is not empty:
        return result

    return UCS(graph, start, goal)               // fallback''')

doc.add_page_break()

# 8. Forward Checking
add_heading('CSP Forward Checking', level=2)
add_para('Forward checking is a look-ahead technique used after each CSP assignment. It prunes the domains of unassigned variables by removing values that would violate constraints given the current assignment. If any domain becomes empty, the algorithm detects failure early without further exploration.', bold=False)
add_code('''function FORWARD_CHECK(assigned_hospital_id, unassigned, domains, capacity_tracker):
    h_id <- assigned_hospital_id

    for each call_id in unassigned:
        new_domain <- empty list

        for each option in domains[call_id]:
            if option.hospital_id == h_id:
                // Check if capacity still allows this assignment
                beds_used <- capacity_tracker[h_id].beds
                if beds_used >= option.available_beds:
                    continue                     // pruned - no beds left

                // Check ICU for critical patients
                em_level <- getEmergencyLevel(call_id)
                if em_level == CRITICAL:
                    icu_used <- capacity_tracker[h_id].icu
                    if icu_used >= option.available_icu:
                        continue                 // pruned - no ICU left

            new_domain.append(option)

        domains[call_id] <- new_domain

        // Early failure detection
        if new_domain is empty:
            return false                         // domain wipeout detected

    return true                                  // all domains still viable''')

# 9. Local Search CSP
add_heading('Local Search CSP - Min-Conflicts', level=2)
add_para('Local Search CSP starts with a random complete assignment and iteratively fixes constraint violations. The Min-Conflicts heuristic selects the variable involved in the most violations and reassigns it to the value that causes the fewest conflicts. This is faster than backtracking for large problems but is incomplete.', bold=False)
add_code('''function LOCAL_SEARCH_CSP(emergencies, domains, max_iterations):
    // Step 1: Random initial assignment
    assignment <- {}
    for each emergency em in emergencies:
        assignment[em.call_id] <- random_choice(domains[em.call_id])

    // Step 2: Iteratively fix violations
    for iteration = 1 to max_iterations:
        conflicts <- FIND_CONFLICTS(assignment, emergencies)

        if conflicts is empty:
            return assignment                    // solution found

        // Pick a random conflicted variable
        var <- random_choice(conflicts)

        // Min-Conflicts: try each value, pick one with fewest conflicts
        best_option <- null
        min_conflict_count <- INFINITY

        for each option in domains[var]:
            old_value <- assignment[var]
            assignment[var] <- option
            c <- |FIND_CONFLICTS(assignment, emergencies)|
            assignment[var] <- old_value

            if c < min_conflict_count:
                min_conflict_count <- c
                best_option <- option

        assignment[var] <- best_option

    return null                                  // no solution in max_iterations''')

doc.add_page_break()

# 10. Minimax (plain, without pruning)
add_heading('Minimax Algorithm (Without Pruning)', level=2)
add_para('The basic Minimax algorithm exhaustively explores the game tree. The MAX player (ambulance) selects moves that maximize the evaluation score, while the MIN player (environment/traffic) selects actions that minimize it. This guarantees optimal play but explores all branches, making it slower than Alpha-Beta.', bold=False)
add_code('''function MINIMAX(state, depth, is_max_turn):
    if depth == 0 or state.isTerminal():
        return evaluate(state), None

    if is_max_turn:                              // Ambulance (MAX) turn
        best_score <- -INFINITY
        best_move <- None
        moves <- state.getAmbulanceMoves()

        if moves is empty:
            return evaluate(state), None

        for each (neighbor_id, edge) in moves:
            child <- state.applyAmbulanceMove(neighbor_id, edge)
            score, _ <- MINIMAX(child, depth-1, False)
            if score > best_score:
                best_score <- score
                best_move <- (neighbor_id, edge)

        return best_score, best_move

    else:                                        // Environment (MIN) turn
        worst_score <- +INFINITY
        worst_action <- None
        actions <- state.getEnvironmentActions()

        for each (action_type, src, dst) in actions:
            child <- state.applyEnvironmentAction(action_type, src, dst)
            score, _ <- MINIMAX(child, depth-1, True)
            if score < worst_score:
                worst_score <- score
                worst_action <- (action_type, src, dst)

        return worst_score, worst_action''')

# 11. Expectimax
add_heading('Expectimax Algorithm', level=2)
add_para('Expectimax replaces the MIN player with a CHANCE node that computes expected values based on traffic change probabilities: 70% no change, 20% increase by 1, and 10% increase by 2. This models traffic as stochastic rather than adversarial, producing more realistic routing decisions.', bold=False)
add_code('''function EXPECTIMAX(state, depth, is_max_turn):
    if depth == 0 or state.isTerminal():
        return evaluate(state), None

    if is_max_turn:                              // MAX: ambulance picks best
        best_score <- -INFINITY
        best_move <- None
        moves <- state.getAmbulanceMoves()

        if moves is empty:
            return evaluate(state), None

        for each (neighbor_id, edge) in moves:
            child <- state.applyAmbulanceMove(neighbor_id, edge)
            score, _ <- EXPECTIMAX(child, depth-1, False)
            if score > best_score:
                best_score <- score
                best_move <- (neighbor_id, edge)
        return best_score, best_move

    else:                                        // CHANCE node
        expected_score <- 0.0
        actions <- state.getEnvironmentActions()

        for each (action_type, src, dst) in actions:
            prob <- getTrafficProbability(action_type, |actions|)
            child <- state.applyEnvironmentAction(action_type, src, dst)
            score, _ <- EXPECTIMAX(child, depth-1, True)
            expected_score <- expected_score + prob * score

        return expected_score, None''')

doc.add_page_break()

# 12. Evaluation Function
add_heading('Adversarial Search Evaluation Function', level=2)
add_para('The evaluation function estimates state desirability for non-terminal states. Higher scores indicate better positions for the ambulance. It combines heuristic distance, traffic conditions, road quality, accumulated cost, and progress toward the goal.', bold=False)
add_code('''function EVALUATE_STATE(state, priority_level):
    if state.ambulance_node == state.goal_node:
        return 1000.0 - state.total_cost         // reached goal

    // Component 1: Heuristic distance to goal (negative = closer is better)
    h <- combinedHeuristic(graph, state.ambulance_node, state.goal_node, priority_level)
    distance_score <- -h

    // Component 2: Average traffic around current position
    neighbors <- graph.getAdjacentEdges(state.ambulance_node)
    avg_traffic <- mean(edge.traffic_level for edge in neighbors)
    avg_condition <- mean(edge.road_condition for edge in neighbors)
    traffic_score <- -(avg_traffic - 1) * 2
    condition_score <- avg_condition * 3

    // Component 3: Cost penalty and progress bonus
    cost_penalty <- -state.total_cost * 0.5
    progress_bonus <- |state.visited| * 0.5

    return distance_score + traffic_score + condition_score
         + cost_penalty + progress_bonus''')

# 13. Viterbi
add_heading('HMM Viterbi Algorithm', level=2)
add_para('The Viterbi algorithm finds the single most likely sequence of hidden states that explains a given observation sequence. It uses dynamic programming with maximization (instead of summation as in the Forward algorithm) and maintains backpointers for path reconstruction.', bold=False)
add_code('''function VITERBI(observations):
    states <- [PeakHour, BadWeather, DelayInRoute,
               TrafficCongestion, PatientCondition, Accident]
    T <- length(observations)

    // Initialization (t = 0)
    for each state s in states:
        V[0][s] <- initial_prob[s] * emission_prob(s, observations[0])
        backpointer[0][s] <- None

    // Recursion (t = 1 to T-1)
    for t = 1 to T-1:
        for each state s in states:
            best_prev <- None
            best_val <- -1
            for each prev_state in states:
                val <- V[t-1][prev_state] * transition[prev_state][s]
                if val > best_val:
                    best_val <- val
                    best_prev <- prev_state
            V[t][s] <- best_val * emission_prob(s, observations[t])
            backpointer[t][s] <- best_prev

    // Termination: find best final state
    best_final <- argmax over s of V[T-1][s]
    best_prob <- V[T-1][best_final]

    // Backtrack to find best path
    best_path <- [best_final]
    for t = T-1 down to 1:
        best_path.insert(0, backpointer[t][best_path[0]])

    return best_path, best_prob''')

doc.add_page_break()

# 14. Bayesian Network Inference
add_heading('Bayesian Network Inference', level=2)
add_para('The Bayesian Network performs probabilistic inference over a directed acyclic graph (DAG). Given observed evidence (weather, time of day, accident status), it computes the posterior probability of each delay cause by marginalizing over unobserved variables using conditional probability tables (CPTs).', bold=False)
add_code('''function BAYESIAN_INFERENCE(evidence):
    weather <- evidence["Weather"]
    time_of_day <- evidence["TimeOfDay"]
    accident <- evidence["Accident"]

    // Step 1: Query traffic level distribution from CPT
    traffic_dist <- P(TrafficLevel | Weather=weather, TimeOfDay=time_of_day)
    // Returns: {Low: p1, Medium: p2, High: p3, Severe: p4}

    // If traffic is directly observed, use it
    if "TrafficLevel" in evidence:
        traffic_dist <- {evidence["TrafficLevel"]: 1.0}

    // Step 2: Marginalize over TrafficLevel to get P(DelayCause)
    cause_probs <- empty dict (default 0)

    for each (traffic_level, t_prob) in traffic_dist:
        delay_dist <- P(DelayCause | TrafficLevel=traffic_level,
                                     Accident=accident)
        for each (cause, c_prob) in delay_dist:
            cause_probs[cause] += t_prob * c_prob

    // Step 3: Normalize to get valid posterior
    total <- sum of all cause_probs values
    for each cause in cause_probs:
        cause_probs[cause] <- cause_probs[cause] / total

    return cause_probs''')

# 15. Bayes Rule
add_heading("Bayes' Rule Computation", level=2)
add_para("Bayes' Rule computes posterior probability P(Cause|Evidence) from the prior P(Cause), likelihood P(Evidence|Cause), and marginal P(Evidence). Multiple evidence factors are combined by multiplying their individual likelihoods, then normalizing to ensure probabilities sum to 1.", bold=False)
add_code('''function BAYES_POSTERIOR(evidence):
    causes <- [PeakHour, BadWeather, TrafficCongestion,
               Accident, Construction, PatientDelay]
    posteriors <- empty dict

    for each cause in causes:
        // Start with prior probability P(Cause)
        prob <- P_prior(cause)

        // Multiply by each evidence likelihood P(Evidence_i | Cause)
        if "high_traffic" in evidence:
            if evidence["high_traffic"] is True:
                prob <- prob * P(HighTraffic | cause)
            else:
                prob <- prob * (1 - P(HighTraffic | cause))

        if "rain" in evidence:
            if evidence["rain"] is True:
                prob <- prob * P(Rain | cause)
            else:
                prob <- prob * (1 - P(Rain | cause))

        if "morning" in evidence:
            if evidence["morning"] is True:
                prob <- prob * P(Morning | cause)
            else:
                prob <- prob * (1 - P(Morning | cause))

        posteriors[cause] <- prob

    // Normalize: P(B) = sum of all numerators
    total <- sum of all posteriors values
    for each cause in posteriors:
        posteriors[cause] <- posteriors[cause] / total

    return posteriors                            // P(Cause | Evidence)''')

doc.add_page_break()

# 16. Traffic Simulation
add_heading('Dynamic Traffic Simulation', level=2)
add_para('The traffic manager simulates realistic traffic conditions across all road segments. Seven predefined scenarios model different conditions. Each scenario assigns traffic levels (1-5) and road condition ratings (0.0-1.0) to every edge in the graph using probability distributions.', bold=False)
add_code('''function GENERATE_TRAFFIC(graph, scenario):
    for each edge in graph.getAllEdges():
        if scenario == "heavy":
            edge.traffic_level <- random_choice([3, 4, 4, 5])
            edge.road_condition <- random_uniform(0.6, 0.9)
        else if scenario == "peak_hour":
            edge.traffic_level <- random_choice([3, 4, 4, 5, 5])
            edge.road_condition <- random_uniform(0.7, 1.0)
        else if scenario == "rain":
            edge.traffic_level <- random_choice([2, 3, 3, 4])
            edge.road_condition <- random_uniform(0.4, 0.7)
        else if scenario == "night":
            edge.traffic_level <- random_choice([1, 1, 1, 2])
            edge.road_condition <- random_uniform(0.8, 1.0)
        else:
            edge.traffic_level <- random_int(1, 5)
            edge.road_condition <- random_uniform(0.5, 1.0)

    recordSnapshot(scenario)

function CALCULATE_EDGE_WEIGHT(distance, traffic_level, road_condition):
    traffic_factor <- 1 + (traffic_level - 1) * 0.3
    condition_factor <- 1 + (1 - road_condition) * 0.5
    return distance * traffic_factor * condition_factor''')

# 17. Multi-Agent Reasoning
add_heading('Multi-Agent Adversarial Reasoning', level=2)
add_para('When multiple ambulances are active simultaneously, each ambulance is modeled as a MAX agent that optimizes its own route. Agents take sequential turns; each agent\'s routing choice increases traffic on the chosen edges, affecting subsequent agents\' decisions. Critical patients use an aggressive evaluation function.', bold=False)
add_code('''function MULTI_AGENT_SOLVE(graph, agent_configs):
    results <- empty list

    for each (amb_location, goal, priority) in agent_configs:
        state <- new RoutingGameState(graph, amb_location, goal)

        // Select evaluation function based on priority
        if priority == CRITICAL:
            eval_fn <- aggressiveEvaluation
        else:
            eval_fn <- standardEvaluation

        // Solve using Alpha-Beta Pruning
        solver <- new AlphaBetaSolver(max_depth=3, eval_fn)
        (best_move, score) <- solver.solve(state)

        if best_move is not null:
            // Apply this agent's move: increase traffic for others
            edge <- best_move.edge
            edge.traffic_level <- min(5, edge.traffic_level + 1)

        results.append((best_move, score))

    return results''')

# Post-process: Force Times New Roman
for paragraph in doc.paragraphs:
    for run in paragraph.runs:
        run.font.name = 'Times New Roman'

doc.save(OUTPUT)
print(f'\n  Extended report saved to: {OUTPUT}')
print('  Additional pseudocode pages added successfully!')
print('  Done!')
