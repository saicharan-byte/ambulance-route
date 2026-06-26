"""
============================================================
  MAP MANAGEMENT MODULE — Map History & Generation
============================================================
  Provides MapData serialization, random map generation,
  map history navigation, and JSON file persistence.
============================================================
"""

import json
import os
import random
import math
import copy
import time

from city_graph import (
    CityGraph, Node, Edge,
    NODE_INTERSECTION, NODE_HOSPITAL, NODE_AMBULANCE,
    NODE_SIGNAL, NODE_EMERGENCY, NODE_RESTRICTED, NODE_NOENTRY,
    build_default_city,
)


# ============================================================
#  MapData — Serializable snapshot of a complete map
# ============================================================
class MapData:
    """Stores a complete, serializable snapshot of a city graph."""

    def __init__(self, name="Untitled Map", graph=None):
        self.name = name
        self.timestamp = time.time()
        self.nodes_data = []   # list of dicts
        self.edges_data = []   # list of dicts

        if graph:
            self._capture(graph)

    # ---------- Capture from live graph ----------
    def _capture(self, graph):
        """Snapshot every node and edge from a CityGraph."""
        self.nodes_data = []
        for nid, node in graph.nodes.items():
            self.nodes_data.append({
                "id":        node.node_id,
                "name":      node.name,
                "type":      node.node_type,
                "x":         node.x,
                "y":         node.y,
                "extra":     node.extra,
            })

        seen = set()
        self.edges_data = []
        for src_id, edges in graph.adj.items():
            for e in edges:
                key = (e.source, e.destination)
                if key in seen:
                    continue
                seen.add(key)
                self.edges_data.append({
                    "source":        e.source,
                    "destination":   e.destination,
                    "distance":      e.base_distance,
                    "travel_time":   e.base_travel_time,
                    "traffic_level": e.traffic_level,
                    "road_condition":e.road_condition,
                    "available":     e.available,
                    "one_way":       e.one_way,
                    "priority_lane": e.priority_lane,
                })

    # ---------- Restore to a live graph ----------
    def restore(self):
        """Build a fresh CityGraph from this snapshot."""
        g = CityGraph()
        for nd in self.nodes_data:
            extra = nd.get("extra", {})
            g.addNode(nd["id"], nd["name"], nd["type"],
                      nd["x"], nd["y"], **extra)

        # Separate one-way edges from two-way to avoid double-adding
        for ed in self.edges_data:
            one_way = ed.get("one_way", False)
            g.adj.setdefault(ed["source"], [])
            fwd = Edge(
                ed["source"], ed["destination"], ed["distance"],
                travel_time=ed["travel_time"],
                traffic_level=ed["traffic_level"],
                road_condition=ed["road_condition"],
                available=ed["available"],
                one_way=one_way,
                priority_lane=ed.get("priority_lane", False),
            )
            g.adj[ed["source"]].append(fwd)

            if not one_way:
                g.adj.setdefault(ed["destination"], [])
                rev = Edge(
                    ed["destination"], ed["source"], ed["distance"],
                    travel_time=ed["travel_time"],
                    traffic_level=ed["traffic_level"],
                    road_condition=ed["road_condition"],
                    available=ed["available"],
                    one_way=one_way,
                    priority_lane=ed.get("priority_lane", False),
                )
                g.adj[ed["destination"]].append(rev)
        return g

    # ---------- JSON serialization ----------
    def to_dict(self):
        return {
            "name":       self.name,
            "timestamp":  self.timestamp,
            "nodes":      self.nodes_data,
            "edges":      self.edges_data,
        }

    @classmethod
    def from_dict(cls, d):
        md = cls(name=d.get("name", "Untitled"))
        md.timestamp  = d.get("timestamp", 0)
        md.nodes_data = d.get("nodes", [])
        md.edges_data = d.get("edges", [])
        return md


