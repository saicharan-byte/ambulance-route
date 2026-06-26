"""
============================================================
  HMM REASONING MODULE — Reasoning Under Uncertainty
============================================================
  Module 5: Bottleneck Diagnosis using Hidden Markov Models.

  WHY did a delay occur?
  Uses an HMM to infer the MOST PROBABLE hidden cause of
  route delays from observable evidence.

  Hidden States : Peak Hour, Bad Weather, Delay in Route,
                  Traffic Congestion, Patient Condition, Accident
  Observations  : Time-of-day, day-of-week, traffic level,
                  weather indicator, road condition

  Algorithms:
    - Forward Algorithm  → P(state | observations)
    - Viterbi Algorithm  → most-likely state sequence
    - Posterior Decoding → marginal state probabilities
============================================================
"""

import random
import math
from collections import defaultdict


# ============================================================
#  HIDDEN STATES (delay causes)
# ============================================================
STATES = [
    "PeakHour",            # Rush-hour congestion
    "BadWeather",          # Rain, fog, storm
    "DelayInRoute",        # Construction, detour
    "TrafficCongestion",   # General heavy traffic
    "PatientCondition",    # Patient instability requiring slower drive
    "Accident",            # Accident on route
]

STATE_LABELS = {
    "PeakHour":          "Peak Hour",
    "BadWeather":        "Bad Weather",
    "DelayInRoute":      "Delay in Route",
    "TrafficCongestion": "Traffic Congestion",
    "PatientCondition":  "Patient Condition",
    "Accident":          "Accident",
}

# ============================================================
#  OBSERVATIONS
# ============================================================
# Time-of-day observations
TIME_OBS = ["Morning", "Afternoon", "Evening", "Night"]

# Day-of-week observations
DAY_OBS = ["Weekday", "Weekend"]

# Traffic level observations (from TrafficManager)
TRAFFIC_OBS = ["Low", "Medium", "High", "Severe"]

# Weather observations
WEATHER_OBS = ["Clear", "Cloudy", "Rain", "Storm"]

# All possible observation symbols
ALL_OBSERVATIONS = TIME_OBS + DAY_OBS + TRAFFIC_OBS + WEATHER_OBS


# ============================================================
#  HMM PARAMETERS
# ============================================================

