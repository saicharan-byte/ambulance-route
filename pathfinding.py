"""
============================================================
  PATHFINDING MODULE — Search Algorithms
============================================================
  BFS, DFS, UCS, Greedy BFS, A* Search
  Each returns (path, cost, explored_count, exec_time).
============================================================
"""

import heapq
import time
from collections import deque


class PathResult:
    """Container for a pathfinding result."""
    def __init__(self, algorithm, path, cost, explored, exec_time, explored_order=None):
        self.algorithm      = algorithm
        self.path           = path          # list of node_ids
        self.cost           = cost          # total weighted cost
        self.explored       = explored      # number of nodes explored
        self.exec_time      = exec_time     # seconds
        self.explored_order = explored_order or []

    def __repr__(self):
        return (f"PathResult({self.algorithm}: "
                f"path={self.path}, cost={self.cost:.2f}, "
                f"explored={self.explored}, time={self.exec_time:.6f}s)")


def reconstructPath(came_from, start, goal):
    """Reconstruct path from came_from map."""
    path = []
    current = goal
    while current is not None:
        path.append(current)
        current = came_from.get(current)
    path.reverse()
    if path and path[0] == start:
        return path
    return []


def calculatePathCost(graph, path):
    """Calculate total weighted cost for a path."""
    total = 0
    for i in range(len(path) - 1):
        edge = graph.getEdge(path[i], path[i+1])
        if edge:
            total += edge.weight
        else:
            total += float('inf')
    return total


# ===== BFS =====
def bfs(graph, start, goal):
    """Breadth-First Search — explores level by level (unweighted)."""
    t0 = time.perf_counter()
    visited   = set()
    queue     = deque([(start, [start])])
    visited.add(start)
    explored_order = []

    while queue:
        current, path = queue.popleft()
        explored_order.append(current)

        if current == goal:
            cost = calculatePathCost(graph, path)
            return PathResult("BFS", path, cost, len(explored_order),
                              time.perf_counter() - t0, explored_order)

        for neighbor_id, edge in graph.getNeighbors(current):
            if neighbor_id not in visited:
                visited.add(neighbor_id)
                queue.append((neighbor_id, path + [neighbor_id]))

    return PathResult("BFS", [], float('inf'), len(explored_order),
                      time.perf_counter() - t0, explored_order)


# ===== DFS =====
def dfs(graph, start, goal):
    """Depth-First Search — explores deep paths first."""
    t0 = time.perf_counter()
    visited = set()
    stack   = [(start, [start])]
    explored_order = []

    while stack:
        current, path = stack.pop()
        if current in visited:
            continue
        visited.add(current)
        explored_order.append(current)

        if current == goal:
            cost = calculatePathCost(graph, path)
            return PathResult("DFS", path, cost, len(explored_order),
                              time.perf_counter() - t0, explored_order)

        for neighbor_id, edge in graph.getNeighbors(current):
            if neighbor_id not in visited:
                stack.append((neighbor_id, path + [neighbor_id]))

    return PathResult("DFS", [], float('inf'), len(explored_order),
                      time.perf_counter() - t0, explored_order)


# ===== Uniform Cost Search =====
def ucs(graph, start, goal):
    """Uniform Cost Search — finds minimum-cost route."""
    t0 = time.perf_counter()
    pq = [(0, start)]           # (cost, node)
    came_from = {start: None}
    cost_so_far = {start: 0}
    explored_order = []

    while pq:
        current_cost, current = heapq.heappop(pq)

        if current_cost > cost_so_far.get(current, float('inf')):
            continue

        explored_order.append(current)

        if current == goal:
            path = reconstructPath(came_from, start, goal)
            return PathResult("UCS", path, current_cost, len(explored_order),
                              time.perf_counter() - t0, explored_order)

        for neighbor_id, edge in graph.getNeighbors(current):
            new_cost = current_cost + edge.weight
            if new_cost < cost_so_far.get(neighbor_id, float('inf')):
                cost_so_far[neighbor_id] = new_cost
                came_from[neighbor_id] = current
                heapq.heappush(pq, (new_cost, neighbor_id))

    return PathResult("UCS", [], float('inf'), len(explored_order),
                      time.perf_counter() - t0, explored_order)



