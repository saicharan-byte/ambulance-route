"""
============================================================
  INTELLIGENT AMBULANCE ROUTING SYSTEM — Main Entry Point
============================================================
  Combines all modules:
    Module 1: PEAS & Data Structures      - peas.py
    Module 2: Search Algorithms            - pathfinding.py, heuristics.py
    Module 3: CSP (MRV, Backtracking, LCV, Local Search, SAT) - csp_solver.py
    Module 4: Adversarial Search           - adversarial_search.py
    Module 5: Reasoning Under Uncertainty  - hmm_reasoning.py, bayesian_network.py

  Supporting modules:
    City Graph, Traffic Manager, Emergency Decision,
    Obstacle Handler, Hospital Selector, Simulation,
    Performance, GUI, Map Manager

  Run this file to launch the application.
============================================================
"""

import sys
import os

# Ensure this directory is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from city_graph import build_default_city
from pathfinding import runAllAlgorithms, printComparisonTable
from heuristics import printHeuristicComparison, combinedHeuristic
from traffic_manager import TrafficManager
from emergency_decision import EmergencyDecisionEngine, EMERGENCY_LABELS
from obstacle_handler import ObstacleHandler
from hospital_selector import HospitalSelector
from simulation import Simulator
from performance import PerformanceEvaluator
from csp_solver import CSPSolver, LocalSearchCSP, SATConstraintChecker, createSampleEmergencies
from hmm_reasoning import HMMReasoningEngine
from peas import printPEAS, DataStructureShowcase
from adversarial_search import (
    RoutingGameState, compareAllSolvers,
    depthLimitedComparison, MultiAgentSolver
)
from bayesian_network import BayesRuleEngine, BayesianNetwork


def print_banner():
    print()
    print("+" + "=" * 60 + "+")
    print("|     INTELLIGENT AMBULANCE ROUTING SYSTEM                 |")
    print("|     AI-based Emergency Route Optimizer                   |")
    print("+" + "=" * 60 + "+")
    print()


