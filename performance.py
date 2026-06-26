"""
============================================================
  PERFORMANCE EVALUATION MODULE
============================================================
  Compare BFS, DFS, UCS, A* across metrics:
  travel time, path cost, nodes explored, execution time,
  memory usage, optimality.
============================================================
"""

import time
import sys
from pathfinding import (bfs, dfs, ucs, astar,
                         runAllAlgorithms, printComparisonTable)
from heuristics import combinedHeuristic
from traffic_manager import TrafficManager


class PerformanceEvaluator:
    """Evaluates and compares all pathfinding algorithms."""

    def __init__(self, graph):
        self.graph   = graph
        self.results = []

    def measureExecutionTime(self, algorithm_fn, *args, runs=5):
        """Measure average execution time of an algorithm over multiple runs."""
        times = []
        for _ in range(runs):
            t0 = time.perf_counter()
            result = algorithm_fn(*args)
            t1 = time.perf_counter()
            times.append(t1 - t0)
        avg_time = sum(times) / len(times)
        return avg_time, result

    def countExploredNodes(self, result):
        """Return number of explored nodes from a PathResult."""
        return result.explored

    def calculatePathCost(self, result):
        """Return total path cost from a PathResult."""
        return result.cost

    def estimateMemoryUsage(self, result):
        """Rough memory estimation based on explored nodes."""
        # Each explored node roughly stores: node_id, cost, parent
        node_bytes = 64  # approximate
        return result.explored * node_bytes

    def compareAlgorithms(self, start, goal, priority_level=1):
        """
        Run all algorithms and produce comparison data.
        Returns list of dicts with metrics.
        """
        def h_fn(g, n, gl):
            return combinedHeuristic(g, n, gl, priority_level)

        algorithms = [
            ("BFS",      bfs,      [self.graph, start, goal]),
            ("DFS",      dfs,      [self.graph, start, goal]),
            ("UCS",      ucs,      [self.graph, start, goal]),
            ("A*",       astar,    [self.graph, start, goal, h_fn]),
        ]

        comparison = []
        best_cost = float('inf')

        # First pass: find optimal cost
        for name, fn, args in algorithms:
            result = fn(*args)
            if result.cost < best_cost:
                best_cost = result.cost

        # Second pass: full evaluation
        for name, fn, args in algorithms:
            avg_time, result = self.measureExecutionTime(fn, *args)
            is_optimal = abs(result.cost - best_cost) < 0.001 if result.path else False

            entry = {
                "algorithm":     name,
                "path":          result.path,
                "path_length":   len(result.path),
                "cost":          result.cost,
                "explored":      result.explored,
                "exec_time_ms":  avg_time * 1000,
                "memory_bytes":  self.estimateMemoryUsage(result),
                "optimal":       is_optimal,
                "explored_order": result.explored_order,
            }
            comparison.append(entry)

        self.results = comparison
        return comparison

    # ---------- Display ----------
    def printPerformanceTable(self, start="A", goal="H1", priority_level=1):
        """Print detailed performance comparison table."""
        comparison = self.compareAlgorithms(start, goal, priority_level)

        print("\n" + "="*95)
        print(f"  PERFORMANCE EVALUATION  ({start} → {goal})")
        print("="*95)
        print(f"  {'Algorithm':<12} {'Path Len':<10} {'Cost':<12} {'Explored':<10} "
              f"{'Time(ms)':<12} {'Memory(B)':<12} {'Optimal'}")
        print("-"*95)

        for c in comparison:
            opt = "  ✓" if c["optimal"] else "  ✗"
            cost_str = f"{c['cost']:.2f}" if c['cost'] < float('inf') else "N/A"
            print(f"  {c['algorithm']:<12} {c['path_length']:<10} {cost_str:<12} "
                  f"{c['explored']:<10} {c['exec_time_ms']:<12.4f} "
                  f"{c['memory_bytes']:<12} {opt}")

        print("="*95)

        # Winner
        valid = [c for c in comparison if c["path_length"] > 0]
        if valid:
            fastest = min(valid, key=lambda x: x["exec_time_ms"])
            cheapest = min(valid, key=lambda x: x["cost"])
            fewest = min(valid, key=lambda x: x["explored"])
            print(f"\n  🏆 Fastest execution : {fastest['algorithm']} ({fastest['exec_time_ms']:.4f} ms)")
            print(f"  🏆 Lowest cost       : {cheapest['algorithm']} (cost={cheapest['cost']:.2f})")
            print(f"  🏆 Fewest explored   : {fewest['algorithm']} ({fewest['explored']} nodes)")
        print()
        return comparison

    def printComplexityAnalysis(self):
        """Print time/space complexity for each algorithm."""
        print("\n" + "="*70)
        print("  ALGORITHM COMPLEXITY ANALYSIS")
        print("="*70)
        complexities = [
            ("BFS",      "O(V + E)",   "O(V)",     "Complete, not optimal for weighted"),
            ("DFS",      "O(V + E)",   "O(V)",     "Not complete, not optimal"),
            ("UCS",      "O(E log V)", "O(V)",     "Complete, optimal"),
            ("A*",       "O(E log V)", "O(V)",     "Complete, optimal (admissible h)"),
        ]
        print(f"  {'Algorithm':<12} {'Time':<15} {'Space':<10} {'Properties'}")
        print("-"*70)
        for name, tc, sc, props in complexities:
            print(f"  {name:<12} {tc:<15} {sc:<10} {props}")
        print("="*70 + "\n")

    def printTrafficComparison(self, start="A", goal="H1"):
        """Compare algorithms under different traffic conditions."""
        tm = TrafficManager(self.graph)
        scenarios = ["low", "medium", "heavy", "peak_hour"]

        print("\n" + "="*85)
        print("  ALGORITHM PERFORMANCE UNDER TRAFFIC CONDITIONS")
        print("="*85)
        print(f"  {'Scenario':<14}", end="")
        for algo in ["BFS", "DFS", "UCS", "A*"]:
            print(f" {algo+' Cost':<14}", end="")
        print()
        print("-"*85)

        for scenario in scenarios:
            self.graph.reset()
            tm.generateTraffic(scenario)
            comparison = self.compareAlgorithms(start, goal)
            print(f"  {scenario:<14}", end="")
            for c in comparison:
                cost_str = f"{c['cost']:.2f}" if c['cost'] < float('inf') else "N/A"
                print(f" {cost_str:<14}", end="")
            print()

        self.graph.reset()
        print("="*85 + "\n")


if __name__ == "__main__":
    from city_graph import build_default_city
    city = build_default_city()
    evaluator = PerformanceEvaluator(city)
    evaluator.printPerformanceTable("A", "H1")
    evaluator.printComplexityAnalysis()
    evaluator.printTrafficComparison("A", "H1")