# ============================================================
#  Random Map Generator
# ============================================================
# --- Name pools for generated maps ---
_STREET_NAMES = [
    "Oak", "Elm", "Pine", "Maple", "Cedar", "Birch", "Willow",
    "Cherry", "Ash", "Spruce", "Walnut", "Poplar", "Cypress",
    "Holly", "Magnolia", "Sycamore", "Chestnut", "Hemlock",
]
_AVE_NAMES = [
    "1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th",
]
_HOSPITAL_NAMES = [
    "City General Hospital", "Heart Care Center", "Trauma Center",
    "Children's Hospital", "Regional Medical Center",
    "Emergency Care Unit", "Metro Health Clinic",
    "University Hospital", "St. Mary's Hospital",
    "Sunrise Medical Center", "Apollo Hospital",
]
_SPECIALTIES = ["General", "Cardiology", "Trauma", "Pediatrics",
                "Neurology", "Orthopedics", "Oncology"]


def generateRandomMap(num_intersections=16, num_hospitals=4,
                      num_ambulances=1, num_signals=2,
                      num_emergency=1, map_name=None):
    """
    Generate a completely random, connected city map.
    Returns a MapData object.
    """
    g = CityGraph()
    grid_cols = max(4, int(math.ceil(math.sqrt(num_intersections))))
    grid_rows = max(4, int(math.ceil(num_intersections / grid_cols)))
    spacing_x = 120
    spacing_y = 100

    used_names = set()

    def _unique_street():
        for _ in range(50):
            s = f"{random.choice(_STREET_NAMES)} St & {random.choice(_AVE_NAMES)} Ave"
            if s not in used_names:
                used_names.add(s)
                return s
        return f"Junction {random.randint(100,999)}"

    # --- 1. Create grid of intersections ---
    grid = {}
    node_count = 0
    for row in range(grid_rows):
        for col in range(grid_cols):
            if node_count >= num_intersections:
                break
            node_count += 1
            nid = f"I{node_count}"
            x = 80 + col * spacing_x + random.randint(-20, 20)
            y = 80 + row * spacing_y + random.randint(-20, 20)
            g.addNode(nid, _unique_street(), NODE_INTERSECTION, x, y)
            grid[(row, col)] = nid
        if node_count >= num_intersections:
            break

    all_intersection_ids = list(g.nodes.keys())

    # --- 2. Connect grid (ensure connectivity) ---
    for (r, c), nid in grid.items():
        # connect right
        if (r, c + 1) in grid:
            neighbor = grid[(r, c + 1)]
            dist = random.uniform(2.0, 5.0)
            tt = dist / random.uniform(30, 50)
            g.addEdge(nid, neighbor, round(dist, 1), travel_time=round(tt, 3),
                      traffic_level=random.randint(1, 3),
                      road_condition=round(random.uniform(0.7, 1.0), 2))
        # connect down
        if (r + 1, c) in grid:
            neighbor = grid[(r + 1, c)]
            dist = random.uniform(2.0, 5.0)
            tt = dist / random.uniform(30, 50)
            g.addEdge(nid, neighbor, round(dist, 1), travel_time=round(tt, 3),
                      traffic_level=random.randint(1, 3),
                      road_condition=round(random.uniform(0.7, 1.0), 2))

    # Add some random diagonal/shortcut edges for variety
    num_extra = max(3, num_intersections // 4)
    for _ in range(num_extra):
        a, b = random.sample(all_intersection_ids, 2)
        if g.getEdge(a, b) is None:
            na, nb = g.nodes[a], g.nodes[b]
            dist = round(math.sqrt((na.x - nb.x)**2 + (na.y - nb.y)**2) / 30, 1)
            dist = max(2.0, min(10.0, dist))
            g.addEdge(a, b, dist,
                      travel_time=round(dist / random.uniform(30, 50), 3),
                      traffic_level=random.randint(1, 4),
                      road_condition=round(random.uniform(0.5, 1.0), 2))

    # --- 3. Add hospitals at random positions ---
    hosp_names = random.sample(_HOSPITAL_NAMES, min(num_hospitals, len(_HOSPITAL_NAMES)))
    hospital_positions = random.sample(
        [(r, c) for (r, c) in grid.keys()], min(num_hospitals, len(grid))
    )
    for i, (hr, hc) in enumerate(hospital_positions):
        hid = f"H{i + 1}"
        anchor = grid[(hr, hc)]
        anchor_node = g.nodes[anchor]
        hx = anchor_node.x + random.randint(30, 80)
        hy = anchor_node.y + random.randint(-40, 40)
        spec = random.choice(_SPECIALTIES)
        g.addNode(hid, hosp_names[i], NODE_HOSPITAL, hx, hy,
                  beds=random.randint(40, 150),
                  icu=random.randint(5, 30),
                  emergency=True,
                  specialty=spec)
        dist = round(random.uniform(2.0, 5.0), 1)
        g.addEdge(anchor, hid, dist,
                  travel_time=round(dist / 40, 3),
                  traffic_level=1, road_condition=1.0)

    # --- 4. Add ambulance starting location(s) ---
    for i in range(num_ambulances):
        aid = "A" if i == 0 else f"A{i + 1}"
        anchor = random.choice(all_intersection_ids)
        anchor_node = g.nodes[anchor]
        ax = anchor_node.x - random.randint(30, 80)
        ay = anchor_node.y + random.randint(-30, 30)
        g.addNode(aid, f"Ambulance Base {i + 1}" if i > 0 else "Ambulance Base",
                  NODE_AMBULANCE, ax, ay)
        dist = round(random.uniform(2.0, 4.0), 1)
        g.addEdge(aid, anchor, dist,
                  travel_time=round(dist / 45, 3),
                  traffic_level=1, road_condition=1.0)
        # Add a priority lane to another intersection
        other = random.choice([n for n in all_intersection_ids if n != anchor])
        dist2 = round(random.uniform(2.0, 4.0), 1)
        g.addEdge(aid, other, dist2,
                  travel_time=round(dist2 / 50, 3),
                  traffic_level=1, road_condition=1.0, priority_lane=True)

    # --- 5. Add traffic signals ---
    for i in range(min(num_signals, num_intersections)):
        tid = f"T{i + 1}"
        a, b = random.sample(all_intersection_ids, 2)
        na, nb = g.nodes[a], g.nodes[b]
        tx = (na.x + nb.x) // 2 + random.randint(-15, 15)
        ty = (na.y + nb.y) // 2 + random.randint(-15, 15)
        g.addNode(tid, f"Signal {i + 1}", NODE_SIGNAL, tx, ty)
        d1 = round(random.uniform(1.0, 2.5), 1)
        d2 = round(random.uniform(1.0, 2.5), 1)
        g.addEdge(a, tid, d1, travel_time=round(d1 / 40, 3),
                  traffic_level=2, road_condition=1.0)
        g.addEdge(tid, b, d2, travel_time=round(d2 / 40, 3),
                  traffic_level=2, road_condition=1.0)

    # --- 6. Add emergency zone ---
    for i in range(num_emergency):
        eid = f"E{i + 1}"
        anchor = random.choice(all_intersection_ids)
        an = g.nodes[anchor]
        g.addNode(eid, f"Emergency Zone {i + 1}", NODE_EMERGENCY,
                  an.x + random.randint(-30, 30),
                  an.y + random.randint(-30, 30))
        dist = round(random.uniform(1.5, 3.5), 1)
        g.addEdge(anchor, eid, dist,
                  travel_time=round(dist / 35, 3),
                  traffic_level=1, road_condition=0.7)

    # --- 7. Verify connectivity via BFS ---
    all_ids = list(g.nodes.keys())
    visited = set()
    queue = [all_ids[0]]
    visited.add(all_ids[0])
    while queue:
        current = queue.pop(0)
        for edge in g.adj.get(current, []):
            if edge.destination not in visited:
                visited.add(edge.destination)
                queue.append(edge.destination)
    # Connect any isolated nodes
    for nid in all_ids:
        if nid not in visited:
            nearest = min(visited,
                          key=lambda v: math.sqrt(
                              (g.nodes[v].x - g.nodes[nid].x)**2 +
                              (g.nodes[v].y - g.nodes[nid].y)**2))
            dist = round(random.uniform(2.0, 5.0), 1)
            g.addEdge(nearest, nid, dist,
                      travel_time=round(dist / 40, 3),
                      traffic_level=1, road_condition=1.0)
            visited.add(nid)

    if map_name is None:
        map_name = f"Random Map #{random.randint(1000, 9999)}"

    return MapData(name=map_name, graph=g)


# ============================================================
#  MapManager — History, Navigation, Persistence
# ============================================================
SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "saved_maps.json")


