"""
============================================================
  MODULE 5 (ADDITION) — Bayesian Reasoning
============================================================
  Bayes Rule + Bayesian Network for ambulance delay diagnosis.

  Complements HMM module with:
    1. Bayes' Rule computation
    2. Bayesian Network (DAG with conditional probability tables)
    3. Inference: P(Cause | Evidence)
============================================================
"""

import random
from collections import defaultdict


# ============================================================
#  1. BAYES' RULE — Direct Application
# ============================================================

class BayesRuleEngine:
    """
    Bayes' Rule:  P(A|B) = P(B|A) * P(A) / P(B)

    Application: Given observed symptoms (traffic, weather, time),
    compute posterior probability of each delay cause.
    """

    def __init__(self):
        # Prior probabilities P(Cause)
        self.priors = {
            "PeakHour":          0.25,
            "BadWeather":        0.10,
            "TrafficCongestion": 0.30,
            "Accident":          0.10,
            "Construction":      0.15,
            "PatientDelay":      0.10,
        }

        # Likelihood P(Evidence | Cause) — manually defined CPTs
        # P(HighTraffic | Cause)
        self.p_high_traffic = {
            "PeakHour": 0.80, "BadWeather": 0.50,
            "TrafficCongestion": 0.90, "Accident": 0.70,
            "Construction": 0.40, "PatientDelay": 0.20,
        }
        # P(Rain | Cause)
        self.p_rain = {
            "PeakHour": 0.15, "BadWeather": 0.85,
            "TrafficCongestion": 0.20, "Accident": 0.25,
            "Construction": 0.10, "PatientDelay": 0.10,
        }
        # P(Morning | Cause)
        self.p_morning = {
            "PeakHour": 0.70, "BadWeather": 0.25,
            "TrafficCongestion": 0.50, "Accident": 0.30,
            "Construction": 0.40, "PatientDelay": 0.25,
        }

    def computePosterior(self, evidence):
        """
        Compute P(Cause | Evidence) using Bayes' Rule.

        evidence: dict like {"high_traffic": True, "rain": False, "morning": True}
        Returns: dict of cause -> posterior probability (normalized)
        """
        posteriors = {}

        for cause in self.priors:
            # Start with prior
            prob = self.priors[cause]

            # Multiply by each evidence likelihood
            if "high_traffic" in evidence:
                if evidence["high_traffic"]:
                    prob *= self.p_high_traffic[cause]
                else:
                    prob *= (1 - self.p_high_traffic[cause])

            if "rain" in evidence:
                if evidence["rain"]:
                    prob *= self.p_rain[cause]
                else:
                    prob *= (1 - self.p_rain[cause])

            if "morning" in evidence:
                if evidence["morning"]:
                    prob *= self.p_morning[cause]
                else:
                    prob *= (1 - self.p_morning[cause])

            posteriors[cause] = prob

        # Normalize (P(B) is the sum of all numerators)
        total = sum(posteriors.values())
        if total > 0:
            for cause in posteriors:
                posteriors[cause] /= total

        return posteriors

    def printBayesResult(self, evidence, posteriors):
        """Print formatted Bayes' Rule result."""
        print("\n" + "=" * 60)
        print("  BAYES' RULE — Posterior Probabilities")
        print("=" * 60)
        print(f"  Evidence: {evidence}")
        print()
        print(f"  P(A|B) = P(B|A) * P(A) / P(B)")
        print()
        print(f"  {'Cause':<22} {'Prior':<10} {'Posterior':<12} {'Bar'}")
        print("-" * 60)
        for cause in sorted(posteriors, key=posteriors.get, reverse=True):
            prior = self.priors[cause]
            post = posteriors[cause]
            bar = chr(9608) * int(post * 40)
            print(f"  {cause:<22} {prior:<10.2f} {post:<12.1%} {bar}")
        print("=" * 60)

        best = max(posteriors, key=posteriors.get)
        print(f"\n  Most probable cause: {best} ({posteriors[best]:.1%})")
        print()


# ============================================================
#  2. BAYESIAN NETWORK — DAG with CPTs
# ============================================================

CAUSE_LABELS = {
    "PeakHour": "Peak Hour",
    "BadWeather": "Bad Weather",
    "TrafficCongestion": "Traffic Congestion",
    "Accident": "Accident",
    "Construction": "Construction",
    "PatientDelay": "Patient Delay",
}


class BayesianNode:
    """A node in a Bayesian Network."""

    def __init__(self, name, parents=None, cpt=None):
        self.name    = name
        self.parents = parents or []
        self.cpt     = cpt or {}     # conditional probability table
        self.value   = None          # observed or inferred value

    def __repr__(self):
        return f"BayesNode({self.name}, parents={self.parents})"


