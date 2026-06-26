"""
============================================================
  TRAFFIC PREDICTION & DYNAMIC ROUTING MODULE
============================================================
  Simulate traffic conditions, dynamically update road
  weights, and predict estimated arrival times.
============================================================
"""

import random
import time


# Traffic level constants
TRAFFIC_LOW      = 1
TRAFFIC_MEDIUM   = 2
TRAFFIC_MODERATE = 3
TRAFFIC_HEAVY    = 4
TRAFFIC_SEVERE   = 5

TRAFFIC_LABELS = {
    1: "Low",
    2: "Medium",
    3: "Moderate",
    4: "Heavy",
    5: "Severe / Accident"
}


class TrafficManager:
    """Manages traffic simulation and dynamic routing."""

    def __init__(self, graph):
        self.graph = graph
        self.traffic_history = []   # list of snapshots

    # ---------- Traffic simulation ----------
    def generateTraffic(self, scenario="random"):
        """
        Simulate traffic across all edges.
        Scenarios: random, low, medium, heavy, accident, peak_hour, night, rain
        """
        for edges in self.graph.adj.values():
            for edge in edges:
                if scenario == "low":
                    edge.traffic_level = random.choice([1, 1, 1, 2])
                    edge.road_condition = random.uniform(0.9, 1.0)
                elif scenario == "medium":
                    edge.traffic_level = random.choice([2, 2, 3, 3])
                    edge.road_condition = random.uniform(0.8, 1.0)
                elif scenario == "heavy":
                    edge.traffic_level = random.choice([3, 4, 4, 5])
                    edge.road_condition = random.uniform(0.6, 0.9)
                elif scenario == "accident":
                    edge.traffic_level = random.choice([3, 4, 5, 5])
                    edge.road_condition = random.uniform(0.4, 0.8)
                elif scenario == "peak_hour":
                    edge.traffic_level = random.choice([3, 4, 4, 5, 5])
                    edge.road_condition = random.uniform(0.7, 1.0)
                elif scenario == "night":
                    edge.traffic_level = random.choice([1, 1, 1, 2])
                    edge.road_condition = random.uniform(0.8, 1.0)
                elif scenario == "rain":
                    edge.traffic_level = random.choice([2, 3, 3, 4])
                    edge.road_condition = random.uniform(0.4, 0.7)
                else:  # random
                    edge.traffic_level = random.randint(1, 5)
                    edge.road_condition = random.uniform(0.5, 1.0)

        self._recordSnapshot(scenario)
        return scenario

    def updateTraffic(self, source=None, destination=None, traffic_level=None):
        """Dynamically change traffic on specific or random edges."""
        if source and destination and traffic_level:
            self.graph.updateRoadCondition(source, destination,
                                           traffic_level=traffic_level)
        else:
            # Random perturbation on a few edges
            all_edges = self.graph.getAllEdges()
            num_changes = max(1, len(all_edges) // 5)
            for edge in random.sample(all_edges, min(num_changes, len(all_edges))):
                delta = random.choice([-1, 0, 0, 1, 1])
                new_level = max(1, min(5, edge.traffic_level + delta))
                edge.traffic_level = new_level
        self._recordSnapshot("update")

    # ---------- Travel time ----------
    def calculateTravelTime(self, path):
        """Estimate total travel time (minutes) for a given path."""
        total_hours = 0
        for i in range(len(path) - 1):
            edge = self.graph.getEdge(path[i], path[i+1])
            if edge:
                total_hours += edge.dynamic_travel_time
            else:
                total_hours += 0.5  # fallback
        return total_hours * 60     # convert to minutes

    def estimateETA(self, path):
        """Return formatted ETA string."""
        minutes = self.calculateTravelTime(path)
        if minutes < 1:
            return f"{minutes*60:.0f} seconds"
        elif minutes < 60:
            return f"{minutes:.1f} minutes"
        else:
            h = int(minutes // 60)
            m = int(minutes % 60)
            return f"{h}h {m}m"

    # ---------- Prediction ----------
    def predictTrafficLevel(self, source, destination):
        """Simple probabilistic prediction based on history."""
        edge = self.graph.getEdge(source, destination)
        if not edge:
            return TRAFFIC_MEDIUM
        # weighted random prediction
        current = edge.traffic_level
        predictions = [
            max(1, current - 1),
            current,
            current,
            current,
            min(5, current + 1),
        ]
        return random.choice(predictions)

    # ---------- Internal ----------
    def _recordSnapshot(self, scenario):
        snapshot = {
            "time": time.time(),
            "scenario": scenario,
            "edges": {}
        }
        for src, edges in self.graph.adj.items():
            for e in edges:
                key = f"{src}->{e.destination}"
                snapshot["edges"][key] = {
                    "traffic": e.traffic_level,
                    "condition": round(e.road_condition, 2),
                    "available": e.available
                }
        self.traffic_history.append(snapshot)

    # ---------- Display ----------
    def printTrafficReport(self):
        """Print current traffic status for all roads."""
        print("\n" + "="*70)
        print("  TRAFFIC STATUS REPORT")
        print("="*70)
        print(f"  {'Road':<35} {'Traffic':<12} {'Condition':<12} {'Status'}")
        print("-"*70)
        seen = set()
        for src, edges in self.graph.adj.items():
            for e in edges:
                key = (min(src, e.destination), max(src, e.destination))
                if key in seen:
                    continue
                seen.add(key)
                src_name = self.graph.nodes[src].name if src in self.graph.nodes else src
                dst_name = (self.graph.nodes[e.destination].name
                            if e.destination in self.graph.nodes else e.destination)
                road = f"{src_name[:15]} → {dst_name[:15]}"
                tlabel = TRAFFIC_LABELS.get(e.traffic_level, "?")
                status = "OPEN" if e.available else "BLOCKED"
                print(f"  {road:<35} {tlabel:<12} {e.road_condition:<12.2f} {status}")
        print("="*70 + "\n")


if __name__ == "__main__":
    from city_graph import build_default_city
    city = build_default_city()
    tm = TrafficManager(city)
    tm.generateTraffic("heavy")
    tm.printTrafficReport()
    path = ["A", "I1", "I2", "I3", "I16", "I15", "H2"]
    print(f"ETA for sample path: {tm.estimateETA(path)}")
