"""
============================================================
  SIMULATION MODULE
============================================================
  Full ambulance routing simulation with scenario switching,
  ambulance movement, and console-based visualization.
============================================================
"""

import time
import random
from pathfinding import astar, ucs, runAllAlgorithms, printComparisonTable
from heuristics import combinedHeuristic
from traffic_manager import TrafficManager
from emergency_decision import EmergencyDecisionEngine, EMERGENCY_LABELS
from obstacle_handler import ObstacleHandler
from hospital_selector import HospitalSelector


class SimulationResult:
    """Stores results of a simulation run."""
    def __init__(self, scenario, path, cost, eta, hospital, emergency_level,
                 obstacles_encountered, rerouted):
        self.scenario              = scenario
        self.path                  = path
        self.cost                  = cost
        self.eta                   = eta
        self.hospital              = hospital
        self.emergency_level       = emergency_level
        self.obstacles_encountered = obstacles_encountered
        self.rerouted              = rerouted


class Simulator:
    """Runs ambulance routing simulations under various scenarios."""

    SCENARIOS = [
        "normal", "heavy_traffic", "multiple_hospitals",
        "emergency_roadblock", "rain", "peak_hour", "night"
    ]

    def __init__(self, graph):
        self.graph              = graph
        self.traffic_manager    = TrafficManager(graph)
        self.emergency_engine   = EmergencyDecisionEngine()
        self.obstacle_handler   = ObstacleHandler(graph)
        self.hospital_selector  = HospitalSelector(graph, self.traffic_manager)
        self.results            = []

    def simulateMovement(self, path, delay=0.3):
        """Simulate ambulance moving node-by-node along a path."""
        if not path:
            print("  No valid path to simulate.")
            return

        print("\n  ┌─────────────────────────────────────────┐")
        print("  │      AMBULANCE MOVEMENT SIMULATION      │")
        print("  └─────────────────────────────────────────┘\n")

        for i, node_id in enumerate(path):
            node = self.graph.nodes.get(node_id)
            name = node.name if node else node_id
            progress = "█" * (i + 1) + "░" * (len(path) - i - 1)
            pct = (i + 1) / len(path) * 100

            if i == 0:
                status = "🚑 STARTING"
            elif i == len(path) - 1:
                status = "🏥 ARRIVED!"
            else:
                status = "🚑 EN ROUTE"

            print(f"  Step {i+1:>2}/{len(path)} | {status} | {name}")
            print(f"           [{progress}] {pct:.0f}%")

            if delay > 0:
                time.sleep(delay)

        print(f"\n  ✅ Ambulance reached destination in {len(path)} steps.\n")

    def runScenario(self, scenario="normal", ambulance_loc="A",
                    patient_condition="critical", delay=0.1):
        """
        Run a complete simulation scenario.
        Returns SimulationResult.
        """
        print("\n" + "╔" + "═"*58 + "╗")
        print(f"║  SCENARIO: {scenario.upper():<46} ║")
        print("╚" + "═"*58 + "╝")

        # Reset graph
        self.graph.reset()
        self.obstacle_handler.clearAllObstacles()

        # 1. Apply traffic scenario
        traffic_map = {
            "normal":              "low",
            "heavy_traffic":       "heavy",
            "emergency_roadblock": "medium",
            "rain":                "rain",
            "peak_hour":           "peak_hour",
            "night":               "night",
            "multiple_hospitals":  "medium",
        }
        traffic_scenario = traffic_map.get(scenario, "random")
        self.traffic_manager.generateTraffic(traffic_scenario)
        print(f"  Traffic scenario: {traffic_scenario}")

        # 2. Add obstacles for specific scenarios
        obstacles_list = []
        if scenario == "emergency_roadblock":
            obs1 = self.obstacle_handler.detectObstacle("I2", "I3", "Roadblock", 1.0)
            obs2 = self.obstacle_handler.detectObstacle("I5", "I6", "Accident", 0.9)
            if obs1: obstacles_list.append(obs1)
            if obs2: obstacles_list.append(obs2)
            print(f"  Obstacles added: {len(obstacles_list)}")
        elif scenario == "rain":
            obs = self.obstacle_handler.detectObstacle("I9", "E1", "Flood", 1.0)
            if obs: obstacles_list.append(obs)

        # 3. Emergency classification
        level = self.emergency_engine.classifyEmergency(patient_condition)
        rules = self.emergency_engine.assignPriority(level)
        print(f"  Patient: {patient_condition} → {EMERGENCY_LABELS[level]}")
        print(f"  Route strategy: {rules['route_priority']}")

        # 4. Select hospital
        self.hospital_selector = HospitalSelector(self.graph, self.traffic_manager)
        best_hospital = self.hospital_selector.selectHospital(
            ambulance_loc, level
        )
        if best_hospital:
            print(f"  Target hospital: {best_hospital.name} (score={best_hospital.score:.3f})")
            goal = best_hospital.node_id
        else:
            print("  WARNING: No reachable hospital found!")
            return None

        # 5. Find route
        def h_fn(g, n, gl):
            return combinedHeuristic(g, n, gl, level)

        result = astar(self.graph, ambulance_loc, goal, h_fn)
        rerouted = False

        if not result.path:
            print("  A* failed, trying UCS...")
            result = ucs(self.graph, ambulance_loc, goal)
            rerouted = True

        if result.path:
            eta = self.traffic_manager.estimateETA(result.path)
            print(f"  Route found: {' → '.join(result.path)}")
            print(f"  Cost: {result.cost:.2f} | ETA: {eta}")
            self.simulateMovement(result.path, delay=delay)
        else:
            eta = "N/A"
            print("  ❌ No route available!")

        # Store result
        sim_result = SimulationResult(
            scenario, result.path, result.cost, eta,
            best_hospital.name if best_hospital else "None",
            level, len(obstacles_list), rerouted
        )
        self.results.append(sim_result)
        return sim_result

    def runAllScenarios(self, ambulance_loc="A", patient_condition="critical", delay=0.05):
        """Run all predefined scenarios."""
        self.results.clear()
        for scenario in self.SCENARIOS:
            self.runScenario(scenario, ambulance_loc, patient_condition, delay)
        self.printSummary()

    def displayRoute(self, path):
        """Display route as formatted text."""
        if not path:
            print("  No route to display.")
            return
        print("\n  ROUTE: ", end="")
        for i, node_id in enumerate(path):
            node = self.graph.nodes.get(node_id)
            name = node.name if node else node_id
            if i > 0:
                print(" → ", end="")
            print(name, end="")
        print("\n")

    # ---------- Summary ----------
    def printSummary(self):
        """Print summary of all simulation runs."""
        print("\n" + "="*85)
        print("  SIMULATION SUMMARY")
        print("="*85)
        print(f"  {'Scenario':<22} {'Hospital':<22} {'Cost':<10} {'ETA':<14} {'Obstacles':<10} {'Rerouted'}")
        print("-"*85)
        for r in self.results:
            rr = "Yes" if r.rerouted else "No"
            cost_str = f"{r.cost:.2f}" if r.cost < float('inf') else "N/A"
            print(f"  {r.scenario:<22} {r.hospital:<22} {cost_str:<10} "
                  f"{r.eta:<14} {r.obstacles_encountered:<10} {rr}")
        print("="*85 + "\n")


if __name__ == "__main__":
    from city_graph import build_default_city
    city = build_default_city()
    sim = Simulator(city)
    sim.runScenario("emergency_roadblock", "A", "cardiac arrest", delay=0.1)
    sim.runScenario("heavy_traffic", "A", "broken leg", delay=0.1)
    sim.printSummary()
