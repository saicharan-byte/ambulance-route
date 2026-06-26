"""
============================================================
  CSP SOLVER MODULE — Constraint Satisfaction Problem
============================================================
  Uses MRV (Minimum Remaining Values) heuristic with
  Backtracking to assign multiple ambulances/emergencies
  to hospitals under real-world constraints.

  Variables   : Each emergency call needing a hospital
  Domains     : Available hospitals for each emergency
  Constraints : ICU capacity, bed capacity, max distance,
                specialty match, one-ambulance-per-emergency
  MRV         : Pick the emergency with fewest valid hospitals
============================================================
"""

import copy
from pathfinding import ucs
from city_graph import (NODE_HOSPITAL, NODE_RESTRICTED, NODE_NOENTRY)
from emergency_decision import (EmergencyDecisionEngine,
                                 EMERGENCY_LABELS,
                                 EMERGENCY_CRITICAL, EMERGENCY_SERIOUS)


# ============================================================
#  DATA CLASSES
# ============================================================

class EmergencyCall:
    """Represents a single emergency call requiring dispatch."""

    def __init__(self, call_id, ambulance_location, patient_condition,
                 priority_level=None):
        self.call_id            = call_id
        self.ambulance_location = ambulance_location
        self.patient_condition  = patient_condition
        # Auto-classify if not provided
        if priority_level is None:
            engine = EmergencyDecisionEngine()
            self.priority_level = engine.classifyEmergency(patient_condition)
        else:
            self.priority_level = priority_level

    def __repr__(self):
        return (f"EmergencyCall({self.call_id}: "
                f"{self.patient_condition}, "
                f"from={self.ambulance_location}, "
                f"level={EMERGENCY_LABELS.get(self.priority_level, '?')})")


class HospitalOption:
    """A hospital option for CSP domain — stores distance and compatibility."""

    def __init__(self, node_id, name, specialty, available_beds,
                 available_icu, distance, has_emergency):
        self.node_id        = node_id
        self.name           = name
        self.specialty      = specialty
        self.available_beds = available_beds
        self.available_icu  = available_icu
        self.distance       = distance
        self.has_emergency  = has_emergency

    def __repr__(self):
        return f"HospitalOption({self.node_id}: {self.name}, dist={self.distance:.1f})"


class CSPAssignment:
    """Result of a CSP assignment for one emergency."""

    def __init__(self, call_id, hospital_id, hospital_name, distance,
                 priority_level, patient_condition):
        self.call_id           = call_id
        self.hospital_id       = hospital_id
        self.hospital_name     = hospital_name
        self.distance          = distance
        self.priority_level    = priority_level
        self.patient_condition = patient_condition

    def __repr__(self):
        return (f"Assign({self.call_id} -> {self.hospital_name}, "
                f"dist={self.distance:.1f})")


# ============================================================
#  CONSTRAINT DEFINITIONS
# ============================================================

# Maximum distance thresholds (in cost units) based on emergency level
MAX_DISTANCE = {
    1: 50.0,     # Critical - must be close
    2: 80.0,     # Serious - moderate range
    3: 150.0,    # Stable - can go further
}

# Specialties that critical patients prefer
CRITICAL_SPECIALTIES = {
    "cardiac": "Cardiology",
    "heart":   "Cardiology",
    "trauma":  "Trauma",
    "child":   "Pediatrics",
    "kid":     "Pediatrics",
    "burn":    "Trauma",
}


# ============================================================
#  CSP SOLVER WITH MRV + BACKTRACKING
# ============================================================

