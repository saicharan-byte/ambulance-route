"""
============================================================
  EMERGENCY PRIORITY DECISION MODULE
============================================================
  AI decision-making based on patient condition.
  Categories: Critical, Serious, Stable.
============================================================
"""


# Emergency levels
EMERGENCY_CRITICAL = 1
EMERGENCY_SERIOUS  = 2
EMERGENCY_STABLE   = 3

EMERGENCY_LABELS = {
    1: "CRITICAL",
    2: "SERIOUS",
    3: "STABLE"
}

EMERGENCY_DESCRIPTIONS = {
    1: "Life-threatening condition — cardiac arrest, severe trauma, stroke",
    2: "Serious condition — fractures, heavy bleeding, breathing difficulty",
    3: "Stable condition — minor injuries, non-urgent transport"
}


class EmergencyDecisionEngine:
    """
    Rule-based decision engine for ambulance routing
    based on patient emergency level.
    """

    def __init__(self):
        # Scoring weights for different emergency levels
        self.rules = {
            EMERGENCY_CRITICAL: {
                "route_priority":    "MINIMUM_TIME",
                "hospital_priority": "NEAREST_ICU",
                "speed_factor":      1.5,       # can exceed normal speed
                "fuel_concern":      False,
                "description":       "Route must minimize time. Nearest ICU hospital selected.",
                "urgency_score":     100,
            },
            EMERGENCY_SERIOUS: {
                "route_priority":    "BALANCED",
                "hospital_priority": "NEAREST_EMERGENCY",
                "speed_factor":      1.2,
                "fuel_concern":      False,
                "description":       "Balanced route: fast with road safety consideration.",
                "urgency_score":     70,
            },
            EMERGENCY_STABLE: {
                "route_priority":    "FUEL_EFFICIENT",
                "hospital_priority": "BEST_AVAILABLE",
                "speed_factor":      1.0,
                "fuel_concern":      True,
                "description":       "Fuel-efficient route allowed. Best overall hospital selected.",
                "urgency_score":     30,
            }
        }

    def classifyEmergency(self, patient_condition):
        """
        Classify emergency level from a text description.
        Returns emergency level (1=Critical, 2=Serious, 3=Stable).
        """
        condition = patient_condition.lower().strip()

        critical_keywords = [
            "cardiac", "arrest", "stroke", "unconscious", "not breathing",
            "severe bleeding", "critical", "heart attack", "trauma",
            "anaphylaxis", "choking", "drowning", "burn", "gunshot",
            "stabbing", "seizure", "coma", "hemorrhage"
        ]
        serious_keywords = [
            "fracture", "broken", "bleeding", "breathing difficulty",
            "serious", "chest pain", "high fever", "severe pain",
            "head injury", "allergic reaction", "poisoning", "fall"
        ]

        for kw in critical_keywords:
            if kw in condition:
                return EMERGENCY_CRITICAL

        for kw in serious_keywords:
            if kw in condition:
                return EMERGENCY_SERIOUS

        return EMERGENCY_STABLE

    def assignPriority(self, level):
        """Return priority rules for a given emergency level."""
        return self.rules.get(level, self.rules[EMERGENCY_STABLE])

    def selectBestRoute(self, priority_rules, routes):
        """
        Select the best route based on emergency priority.
        routes: list of PathResult objects.
        """
        if not routes:
            return None

        valid = [r for r in routes if r.path]
        if not valid:
            return None

        route_type = priority_rules["route_priority"]

        if route_type == "MINIMUM_TIME":
            # Pure minimum cost
            return min(valid, key=lambda r: r.cost)
        elif route_type == "FUEL_EFFICIENT":
            # Prefer shorter distance (fewer hops)
            return min(valid, key=lambda r: len(r.path))
        else:
            # Balanced: weighted score
            return min(valid, key=lambda r: r.cost * 0.7 + len(r.path) * 0.3)

    def getEmergencyScore(self, level):
        """Get urgency score (0-100) for an emergency level."""
        return self.rules.get(level, {}).get("urgency_score", 30)

    # ---------- Display ----------
    def printPriorityTable(self):
        """Print the emergency priority decision rules."""
        print("\n" + "="*70)
        print("  EMERGENCY PRIORITY DECISION TABLE")
        print("="*70)
        print(f"  {'Level':<12} {'Label':<12} {'Route':<18} {'Hospital':<22} {'Score'}")
        print("-"*70)
        for level in [1, 2, 3]:
            r = self.rules[level]
            label = EMERGENCY_LABELS[level]
            print(f"  {level:<12} {label:<12} {r['route_priority']:<18} "
                  f"{r['hospital_priority']:<22} {r['urgency_score']}")
        print("="*70)
        print()
        for level in [1, 2, 3]:
            print(f"  [{EMERGENCY_LABELS[level]}] {EMERGENCY_DESCRIPTIONS[level]}")
        print()

    def printClassification(self, patient_condition):
        """Classify and display result."""
        level = self.classifyEmergency(patient_condition)
        rules = self.assignPriority(level)
        print(f"\n  Patient Condition : {patient_condition}")
        print(f"  Emergency Level   : {EMERGENCY_LABELS[level]} (Level {level})")
        print(f"  Urgency Score     : {rules['urgency_score']}/100")
        print(f"  Route Strategy    : {rules['route_priority']}")
        print(f"  Hospital Target   : {rules['hospital_priority']}")
        print(f"  Description       : {rules['description']}")
        print()
        return level


if __name__ == "__main__":
    engine = EmergencyDecisionEngine()
    engine.printPriorityTable()
    engine.printClassification("cardiac arrest")
    engine.printClassification("broken leg with bleeding")
    engine.printClassification("mild headache")
