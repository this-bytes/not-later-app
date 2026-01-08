from typing import Dict, List


class Optimizer:
    """Stateless optimizer skeleton.

    Public method: compute_plan(snapshot) -> plan
    Snapshot includes: signals, backlog (tasks), calendar slots
    """

    def __init__(self):
        pass

    def compute_plan(self, snapshot: Dict) -> Dict:
        # TODO: Implement matching logic (predicate matching, scoring)
        # For now, return a simple empty plan
        return {"plan": [], "decisions": []}


def create_optimizer():
    return Optimizer()
