"""
============================================================
  MODULE 1 — PEAS Description & Data Structure Showcase
============================================================
  PEAS: Performance measure, Environment, Actuators, Sensors
  for the Intelligent Ambulance Routing Agent.

  Also demonstrates usage of:
    Graphs, Trees, Lists, Dictionaries, Sets
============================================================
"""


# ============================================================
#  PEAS DEFINITION FOR AMBULANCE ROUTING AGENT
# ============================================================

PEAS_DEFINITION = {
    "Agent": "Intelligent Ambulance Routing Agent",

    "Performance": [
        "Minimize travel time from ambulance to hospital",
        "Minimize route cost (distance × traffic × road condition)",
        "Maximize patient survival probability (fastest route for critical)",
        "Minimize number of nodes explored (algorithmic efficiency)",
        "Select the optimal hospital based on emergency type",
        "Avoid obstacles and blocked roads",
        "Handle multiple simultaneous emergencies (CSP dispatch)",
    ],

    "Environment": [
        "City road network (weighted graph with 20+ intersections)",
        "4 hospitals with ICU, beds, specialty, emergency facilities",
        "Dynamic traffic conditions (7 scenarios: low, heavy, rain, etc.)",
        "Road obstacles (accidents, construction, floods, roadblocks)",
        "Restricted zones (school zones, pedestrian malls)",
        "No-entry zones (construction sites — impassable)",
        "One-way roads and priority ambulance lanes",
        "Traffic signals at key intersections",
        "Emergency zones (accident-prone areas)",
        "Weather conditions affecting road quality",
    ],

    "Actuators": [
        "Route selection (choose which path the ambulance takes)",
        "Hospital assignment (select destination hospital)",
        "Speed adjustment (based on emergency priority level)",
        "Rerouting (change path when obstacles are detected)",
        "Traffic signal preemption (ambulance priority lanes)",
        "Multi-ambulance dispatch (assign ambulances to emergencies)",
        "Alert hospital for immediate patient intake",
    ],

    "Sensors": [
        "GPS location of ambulance (current node on graph)",
        "Real-time traffic data on each road (traffic level 1-5)",
        "Road condition sensors (condition score 0.0-1.0)",
        "Obstacle detection (type: accident, flood, construction)",
        "Hospital status (available beds, ICU, emergency facility)",
        "Patient condition input (text classification to priority level)",
        "Weather data (clear, cloudy, rain, storm)",
        "Time-of-day and day-of-week information",
    ],
}

# ============================================================
#  AGENT TYPE CLASSIFICATION
# ============================================================

AGENT_TYPE = {
    "type": "Utility-Based Agent",
    "description": (
        "The ambulance routing agent is a utility-based agent because it "
        "does not just achieve a goal (reach hospital) — it maximizes a "
        "utility function that considers travel time, cost, patient priority, "
        "hospital suitability, and traffic conditions to find the BEST route, "
        "not just any route."
    ),
    "rational": True,
    "rationality_explanation": (
        "The agent is rational because for each percept sequence (traffic, "
        "obstacles, patient condition), it selects the action (route) that "
        "maximizes expected performance (minimizes cost/time while matching "
        "hospital capabilities to patient needs)."
    ),
}

# ============================================================
#  ENVIRONMENT PROPERTIES
# ============================================================

ENVIRONMENT_PROPERTIES = {
    "Observable":      "Partially Observable — traffic and obstacles are dynamic",
    "Deterministic":   "Stochastic — traffic changes, new obstacles can appear",
    "Episodic":        "Sequential — current routing decision affects future options",
    "Static":          "Dynamic — traffic and obstacles change during routing",
    "Discrete":        "Discrete — finite set of intersections and roads",
    "Single/Multi":    "Multi-agent — multiple ambulances and competing traffic",
}

# ============================================================
#  DATA STRUCTURE DEMONSTRATION
# ============================================================