class CSPSolver:
    """
    Constraint Satisfaction Problem solver for ambulance-hospital assignment.

    How it works:
    -------------
    1. VARIABLES:   Each emergency call is a variable to be assigned.
    2. DOMAINS:     Each variable's domain = list of reachable hospitals.
    3. CONSTRAINTS: Applied to filter invalid assignments:
                    - Hospital must have available beds/ICU
                    - Distance must be within threshold for emergency level
                    - Critical patients need ICU availability
                    - Specialty matching for critical conditions
                    - Hospital capacity isn't exceeded by multiple assignments
    4. MRV:         Always pick the emergency with the FEWEST remaining
                    valid hospital options — fail-first strategy.
    5. BACKTRACK:   If no valid hospital for an emergency, undo the last
                    assignment and try a different option.
    6. FORWARD CHECK: After each assignment, prune domains of remaining
                      variables (reduce hospital capacity counts).
    """

    def __init__(self, graph, traffic_manager=None):
        self.graph           = graph
        self.traffic_manager = traffic_manager
        self.steps_log       = []      # logs each step for explanation
        self.nodes_explored  = 0
        self.backtracks      = 0

    # ─────────────────────────────────────────────
    #  STEP 1: Build domains for each emergency
    # ─────────────────────────────────────────────
    def _buildDomains(self, emergencies):
        """
        For each emergency, compute the list of valid hospitals (domain).
        Each hospital option includes distance, beds, ICU, specialty.
        """
        hospitals = self.graph.getNodesByType(NODE_HOSPITAL)
        domains = {}

        for em in emergencies:
            options = []
            for h_node in hospitals:
                # Compute shortest path cost
                result = ucs(self.graph, em.ambulance_location, h_node.node_id)
                if not result.path:
                    continue  # unreachable

                dist = result.cost
                max_dist = MAX_DISTANCE.get(em.priority_level, 150.0)

                # CONSTRAINT: Distance threshold
                if dist > max_dist:
                    continue

                # Build hospital option
                beds = h_node.extra.get("beds", 0)
                icu  = h_node.extra.get("icu", 0)
                option = HospitalOption(
                    node_id        = h_node.node_id,
                    name           = h_node.name,
                    specialty      = h_node.extra.get("specialty", "General"),
                    available_beds = max(0, beds - int(beds * 0.6)),
                    available_icu  = max(0, icu - int(icu * 0.5)),
                    distance       = dist,
                    has_emergency  = h_node.extra.get("emergency", False),
                )

                # CONSTRAINT: Critical patients need ICU
                if em.priority_level == EMERGENCY_CRITICAL and option.available_icu <= 0:
                    continue

                # CONSTRAINT: Must have beds
                if option.available_beds <= 0:
                    continue

                # CONSTRAINT: Must have emergency facility for critical
                if em.priority_level == EMERGENCY_CRITICAL and not option.has_emergency:
                    continue

                options.append(option)

            # Sort domain by distance (nearest first)
            options.sort(key=lambda o: o.distance)
            domains[em.call_id] = options

        return domains

    # ---------------------------------------------
    #  STEP 2: MRV + Degree Heuristic
    # ---------------------------------------------
    def _degreeHeuristic(self, call_id, unassigned, domains):
        """
        Degree Heuristic: count how many OTHER unassigned variables
        share at least one hospital in common with this variable.
        Higher degree = more constraints on others = assign first.
        """
        my_hospitals = {o.node_id for o in domains.get(call_id, [])}
        degree = 0
        for other_id in unassigned:
            if other_id == call_id:
                continue
            other_hospitals = {o.node_id for o in domains.get(other_id, [])}
            if my_hospitals & other_hospitals:  # shared hospitals exist
                degree += 1
        return degree

    def _selectVariableMRV(self, unassigned, domains):
        """
        MRV (Minimum Remaining Values) Heuristic:
        Pick the emergency with the FEWEST valid hospital options.
        Tie-breaker 1: Degree Heuristic (most constraints on others).
        Tie-breaker 2: Higher priority (lower level number).
        """
        best_var    = None
        best_count  = float('inf')
        best_degree = -1
        best_level  = float('inf')

        for call_id in unassigned:
            count = len(domains[call_id])
            degree = self._degreeHeuristic(call_id, unassigned, domains)
            level = 3
            for em in self._current_emergencies:
                if em.call_id == call_id:
                    level = em.priority_level
                    break

            # MRV first, then Degree (higher=better), then priority
            if (count < best_count or
                (count == best_count and degree > best_degree) or
                (count == best_count and degree == best_degree and level < best_level)):
                best_var    = call_id
                best_count  = count
                best_degree = degree
                best_level  = level

        self.steps_log.append(
            f"  MRV selects: {best_var} "
            f"({best_count} option(s), degree={best_degree})"
        )
        return best_var

    # ---------------------------------------------
    #  STEP 2b: LCV - Order domain values
    # ---------------------------------------------
    def _orderDomainLCV(self, call_id, unassigned, domains):
        """
        LCV (Least Constraining Value) Heuristic:
        Order hospital options so the one that rules out the FEWEST
        options for other variables is tried first.
        """
        options = domains.get(call_id, [])
        if len(options) <= 1:
            return options

        scored = []
        for option in options:
            eliminated = 0
            for other_id in unassigned:
                if other_id == call_id:
                    continue
                for other_opt in domains.get(other_id, []):
                    if other_opt.node_id == option.node_id:
                        # This option shares a hospital with another variable
                        eliminated += 1
            scored.append((eliminated, option))

        # Sort ascending: least constraining (fewest eliminations) first
        scored.sort(key=lambda x: x[0])
        ordered = [opt for _, opt in scored]

        self.steps_log.append(
            f"  LCV order for {call_id}: "
            f"{[(o.name, e) for e, o in scored]}"
        )
        return ordered

    # ---------------------------------------------
    #  STEP 3: Check ALL constraints
    # ---------------------------------------------
    def _isConsistent(self, call_id, hospital_option, assignment, domains,
                      capacity_tracker):
        """
        Check ALL hard constraints for this assignment.
        Returns (is_valid, reason_string).
        """
        h_id = hospital_option.node_id
        h_node = self.graph.getNode(h_id)

        # Find emergency's priority
        em_level = 3
        for em in self._current_emergencies:
            if em.call_id == call_id:
                em_level = em.priority_level
                break

        # HARD CONSTRAINT 1: Hospital bed capacity
        beds_used = capacity_tracker.get(h_id, {}).get("beds", 0)
        if beds_used >= hospital_option.available_beds:
            self._logFilter(call_id, h_id, "BED_CAPACITY",
                            f"beds full ({beds_used}/{hospital_option.available_beds})")
            return False, "No beds remaining"

        # HARD CONSTRAINT 2: ICU capacity for critical
        if em_level == EMERGENCY_CRITICAL:
            icu_used = capacity_tracker.get(h_id, {}).get("icu", 0)
            if icu_used >= hospital_option.available_icu:
                self._logFilter(call_id, h_id, "ICU_CAPACITY",
                                f"ICU full ({icu_used}/{hospital_option.available_icu})")
                return False, "No ICU remaining"

        # HARD CONSTRAINT 3: No-Entry Zone check
        # Check if path to hospital goes through a no-entry node
        result = ucs(self.graph, self._getAmbulanceLoc(call_id), h_id)
        if result.path:
            for node_id in result.path:
                node = self.graph.getNode(node_id)
                if node and node.node_type == NODE_NOENTRY:
                    self._logFilter(call_id, h_id, "NO_ENTRY_ZONE",
                                    f"path passes through {node.name}")
                    return False, f"No-entry zone: {node.name}"

        # HARD CONSTRAINT 4: Restricted zone penalty for critical
        if em_level == EMERGENCY_CRITICAL and result.path:
            restricted_count = sum(
                1 for nid in result.path
                if self.graph.getNode(nid) and
                   self.graph.getNode(nid).node_type == NODE_RESTRICTED
            )
            if restricted_count > 0:
                self._logFilter(call_id, h_id, "RESTRICTED_ZONE",
                                f"critical patient route has {restricted_count} restricted zone(s)")
                return False, "Restricted zone on critical route"

        # HARD CONSTRAINT 5: Road closure check (already in pathfinding)
        if not result.path:
            self._logFilter(call_id, h_id, "ROAD_CLOSURE",
                            "no available path (roads blocked)")
            return False, "No path available (road closure)"

        return True, "OK"

    def _getAmbulanceLoc(self, call_id):
        """Get ambulance location for a call_id."""
        for em in self._current_emergencies:
            if em.call_id == call_id:
                return em.ambulance_location
        return "A"

    def _logFilter(self, call_id, hospital_id, constraint_name, detail):
        """Log constraint filtering for explainability."""
        self.steps_log.append(
            f"  FILTER: {call_id} x {hospital_id} "
            f"[{constraint_name}] {detail}"
        )

    # ─────────────────────────────────────────────
    #  STEP 4: Forward checking — prune domains
    # ─────────────────────────────────────────────
    def _forwardCheck(self, assigned_hospital_id, unassigned, domains,
                      capacity_tracker):
        """
        After making an assignment, prune domains of remaining variables.
        Remove hospital options that would violate capacity constraints.
        Returns True if all remaining domains are non-empty.
        """
        h_id = assigned_hospital_id

        for call_id in unassigned:
            new_domain = []
            for option in domains[call_id]:
                if option.node_id == h_id:
                    # Check if capacity still allows this
                    beds_used = capacity_tracker.get(h_id, {}).get("beds", 0)
                    if beds_used >= option.available_beds:
                        continue  # pruned!

                    # Check ICU for critical
                    em_level = 3
                    for em in self._current_emergencies:
                        if em.call_id == call_id:
                            em_level = em.priority_level
                            break
                    if em_level == EMERGENCY_CRITICAL:
                        icu_used = capacity_tracker.get(h_id, {}).get("icu", 0)
                        if icu_used >= option.available_icu:
                            continue  # pruned!

                new_domain.append(option)

            domains[call_id] = new_domain

            # If any domain becomes empty, fail early
            if len(new_domain) == 0:
                return False

        return True

    # ─────────────────────────────────────────────
    #  STEP 5: Backtracking search
    # ─────────────────────────────────────────────
    def _backtrack(self, assignment, unassigned, domains, capacity_tracker):
        """
        Recursive backtracking search with MRV + forward checking.

        1. If all variables assigned → return solution
        2. Pick next variable using MRV
        3. Try each value in its domain
        4. Check constraints → if valid, assign and recurse
        5. If no value works → BACKTRACK (undo and return failure)
        """
        # Base case: all emergencies assigned
        if not unassigned:
            return dict(assignment)

        self.nodes_explored += 1

        # MRV: pick most constrained emergency
        var = self._selectVariableMRV(unassigned, domains)

        # LCV: order domain values by least constraining first
        ordered_options = self._orderDomainLCV(var, unassigned, domains)

        for option in ordered_options:
            consistent, reason = self._isConsistent(
                var, option, assignment, domains, capacity_tracker
            )

            if consistent:
                # Make assignment
                assignment[var] = option
                self.steps_log.append(
                    f"  ASSIGN: {var} -> {option.name} "
                    f"(dist={option.distance:.1f})"
                )

                # Update capacity tracker
                old_tracker = copy.deepcopy(capacity_tracker)
                h_id = option.node_id
                if h_id not in capacity_tracker:
                    capacity_tracker[h_id] = {"beds": 0, "icu": 0}
                capacity_tracker[h_id]["beds"] += 1

                # Track ICU for critical
                em_level = 3
                for em in self._current_emergencies:
                    if em.call_id == var:
                        em_level = em.priority_level
                        break
                if em_level == EMERGENCY_CRITICAL:
                    capacity_tracker[h_id]["icu"] += 1

                # Forward check: prune remaining domains
                new_unassigned = [v for v in unassigned if v != var]
                saved_domains = copy.deepcopy(domains)

                if self._forwardCheck(h_id, new_unassigned, domains,
                                      capacity_tracker):
                    # Recurse
                    result = self._backtrack(
                        assignment, new_unassigned, domains, capacity_tracker
                    )
                    if result is not None:
                        return result

                # BACKTRACK: undo assignment
                self.backtracks += 1
                self.steps_log.append(
                    f"  BACKTRACK: Undo {var} -> {option.name}"
                )
                del assignment[var]
                capacity_tracker.clear()
                capacity_tracker.update(old_tracker)
                # Restore domains
                for k in saved_domains:
                    domains[k] = saved_domains[k]

            else:
                self.steps_log.append(
                    f"  SKIP: {var} -> {option.name} ({reason})"
                )

        # No valid assignment found for this variable
        return None

    # ─────────────────────────────────────────────
    #  PUBLIC API
    # ─────────────────────────────────────────────
    def solve(self, emergencies):
        """
        Solve the ambulance-hospital assignment CSP.

        Args:
            emergencies: list of EmergencyCall objects

        Returns:
            list of CSPAssignment, or None if no solution exists
        """
        self.steps_log.clear()
        self.nodes_explored = 0
        self.backtracks     = 0
        self._current_emergencies = emergencies

        self.steps_log.append("=" * 50)
        self.steps_log.append("  CSP SOLVER - MRV + Backtracking")
        self.steps_log.append("=" * 50)
        self.steps_log.append(f"  Emergencies: {len(emergencies)}")
        for em in emergencies:
            self.steps_log.append(
                f"    {em.call_id}: {em.patient_condition} "
                f"({EMERGENCY_LABELS[em.priority_level]}) "
                f"from {em.ambulance_location}"
            )

        # Build domains
        self.steps_log.append("\n  Building domains (valid hospitals)...")
        domains = self._buildDomains(emergencies)

        for em in emergencies:
            d = domains.get(em.call_id, [])
            self.steps_log.append(
                f"    {em.call_id}: {len(d)} option(s) - "
                f"{[o.name for o in d]}"
            )

        # Check for empty domains
        for em in emergencies:
            if not domains.get(em.call_id):
                self.steps_log.append(
                    f"\n  FAILED: {em.call_id} has NO valid hospitals! "
                    f"CSP unsolvable."
                )
                return None

        # Run backtracking with MRV
        self.steps_log.append("\n  Starting backtracking search...\n")
        unassigned = [em.call_id for em in emergencies]
        assignment = {}
        capacity_tracker = {}

        result = self._backtrack(assignment, unassigned, domains,
                                  capacity_tracker)

        if result is None:
            self.steps_log.append("\n  FAILED: No valid assignment found!")
            return None

        # Build result list
        assignments = []
        for em in emergencies:
            option = result[em.call_id]
            assignments.append(CSPAssignment(
                call_id           = em.call_id,
                hospital_id       = option.node_id,
                hospital_name     = option.name,
                distance          = option.distance,
                priority_level    = em.priority_level,
                patient_condition = em.patient_condition,
            ))

        self.steps_log.append(f"\n  SOLVED: Solution found!")
        self.steps_log.append(f"  Nodes explored: {self.nodes_explored}")
        self.steps_log.append(f"  Backtracks: {self.backtracks}")

        return assignments

    # ─────────────────────────────────────────────
    #  DISPLAY
    # ─────────────────────────────────────────────
    def getStepsLog(self):
        """Return the step-by-step log as a single string."""
        return "\n".join(self.steps_log)

    def printSolution(self, assignments):
        """Print the CSP solution table."""
        print("\n" + "=" * 75)
        print("  CSP ASSIGNMENT RESULT (MRV + Backtracking)")
        print("=" * 75)
        print(f"  {'Call':<8} {'Condition':<22} {'Level':<10} "
              f"{'Hospital':<25} {'Dist'}")
        print("-" * 75)
        for a in assignments:
            level = EMERGENCY_LABELS.get(a.priority_level, "?")
            print(f"  {a.call_id:<8} {a.patient_condition:<22} "
                  f"{level:<10} {a.hospital_name:<25} {a.distance:.1f}")
        print("=" * 75)
        print(f"  Nodes explored : {self.nodes_explored}")
        print(f"  Backtracks     : {self.backtracks}")
        print()