class BayesianNetwork:
    """
    Bayesian Network for ambulance delay diagnosis.

    Network structure (DAG):

        Weather  -->  TrafficLevel  <--  TimeOfDay
           |              |
           v              v
        RoadCondition   DelayCause  <--  Accident
                          |
                          v
                      AmbulanceDelay

    Each node has a CPT (Conditional Probability Table).
    Inference: Given evidence, compute P(DelayCause | evidence).
    """

    def __init__(self):
        self.nodes = {}
        self._buildNetwork()

    def _buildNetwork(self):
        """Build the Bayesian Network structure with CPTs."""

        # Root nodes (no parents)
        self.nodes["Weather"] = BayesianNode(
            "Weather", parents=[],
            cpt={
                "Clear": 0.50, "Cloudy": 0.25,
                "Rain": 0.18, "Storm": 0.07,
            }
        )

        self.nodes["TimeOfDay"] = BayesianNode(
            "TimeOfDay", parents=[],
            cpt={
                "Morning": 0.25, "Afternoon": 0.25,
                "Evening": 0.30, "Night": 0.20,
            }
        )

        self.nodes["Accident"] = BayesianNode(
            "Accident", parents=[],
            cpt={"Yes": 0.08, "No": 0.92}
        )

        # TrafficLevel depends on Weather and TimeOfDay
        self.nodes["TrafficLevel"] = BayesianNode(
            "TrafficLevel", parents=["Weather", "TimeOfDay"],
            cpt={
                # (Weather, TimeOfDay) -> {Low, Medium, High, Severe}
                ("Clear", "Morning"):   {"Low": 0.10, "Medium": 0.30, "High": 0.45, "Severe": 0.15},
                ("Clear", "Afternoon"): {"Low": 0.20, "Medium": 0.40, "High": 0.30, "Severe": 0.10},
                ("Clear", "Evening"):   {"Low": 0.05, "Medium": 0.25, "High": 0.50, "Severe": 0.20},
                ("Clear", "Night"):     {"Low": 0.50, "Medium": 0.30, "High": 0.15, "Severe": 0.05},
                ("Rain", "Morning"):    {"Low": 0.05, "Medium": 0.15, "High": 0.45, "Severe": 0.35},
                ("Rain", "Afternoon"):  {"Low": 0.10, "Medium": 0.20, "High": 0.40, "Severe": 0.30},
                ("Rain", "Evening"):    {"Low": 0.05, "Medium": 0.10, "High": 0.40, "Severe": 0.45},
                ("Rain", "Night"):      {"Low": 0.20, "Medium": 0.30, "High": 0.35, "Severe": 0.15},
                ("Cloudy", "Morning"):  {"Low": 0.15, "Medium": 0.35, "High": 0.35, "Severe": 0.15},
                ("Cloudy", "Afternoon"):{"Low": 0.25, "Medium": 0.35, "High": 0.30, "Severe": 0.10},
                ("Cloudy", "Evening"):  {"Low": 0.10, "Medium": 0.25, "High": 0.45, "Severe": 0.20},
                ("Cloudy", "Night"):    {"Low": 0.40, "Medium": 0.35, "High": 0.20, "Severe": 0.05},
                ("Storm", "Morning"):   {"Low": 0.02, "Medium": 0.08, "High": 0.35, "Severe": 0.55},
                ("Storm", "Afternoon"): {"Low": 0.05, "Medium": 0.10, "High": 0.35, "Severe": 0.50},
                ("Storm", "Evening"):   {"Low": 0.02, "Medium": 0.08, "High": 0.30, "Severe": 0.60},
                ("Storm", "Night"):     {"Low": 0.10, "Medium": 0.20, "High": 0.35, "Severe": 0.35},
            }
        )

        # DelayCause depends on TrafficLevel and Accident
        self.nodes["DelayCause"] = BayesianNode(
            "DelayCause", parents=["TrafficLevel", "Accident"],
            cpt={
                ("Low", "No"):     {"PeakHour": 0.05, "BadWeather": 0.10, "TrafficCongestion": 0.05, "Accident": 0.02, "Construction": 0.08, "None": 0.70},
                ("Low", "Yes"):    {"PeakHour": 0.05, "BadWeather": 0.05, "TrafficCongestion": 0.05, "Accident": 0.60, "Construction": 0.05, "None": 0.20},
                ("Medium", "No"):  {"PeakHour": 0.15, "BadWeather": 0.15, "TrafficCongestion": 0.20, "Accident": 0.05, "Construction": 0.15, "None": 0.30},
                ("Medium", "Yes"): {"PeakHour": 0.10, "BadWeather": 0.10, "TrafficCongestion": 0.15, "Accident": 0.45, "Construction": 0.10, "None": 0.10},
                ("High", "No"):    {"PeakHour": 0.30, "BadWeather": 0.10, "TrafficCongestion": 0.35, "Accident": 0.05, "Construction": 0.10, "None": 0.10},
                ("High", "Yes"):   {"PeakHour": 0.15, "BadWeather": 0.05, "TrafficCongestion": 0.20, "Accident": 0.45, "Construction": 0.05, "None": 0.10},
                ("Severe", "No"):  {"PeakHour": 0.25, "BadWeather": 0.15, "TrafficCongestion": 0.40, "Accident": 0.05, "Construction": 0.10, "None": 0.05},
                ("Severe", "Yes"): {"PeakHour": 0.10, "BadWeather": 0.05, "TrafficCongestion": 0.15, "Accident": 0.60, "Construction": 0.05, "None": 0.05},
            }
        )

    def infer(self, evidence):
        """
        Perform inference: compute P(DelayCause | evidence).

        evidence: dict like {"Weather": "Rain", "TimeOfDay": "Morning", "Accident": "No"}
        Returns: dict of cause -> probability
        """
        log = []
        log.append("=" * 60)
        log.append("  BAYESIAN NETWORK — Inference")
        log.append("=" * 60)
        log.append(f"  Evidence: {evidence}")
        log.append("")

        # Get weather and time
        weather = evidence.get("Weather", "Clear")
        time_of_day = evidence.get("TimeOfDay", "Morning")
        accident = evidence.get("Accident", "No")

        # Step 1: Get traffic level distribution
        traffic_key = (weather, time_of_day)
        traffic_dist = self.nodes["TrafficLevel"].cpt.get(
            traffic_key, {"Low": 0.25, "Medium": 0.25, "High": 0.25, "Severe": 0.25}
        )

        log.append(f"  Step 1: P(TrafficLevel | Weather={weather}, Time={time_of_day})")
        for level, prob in traffic_dist.items():
            log.append(f"    P(Traffic={level}) = {prob:.2f}")

        # If traffic is observed, use it directly
        if "TrafficLevel" in evidence:
            observed_traffic = evidence["TrafficLevel"]
            traffic_dist = {observed_traffic: 1.0}
            log.append(f"\n  Traffic observed as: {observed_traffic}")

        # Step 2: Compute P(DelayCause | evidence) by marginalization
        log.append(f"\n  Step 2: P(DelayCause | TrafficLevel, Accident={accident})")

        cause_probs = defaultdict(float)
        for traffic_level, t_prob in traffic_dist.items():
            delay_key = (traffic_level, accident)
            delay_dist = self.nodes["DelayCause"].cpt.get(delay_key, {})
            for cause, c_prob in delay_dist.items():
                cause_probs[cause] += t_prob * c_prob

        # Normalize
        total = sum(cause_probs.values())
        if total > 0:
            for cause in cause_probs:
                cause_probs[cause] /= total

        log.append("")
        log.append(f"  {'Cause':<22} {'Probability':<14} {'Bar'}")
        log.append("-" * 60)
        for cause in sorted(cause_probs, key=cause_probs.get, reverse=True):
            bar = chr(9608) * int(cause_probs[cause] * 40)
            label = CAUSE_LABELS.get(cause, cause)
            log.append(f"  {label:<22} {cause_probs[cause]:<14.1%} {bar}")

        best = max(cause_probs, key=cause_probs.get)
        log.append("")
        log.append(f"  Most probable cause: {CAUSE_LABELS.get(best, best)} "
                    f"({cause_probs[best]:.1%})")
        log.append("=" * 60)

        return dict(cause_probs), "\n".join(log)

    def printNetworkStructure(self):
        """Print the Bayesian Network DAG structure."""
        print("\n" + "=" * 55)
        print("  BAYESIAN NETWORK — Structure (DAG)")
        print("=" * 55)
        print("""
    Weather -----+           TimeOfDay
        |         \\            |
        |          v           v
        |       TrafficLevel ---+
        |                       |
        v                       v
   RoadCondition          DelayCause <--- Accident
                               |
                               v
                        AmbulanceDelay
        """)
        for name, node in self.nodes.items():
            parents = node.parents if node.parents else ["None (Root)"]
            print(f"  {name}: parents = {parents}")
        print("=" * 55 + "\n")


