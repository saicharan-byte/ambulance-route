"""
============================================================
  MODULE 4 — Decision Making in Adversarial Search
============================================================
  Ambulance Routing framed as a two-player game:
    MAX player = Ambulance Dispatcher (wants to MINIMIZE cost)
    MIN player = Environment/Traffic (wants to MAXIMIZE cost)

  Implements:
    1. Minimax Algorithm
    2. Alpha-Beta Pruning
    3. Evaluation Functions with Depth Limit
    4. Stochastic Decision (Expectimax)
    5. Multi-Agent Reasoning
============================================================
"""

import math
import random
import time
import copy
from pathfinding import astar, ucs, calculatePathCost
from heuristics import combinedHeuristic
from city_graph import NODE_HOSPITAL


# ============================================================
#  GAME STATE for Adversarial Routing
# ============================================================

class RoutingGameState:
    """
    Represents a state in the adversarial routing game.

    The ambulance is at some node and must reach a hospital.
    The environment can increase traffic or add obstacles.
    """

    def __init__(self, graph, ambulance_node, goal_node,
                 visited=None, total_cost=0.0, depth=0):
        self.graph          = graph
        self.ambulance_node = ambulance_node
        self.goal_node      = goal_node
        self.visited        = visited or {ambulance_node}
        self.total_cost     = total_cost
        self.depth          = depth

    def isTerminal(self):
        """Check if game is over (ambulance reached hospital or stuck)."""
        if self.ambulance_node == self.goal_node:
            return True
        # Stuck: no unvisited reachable neighbors
        neighbors = self.graph.getNeighbors(self.ambulance_node)
        reachable = [n for n, e in neighbors if n not in self.visited]
        return len(reachable) == 0

    def getAmbulanceMoves(self):
        """MAX player moves: ambulance chooses next intersection."""
        neighbors = self.graph.getNeighbors(self.ambulance_node)
        moves = []
        for neighbor_id, edge in neighbors:
            if neighbor_id not in self.visited:
                moves.append((neighbor_id, edge))
        return moves

    def getEnvironmentActions(self):
        """
        MIN player actions: environment can worsen traffic
        on edges adjacent to the ambulance's current position.
        Returns list of (edge_source, edge_dest, new_traffic_level).
        """
        actions = [("no_change", None, None)]  # do nothing
        neighbors = self.graph.getNeighbors(self.ambulance_node)
        for nid, edge in neighbors:
            if edge.traffic_level < 5:
                actions.append(("increase_traffic", edge.source,
                                edge.destination))
        return actions

    def applyAmbulanceMove(self, neighbor_id, edge):
        """Return new state after ambulance moves to neighbor."""
        new_visited = set(self.visited)
        new_visited.add(neighbor_id)
        return RoutingGameState(
            self.graph, neighbor_id, self.goal_node,
            new_visited, self.total_cost + edge.weight, self.depth + 1
        )

    def applyEnvironmentAction(self, action_type, src, dst):
        """Return new state after environment action."""
        if action_type == "no_change":
            return RoutingGameState(
                self.graph, self.ambulance_node, self.goal_node,
                set(self.visited), self.total_cost, self.depth + 1
            )
        # Increase traffic on the specified edge
        edge = self.graph.getEdge(src, dst)
        if edge and edge.traffic_level < 5:
            edge.traffic_level = min(5, edge.traffic_level + 1)
        return RoutingGameState(
            self.graph, self.ambulance_node, self.goal_node,
            set(self.visited), self.total_cost, self.depth + 1
        )

    def copy(self):
        return RoutingGameState(
            self.graph, self.ambulance_node, self.goal_node,
            set(self.visited), self.total_cost, self.depth
        )


# ============================================================
#  EVALUATION FUNCTIONS (with Depth Limit)
# ============================================================

