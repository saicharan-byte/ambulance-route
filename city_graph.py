"""
============================================================
  CITY GRAPH MODULE — City Map Representation
============================================================
  Purpose: Create and manage the city map as a weighted graph.
  Nodes: Intersections, hospitals, ambulance locations,
         traffic signals, emergency zones.
  Edges: Roads with distance, travel time, traffic level,
         road condition, availability.
============================================================
"""

import math
import random


# --------------- Node Types ---------------
NODE_INTERSECTION = "Intersection"
NODE_HOSPITAL     = "Hospital"
NODE_AMBULANCE    = "Ambulance"
NODE_SIGNAL       = "TrafficSignal"
NODE_EMERGENCY    = "EmergencyZone"
NODE_RESTRICTED   = "RestrictedZone"
NODE_NOENTRY      = "NoEntryZone"


class Node:
    """Represents a single location on the city map."""

    def __init__(self, node_id, name, node_type=NODE_INTERSECTION, x=0, y=0, **kwargs):
        self.node_id   = node_id
        self.name      = name
        self.node_type = node_type
        self.x         = x          # X-coordinate for heuristic / visualization
        self.y         = y          # Y-coordinate
        self.extra     = kwargs     # hospital beds, ICU, etc.

    def __repr__(self):
        return f"Node({self.node_id}, {self.name}, {self.node_type})"


class Edge:
    """Represents a road connecting two nodes."""

    def __init__(self, source, destination, distance,
                 travel_time=None, traffic_level=1,
                 road_condition=1.0, available=True, one_way=False,
                 priority_lane=False):
        self.source         = source
        self.destination    = destination
        self.distance       = distance                        # km
        self.base_distance  = distance
        self.travel_time    = travel_time or distance / 40    # hours (default 40 km/h)
        self.base_travel_time = self.travel_time
        self.traffic_level  = traffic_level                   # 1=low ... 5=heavy
        self.road_condition = road_condition                  # 0.0-1.0 (1=perfect)
        self.available      = available
        self.one_way        = one_way
        self.priority_lane  = priority_lane                   # ambulance priority lane

    @property
    def weight(self):
        """Dynamic weight combining distance, traffic, and road condition."""
        if not self.available:
            return float('inf')
        traffic_factor   = 1 + (self.traffic_level - 1) * 0.3   # 1.0 – 2.2
        condition_factor = 1 + (1 - self.road_condition) * 0.5   # penalty for bad roads
        return self.distance * traffic_factor * condition_factor

    @property
    def dynamic_travel_time(self):
        """Travel time adjusted for traffic and road condition."""
        if not self.available:
            return float('inf')
        traffic_factor   = 1 + (self.traffic_level - 1) * 0.35
        condition_factor = 1 + (1 - self.road_condition) * 0.4
        return self.travel_time * traffic_factor * condition_factor

    def __repr__(self):
        status = "OPEN" if self.available else "BLOCKED"
        return (f"Edge({self.source}->{self.destination}, "
                f"dist={self.distance:.1f}, traffic={self.traffic_level}, "
                f"cond={self.road_condition:.1f}, {status})")


