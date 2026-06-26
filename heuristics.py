"""
============================================================
  HEURISTIC DESIGN MODULE
============================================================
  Provides admissible & consistent heuristic functions
  for A* ambulance routing.
============================================================
"""

import math


def heuristicDistance(graph, node_id, goal_id):
    """
    Straight-Line (Euclidean) Distance Heuristic.
    Admissible: never overestimates actual road distance.
    Consistent: satisfies triangle inequality.
    """
    a = graph.nodes[node_id]
    b = graph.nodes[goal_id]
    return math.sqrt((a.x - b.x)**2 + (a.y - b.y)**2) * 0.03  # scale to match road weights


def manhattanHeuristic(graph, node_id, goal_id):
    """Manhattan distance heuristic (grid-like cities)."""
    a = graph.nodes[node_id]
    b = graph.nodes[goal_id]
    return (abs(a.x - b.x) + abs(a.y - b.y)) * 0.03


def trafficHeuristic(graph, node_id, goal_id):
    """
    Traffic-Based Heuristic.
    Uses straight-line distance scaled by average traffic near the node.
    """
    base = heuristicDistance(graph, node_id, goal_id)
    # Estimate average traffic around current node
    neighbors = graph.adj.get(node_id, [])
    if neighbors:
        avg_traffic = sum(e.traffic_level for e in neighbors) / len(neighbors)
    else:
        avg_traffic = 1
    traffic_factor = 1 + (avg_traffic - 1) * 0.15
    return base * traffic_factor


def emergencyHeuristic(graph, node_id, goal_id, priority_level=1):
    """
    Emergency-Priority Heuristic.
    priority_level: 1 = Critical, 2 = Serious, 3 = Stable
    Lower priority → more aggressive (lower) heuristic to push for speed.
    """
    base = heuristicDistance(graph, node_id, goal_id)
    if priority_level == 1:      # Critical
        return base * 0.7        # under-estimate → expand more, find true optimal
    elif priority_level == 2:    # Serious
        return base * 0.9
    else:                        # Stable
        return base * 1.0


def roadQualityHeuristic(graph, node_id, goal_id):
    """
    Road Quality Heuristic.
    Penalizes routes near nodes with poor road conditions.
    """
    base = heuristicDistance(graph, node_id, goal_id)
    neighbors = graph.adj.get(node_id, [])
    if neighbors:
        avg_condition = sum(e.road_condition for e in neighbors) / len(neighbors)
    else:
        avg_condition = 1.0
    condition_factor = 1 + (1 - avg_condition) * 0.3
    return base * condition_factor


def combinedHeuristic(graph, node_id, goal_id, priority_level=1):
    """
    Combined Heuristic = Distance + Traffic + Emergency Priority + Road Quality.
    This is the primary heuristic for the A* ambulance routing.
    """
    dist  = heuristicDistance(graph, node_id, goal_id)
    # traffic component
    neighbors = graph.adj.get(node_id, [])
    if neighbors:
        avg_traffic   = sum(e.traffic_level for e in neighbors) / len(neighbors)
        avg_condition = sum(e.road_condition for e in neighbors) / len(neighbors)
    else:
        avg_traffic   = 1
        avg_condition  = 1.0

    traffic_factor   = 1 + (avg_traffic - 1) * 0.12
    condition_factor = 1 + (1 - avg_condition) * 0.2

    # emergency scaling
    if priority_level == 1:
        priority_factor = 0.75
    elif priority_level == 2:
        priority_factor = 0.90
    else:
        priority_factor = 1.0

    return dist * traffic_factor * condition_factor * priority_factor


# ===== Comparison =====
def compareHeuristics(graph, node_id, goal_id, priority_level=1):
    """Compare all heuristic values for a given node → goal pair."""
    results = {
        "Euclidean Distance":  heuristicDistance(graph, node_id, goal_id),
        "Manhattan Distance":  manhattanHeuristic(graph, node_id, goal_id),
        "Traffic-Based":       trafficHeuristic(graph, node_id, goal_id),
        "Emergency Priority":  emergencyHeuristic(graph, node_id, goal_id, priority_level),
        "Road Quality":        roadQualityHeuristic(graph, node_id, goal_id),
        "Combined":            combinedHeuristic(graph, node_id, goal_id, priority_level),
    }
    return results


def printHeuristicComparison(graph, node_id, goal_id, priority_level=1):
    """Print a comparison table of all heuristics."""
    results = compareHeuristics(graph, node_id, goal_id, priority_level)
    n = graph.nodes.get(node_id)
    g = graph.nodes.get(goal_id)
    print("\n" + "="*55)
    print(f"  HEURISTIC COMPARISON: {n.name} → {g.name}")
    print(f"  Emergency Priority Level: {priority_level}")
    print("="*55)
    for name, value in results.items():
        print(f"  {name:<25} : {value:.4f}")
    print("="*55 + "\n")


if __name__ == "__main__":
    from city_graph import build_default_city
    city = build_default_city()
    printHeuristicComparison(city, "A", "H1", priority_level=1)
    printHeuristicComparison(city, "A", "H2", priority_level=2)
    printHeuristicComparison(city, "A", "H3", priority_level=3)