def evaluateState(state, priority_level=1):
    """
    Evaluation function for non-terminal states.
    Estimates the desirability of a state for the ambulance.

    Higher score = better for ambulance (lower cost).
    Components:
      - Distance to goal (heuristic estimate)
      - Traffic around current node
      - Road condition quality
      - Progress toward goal
    """
    if state.ambulance_node == state.goal_node:
        return 1000.0 - state.total_cost  # reached goal

    # Heuristic distance to goal
    h = combinedHeuristic(state.graph, state.ambulance_node,
                          state.goal_node, priority_level)

    # Average traffic around current position
    neighbors = state.graph.adj.get(state.ambulance_node, [])
    if neighbors:
        avg_traffic = sum(e.traffic_level for e in neighbors) / len(neighbors)
        avg_condition = sum(e.road_condition for e in neighbors) / len(neighbors)
    else:
        avg_traffic = 3
        avg_condition = 0.5

    # Score: higher is better for ambulance
    distance_score = -h                              # closer to goal = better
    traffic_score = -(avg_traffic - 1) * 2           # lower traffic = better
    condition_score = avg_condition * 3              # better roads = better
    cost_penalty = -state.total_cost * 0.5           # lower cost so far = better
    progress_bonus = len(state.visited) * 0.5        # more progress = better

    return distance_score + traffic_score + condition_score + cost_penalty + progress_bonus


def simpleEvaluation(state):
    """Simple evaluation: just negative cost + negative heuristic."""
    if state.ambulance_node == state.goal_node:
        return 1000.0 - state.total_cost
    h = state.graph.calculateDistance(state.ambulance_node, state.goal_node) * 0.03
    return -(state.total_cost + h)


def aggressiveEvaluation(state):
    """Aggressive evaluation for critical patients: strongly prefers speed."""
    if state.ambulance_node == state.goal_node:
        return 2000.0 - state.total_cost * 2
    h = state.graph.calculateDistance(state.ambulance_node, state.goal_node) * 0.03
    return -(state.total_cost * 2 + h * 1.5)


# ============================================================
#  1. MINIMAX ALGORITHM
# ============================================================

class MinimaxSolver:
    """
    Minimax algorithm for adversarial ambulance routing.

    MAX (ambulance) picks the move that MAXIMIZES the evaluation.
    MIN (environment) picks the action that MINIMIZES it.
    """

    def __init__(self, max_depth=4, eval_fn=None):
        self.max_depth      = max_depth
        self.eval_fn        = eval_fn or evaluateState
        self.nodes_explored = 0
        self.steps_log      = []

    def solve(self, state):
        """Find the best move for the ambulance using Minimax."""
        self.nodes_explored = 0
        self.steps_log = []
        self.steps_log.append("=" * 55)
        self.steps_log.append("  MINIMAX — Adversarial Route Decision")
        self.steps_log.append("=" * 55)
        self.steps_log.append(f"  Ambulance at: {state.ambulance_node}")
        self.steps_log.append(f"  Goal: {state.goal_node}")
        self.steps_log.append(f"  Max depth: {self.max_depth}")

        t0 = time.perf_counter()
        best_score, best_move = self._minimax(state, self.max_depth,
                                               True)
        elapsed = time.perf_counter() - t0

        self.steps_log.append(f"\n  Result:")
        if best_move:
            self.steps_log.append(f"    Best move: {best_move[0]}")
            self.steps_log.append(f"    Score: {best_score:.2f}")
        self.steps_log.append(f"    Nodes explored: {self.nodes_explored}")
        self.steps_log.append(f"    Time: {elapsed*1000:.2f} ms")
        self.steps_log.append("=" * 55)

        return best_move, best_score

    def _minimax(self, state, depth, is_max_turn):
        """Recursive minimax."""
        self.nodes_explored += 1

        if depth == 0 or state.isTerminal():
            score = self.eval_fn(state)
            return score, None

        if is_max_turn:
            # MAX player: ambulance picks best move
            best_score = -math.inf
            best_move = None
            moves = state.getAmbulanceMoves()

            if not moves:
                return self.eval_fn(state), None

            for neighbor_id, edge in moves:
                child = state.applyAmbulanceMove(neighbor_id, edge)
                score, _ = self._minimax(child, depth - 1, False)

                self.steps_log.append(
                    f"  {'  ' * (self.max_depth - depth)}"
                    f"MAX d={depth}: move {neighbor_id}, "
                    f"score={score:.2f}"
                )

                if score > best_score:
                    best_score = score
                    best_move = (neighbor_id, edge)

            return best_score, best_move

        else:
            # MIN player: environment picks worst for ambulance
            worst_score = math.inf
            worst_action = None
            actions = state.getEnvironmentActions()

            for action_type, src, dst in actions:
                child = state.applyEnvironmentAction(action_type, src, dst)
                score, _ = self._minimax(child, depth - 1, True)

                self.steps_log.append(
                    f"  {'  ' * (self.max_depth - depth)}"
                    f"MIN d={depth}: action={action_type}, "
                    f"score={score:.2f}"
                )

                if score < worst_score:
                    worst_score = score
                    worst_action = (action_type, src, dst)

            return worst_score, worst_action

    def getLog(self):
        return "\n".join(self.steps_log)