# ============================================================
#  LOCAL SEARCH CSP — Hill Climbing + Min-Conflicts
# ============================================================

class LocalSearchCSP:
    """
    Local Search approach to CSP:
      1. Start with a random complete assignment
      2. Iteratively fix constraint violations using Min-Conflicts
      3. Hill Climbing: pick the variable with most violations,
         reassign it to the value causing fewest conflicts.

    This is faster than backtracking for large problems but
    NOT guaranteed to find a solution (incomplete).
    """

    def __init__(self, graph, max_iterations=100):
        self.graph          = graph
        self.max_iterations = max_iterations
        self.steps_log      = []
        self.iterations     = 0

    def solve(self, emergencies):
        """Solve using local search with min-conflicts."""
        self.steps_log = []
        self.iterations = 0
        self.steps_log.append("=" * 55)
        self.steps_log.append("  LOCAL SEARCH CSP — Min-Conflicts")
        self.steps_log.append("=" * 55)

        # Build domains
        hospitals = self.graph.getNodesByType(NODE_HOSPITAL)
        domains = {}
        for em in emergencies:
            options = []
            for h in hospitals:
                result = ucs(self.graph, em.ambulance_location, h.node_id)
                if result.path:
                    options.append(HospitalOption(
                        h.node_id, h.name,
                        h.extra.get("specialty", "General"),
                        max(0, h.extra.get("beds", 0) - int(h.extra.get("beds", 0) * 0.6)),
                        max(0, h.extra.get("icu", 0) - int(h.extra.get("icu", 0) * 0.5)),
                        result.cost,
                        h.extra.get("emergency", False)
                    ))
            domains[em.call_id] = options

        # Step 1: Random initial assignment
        import random as rng
        assignment = {}
        for em in emergencies:
            if domains[em.call_id]:
                assignment[em.call_id] = rng.choice(domains[em.call_id])
            else:
                self.steps_log.append(f"  FAILED: No options for {em.call_id}")
                return None

        self.steps_log.append(f"\n  Initial random assignment:")
        for cid, opt in assignment.items():
            self.steps_log.append(f"    {cid} -> {opt.name}")

        # Step 2: Iteratively fix violations
        for iteration in range(self.max_iterations):
            self.iterations = iteration + 1
            conflicts = self._findConflicts(assignment, emergencies)

            if not conflicts:
                self.steps_log.append(
                    f"\n  SOLVED in {iteration + 1} iterations!"
                )
                break

            self.steps_log.append(
                f"\n  Iteration {iteration + 1}: "
                f"{len(conflicts)} conflict(s)"
            )

            # Pick a random conflicted variable
            var = rng.choice(conflicts)

            # Min-Conflicts: find value with fewest conflicts
            best_option = None
            min_conflicts = float('inf')
            for option in domains[var]:
                old = assignment[var]
                assignment[var] = option
                c = len(self._findConflicts(assignment, emergencies))
                assignment[var] = old
                if c < min_conflicts:
                    min_conflicts = c
                    best_option = option

            if best_option:
                old_name = assignment[var].name
                assignment[var] = best_option
                self.steps_log.append(
                    f"    {var}: {old_name} -> {best_option.name} "
                    f"(conflicts: {min_conflicts})"
                )

        # Build result
        result = []
        for em in emergencies:
            opt = assignment[em.call_id]
            result.append(CSPAssignment(
                em.call_id, opt.node_id, opt.name, opt.distance,
                em.priority_level, em.patient_condition
            ))

        self.steps_log.append(f"  Total iterations: {self.iterations}")
        remaining = self._findConflicts(assignment, emergencies)
        self.steps_log.append(f"  Remaining conflicts: {len(remaining)}")
        self.steps_log.append("=" * 55)

        return result if not remaining else None

    def _findConflicts(self, assignment, emergencies):
        """Find variables involved in constraint violations."""
        conflicts = []
        em_map = {e.call_id: e for e in emergencies}

        # Check capacity conflicts (two calls to same hospital)
        hospital_count = {}
        for cid, opt in assignment.items():
            hospital_count.setdefault(opt.node_id, []).append(cid)

        for hid, calls in hospital_count.items():
            opt = assignment[calls[0]]
            if len(calls) > opt.available_beds:
                conflicts.extend(calls)

            # ICU check for critical
            icu_needed = sum(1 for c in calls
                            if em_map[c].priority_level == EMERGENCY_CRITICAL)
            if icu_needed > opt.available_icu:
                for c in calls:
                    if em_map[c].priority_level == EMERGENCY_CRITICAL:
                        conflicts.append(c)

        return list(set(conflicts))

    def getLog(self):
        return "\n".join(self.steps_log)