def console_demo():
    """Run a full console demonstration of all modules."""
    print_banner()

    # ── MODULE 1: PEAS & Data Structures ──
    print("\n[MODULE 1] PEAS Description & Data Structures...")
    printPEAS()
    ds = DataStructureShowcase()
    ds.demonstrateAll()

    # ── MODULE 2: Search Algorithms ──
    print("\n[MODULE 2] Building city map & running search algorithms...")
    city = build_default_city()
    city.displayGraph()

    # Traffic
    tm = TrafficManager(city)
    tm.generateTraffic("heavy")
    tm.printTrafficReport()

    # Emergency decision
    engine = EmergencyDecisionEngine()
    engine.printPriorityTable()
    level = engine.printClassification("cardiac arrest")

    # Hospital selection
    hs = HospitalSelector(city, tm)
    hs.printHospitalRanking("A", level)
    best = hs.selectHospital("A", level)
    print(f"  Selected hospital: {best.name}\n")

    # Heuristic comparison
    printHeuristicComparison(city, "A", best.node_id, level)

    # Algorithm comparison
    def h_fn(g, n, gl):
        return combinedHeuristic(g, n, gl, level)
    results = runAllAlgorithms(city, "A", best.node_id, h_fn)
    printComparisonTable(results)

    # Obstacle handling
    oh = ObstacleHandler(city)
    oh.detectObstacle("I2", "I3", "Accident", 1.0)
    oh.printObstacles()
    alt = oh.findAlternateRoute("A", best.node_id, h_fn)
    if alt.path:
        print(f"  Alternate route: {' -> '.join(alt.path)}")
        print(f"  Cost: {alt.cost:.2f}")

    # Performance evaluation
    print("\n[MODULE 2] Performance evaluation...")
    city.reset()
    evaluator = PerformanceEvaluator(city)
    evaluator.printPerformanceTable("A", "H1")
    evaluator.printComplexityAnalysis()

    # Simulation
    print("\n[MODULE 2] Running simulations...")
    city_fresh = build_default_city()
    sim = Simulator(city_fresh)
    sim.runScenario("emergency_roadblock", "A", "cardiac arrest", delay=0.05)
    sim.runScenario("heavy_traffic", "A", "broken leg", delay=0.05)
    sim.printSummary()

    # ── MODULE 3: CSP (MRV + Backtracking + LCV + Local Search + SAT) ──
    print("\n[MODULE 3] CSP Multi-Dispatch (MRV + Backtracking)...")
    city_csp = build_default_city()
    csp = CSPSolver(city_csp)
    emergencies = createSampleEmergencies()
    result = csp.solve(emergencies)
    print(csp.getStepsLog())
    if result:
        csp.printSolution(result)

    print("\n[MODULE 3] Local Search CSP (Min-Conflicts)...")
    city_ls = build_default_city()
    ls_solver = LocalSearchCSP(city_ls)
    ls_result = ls_solver.solve(createSampleEmergencies())
    print(ls_solver.getLog())
    if ls_result:
        print("  Local Search found a valid assignment!")

    print("\n[MODULE 3] SAT Constraint Satisfiability Check...")
    city_sat = build_default_city()
    sat = SATConstraintChecker(city_sat)
    sat_emergencies = createSampleEmergencies()
    # Build domains for SAT
    from pathfinding import ucs as ucs_fn
    from city_graph import NODE_HOSPITAL as NH
    from csp_solver import HospitalOption
    sat_domains = {}
    for em in sat_emergencies:
        opts = []
        for h in city_sat.getNodesByType(NH):
            r = ucs_fn(city_sat, em.ambulance_location, h.node_id)
            if r.path:
                opts.append(HospitalOption(
                    h.node_id, h.name, h.extra.get("specialty", "General"),
                    max(0, h.extra.get("beds", 0) - int(h.extra.get("beds", 0) * 0.6)),
                    max(0, h.extra.get("icu", 0) - int(h.extra.get("icu", 0) * 0.5)),
                    r.cost, h.extra.get("emergency", False)
                ))
        sat_domains[em.call_id] = opts
    sat_ok, sat_model = sat.checkSatisfiability(sat_emergencies, sat_domains)
    print(sat.getLog())

    # ── MODULE 4: Adversarial Search ──
    print("\n[MODULE 4] Adversarial Search (Minimax vs Alpha-Beta vs Expectimax)...")
    city_adv = build_default_city()
    compareAllSolvers(city_adv, "A", "H1", max_depth=3)

    print("\n[MODULE 4] Depth-Limited Evaluation Comparison...")
    city_dl = build_default_city()
    state = RoutingGameState(city_dl, "A", "H1")
    depthLimitedComparison(state, max_depths=[2, 3, 4])

    print("\n[MODULE 4] Multi-Agent Reasoning...")
    city_ma = build_default_city()
    ma = MultiAgentSolver(city_ma, max_depth=3)
    agents = [("A", "H1", 1), ("I3", "H2", 2), ("I7", "H3", 3)]
    ma.solve(agents)
    print(ma.getLog())

    # ── MODULE 5: Reasoning Under Uncertainty ──
    print("\n[MODULE 5] Bayes' Rule...")
    bayes = BayesRuleEngine()
    evidence = {"high_traffic": True, "rain": False, "morning": True}
    posteriors = bayes.computePosterior(evidence)
    bayes.printBayesResult(evidence, posteriors)

    print("\n[MODULE 5] Bayesian Network Inference...")
    bn = BayesianNetwork()
    bn.printNetworkStructure()
    bn_evidence = {"Weather": "Rain", "TimeOfDay": "Morning", "Accident": "No"}
    _, bn_log = bn.infer(bn_evidence)
    print(bn_log)

    print("\n[MODULE 5] HMM Bottleneck Diagnosis...")
    hmm = HMMReasoningEngine()
    d1 = hmm.diagnoseDelay("Morning", "Weekday", "High", "Clear")
    print(hmm.getDiagnosisLog())
    hmm.printDiagnosis(d1)

    d2 = hmm.diagnoseDelay("Evening", "Weekday", "Severe", "Rain")
    print(hmm.getDiagnosisLog())
    hmm.printDiagnosis(d2)

    # Route delay probability analysis
    city_hmm = build_default_city()
    tm_hmm = TrafficManager(city_hmm)
    tm_hmm.generateTraffic("heavy")
    path_test = ["A", "I1", "I2", "I3", "I16", "I15", "H2"]
    delays = hmm.routeDelayProbability(path_test, city_hmm, tm_hmm)
    hmm.printRouteDelayAnalysis(delays, city_hmm)

    print("\n  All modules demonstrated successfully!\n")


def launch_gui():
    """Launch the Tkinter GUI."""
    from gui import AmbulanceRoutingGUI
    app = AmbulanceRoutingGUI()
    app.run()


def main():
    print_banner()
    print("  Select mode:")
    print("  [1] Launch GUI (Interactive Map)")
    print("  [2] Console Demo (All Modules)")
    print("  [3] Exit")
    print()

    choice = input("  Enter choice (1/2/3): ").strip()

    if choice == "1":
        launch_gui()
    elif choice == "2":
        console_demo()
    elif choice == "3":
        print("  Goodbye!")
        sys.exit(0)
    else:
        print("  Invalid choice. Launching GUI...")
        launch_gui()


if __name__ == "__main__":
    main()