# ============================================================
#  2. ALPHA-BETA PRUNING
# ============================================================

class AlphaBetaSolver:
    """
    Minimax with Alpha-Beta Pruning.
    Prunes branches that cannot affect the final decision.
      alpha = best score MAX can guarantee (lower bound)
      beta  = best score MIN can guarantee (upper bound)
    Prune when alpha >= beta.
    """

    def __init__(self, max_depth=4, eval_fn=None):
        self.max_depth      = max_depth
        self.eval_fn        = eval_fn or evaluateState
        self.nodes_explored = 0
        self.pruned         = 0
        self.steps_log      = []

    def solve(self, state):
        """Find best move using Alpha-Beta Pruning."""
        self.nodes_explored = 0
        self.pruned = 0
        self.steps_log = []
        self.steps_log.append("=" * 55)
        self.steps_log.append("  ALPHA-BETA PRUNING — Optimized Minimax")
        self.steps_log.append("=" * 55)
        self.steps_log.append(f"  Ambulance at: {state.ambulance_node}")
        self.steps_log.append(f"  Goal: {state.goal_node}")
        self.steps_log.append(f"  Max depth: {self.max_depth}")

        t0 = time.perf_counter()
        best_score, best_move = self._alphabeta(
            state, self.max_depth, -math.inf, math.inf, True
        )
        elapsed = time.perf_counter() - t0

        self.steps_log.append(f"\n  Result:")
        if best_move:
            self.steps_log.append(f"    Best move: {best_move[0]}")
            self.steps_log.append(f"    Score: {best_score:.2f}")
        self.steps_log.append(f"    Nodes explored: {self.nodes_explored}")
        self.steps_log.append(f"    Branches pruned: {self.pruned}")
        self.steps_log.append(f"    Time: {elapsed*1000:.2f} ms")
        self.steps_log.append("=" * 55)

        return best_move, best_score

    def _alphabeta(self, state, depth, alpha, beta, is_max_turn):
        """Recursive alpha-beta pruning."""
        self.nodes_explored += 1

        if depth == 0 or state.isTerminal():
            return self.eval_fn(state), None

        if is_max_turn:
            best_score = -math.inf
            best_move = None
            moves = state.getAmbulanceMoves()

            if not moves:
                return self.eval_fn(state), None

            for neighbor_id, edge in moves:
                child = state.applyAmbulanceMove(neighbor_id, edge)
                score, _ = self._alphabeta(child, depth - 1,
                                            alpha, beta, False)

                if score > best_score:
                    best_score = score
                    best_move = (neighbor_id, edge)

                alpha = max(alpha, best_score)

                if alpha >= beta:
                    self.pruned += 1
                    self.steps_log.append(
                        f"  {'  ' * (self.max_depth - depth)}"
                        f"PRUNE at d={depth}: alpha={alpha:.2f} "
                        f">= beta={beta:.2f}"
                    )
                    break  # Beta cutoff

            return best_score, best_move

        else:
            worst_score = math.inf
            worst_action = None
            actions = state.getEnvironmentActions()

            for action_type, src, dst in actions:
                child = state.applyEnvironmentAction(action_type, src, dst)
                score, _ = self._alphabeta(child, depth - 1,
                                            alpha, beta, True)

                if score < worst_score:
                    worst_score = score
                    worst_action = (action_type, src, dst)

                beta = min(beta, worst_score)

                if alpha >= beta:
                    self.pruned += 1
                    self.steps_log.append(
                        f"  {'  ' * (self.max_depth - depth)}"
                        f"PRUNE at d={depth}: alpha={alpha:.2f} "
                        f">= beta={beta:.2f}"
                    )
                    break  # Alpha cutoff

            return worst_score, worst_action

    def getLog(self):
        return "\n".join(self.steps_log)