# ===== Greedy Best-First Search =====
def greedy_bfs(graph, start, goal, heuristic_fn=None):
    """
    Greedy Best-First Search - uses ONLY heuristic h(n).
    Fast but NOT guaranteed optimal.
    """
    if heuristic_fn is None:
        def heuristic_fn(g, n, gl):
            return g.calculateDistance(n, gl)

    t0 = time.perf_counter()
    pq = [(0, start)]           # (h, node)
    came_from = {start: None}
    visited = set()
    explored_order = []
    counter = 0

    while pq:
        h, current = heapq.heappop(pq)

        if current in visited:
            continue
        visited.add(current)
        explored_order.append(current)

        if current == goal:
            path = reconstructPath(came_from, start, goal)
            cost = sum(
                graph.getEdge(path[i], path[i+1]).weight
                for i in range(len(path)-1)
            ) if len(path) > 1 else 0
            return PathResult("Greedy BFS", path, cost, len(explored_order),
                              time.perf_counter() - t0, explored_order)

        for neighbor_id, edge in graph.getNeighbors(current):
            if neighbor_id not in visited:
                counter += 1
                came_from[neighbor_id] = current
                h_val = heuristic_fn(graph, neighbor_id, goal)
                heapq.heappush(pq, (h_val, neighbor_id))

    return PathResult("Greedy BFS", [], float('inf'), len(explored_order),
                      time.perf_counter() - t0, explored_order)


# ===== A* Search =====
def astar(graph, start, goal, heuristic_fn=None):
    """
    A* Search — fastest intelligent routing.
    heuristic_fn(graph, node_id, goal_id) → estimated cost.
    """
    if heuristic_fn is None:
        # default: Euclidean distance
        def heuristic_fn(g, n, gl):
            return g.calculateDistance(n, gl)

    t0 = time.perf_counter()
    pq = [(0, 0, start)]        # (f, g, node)
    came_from = {start: None}
    g_score = {start: 0}
    explored_order = []
    counter = 0                 # tie-breaker

    while pq:
        f, g, current = heapq.heappop(pq)

        if g > g_score.get(current, float('inf')):
            continue

        explored_order.append(current)

        if current == goal:
            path = reconstructPath(came_from, start, goal)
            return PathResult("A*", path, g, len(explored_order),
                              time.perf_counter() - t0, explored_order)

        for neighbor_id, edge in graph.getNeighbors(current):
            ng = g + edge.weight
            if ng < g_score.get(neighbor_id, float('inf')):
                g_score[neighbor_id] = ng
                h = heuristic_fn(graph, neighbor_id, goal)
                counter += 1
                came_from[neighbor_id] = current
                heapq.heappush(pq, (ng + h, ng, neighbor_id))

    return PathResult("A*", [], float('inf'), len(explored_order),
                      time.perf_counter() - t0, explored_order)


# ===== Run all algorithms =====
def runAllAlgorithms(graph, start, goal, heuristic_fn=None):
    """Run BFS, DFS, UCS, Greedy BFS, A* and return list of PathResults."""
    results = [
        bfs(graph, start, goal),
        dfs(graph, start, goal),
        ucs(graph, start, goal),
        greedy_bfs(graph, start, goal, heuristic_fn),
        astar(graph, start, goal, heuristic_fn),
    ]
    return results


# ===== Print comparison table =====
def printComparisonTable(results):
    """Pretty-print an algorithm comparison table."""
    print("\n" + "="*80)
    print("  ALGORITHM COMPARISON TABLE")
    print("="*80)
    header = f"{'Algorithm':<12} {'Path Length':<12} {'Cost':<12} {'Explored':<10} {'Time (ms)':<12} {'Path'}"
    print(header)
    print("-"*80)
    for r in results:
        path_str = " → ".join(r.path) if r.path else "NO PATH"
        print(f"{r.algorithm:<12} {len(r.path):<12} {r.cost:<12.2f} "
              f"{r.explored:<10} {r.exec_time*1000:<12.4f} {path_str}")
    print("="*80 + "\n")


if __name__ == "__main__":
    from city_graph import build_default_city
    city = build_default_city()
    results = runAllAlgorithms(city, "A", "H1")
    printComparisonTable(results)