# ============================================================
#  SAT — Satisfiability Checking for CSP Constraints
# ============================================================

class SATConstraintChecker:
    """
    SAT (Satisfiability) approach to CSP constraint verification.

    Models CSP constraints as Boolean clauses:
      - Each (emergency, hospital) pair is a Boolean variable
      - Constraints are expressed as logical clauses (CNF)
      - Checks if the set of constraints is satisfiable

    Clauses:
      1. At-Least-One: Each emergency must be assigned to at least one hospital
      2. At-Most-One:  Each emergency assigned to exactly one hospital
      3. Capacity:     Hospital cannot exceed bed/ICU limits
      4. Distance:     Critical patients must be within distance threshold
    """

    def __init__(self, graph):
        self.graph     = graph
        self.clauses   = []    # list of clauses (each clause = set of literals)
        self.variables = {}    # (call_id, hospital_id) -> variable index
        self.var_names = {}    # index -> (call_id, hospital_id)
        self.steps_log = []

    def buildSAT(self, emergencies, domains):
        """
        Convert CSP to SAT (CNF form).
        Variables: x_{call_id, hospital_id} = True if assigned.
        """
        self.clauses = []
        self.variables = {}
        self.var_names = {}
        self.steps_log = []

        self.steps_log.append("=" * 55)
        self.steps_log.append("  SAT — Constraint Satisfiability Check")
        self.steps_log.append("=" * 55)

        # Create variables
        var_idx = 1
        for em in emergencies:
            for opt in domains.get(em.call_id, []):
                key = (em.call_id, opt.node_id)
                self.variables[key] = var_idx
                self.var_names[var_idx] = key
                var_idx += 1

        self.steps_log.append(f"  Variables: {len(self.variables)}")

        # Clause 1: At-Least-One (each emergency -> at least one hospital)
        for em in emergencies:
            clause = set()
            for opt in domains.get(em.call_id, []):
                key = (em.call_id, opt.node_id)
                clause.add(self.variables[key])  # positive literal
            if clause:
                self.clauses.append(clause)
        self.steps_log.append(
            f"  At-Least-One clauses: {len(emergencies)}"
        )

        # Clause 2: At-Most-One (each emergency -> at most one hospital)
        amo_count = 0
        for em in emergencies:
            opts = domains.get(em.call_id, [])
            for i in range(len(opts)):
                for j in range(i + 1, len(opts)):
                    key_i = (em.call_id, opts[i].node_id)
                    key_j = (em.call_id, opts[j].node_id)
                    # NOT x_i OR NOT x_j
                    clause = {-self.variables[key_i], -self.variables[key_j]}
                    self.clauses.append(clause)
                    amo_count += 1
        self.steps_log.append(f"  At-Most-One clauses: {amo_count}")

        # Clause 3: Capacity constraints
        cap_count = 0
        hospitals = self.graph.getNodesByType(NODE_HOSPITAL)
        for h in hospitals:
            beds = max(0, h.extra.get("beds", 0) - int(h.extra.get("beds", 0) * 0.6))
            # If more emergencies than beds, some must be excluded
            h_vars = []
            for em in emergencies:
                key = (em.call_id, h.node_id)
                if key in self.variables:
                    h_vars.append(self.variables[key])
            if len(h_vars) > beds:
                # At most 'beds' can be assigned to this hospital
                from itertools import combinations
                for combo in combinations(h_vars, beds + 1):
                    clause = {-v for v in combo}
                    self.clauses.append(clause)
                    cap_count += 1
        self.steps_log.append(f"  Capacity clauses: {cap_count}")

        total = len(self.clauses)
        self.steps_log.append(f"  Total clauses: {total}")

        return total

    def checkSatisfiability(self, emergencies, domains):
        """
        Check if the CSP is satisfiable using simple DPLL-like approach.
        Returns (is_satisfiable, model_or_None).
        """
        self.buildSAT(emergencies, domains)

        # Simple satisfiability check: try to find a valid assignment
        # Use greedy approach (not full DPLL for simplicity)
        model = {}  # var_idx -> True/False

        # For each emergency, try to assign exactly one hospital
        used_hospitals = {}  # hospital_id -> count

        satisfiable = True
        for em in emergencies:
            assigned = False
            for opt in domains.get(em.call_id, []):
                key = (em.call_id, opt.node_id)
                var = self.variables.get(key)
                if var is None:
                    continue

                # Check capacity
                count = used_hospitals.get(opt.node_id, 0)
                if count < opt.available_beds:
                    # Check ICU for critical
                    if em.priority_level == EMERGENCY_CRITICAL:
                        icu_used = sum(1 for k, v in model.items()
                                      if v and k in self.var_names
                                      and self.var_names[k][1] == opt.node_id)
                        if icu_used >= opt.available_icu:
                            continue

                    model[var] = True
                    used_hospitals[opt.node_id] = count + 1
                    assigned = True

                    # Set all other vars for this emergency to False
                    for other_opt in domains.get(em.call_id, []):
                        other_key = (em.call_id, other_opt.node_id)
                        other_var = self.variables.get(other_key)
                        if other_var and other_var != var:
                            model[other_var] = False
                    break

            if not assigned:
                satisfiable = False
                self.steps_log.append(
                    f"\n  UNSATISFIABLE: Cannot assign {em.call_id}"
                )
                break

        if satisfiable:
            self.steps_log.append(f"\n  SATISFIABLE! Valid assignment found.")
            for var, val in model.items():
                if val and var in self.var_names:
                    cid, hid = self.var_names[var]
                    h = self.graph.getNode(hid)
                    h_name = h.name if h else hid
                    self.steps_log.append(f"    {cid} -> {h_name}")
        else:
            self.steps_log.append(f"\n  UNSATISFIABLE! No valid assignment.")

        self.steps_log.append("=" * 55)
        return satisfiable, model

    def getLog(self):
        return "\n".join(self.steps_log)


# ============================================================
#  DEMO / PRESET EMERGENCIES
# ============================================================

def createSampleEmergencies():
    """Create a sample set of simultaneous emergency calls."""
    return [
        EmergencyCall("E1", "A",   "cardiac arrest"),        # Critical
        EmergencyCall("E2", "I3",  "broken leg with bleeding"),  # Serious
        EmergencyCall("E3", "I7",  "severe trauma"),         # Critical
        EmergencyCall("E4", "I16", "mild headache"),         # Stable
        EmergencyCall("E5", "I5",  "chest pain"),            # Serious
    ]


if __name__ == "__main__":
    from city_graph import build_default_city

    city = build_default_city()
    solver = CSPSolver(city)

    emergencies = createSampleEmergencies()
    result = solver.solve(emergencies)

    print(solver.getStepsLog())
    if result:
        solver.printSolution(result)
    else:
        print("  No solution found!")
