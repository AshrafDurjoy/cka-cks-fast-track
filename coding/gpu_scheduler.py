"""Object-oriented GPU-aware scheduler (M19 interview pack, B51). Status: unit tested.

Pattern: model the domain as small classes (Node, Pod, Cluster), keep placement a pure decision,
and make preemption minimal. Cost: submit is O(N) nodes plus O(P log P) on the eviction path.
Cold variant: add topology (nodes in racks, prefer one rack for a pod set) and gang submit.
"""

from dataclasses import dataclass, field


class Unschedulable(Exception):
    pass


@dataclass
class Pod:
    name: str
    gpus: int
    priority: int = 0

    def __post_init__(self):
        if self.gpus <= 0:
            raise ValueError("a GPU pod needs at least one GPU")


@dataclass
class Node:
    name: str
    gpus: int
    pods: dict = field(default_factory=dict)

    @property
    def used(self):
        return sum(p.gpus for p in self.pods.values())

    @property
    def free(self):
        return self.gpus - self.used


class Cluster:
    def __init__(self):
        self.nodes = {}
        self.where = {}

    def add_node(self, name, gpus):
        self.nodes[name] = Node(name, gpus)

    def free(self, node):
        return self.nodes[node].free

    def running(self, node):
        return set(self.nodes[node].pods)

    def utilisation(self):
        return {n.name: n.used / n.gpus for n in self.nodes.values()}

    def _place(self, node, pod):
        node.pods[pod.name] = pod
        self.where[pod.name] = node.name
        return node.name

    def submit(self, pod, on_evict=None):
        if pod.name in self.where:
            raise ValueError(f"pod {pod.name} already exists")
        fits = [n for n in self.nodes.values() if n.free >= pod.gpus]
        if fits:
            best = min(fits, key=lambda n: (n.free - pod.gpus, n.name))  # best fit keeps big holes
            return self._place(best, pod)
        plan = self._preemption_plan(pod)
        if plan is None:
            raise Unschedulable(f"no node can give {pod.gpus} GPUs to {pod.name}, even by preempting lower priority")
        node, victims = plan
        for v in victims:
            self.finish(v.name)
            if on_evict:
                on_evict(v.name)
        return self._place(node, pod)

    def _preemption_plan(self, pod):
        """Per node, evict the fewest lower-priority pods (largest first) that free enough GPUs."""
        best = None
        for node in self.nodes.values():
            lower = sorted((p for p in node.pods.values() if p.priority < pod.priority),
                           key=lambda p: (-p.gpus, p.priority, p.name))
            freed, victims = node.free, []
            for p in lower:
                if freed >= pod.gpus:
                    break
                victims.append(p)
                freed += p.gpus
            if freed >= pod.gpus and (best is None or len(victims) < len(best[1])):
                best = (node, victims)
        return best

    def finish(self, name):
        node = self.nodes[self.where.pop(name)]
        del node.pods[name]