# ============================================================
#  3. DEPTH-LIMITED EVALUATION COMPARISON
# ============================================================

def depthLimitedComparison(state, eval_fn=None, max_depths=None):
    """
    Compare Minimax results at different depth limits.
    Shows how deeper search leads to better decisions.
    """
    if max_depths is None:
        max_depths = [2, 3, 4, 5]
    if eval_fn is None:
        eval_fn = evaluateState

    results = []
    print("\n" + "=" * 65)
    print("  DEPTH-LIMITED EVALUATION COMPARISON")
    print("=" * 65)
    print(f"  {'Depth':<8} {'Best Move':<12} {'Score':<12} "
          f"{'Nodes':<10} {'Time (ms)'}")
    print("-" * 65)

    for depth in max_depths:
        solver = AlphaBetaSolver(max_depth=depth, eval_fn=eval_fn)
        t0 = time.perf_counter()
        move, score = solver.solve(state)
        elapsed = (time.perf_counter() - t0) * 1000

        move_name = move[0] if move else "None"
        print(f"  {depth:<8} {move_name:<12} {score:<12.2f} "
              f"{solver.nodes_explored:<10} {elapsed:.2f}")

        results.append({
            "depth": depth, "move": move_name, "score": score,
            "nodes": solver.nodes_explored, "time_ms": elapsed,
            "pruned": solver.pruned,
        })

    print("=" * 65)
    return results


# ============================================================
#  4. STOCHASTIC DECISION (EXPECTIMAX)
# ============================================================

class ExpectimaxSolver:
    """
    Expectimax: Minimax variant where the MIN player is replaced
    by a CHANCE node. Instead of assuming worst-case (adversarial),
    we compute the EXPECTED value based on probabilities.

    This models traffic changes as probabilistic rather than
    adversarial — more realistic for real-world routing.

    Traffic change probabilities:
      70% — no change
      20% — traffic increases by 1
      10% — traffic increases by 2 (accident)
    """

    TRAFFIC_PROBS = {
        "no_change":      0.70,
        "increase_1":     0.20,
        "increase_2":     0.10,
    }

    def __init__(self, max_depth=4, eval_fn=None):
        self.max_depth      = max_depth
        self.eval_fn        = eval_fn or evaluateState
        self.nodes_explored = 0
        self.steps_log      = []

    def solve(self, state):
        """Find best move using Expectimax."""
        self.nodes_explored = 0
        self.steps_log = []
        self.steps_log.append("=" * 55)
        self.steps_log.append("  EXPECTIMAX — Stochastic Decision")
        self.steps_log.append("=" * 55)
        self.steps_log.append(f"  Ambulance at: {state.ambulance_node}")
        self.steps_log.append(f"  Traffic probs: {self.TRAFFIC_PROBS}")

        t0 = time.perf_counter()
        best_score, best_move = self._expectimax(state, self.max_depth,
                                                  True)
        elapsed = time.perf_counter() - t0

        self.steps_log.append(f"\n  Result:")
        if best_move:
            self.steps_log.append(f"    Best move: {best_move[0]}")
            self.steps_log.append(f"    Expected score: {best_score:.2f}")
        self.steps_log.append(f"    Nodes explored: {self.nodes_explored}")
        self.steps_log.append(f"    Time: {elapsed*1000:.2f} ms")
        self.steps_log.append("=" * 55)

        return best_move, best_score

    def _expectimax(self, state, depth, is_max_turn):
        """Recursive expectimax."""
        self.nodes_explored += 1

        if depth == 0 or state.isTerminal():
            return self.eval_fn(state), None

        if is_max_turn:
            # MAX: ambulance picks best move
            best_score = -math.inf
            best_move = None
            moves = state.getAmbulanceMoves()

            if not moves:
                return self.eval_fn(state), None

            for neighbor_id, edge in moves:
                child = state.applyAmbulanceMove(neighbor_id, edge)
                score, _ = self._expectimax(child, depth - 1, False)
                if score > best_score:
                    best_score = score
                    best_move = (neighbor_id, edge)

            return best_score, best_move

        else:
            # CHANCE: compute expected value over traffic outcomes
            expected_score = 0.0
            actions = state.getEnvironmentActions()
            # Map actions to probabilities
            for action_type, src, dst in actions:
                if action_type == "no_change":
                    prob = self.TRAFFIC_PROBS["no_change"]
                else:
                    prob = self.TRAFFIC_PROBS["increase_1"] / max(1, len(actions) - 1)

                child = state.applyEnvironmentAction(action_type, src, dst)
                score, _ = self._expectimax(child, depth - 1, True)
                expected_score += prob * score

            return expected_score, None

    def getLog(self):
        return "\n".join(self.steps_log)