class DataStructureShowcase:
    """
    Demonstrates all required data structures used in the project
    and their specific applications in ambulance routing.
    """

    def __init__(self):
        # ---- GRAPH ----
        # The city is represented as a weighted directed graph
        # Adjacency list: dict of node_id -> list of (neighbor, weight)
        self.graph_example = {
            "A":  [("I1", 3.0), ("I4", 2.5)],
            "I1": [("A", 3.0), ("I2", 3.5), ("I4", 3.5)],
            "I2": [("I1", 3.5), ("I3", 3.5), ("I5", 3.5)],
            "H1": [("I14", 3.5), ("I11", 8.0)],
        }

        # ---- TREE ----
        # Search tree generated during BFS/DFS/A*
        # Each node stores: (state, parent, cost, depth)
        self.search_tree_example = {
            "A":   {"parent": None,  "cost": 0,    "depth": 0},
            "I1":  {"parent": "A",   "cost": 3.0,  "depth": 1},
            "I4":  {"parent": "A",   "cost": 2.5,  "depth": 1},
            "I2":  {"parent": "I1",  "cost": 6.5,  "depth": 2},
            "I5":  {"parent": "I4",  "cost": 6.0,  "depth": 2},
        }

        # ---- LIST ----
        # Used for: paths, explored order, algorithm results
        self.path_example = ["A", "I1", "I2", "I3", "I13", "I14", "H1"]
        self.explored_order = ["A", "I4", "I1", "I7", "I5", "I2"]
        self.algorithm_results_list = [
            {"algo": "BFS", "cost": 24.5, "explored": 15},
            {"algo": "A*",  "cost": 21.3, "explored": 8},
        ]

        # ---- DICTIONARY ----
        # Used for: node storage, heuristic values, traffic data,
        # hospital info, CSP domains, HMM probabilities
        self.node_dict = {
            "H1": {"name": "City General Hospital", "beds": 120, "icu": 20},
            "H2": {"name": "Heart Care Center", "beds": 80, "icu": 15},
        }
        self.heuristic_dict = {
            "A": 15.3, "I1": 12.1, "I2": 9.8, "I3": 7.2, "H1": 0.0
        }
        self.hmm_probabilities = {
            "PeakHour": 0.25, "BadWeather": 0.10,
            "TrafficCongestion": 0.30, "Accident": 0.10,
        }

        # ---- SET ----
        # Used for: visited nodes, path edges, blocked roads
        self.visited_set = {"A", "I1", "I2", "I3", "I4"}
        self.blocked_roads_set = {("I2", "I3"), ("I6", "I13")}
        self.path_edge_set = {
            ("A", "I1"), ("I1", "I2"), ("I2", "I3"),
            ("I3", "I13"), ("I13", "I14"), ("I14", "H1")
        }

    def demonstrateAll(self):
        """Print demonstration of all data structures."""
        print("\n" + "=" * 65)
        print("  MODULE 1 — DATA STRUCTURES IN AMBULANCE ROUTING")
        print("=" * 65)

        # Graph
        print("\n  1. GRAPH (Adjacency List Representation)")
        print("  " + "-" * 50)
        for node, neighbors in self.graph_example.items():
            n_str = ", ".join(f"{n}(w={w})" for n, w in neighbors)
            print(f"     {node} -> [{n_str}]")

        # Tree
        print("\n  2. TREE (Search Tree during A*)")
        print("  " + "-" * 50)
        for node, info in self.search_tree_example.items():
            parent = info['parent'] or 'ROOT'
            print(f"     {node}: parent={parent}, "
                  f"cost={info['cost']}, depth={info['depth']}")

        # List
        print("\n  3. LIST (Route Path)")
        print("  " + "-" * 50)
        print(f"     Path: {' -> '.join(self.path_example)}")
        print(f"     Explored: {self.explored_order}")

        # Dictionary
        print("\n  4. DICTIONARY (Hospital Info)")
        print("  " + "-" * 50)
        for hid, info in self.node_dict.items():
            print(f"     {hid}: {info}")

        # Set
        print("\n  5. SET (Visited Nodes & Blocked Roads)")
        print("  " + "-" * 50)
        print(f"     Visited: {self.visited_set}")
        print(f"     Blocked: {self.blocked_roads_set}")

        print("\n" + "=" * 65)


# ============================================================
#  DISPLAY FUNCTIONS
# ============================================================

def printPEAS():
    """Print the PEAS description in a formatted table."""
    print("\n" + "=" * 65)
    print("  MODULE 1 — PEAS DESCRIPTION")
    print("  Agent: Intelligent Ambulance Routing Agent")
    print("=" * 65)

    for category in ["Performance", "Environment", "Actuators", "Sensors"]:
        print(f"\n  [{category.upper()}]")
        for item in PEAS_DEFINITION[category]:
            print(f"    - {item}")

    print("\n" + "=" * 65)
    print(f"  Agent Type: {AGENT_TYPE['type']}")
    print(f"  {AGENT_TYPE['description']}")
    print("=" * 65)

    print("\n  ENVIRONMENT PROPERTIES:")
    for prop, value in ENVIRONMENT_PROPERTIES.items():
        print(f"    {prop:<15}: {value}")
    print("=" * 65 + "\n")


# ============================================================
if __name__ == "__main__":
    printPEAS()
    ds = DataStructureShowcase()
    ds.demonstrateAll()
