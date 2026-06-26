"""
============================================================
  HOSPITAL SELECTION MODULE
============================================================
  Intelligent hospital recommendation using
  multi-constraint weighted scoring.
============================================================
"""

from pathfinding import ucs
from city_graph import NODE_HOSPITAL


class HospitalInfo:
    """Wraps hospital node with availability data."""
    def __init__(self, node, distance=0, travel_time=0):
        self.node        = node
        self.name        = node.name
        self.node_id     = node.node_id
        self.beds        = node.extra.get("beds", 0)
        self.icu         = node.extra.get("icu", 0)
        self.emergency   = node.extra.get("emergency", False)
        self.specialty   = node.extra.get("specialty", "General")
        # Dynamic values
        self.available_beds = max(0, self.beds - int(self.beds * 0.6))  # simulate 60% occupancy
        self.available_icu  = max(0, self.icu  - int(self.icu  * 0.5))
        self.distance       = distance
        self.travel_time    = travel_time
        self.score          = 0

    def __repr__(self):
        return f"HospitalInfo({self.name}, score={self.score:.2f})"


class HospitalSelector:
    """Rank and select hospitals using multi-constraint optimization."""

    # Weights for scoring (adjustable)
    WEIGHTS = {
        "distance":      0.30,
        "travel_time":   0.25,
        "beds":          0.10,
        "icu":           0.15,
        "emergency":     0.10,
        "specialty":     0.10,
    }

    def __init__(self, graph, traffic_manager=None):
        self.graph           = graph
        self.traffic_manager = traffic_manager
        self.hospitals       = []
        self._loadHospitals()

    def _loadHospitals(self):
        """Load all hospital nodes from graph."""
        self.hospitals = []
        for node in self.graph.getNodesByType(NODE_HOSPITAL):
            self.hospitals.append(HospitalInfo(node))

    def checkHospitalAvailability(self, hospital_id=None):
        """Verify beds / ICU availability for one or all hospitals."""
        result = {}
        for h in self.hospitals:
            if hospital_id and h.node_id != hospital_id:
                continue
            result[h.node_id] = {
                "name":           h.name,
                "total_beds":     h.beds,
                "available_beds": h.available_beds,
                "total_icu":      h.icu,
                "available_icu":  h.available_icu,
                "emergency":      h.emergency,
                "specialty":      h.specialty,
            }
        return result

    def rankHospitals(self, ambulance_location, emergency_level=1,
                      required_specialty=None):
        """
        Rank hospitals based on distance, travel time, bed/ICU availability,
        emergency facilities, and specialty match.
        Returns sorted list of HospitalInfo.
        """
        scored = []
        max_dist = 1
        max_time = 1

        # Compute distances
        for h in self.hospitals:
            result = ucs(self.graph, ambulance_location, h.node_id)
            h.distance = result.cost if result.path else float('inf')
            if self.traffic_manager and result.path:
                h.travel_time = self.traffic_manager.calculateTravelTime(result.path)
            else:
                h.travel_time = h.distance * 2  # rough estimate
            if h.distance < float('inf'):
                max_dist = max(max_dist, h.distance)
                max_time = max(max_time, h.travel_time)

        # Score each hospital
        for h in self.hospitals:
            if h.distance == float('inf'):
                h.score = -1
                scored.append(h)
                continue

            # Normalize components (lower is better for dist/time)
            dist_score      = 1 - (h.distance / max_dist) if max_dist > 0 else 0
            time_score      = 1 - (h.travel_time / max_time) if max_time > 0 else 0
            bed_score       = min(1.0, h.available_beds / 20) if h.beds > 0 else 0
            icu_score       = min(1.0, h.available_icu / 5)   if h.icu  > 0 else 0
            emergency_score = 1.0 if h.emergency else 0.0

            # Specialty match
            if required_specialty:
                specialty_score = 1.0 if h.specialty.lower() == required_specialty.lower() else 0.3
            else:
                specialty_score = 0.5

            # Emergency level adjustments
            w = dict(self.WEIGHTS)
            if emergency_level == 1:  # Critical
                w["travel_time"] = 0.35
                w["icu"]         = 0.25
                w["distance"]    = 0.20
                w["beds"]        = 0.05
                w["emergency"]   = 0.10
                w["specialty"]   = 0.05
            elif emergency_level == 3:  # Stable
                w["distance"]    = 0.20
                w["travel_time"] = 0.15
                w["beds"]        = 0.25
                w["icu"]         = 0.05
                w["emergency"]   = 0.10
                w["specialty"]   = 0.25

            h.score = (
                w["distance"]    * dist_score +
                w["travel_time"] * time_score +
                w["beds"]        * bed_score +
                w["icu"]         * icu_score +
                w["emergency"]   * emergency_score +
                w["specialty"]   * specialty_score
            )
            scored.append(h)

        scored.sort(key=lambda x: x.score, reverse=True)
        return scored

    def selectHospital(self, ambulance_location, emergency_level=1,
                       required_specialty=None):
        """Select the single best hospital."""
        ranked = self.rankHospitals(ambulance_location, emergency_level,
                                    required_specialty)
        for h in ranked:
            if h.score > 0:
                return h
        return ranked[0] if ranked else None

    # ---------- Display ----------
    def printHospitalRanking(self, ambulance_location, emergency_level=1,
                             required_specialty=None):
        """Print hospital ranking table."""
        ranked = self.rankHospitals(ambulance_location, emergency_level,
                                    required_specialty)
        level_labels = {1: "CRITICAL", 2: "SERIOUS", 3: "STABLE"}
        print("\n" + "="*90)
        print(f"  HOSPITAL RANKING  (Emergency: {level_labels.get(emergency_level, '?')})")
        print("="*90)
        print(f"  {'Rank':<6} {'Hospital':<25} {'Dist':<8} {'ETA(min)':<10} "
              f"{'Beds':<8} {'ICU':<6} {'Specialty':<15} {'Score'}")
        print("-"*90)
        for i, h in enumerate(ranked, 1):
            eta = f"{h.travel_time:.1f}" if h.travel_time < 9999 else "N/A"
            dist = f"{h.distance:.1f}" if h.distance < 9999 else "N/A"
            marker = " ★" if i == 1 else ""
            print(f"  {i:<6} {h.name:<25} {dist:<8} {eta:<10} "
                  f"{h.available_beds:<8} {h.available_icu:<6} "
                  f"{h.specialty:<15} {h.score:.3f}{marker}")
        print("="*90 + "\n")
        return ranked


if __name__ == "__main__":
    from city_graph import build_default_city
    city = build_default_city()
    selector = HospitalSelector(city)
    selector.printHospitalRanking("A", emergency_level=1)
    selector.printHospitalRanking("A", emergency_level=3)
    best = selector.selectHospital("A", 1)
    print(f"Best hospital for critical patient: {best.name}")