class HMMParameters:
    """
    Stores the three core HMM probability tables:
      π (initial)  — P(state at t=0)
      A (transition) — P(state_t | state_t-1)
      B (emission)   — P(observation | state)
    """

    def __init__(self):
        self.states = STATES
        self.observations = ALL_OBSERVATIONS

        # ── π: Initial State Probabilities ──
        # Based on general urban delay statistics
        self.initial = {
            "PeakHour":          0.25,
            "BadWeather":        0.10,
            "DelayInRoute":      0.15,
            "TrafficCongestion": 0.30,
            "PatientCondition":  0.10,
            "Accident":          0.10,
        }

        # ── A: Transition Probabilities ──
        # P(next_state | current_state) — models how delay causes evolve
        self.transition = {
            "PeakHour": {
                "PeakHour": 0.50, "BadWeather": 0.05, "DelayInRoute": 0.10,
                "TrafficCongestion": 0.25, "PatientCondition": 0.05, "Accident": 0.05,
            },
            "BadWeather": {
                "PeakHour": 0.05, "BadWeather": 0.55, "DelayInRoute": 0.10,
                "TrafficCongestion": 0.15, "PatientCondition": 0.05, "Accident": 0.10,
            },
            "DelayInRoute": {
                "PeakHour": 0.10, "BadWeather": 0.05, "DelayInRoute": 0.45,
                "TrafficCongestion": 0.20, "PatientCondition": 0.10, "Accident": 0.10,
            },
            "TrafficCongestion": {
                "PeakHour": 0.20, "BadWeather": 0.05, "DelayInRoute": 0.10,
                "TrafficCongestion": 0.45, "PatientCondition": 0.05, "Accident": 0.15,
            },
            "PatientCondition": {
                "PeakHour": 0.05, "BadWeather": 0.05, "DelayInRoute": 0.10,
                "TrafficCongestion": 0.10, "PatientCondition": 0.60, "Accident": 0.10,
            },
            "Accident": {
                "PeakHour": 0.05, "BadWeather": 0.10, "DelayInRoute": 0.15,
                "TrafficCongestion": 0.20, "PatientCondition": 0.05, "Accident": 0.45,
            },
        }

        # ── B: Emission Probabilities ──
        # P(observation | hidden_state)
        self.emission = {
            "PeakHour": {
                "Morning": 0.35, "Afternoon": 0.15, "Evening": 0.40, "Night": 0.10,
                "Weekday": 0.80, "Weekend": 0.20,
                "Low": 0.05, "Medium": 0.15, "High": 0.50, "Severe": 0.30,
                "Clear": 0.50, "Cloudy": 0.30, "Rain": 0.15, "Storm": 0.05,
            },
            "BadWeather": {
                "Morning": 0.25, "Afternoon": 0.25, "Evening": 0.25, "Night": 0.25,
                "Weekday": 0.55, "Weekend": 0.45,
                "Low": 0.10, "Medium": 0.25, "High": 0.35, "Severe": 0.30,
                "Clear": 0.05, "Cloudy": 0.20, "Rain": 0.45, "Storm": 0.30,
            },
            "DelayInRoute": {
                "Morning": 0.30, "Afternoon": 0.30, "Evening": 0.25, "Night": 0.15,
                "Weekday": 0.70, "Weekend": 0.30,
                "Low": 0.10, "Medium": 0.30, "High": 0.40, "Severe": 0.20,
                "Clear": 0.40, "Cloudy": 0.30, "Rain": 0.20, "Storm": 0.10,
            },
            "TrafficCongestion": {
                "Morning": 0.30, "Afternoon": 0.20, "Evening": 0.35, "Night": 0.15,
                "Weekday": 0.75, "Weekend": 0.25,
                "Low": 0.05, "Medium": 0.10, "High": 0.45, "Severe": 0.40,
                "Clear": 0.45, "Cloudy": 0.30, "Rain": 0.15, "Storm": 0.10,
            },
            "PatientCondition": {
                "Morning": 0.25, "Afternoon": 0.25, "Evening": 0.25, "Night": 0.25,
                "Weekday": 0.55, "Weekend": 0.45,
                "Low": 0.30, "Medium": 0.35, "High": 0.25, "Severe": 0.10,
                "Clear": 0.40, "Cloudy": 0.30, "Rain": 0.20, "Storm": 0.10,
            },
            "Accident": {
                "Morning": 0.20, "Afternoon": 0.25, "Evening": 0.30, "Night": 0.25,
                "Weekday": 0.60, "Weekend": 0.40,
                "Low": 0.05, "Medium": 0.10, "High": 0.35, "Severe": 0.50,
                "Clear": 0.35, "Cloudy": 0.25, "Rain": 0.25, "Storm": 0.15,
            },
        }


# ============================================================
#  HMM ENGINE
# ============================================================

