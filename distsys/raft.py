"""A small, deterministic teaching model of Raft: elections, log replication, majority commit.
Status: not run. No threads, no timers, no network: you call elect, append and replicate yourself,
and partition decides who can talk to whom. Simplifications are listed in distsys/README.md.
"""


def quorum(n):
    """Votes or acks needed out of n members: a strict majority."""
    return n // 2 + 1


def fault_tolerance(n):
    """Members that can fail while a majority remains."""
    return (n - 1) // 2


class Node:
    def __init__(self, node_id):
        self.id = node_id
        self.term = 0
        self.voted = {}          # term -> candidate id
        self.log = []            # list of (term, command)
        self.commit = 0          # number of committed entries
        self.role = "follower"

    def last(self):
        """(last log term, log length): what 'up to date' compares."""
        return (self.log[-1][0] if self.log else 0, len(self.log))


class Cluster:
    def __init__(self, n):
        self.nodes = [Node(i) for i in range(n)]
        self.groups = [set(range(n))]

    # network
    def partition(self, *groups):
        self.groups = [set(g) for g in groups]

    def heal(self):
        self.groups = [set(range(len(self.nodes)))]

    def reachable(self, a, b):
        return any(a in g and b in g for g in self.groups)

    def peers(self, node_id):
        return [n for n in self.nodes if n.id != node_id and self.reachable(node_id, n.id)]

    def leader(self):
        leaders = [n for n in self.nodes if n.role == "leader"]
        if not leaders:
            return None
        return max(leaders, key=lambda n: n.term).id

    # elections
    def _step_down(self, node, term):
        node.term = term
        node.role = "follower"

    def _grant(self, voter, cand):
        if cand.term < voter.term:
            return False
        if cand.term > voter.term:
            self._step_down(voter, cand.term)
        if voter.voted.get(cand.term) not in (None, cand.id):
            return False
        if cand.last() < voter.last():
            return False
        voter.voted[cand.term] = cand.id
        return True

    def elect(self, cand_id):
        """Candidate starts a new term and asks reachable peers for votes. True if it wins."""
        cand = self.nodes[cand_id]
        cand.term += 1
        cand.role = "candidate"
        cand.voted[cand.term] = cand.id
        votes = 1 + sum(self._grant(p, cand) for p in self.peers(cand_id))
        if votes >= quorum(len(self.nodes)):
            cand.role = "leader"
            self.replicate(cand_id)
            return True
        return False

    # replication
    def replicate(self, leader_id):
        """Leader sends its log to reachable peers. Returns how many members hold the full log,
        or None if the leader discovered a newer term and stepped down."""
        leader = self.nodes[leader_id]
        if leader.role != "leader":
            return None
        holders = 1
        acked = []
        for p in self.peers(leader_id):
            if p.term > leader.term:
                self._step_down(leader, p.term)
                return None
            self._step_down(p, leader.term)
            # Real Raft walks back to the last matching entry and truncates the rest; copying the
            # leader's log has the same end result for this model.
            p.log = list(leader.log)
            holders += 1
            acked.append(p)
        # Commit the newest entry from the current term that a majority holds.
        if holders >= quorum(len(self.nodes)):
            for idx in range(len(leader.log), leader.commit, -1):
                if leader.log[idx - 1][0] == leader.term:
                    leader.commit = idx
                    break
        for p in acked:
            p.commit = min(leader.commit, len(p.log))
        return holders

    def append(self, leader_id, command):
        """Client write to a node that believes it is leader. True if the entry is committed."""
        leader = self.nodes[leader_id]
        if leader.role != "leader":
            return False
        leader.log.append((leader.term, command))
        holders = self.replicate(leader_id)
        if holders is None:
            return False
        return leader.commit >= len(leader.log)
