"""
============================================================
  OBSTACLE DETECTION & ALTERNATIVE ROUTING MODULE
============================================================
  Detect and handle roadblocks, construction, floods,
  traffic jams, and accidents. Provide instant rerouting.
============================================================
"""

import random
from pathfinding import astar, ucs, calculatePathCost


# Obstacle types
OBSTACLE_ROADBLOCK     = "Roadblock"
OBSTACLE_CONSTRUCTION  = "Construction"
OBSTACLE_FLOOD         = "Flood"
OBSTACLE_TRAFFIC_JAM   = "TrafficJam"
OBSTACLE_ACCIDENT      = "Accident"

ALL_OBSTACLE_TYPES = [
    OBSTACLE_ROADBLOCK, OBSTACLE_CONSTRUCTION,
    OBSTACLE_FLOOD, OBSTACLE_TRAFFIC_JAM, OBSTACLE_ACCIDENT
]


class Obstacle:
    """Represents a single obstacle on a road segment."""
    def __init__(self, source, destination, obstacle_type, severity=1.0):
        self.source       = source
        self.destination  = destination
        self.obstacle_type = obstacle_type
        self.severity     = severity   # 0.0 – 1.0 (1.0 = completely blocked)
        self.active       = True

    def __repr__(self):
        return (f"Obstacle({self.obstacle_type}: "
                f"{self.source}→{self.destination}, "
                f"severity={self.severity:.1f})")


class ObstacleHandler:
    """Manages obstacles and provides alternative routing."""

    def __init__(self, graph):
        self.graph     = graph
        self.obstacles = []

    # ---------- Detection ----------
    def detectObstacle(self, source=None, destination=None,
                       obstacle_type=None, severity=1.0):
        """
        Detect / add an obstacle on a road.
        If no params, generate a random obstacle.
        """
        if source is None or destination is None:
            # pick a random edge
            all_edges = self.graph.getAllEdges()
            if not all_edges:
                return None
            edge = random.choice(all_edges)
            source = edge.source
            destination = edge.destination

        if obstacle_type is None:
            obstacle_type = random.choice(ALL_OBSTACLE_TYPES)

        obs = Obstacle(source, destination, obstacle_type, severity)
        self.obstacles.append(obs)

        # Apply to graph
        if severity >= 0.9:
            self.blockRoad(source, destination)
        else:
            # Degrade road condition
            self.graph.updateRoadCondition(
                source, destination,
                traffic_level=min(5, 3 + int(severity * 3)),
                road_condition=max(0.1, 1.0 - severity)
            )
        return obs

    # ---------- Road blocking ----------
    def blockRoad(self, source, destination):
        """Mark a road as completely blocked."""
        self.graph.blockRoad(source, destination)

    def unblockRoad(self, source, destination):
        """Remove block from a road."""
        self.graph.unblockRoad(source, destination)
        # Remove matching obstacle
        self.obstacles = [o for o in self.obstacles
                          if not (o.source == source and o.destination == destination)]

    def clearAllObstacles(self):
        """Remove all obstacles and restore roads."""
        for obs in self.obstacles:
            self.graph.unblockRoad(obs.source, obs.destination)
            self.graph.updateRoadCondition(
                obs.source, obs.destination,
                road_condition=1.0, traffic_level=1
            )
        self.obstacles.clear()

    # ---------- Alternative routing ----------
    def findAlternateRoute(self, start, goal, heuristic_fn=None):
        """
        Find an alternate route avoiding all blocked roads.
        Uses A* as primary, falls back to UCS.
        """
        result = astar(self.graph, start, goal, heuristic_fn)
        if result.path:
            return result

        # Fallback to UCS
        result = ucs(self.graph, start, goal)
        return result

    def rerouteAroundObstacle(self, current_path, obstacle, heuristic_fn=None):
        """
        Given a current path and a new obstacle, compute a new route.
        """
        if not current_path or len(current_path) < 2:
            return None

        # Check if obstacle affects current path
        affected = False
        for i in range(len(current_path) - 1):
            if (current_path[i] == obstacle.source and
                    current_path[i+1] == obstacle.destination):
                affected = True
                break
            if (current_path[i] == obstacle.destination and
                    current_path[i+1] == obstacle.source):
                affected = True
                break

        if not affected:
            return None  # no reroute needed

        start = current_path[0]
        goal  = current_path[-1]
        return self.findAlternateRoute(start, goal, heuristic_fn)

    # ---------- Simulation ----------
    def simulateRandomObstacles(self, count=3):
        """Generate multiple random obstacles for simulation."""
        generated = []
        for _ in range(count):
            obs = self.detectObstacle()
            if obs:
                generated.append(obs)
        return generated

    # ---------- Display ----------
    def printObstacles(self):
        """Print all active obstacles."""
        print("\n" + "="*65)
        print("  ACTIVE OBSTACLES")
        print("="*65)
        if not self.obstacles:
            print("  No obstacles detected.")
        else:
            print(f"  {'Type':<18} {'Road':<30} {'Severity':<10} {'Status'}")
            print("-"*65)
            for obs in self.obstacles:
                s_name = (self.graph.nodes[obs.source].name
                          if obs.source in self.graph.nodes else obs.source)
                d_name = (self.graph.nodes[obs.destination].name
                          if obs.destination in self.graph.nodes else obs.destination)
                road = f"{s_name[:13]} → {d_name[:13]}"
                status = "BLOCKED" if obs.severity >= 0.9 else "DEGRADED"
                print(f"  {obs.obstacle_type:<18} {road:<30} "
                      f"{obs.severity:<10.1f} {status}")
        print("="*65 + "\n")


if __name__ == "__main__":
    from city_graph import build_default_city
    city = build_default_city()
    handler = ObstacleHandler(city)

    # Add some obstacles
    handler.detectObstacle("I2", "I3", OBSTACLE_ACCIDENT, 1.0)
    handler.detectObstacle("I6", "I13", OBSTACLE_FLOOD, 0.8)
    handler.printObstacles()

    # Find alternate route
    result = handler.findAlternateRoute("A", "H1")
    print(f"Alternate route: {' → '.join(result.path)}")
    print(f"Cost: {result.cost:.2f}")