class HMMReasoningEngine:
    """
    Hidden Markov Model engine for ambulance route delay diagnosis.

    Given a sequence of observations (time, day, traffic, weather),
    infers the most probable HIDDEN CAUSE of delay.
    """

    def __init__(self):
        self.params = HMMParameters()
        self.diagnosis_log = []

    # ─────────────────────────────────────────────
    #  FORWARD ALGORITHM
    # ─────────────────────────────────────────────
    def forward(self, observations):
        """
        Forward Algorithm — computes P(observations, state_t = s)
        for each state at each time step.

        Returns:
            alpha: list of dicts, alpha[t][state] = forward probability
            scaling: list of scaling factors (for numerical stability)
        """
        states = self.params.states
        alpha = []
        scaling = []

        # t = 0: initialization
        a0 = {}
        for s in states:
            emit_prob = self._emission_prob(s, observations[0])
            a0[s] = self.params.initial[s] * emit_prob

        # Scale
        c0 = sum(a0.values())
        if c0 > 0:
            for s in states:
                a0[s] /= c0
        scaling.append(c0)
        alpha.append(a0)

        # t = 1, 2, ..., T-1: recursion
        for t in range(1, len(observations)):
            at = {}
            for s in states:
                total = sum(
                    alpha[t-1][prev] * self.params.transition[prev][s]
                    for prev in states
                )
                emit_prob = self._emission_prob(s, observations[t])
                at[s] = total * emit_prob

            # Scale
            ct = sum(at.values())
            if ct > 0:
                for s in states:
                    at[s] /= ct
            scaling.append(ct)
            alpha.append(at)

        return alpha, scaling

    # ─────────────────────────────────────────────
    #  VITERBI ALGORITHM
    # ─────────────────────────────────────────────
    def viterbi(self, observations):
        """
        Viterbi Algorithm — finds the single MOST LIKELY sequence
        of hidden states that explains the observations.

        Returns:
            best_path: list of state names (one per observation)
            best_prob: probability of the best path
        """
        states = self.params.states
        T = len(observations)

        # V[t][s] = max probability of any path ending in state s at time t
        V = [{}]
        backpointer = [{}]

        # t = 0
        for s in states:
            emit_prob = self._emission_prob(s, observations[0])
            V[0][s] = self.params.initial[s] * emit_prob
            backpointer[0][s] = None

        # t = 1..T-1
        for t in range(1, T):
            Vt = {}
            bpt = {}
            for s in states:
                # Find the previous state that maximizes the probability
                best_prev = None
                best_val = -1
                for prev in states:
                    val = V[t-1][prev] * self.params.transition[prev][s]
                    if val > best_val:
                        best_val = val
                        best_prev = prev

                emit_prob = self._emission_prob(s, observations[t])
                Vt[s] = best_val * emit_prob
                bpt[s] = best_prev

            V.append(Vt)
            backpointer.append(bpt)

        # Termination: find best final state
        best_final_state = max(V[T-1], key=V[T-1].get)
        best_prob = V[T-1][best_final_state]

        # Backtrack
        best_path = [best_final_state]
        for t in range(T-1, 0, -1):
            best_path.insert(0, backpointer[t][best_path[0]])

        return best_path, best_prob

    # ─────────────────────────────────────────────
    #  POSTERIOR DECODING (State Probabilities)
    # ─────────────────────────────────────────────
    def posteriorDecode(self, observations):
        """
        Compute posterior probability P(state | all observations)
        at the final time step using the forward algorithm.

        Returns dict: state -> probability (sums to 1.0)
        """
        alpha, scaling = self.forward(observations)
        final = alpha[-1]

        # Normalize to get posterior
        total = sum(final.values())
        posterior = {}
        for s in self.params.states:
            posterior[s] = final[s] / total if total > 0 else 0

        return posterior

    # ─────────────────────────────────────────────
    #  BOTTLENECK DIAGNOSIS
    # ─────────────────────────────────────────────
    def diagnoseDelay(self, time_of_day="Morning", day_type="Weekday",
                      traffic_level="High", weather="Clear",
                      patient_condition="cardiac arrest"):
        """
        Main diagnosis function: WHY did a delay occur?

        Takes observable evidence and uses HMM to infer the
        most probable hidden cause.

        Returns a BottleneckDiagnosis object.
        """
        self.diagnosis_log = []

        # Build observation sequence
        observations = [time_of_day, day_type, traffic_level, weather]

        self.diagnosis_log.append("=" * 55)
        self.diagnosis_log.append("  HMM BOTTLENECK DIAGNOSIS")
        self.diagnosis_log.append("=" * 55)
        self.diagnosis_log.append(f"  Observations: {observations}")
        self.diagnosis_log.append("")

        # 1. Forward algorithm → posterior probabilities
        posterior = self.posteriorDecode(observations)
        self.diagnosis_log.append("  Forward Algorithm — State Probabilities:")
        for state in sorted(posterior, key=posterior.get, reverse=True):
            bar = "█" * int(posterior[state] * 40)
            self.diagnosis_log.append(
                f"    {STATE_LABELS[state]:<22} {posterior[state]:>6.1%}  {bar}"
            )

        # 2. Viterbi → most likely state sequence
        best_path, best_prob = self.viterbi(observations)
        self.diagnosis_log.append("")
        self.diagnosis_log.append("  Viterbi — Most Likely Cause Sequence:")
        for i, (obs, state) in enumerate(zip(observations, best_path)):
            self.diagnosis_log.append(
                f"    Step {i+1}: {obs:<12} → {STATE_LABELS[state]}"
            )
        self.diagnosis_log.append(f"    Sequence probability: {best_prob:.6f}")

        # 3. Top diagnosis
        sorted_posterior = sorted(posterior.items(), key=lambda x: x[1], reverse=True)
        primary_cause = sorted_posterior[0]
        secondary_cause = sorted_posterior[1] if len(sorted_posterior) > 1 else None

        self.diagnosis_log.append("")
        self.diagnosis_log.append("  ┌──────────────────────────────────────────┐")
        self.diagnosis_log.append(f"  │  PRIMARY CAUSE: {STATE_LABELS[primary_cause[0]]:<24} │")
        self.diagnosis_log.append(f"  │  Probability:   {primary_cause[1]:>6.1%}                     │")
        if secondary_cause:
            self.diagnosis_log.append(f"  │  Secondary:     {STATE_LABELS[secondary_cause[0]]:<24} │")
            self.diagnosis_log.append(f"  │  Probability:   {secondary_cause[1]:>6.1%}                     │")
        self.diagnosis_log.append("  └──────────────────────────────────────────┘")

        # 4. Build recommendation
        recommendation = self._getRecommendation(primary_cause[0], traffic_level)
        self.diagnosis_log.append("")
        self.diagnosis_log.append(f"  RECOMMENDATION: {recommendation}")

        # Build result object
        result = BottleneckDiagnosis(
            observations=observations,
            posterior=posterior,
            viterbi_path=best_path,
            viterbi_prob=best_prob,
            primary_cause=primary_cause[0],
            primary_prob=primary_cause[1],
            secondary_cause=secondary_cause[0] if secondary_cause else None,
            secondary_prob=secondary_cause[1] if secondary_cause else 0,
            recommendation=recommendation,
        )
        return result

    # ─────────────────────────────────────────────
    #  ROUTE DELAY PROBABILITY
    # ─────────────────────────────────────────────
    def routeDelayProbability(self, path, graph, traffic_manager=None):
        """
        Estimate the probability of delay on each segment of a route.
        Uses HMM emission probabilities to compute per-edge delay risk.

        Returns list of (source, dest, delay_probability, risk_level)
        """
        results = []
        for i in range(len(path) - 1):
            src, dst = path[i], path[i+1]
            edge = graph.getEdge(src, dst)
            if not edge:
                results.append((src, dst, 0.5, "UNKNOWN"))
                continue

            # Map edge properties to observation categories
            traffic = edge.traffic_level
            if traffic <= 1:
                t_obs = "Low"
            elif traffic <= 2:
                t_obs = "Medium"
            elif traffic <= 4:
                t_obs = "High"
            else:
                t_obs = "Severe"

            condition = edge.road_condition
            if condition >= 0.8:
                w_obs = "Clear"
            elif condition >= 0.6:
                w_obs = "Cloudy"
            elif condition >= 0.4:
                w_obs = "Rain"
            else:
                w_obs = "Storm"

            # Get posterior for this segment
            obs = [t_obs, w_obs]
            posterior = self.posteriorDecode(obs)

            # Delay probability = sum of high-delay states
            delay_prob = (
                posterior.get("TrafficCongestion", 0) * 0.8 +
                posterior.get("Accident", 0) * 1.0 +
                posterior.get("BadWeather", 0) * 0.6 +
                posterior.get("PeakHour", 0) * 0.5 +
                posterior.get("DelayInRoute", 0) * 0.7 +
                posterior.get("PatientCondition", 0) * 0.3
            )
            delay_prob = min(1.0, delay_prob)

            if delay_prob >= 0.7:
                risk = "HIGH"
            elif delay_prob >= 0.4:
                risk = "MEDIUM"
            else:
                risk = "LOW"

            results.append((src, dst, delay_prob, risk))

        return results

    # ─────────────────────────────────────────────
    #  INTERNAL HELPERS
    # ─────────────────────────────────────────────
    def _emission_prob(self, state, observation):
        """Get emission probability P(observation | state)."""
        emission_table = self.params.emission.get(state, {})
        prob = emission_table.get(observation, 0.01)  # small epsilon for unseen
        return prob

    def _getRecommendation(self, cause, traffic_level):
        """Generate actionable recommendation based on diagnosed cause."""
        recommendations = {
            "PeakHour": "Use ambulance priority lanes. Consider alternate "
                        "routes avoiding main arterial roads during rush hour.",
            "BadWeather": "Reduce speed. Activate hazard lights. Use routes "
                          "with better road surface. Avoid flood-prone areas.",
            "DelayInRoute": "Reroute immediately via obstacle handler. "
                            "Check for construction detours on current path.",
            "TrafficCongestion": "Switch to priority lane if available. "
                                 "Use A* with traffic-aware heuristic for rerouting.",
            "PatientCondition": "Maintain current speed for patient safety. "
                                "Alert destination hospital for immediate intake.",
            "Accident": "Reroute to avoid accident zone. Block affected road "
                        "segment and find alternate path via UCS fallback.",
        }
        return recommendations.get(cause, "Monitor situation and reassess.")

    # ─────────────────────────────────────────────
    #  DISPLAY
    # ─────────────────────────────────────────────
    def getDiagnosisLog(self):
        """Return the step-by-step diagnosis log as a string."""
        return "\n".join(self.diagnosis_log)

    def printDiagnosis(self, diagnosis):
        """Print formatted diagnosis result."""
        print("\n" + "=" * 60)
        print("  HMM BOTTLENECK DIAGNOSIS RESULT")
        print("=" * 60)
        print(f"  Observations : {diagnosis.observations}")
        print(f"  Primary Cause: {STATE_LABELS[diagnosis.primary_cause]} "
              f"({diagnosis.primary_prob:.1%})")
        if diagnosis.secondary_cause:
            print(f"  Secondary    : {STATE_LABELS[diagnosis.secondary_cause]} "
                  f"({diagnosis.secondary_prob:.1%})")
        print(f"  Viterbi Path : {[STATE_LABELS[s] for s in diagnosis.viterbi_path]}")
        print(f"  Recommendation: {diagnosis.recommendation}")
        print("=" * 60)

        print("\n  State Posterior Probabilities:")
        for state in sorted(diagnosis.posterior, key=diagnosis.posterior.get, reverse=True):
            bar = "█" * int(diagnosis.posterior[state] * 40)
            pct = diagnosis.posterior[state] * 100
            print(f"    {STATE_LABELS[state]:<22} {pct:>5.1f}%  {bar}")
        print()

    def printRouteDelayAnalysis(self, delay_results, graph):
        """Print route delay analysis table."""
        print("\n" + "=" * 70)
        print("  HMM ROUTE DELAY PROBABILITY ANALYSIS")
        print("=" * 70)
        print(f"  {'Segment':<30} {'Delay Prob':<14} {'Risk Level'}")
        print("-" * 70)
        for src, dst, prob, risk in delay_results:
            s_name = graph.nodes[src].name if src in graph.nodes else src
            d_name = graph.nodes[dst].name if dst in graph.nodes else dst
            seg = f"{s_name[:13]} → {d_name[:13]}"
            risk_marker = {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢"}.get(risk, "⚪")
            print(f"  {seg:<30} {prob:>8.1%}      {risk_marker} {risk}")
        print("=" * 70 + "\n")


# ============================================================
#  RESULT DATA CLASS
# ============================================================

class BottleneckDiagnosis:
    """Result of an HMM bottleneck diagnosis."""

    def __init__(self, observations, posterior, viterbi_path, viterbi_prob,
                 primary_cause, primary_prob, secondary_cause, secondary_prob,
                 recommendation):
        self.observations    = observations
        self.posterior        = posterior        # dict: state -> P(state | obs)
        self.viterbi_path    = viterbi_path     # list of states
        self.viterbi_prob    = viterbi_prob
        self.primary_cause   = primary_cause
        self.primary_prob    = primary_prob
        self.secondary_cause = secondary_cause
        self.secondary_prob  = secondary_prob
        self.recommendation  = recommendation

    def __repr__(self):
        return (f"BottleneckDiagnosis(cause={STATE_LABELS[self.primary_cause]} "
                f"({self.primary_prob:.1%}))")


# ============================================================
#  DEMO
# ============================================================

if __name__ == "__main__":
    engine = HMMReasoningEngine()

    # Scenario 1: Morning weekday, heavy traffic, clear weather
    print("\n" + "─" * 60)
    print("  SCENARIO 1: Morning rush hour")
    print("─" * 60)
    d1 = engine.diagnoseDelay("Morning", "Weekday", "High", "Clear")
    print(engine.getDiagnosisLog())
    engine.printDiagnosis(d1)

    # Scenario 2: Evening, rain, severe traffic
    print("\n" + "─" * 60)
    print("  SCENARIO 2: Rainy evening")
    print("─" * 60)
    d2 = engine.diagnoseDelay("Evening", "Weekday", "Severe", "Rain")
    print(engine.getDiagnosisLog())
    engine.printDiagnosis(d2)

    # Scenario 3: Night, weekend, accident
    print("\n" + "─" * 60)
    print("  SCENARIO 3: Night accident")
    print("─" * 60)
    d3 = engine.diagnoseDelay("Night", "Weekend", "Severe", "Clear")
    print(engine.getDiagnosisLog())
    engine.printDiagnosis(d3)

    # Route delay analysis
    from city_graph import build_default_city
    city = build_default_city()
    from traffic_manager import TrafficManager
    tm = TrafficManager(city)
    tm.generateTraffic("heavy")

    path = ["A", "I1", "I2", "I3", "I16", "I15", "H2"]
    delays = engine.routeDelayProbability(path, city, tm)
    engine.printRouteDelayAnalysis(delays, city)