# ============================================================
#  DEMO
# ============================================================

if __name__ == "__main__":
    # 1. Bayes' Rule
    print("\n" + "=" * 60)
    print("  BAYES' RULE DEMONSTRATION")
    print("=" * 60)

    bayes = BayesRuleEngine()

    # Scenario 1: High traffic + morning + no rain
    evidence1 = {"high_traffic": True, "rain": False, "morning": True}
    post1 = bayes.computePosterior(evidence1)
    bayes.printBayesResult(evidence1, post1)

    # Scenario 2: High traffic + rain + evening
    evidence2 = {"high_traffic": True, "rain": True, "morning": False}
    post2 = bayes.computePosterior(evidence2)
    bayes.printBayesResult(evidence2, post2)

    # 2. Bayesian Network
    print("\n" + "=" * 60)
    print("  BAYESIAN NETWORK DEMONSTRATION")
    print("=" * 60)

    bn = BayesianNetwork()
    bn.printNetworkStructure()

    # Inference 1: Rain + Morning + No accident
    evidence_bn1 = {"Weather": "Rain", "TimeOfDay": "Morning", "Accident": "No"}
    result1, log1 = bn.infer(evidence_bn1)
    print(log1)

    # Inference 2: Clear + Evening + Accident
    evidence_bn2 = {"Weather": "Clear", "TimeOfDay": "Evening", "Accident": "Yes"}
    result2, log2 = bn.infer(evidence_bn2)
    print(log2)

    # Inference 3: Storm + Night
    evidence_bn3 = {"Weather": "Storm", "TimeOfDay": "Night", "Accident": "No"}
    result3, log3 = bn.infer(evidence_bn3)
    print(log3)