class CityGraph:
    """Weighted directed/undirected graph representing a city map."""

    def __init__(self):
        self.nodes = {}          # node_id -> Node
        self.adj   = {}          # node_id -> [Edge, ...]

    # ---------- Node operations ----------
    def addNode(self, node_id, name, node_type=NODE_INTERSECTION, x=0, y=0, **kwargs):
        """Add a node (intersection, hospital, ambulance location, etc.)."""
        node = Node(node_id, name, node_type, x, y, **kwargs)
        self.nodes[node_id] = node
        if node_id not in self.adj:
            self.adj[node_id] = []
        return node

    def getNode(self, node_id):
        return self.nodes.get(node_id)

    def getNodesByType(self, node_type):
        return [n for n in self.nodes.values() if n.node_type == node_type]

    # ---------- Edge operations ----------
    def addEdge(self, source, destination, distance,
                travel_time=None, traffic_level=1,
                road_condition=1.0, available=True, one_way=False,
                priority_lane=False):
        """Connect two locations with a road."""
        edge = Edge(source, destination, distance,
                    travel_time, traffic_level, road_condition, available,
                    one_way, priority_lane)
        self.adj.setdefault(source, []).append(edge)
        if not one_way:
            rev = Edge(destination, source, distance,
                       travel_time, traffic_level, road_condition, available,
                       one_way, priority_lane)
            self.adj.setdefault(destination, []).append(rev)
        return edge

    def removeEdge(self, source, destination):
        """Remove / block a road between two nodes."""
        self.adj[source] = [e for e in self.adj.get(source, [])
                            if e.destination != destination]
        # also remove reverse if not one-way
        self.adj[destination] = [e for e in self.adj.get(destination, [])
                                 if e.destination != source]

    def getEdge(self, source, destination):
        for e in self.adj.get(source, []):
            if e.destination == destination:
                return e
        return None

    def getNeighbors(self, node_id):
        """Return list of (neighbor_id, edge) tuples for reachable neighbors."""
        return [(e.destination, e) for e in self.adj.get(node_id, []) if e.available]

    # ---------- Display ----------
    def displayGraph(self):
        """Print adjacency list representation."""
        print("\n" + "="*60)
        print("  CITY MAP — Adjacency List")
        print("="*60)
        for nid, edges in self.adj.items():
            node = self.nodes.get(nid)
            label = f"{node.name} [{node.node_type}]" if node else nid
            neighbors = []
            for e in edges:
                dest_node = self.nodes.get(e.destination)
                dest_name = dest_node.name if dest_node else e.destination
                status = "✓" if e.available else "✗"
                neighbors.append(f"{dest_name}(d={e.distance:.1f}, "
                                 f"t={e.traffic_level}, w={e.weight:.1f}) {status}")
            print(f"  {label}")
            for n in neighbors:
                print(f"      → {n}")
        print("="*60 + "\n")

    # ---------- Update operations ----------
    def updateRoadCondition(self, source, destination, traffic_level=None,
                            road_condition=None, available=None):
        """Update traffic or road status for an edge (and its reverse)."""
        for e in self.adj.get(source, []):
            if e.destination == destination:
                if traffic_level is not None:
                    e.traffic_level = traffic_level
                if road_condition is not None:
                    e.road_condition = road_condition
                if available is not None:
                    e.available = available
        for e in self.adj.get(destination, []):
            if e.destination == source:
                if traffic_level is not None:
                    e.traffic_level = traffic_level
                if road_condition is not None:
                    e.road_condition = road_condition
                if available is not None:
                    e.available = available

    def blockRoad(self, source, destination):
        """Mark a road as blocked (unavailable)."""
        self.updateRoadCondition(source, destination, available=False)

    def unblockRoad(self, source, destination):
        """Re-open a previously blocked road."""
        self.updateRoadCondition(source, destination, available=True)

    # ---------- Utility ----------
    def calculateDistance(self, id_a, id_b):
        """Euclidean distance between two nodes (using coordinates)."""
        a = self.nodes[id_a]
        b = self.nodes[id_b]
        return math.sqrt((a.x - b.x)**2 + (a.y - b.y)**2)

    def getAllEdges(self):
        """Return a flat list of all edges (no duplicates for undirected)."""
        seen = set()
        edges = []
        for src, el in self.adj.items():
            for e in el:
                key = (min(src, e.destination), max(src, e.destination))
                if key not in seen:
                    seen.add(key)
                    edges.append(e)
        return edges

    def reset(self):
        """Reset all edges to their base values."""
        for edges in self.adj.values():
            for e in edges:
                e.distance      = e.base_distance
                e.travel_time   = e.base_travel_time
                e.traffic_level = 1
                e.road_condition = 1.0
                e.available     = True