class MapManager:
    """Manages map history, navigation, and JSON persistence."""

    def __init__(self):
        self.mapHistory = []        # list of MapData
        self.currentMapIndex = -1   # -1 = no saved maps loaded

        # Always start with the default map
        default_graph = build_default_city()
        default_map = MapData(name="Default City Map", graph=default_graph)
        self.mapHistory.append(default_map)
        self.currentMapIndex = 0

        # Try to load saved maps from file
        self.loadMapsFromFile()

    # ---------- Navigation ----------
    def nextMap(self):
        """Move to the next map in history. Returns MapData or None."""
        if self.currentMapIndex < len(self.mapHistory) - 1:
            self.currentMapIndex += 1
            return self.mapHistory[self.currentMapIndex]
        return None

    def previousMap(self):
        """Move to the previous map in history. Returns MapData or None."""
        if self.currentMapIndex > 0:
            self.currentMapIndex -= 1
            return self.mapHistory[self.currentMapIndex]
        return None

    def loadMap(self, index):
        """Load a specific map by index. Returns MapData or None."""
        if 0 <= index < len(self.mapHistory):
            self.currentMapIndex = index
            return self.mapHistory[index]
        return None

    def currentMap(self):
        """Return the currently active MapData."""
        if 0 <= self.currentMapIndex < len(self.mapHistory):
            return self.mapHistory[self.currentMapIndex]
        return None

    # ---------- Map actions ----------
    def saveCurrentMap(self, graph, name=None):
        """Save the current graph state into history."""
        if name is None:
            name = f"Saved Map #{len(self.mapHistory)}"
        md = MapData(name=name, graph=graph)
        self.mapHistory.append(md)
        self.currentMapIndex = len(self.mapHistory) - 1
        self.saveMapsToFile()
        return md

    def generateRandomMap(self):
        """Generate a new random map, add to history, return MapData."""
        md = generateRandomMap()
        self.mapHistory.append(md)
        self.currentMapIndex = len(self.mapHistory) - 1
        self.saveMapsToFile()
        return md

    # ---------- Persistence ----------
    def saveMapsToFile(self):
        """Save all maps to saved_maps.json."""
        data = [md.to_dict() for md in self.mapHistory]
        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, default=str)
        except Exception as e:
            print(f"[MapManager] Save error: {e}")

    def loadMapsFromFile(self):
        """Load maps from saved_maps.json (if it exists)."""
        if not os.path.exists(SAVE_FILE):
            return
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, list):
                return
            loaded = [MapData.from_dict(d) for d in data]
            if loaded:
                self.mapHistory = loaded
                self.currentMapIndex = 0
        except Exception as e:
            print(f"[MapManager] Load error: {e}")

    # ---------- State info ----------
    def hasNext(self):
        return self.currentMapIndex < len(self.mapHistory) - 1

    def hasPrevious(self):
        return self.currentMapIndex > 0

    def totalMaps(self):
        return len(self.mapHistory)

    def currentLabel(self):
        """Return a display string like 'Map 2 / 5 — Random Map #1234'."""
        if not self.mapHistory:
            return "No maps"
        md = self.mapHistory[self.currentMapIndex]
        return f"Map {self.currentMapIndex + 1}/{len(self.mapHistory)} — {md.name}"