# ============================================================
#  5. MULTI-AGENT REASONING
# ============================================================

class MultiAgentSolver:
    """
    Multi-Agent reasoning: Multiple ambulances compete for routes.
    Each ambulance is a MAX agent that tries to optimize its own route
    while considering the impact on other ambulances.

    Agents take turns making decisions. Each agent's choice
    affects traffic for subsequent agents.
    """

    def __init__(self, graph, max_depth=3):
        self.graph           = graph
        self.max_depth       = max_depth
        self.nodes_explored  = 0
        self.steps_log       = []

    def solve(self, agent_configs):
        """
        Solve multi-agent routing.

        agent_configs: list of (ambulance_location, goal_node, priority)
        Returns: list of (best_move, score) for each agent
        """
        self.nodes_explored = 0
        self.steps_log = []
        self.steps_log.append("=" * 60)
        self.steps_log.append("  MULTI-AGENT ADVERSARIAL REASONING")
        self.steps_log.append("=" * 60)
        self.steps_log.append(f"  Number of agents: {len(agent_configs)}")

        results = []
        t0 = time.perf_counter()

        for i, (amb_loc, goal, priority) in enumerate(agent_configs):
            self.steps_log.append(
                f"\n  Agent {i+1}: {amb_loc} -> {goal} "
                f"(priority={priority})"
            )

            state = RoutingGameState(self.graph, amb_loc, goal)

            # Use evaluation function scaled by priority
            if priority == 1:  # Critical
                eval_fn = aggressiveEvaluation
            else:
                eval_fn = evaluateState

            solver = AlphaBetaSolver(max_depth=self.max_depth,
                                      eval_fn=eval_fn)
            move, score = solver.solve(state)
            self.nodes_explored += solver.nodes_explored

            if move:
                # Apply this agent's move to affect traffic for others
                edge = move[1]
                if edge:
                    edge.traffic_level = min(5, edge.traffic_level + 1)
                self.steps_log.append(
                    f"    Best move: {move[0]}, Score: {score:.2f}"
                )
                self.steps_log.append(
                    f"    (Traffic on {amb_loc}->{move[0]} "
                    f"increased for subsequent agents)"
                )
            else:
                self.steps_log.append("    No valid move found!")

            results.append((move, score))

        elapsed = time.perf_counter() - t0
        self.steps_log.append(f"\n  Total nodes explored: {self.nodes_explored}")
        self.steps_log.append(f"  Total time: {elapsed*1000:.2f} ms")
        self.steps_log.append("=" * 60)

        return results

    def getLog(self):
        return "\n".join(self.steps_log)


# ============================================================
#  FULL COMPARISON: Minimax vs Alpha-Beta vs Expectimax
# ============================================================