# ============================================================
#  DEFAULT CITY MAP BUILDER
# ============================================================
def build_default_city():
    """
    Build a sample city graph with:
      - 20 intersections
      - 4 hospitals
      - 1 ambulance starting location
      - multiple traffic signals & emergency zones
    Returns a CityGraph instance.
    """
    g = CityGraph()

    # ---- Nodes (id, name, type, x, y, **extra) ----
    # Ambulance
    g.addNode("A",  "Ambulance Base",     NODE_AMBULANCE,     50,  400)

    # Hospitals
    g.addNode("H1", "City General Hospital", NODE_HOSPITAL,   500, 100,
              beds=120, icu=20, emergency=True, specialty="General")
    g.addNode("H2", "Heart Care Center",     NODE_HOSPITAL,   700, 350,
              beds=80,  icu=15, emergency=True, specialty="Cardiology")
    g.addNode("H3", "Trauma Center",         NODE_HOSPITAL,   300, 50,
              beds=60,  icu=25, emergency=True, specialty="Trauma")
    g.addNode("H4", "Children's Hospital",   NODE_HOSPITAL,   650, 500,
              beds=90,  icu=10, emergency=True, specialty="Pediatrics")

    # Intersections
    g.addNode("I1",  "Main St & 1st Ave",    NODE_INTERSECTION, 150, 400)
    g.addNode("I2",  "Main St & 2nd Ave",    NODE_INTERSECTION, 250, 400)
    g.addNode("I3",  "Main St & 3rd Ave",    NODE_INTERSECTION, 350, 400)
    g.addNode("I4",  "Park Rd & 1st Ave",    NODE_INTERSECTION, 150, 300)
    g.addNode("I5",  "Park Rd & 2nd Ave",    NODE_INTERSECTION, 250, 300)
    g.addNode("I6",  "Park Rd & 3rd Ave",    NODE_INTERSECTION, 350, 300)
    g.addNode("I7",  "Lake Rd & 1st Ave",    NODE_INTERSECTION, 150, 200)
    g.addNode("I8",  "Lake Rd & 2nd Ave",    NODE_INTERSECTION, 250, 200)
    g.addNode("I9",  "Lake Rd & 3rd Ave",    NODE_INTERSECTION, 350, 200)
    g.addNode("I10", "Hill Rd & 1st Ave",    NODE_INTERSECTION, 150, 100)
    g.addNode("I11", "Hill Rd & 2nd Ave",    NODE_INTERSECTION, 250, 100)
    g.addNode("I12", "Hill Rd & 3rd Ave",    NODE_INTERSECTION, 350, 100)
    g.addNode("I13", "River Rd Junction",    NODE_INTERSECTION, 450, 300)
    g.addNode("I14", "Highway Exit A",       NODE_INTERSECTION, 550, 250)
    g.addNode("I15", "Highway Exit B",       NODE_INTERSECTION, 550, 450)
    g.addNode("I16", "Elm St Crossing",      NODE_INTERSECTION, 450, 450)

    # Traffic Signals
    g.addNode("T1", "Signal: Main/Park",     NODE_SIGNAL,       200, 350)
    g.addNode("T2", "Signal: Lake/Hill",     NODE_SIGNAL,       200, 150)

    # Emergency Zone
    g.addNode("E1", "Accident Zone North",   NODE_EMERGENCY,    300, 150)

    # Restricted Zones (ambulances should avoid if possible)
    g.addNode("R1", "School Zone",           NODE_RESTRICTED,   450, 200)
    g.addNode("R2", "Pedestrian Mall",       NODE_RESTRICTED,   600, 400)

    # No-Entry Zones (ambulances CANNOT pass through)
    g.addNode("N1", "Construction Site",     NODE_NOENTRY,      500, 450)

    # ---- Edges (source, dest, distance, travel_time, traffic, condition) ----
    edges_data = [
        # Ambulance connections
        ("A",  "I1",  3.0,  0.08, 1, 1.0),
        # Main Street (horizontal)
        ("I1", "I2",  3.5,  0.09, 2, 1.0),
        ("I2", "I3",  3.5,  0.09, 2, 0.9),
        ("I3", "I16", 4.0,  0.10, 3, 1.0),
        # Park Road (horizontal)
        ("I4", "I5",  3.5,  0.09, 2, 1.0),
        ("I5", "I6",  3.5,  0.09, 1, 1.0),
        ("I6", "I13", 4.0,  0.10, 2, 0.8),
        # Lake Road (horizontal)
        ("I7", "I8",  3.0,  0.08, 1, 1.0),
        ("I8", "I9",  3.0,  0.08, 1, 0.9),
        ("I9", "E1",  2.5,  0.06, 1, 0.7),
        # Hill Road (horizontal)
        ("I10","I11", 3.0,  0.08, 1, 1.0),
        ("I11","I12", 3.0,  0.08, 1, 1.0),
        ("I12","H3",  2.5,  0.06, 1, 1.0),
        # Vertical streets (1st Ave)
        ("I1", "I4",  3.5,  0.09, 2, 1.0),
        ("I4", "I7",  3.5,  0.09, 1, 1.0),
        ("I7", "I10", 3.5,  0.09, 1, 1.0),
        # Vertical streets (2nd Ave)
        ("I2", "I5",  3.5,  0.09, 2, 1.0),
        ("I5", "I8",  3.5,  0.09, 1, 1.0),
        ("I8", "I11", 3.5,  0.09, 1, 1.0),
        # Vertical streets (3rd Ave)
        ("I3", "I6",  3.5,  0.09, 2, 0.9),
        ("I6", "I9",  3.5,  0.09, 1, 0.8),
        ("I9", "I12", 3.5,  0.09, 1, 1.0),
        # Highway connections
        ("I13","I14", 4.5,  0.08, 1, 1.0),
        ("I14","H1",  3.5,  0.06, 1, 1.0),
        ("I14","H2",  5.0,  0.09, 2, 1.0),
        ("I16","I15", 4.0,  0.08, 2, 1.0),
        ("I15","H2",  5.0,  0.09, 1, 1.0),
        ("I15","H4",  4.5,  0.08, 1, 1.0),
        # Cross connections
        ("I13","I16", 5.0,  0.12, 3, 0.9),
        ("I11","H1",  8.0,  0.15, 2, 1.0),
        ("E1", "H3",  4.0,  0.10, 1, 0.7),
        # Signal edges
        ("I1", "T1",  1.5,  0.05, 2, 1.0),
        ("T1", "I5",  1.5,  0.05, 2, 1.0),
        ("I7", "T2",  1.5,  0.04, 1, 1.0),
        ("T2", "I10", 1.5,  0.04, 1, 1.0),
        # Restricted zone connections (passable but penalized)
        ("I13","R1",  3.0,  0.08, 2, 0.6),
        ("R1", "I14", 3.0,  0.08, 2, 0.6),
        ("I15","R2",  3.5,  0.09, 3, 0.5),
        ("R2", "H2",  3.0,  0.07, 3, 0.5),
    ]

    for src, dst, dist, tt, traf, cond in edges_data:
        g.addEdge(src, dst, dist, travel_time=tt, traffic_level=traf,
                  road_condition=cond)

    # ---- One-Way Roads ----
    g.addEdge("I13", "I9",  3.5, travel_time=0.07, traffic_level=1,
              road_condition=1.0, one_way=True)     # Highway ramp, one direction only
    g.addEdge("I16", "I13", 3.0, travel_time=0.06, traffic_level=2,
              road_condition=0.9, one_way=True)     # Overpass, one-way

    # ---- Ambulance Priority Lanes (faster travel for ambulances) ----
    g.addEdge("A",  "I4",  2.5, travel_time=0.04, traffic_level=1,
              road_condition=1.0, priority_lane=True)   # Direct priority lane
    g.addEdge("I3", "I13", 3.0, travel_time=0.05, traffic_level=1,
              road_condition=1.0, priority_lane=True)   # Emergency corridor
    g.addEdge("I6", "H3",  4.0, travel_time=0.06, traffic_level=1,
              road_condition=1.0, priority_lane=True)   # Hospital express lane

    return g


# ============================================================
if __name__ == "__main__":
    city = build_default_city()
    city.displayGraph()
    print(f"Total nodes : {len(city.nodes)}")
    print(f"Total edges : {len(city.getAllEdges())}")