def compareAllSolvers(graph, ambulance_node, goal_node, max_depth=4):
    """Compare Minimax, Alpha-Beta, and Expectimax on the same state."""
    state = RoutingGameState(graph, ambulance_node, goal_node)

    print("\n" + "=" * 70)
    print("  MODULE 4 — ADVERSARIAL SEARCH COMPARISON")
    print("=" * 70)
    print(f"  Route: {ambulance_node} -> {goal_node}, Depth: {max_depth}")
    print("-" * 70)
    print(f"  {'Algorithm':<22} {'Best Move':<12} {'Score':<12} "
          f"{'Nodes':<10} {'Pruned':<8} {'Time (ms)'}")
    print("-" * 70)

    # Minimax
    mm = MinimaxSolver(max_depth=max_depth)
    t0 = time.perf_counter()
    mm_move, mm_score = mm.solve(state)
    mm_time = (time.perf_counter() - t0) * 1000
    mm_name = mm_move[0] if mm_move else "None"
    print(f"  {'Minimax':<22} {mm_name:<12} {mm_score:<12.2f} "
          f"{mm.nodes_explored:<10} {'N/A':<8} {mm_time:.2f}")

    # Alpha-Beta
    state2 = RoutingGameState(graph, ambulance_node, goal_node)
    ab = AlphaBetaSolver(max_depth=max_depth)
    t0 = time.perf_counter()
    ab_move, ab_score = ab.solve(state2)
    ab_time = (time.perf_counter() - t0) * 1000
    ab_name = ab_move[0] if ab_move else "None"
    print(f"  {'Alpha-Beta Pruning':<22} {ab_name:<12} {ab_score:<12.2f} "
          f"{ab.nodes_explored:<10} {ab.pruned:<8} {ab_time:.2f}")

    # Expectimax
    state3 = RoutingGameState(graph, ambulance_node, goal_node)
    ex = ExpectimaxSolver(max_depth=max_depth)
    t0 = time.perf_counter()
    ex_move, ex_score = ex.solve(state3)
    ex_time = (time.perf_counter() - t0) * 1000
    ex_name = ex_move[0] if ex_move else "None"
    print(f"  {'Expectimax':<22} {ex_name:<12} {ex_score:<12.2f} "
          f"{ex.nodes_explored:<10} {'N/A':<8} {ex_time:.2f}")

    print("=" * 70)

    # Show efficiency gain
    if mm.nodes_explored > 0:
        savings = (1 - ab.nodes_explored / mm.nodes_explored) * 100
        print(f"\n  Alpha-Beta Efficiency: {savings:.1f}% fewer nodes "
              f"than Minimax")
        print(f"  Alpha-Beta pruned {ab.pruned} branches")

    print()
    return {
        "minimax": {"move": mm_name, "score": mm_score,
                    "nodes": mm.nodes_explored, "time": mm_time},
        "alphabeta": {"move": ab_name, "score": ab_score,
                      "nodes": ab.nodes_explored, "time": ab_time,
                      "pruned": ab.pruned},
        "expectimax": {"move": ex_name, "score": ex_score,
                       "nodes": ex.nodes_explored, "time": ex_time},
    }


# ============================================================
#  DEMO
# ============================================================

if __name__ == "__main__":
    from city_graph import build_default_city

    city = build_default_city()

    # 1. Compare all solvers
    print("\n  [1] Comparing Minimax vs Alpha-Beta vs Expectimax...\n")
    compareAllSolvers(city, "A", "H1", max_depth=3)

    # 2. Depth-limited comparison
    print("\n  [2] Depth-Limited Evaluation...\n")
    state = RoutingGameState(city, "A", "H1")
    depthLimitedComparison(state, max_depths=[2, 3, 4])

    # 3. Multi-agent
    print("\n  [3] Multi-Agent Reasoning...\n")
    city2 = build_default_city()
    ma = MultiAgentSolver(city2, max_depth=3)
    agents = [
        ("A",   "H1", 1),  # Critical patient
        ("I3",  "H2", 2),  # Serious patient
        ("I7",  "H3", 3),  # Stable patient
    ]
    results = ma.solve(agents)
    print(ma.getLog())
