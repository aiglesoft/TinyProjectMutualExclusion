"""Step 3: Ricart-Agrawala distributed mutual exclusion (message passing only)."""
import queue
import threading
import time

from step2_lamport_clock import LamportClock


class Node:
    """One ticket counter. It only communicates by sending messages."""

    def __init__(self, node_id):
        self.id = node_id
        self.clock = LamportClock()
        self.inbox = queue.Queue()            # incoming messages
        self.peers = {}                       # id -> Node (the other counters)
        self.state = "RELEASED"               # RELEASED, WANTED or HELD
        self.request_ts = None                # time of our current request
        self.replies = 0                      # replies received so far
        self.deferred = []                    # nodes waiting for our reply
        self.lock = threading.RLock()         # protects this node's own variables
        self.all_replies = threading.Event()
        self.running = True
        self.messages_sent = 0
        threading.Thread(target=self._listen, daemon=True).start()

    # ---- sending ---------------------------------------------------------
    def _send(self, to_id, kind, timestamp):
        with self.lock:
            self.messages_sent += 1
        self.peers[to_id].inbox.put((kind, timestamp, self.id))

    # ---- entering / leaving the critical section ----------------------------
    def request_cs(self):
        """Ask permission, and wait until every other node has replied."""
        with self.lock:
            self.state = "WANTED"
            self.request_ts = self.clock.tick()
            self.replies = 0
            self.all_replies.clear()
            ts = self.request_ts
            if not self.peers:                # alone in the system
                self.state = "HELD"
                return
        for pid in self.peers:
            self._send(pid, "REQUEST", ts)
        self.all_replies.wait()

    def release_cs(self):
        """Leave the critical section and answer everyone who was waiting."""
        with self.lock:
            self.state = "RELEASED"
            waiting, self.deferred = self.deferred, []
        for pid in waiting:
            with self.lock:
                ts = self.clock.tick()
            self._send(pid, "REPLY", ts)

    # ---- receiving ---------------------------------------------------------
    def _listen(self):
        while self.running:
            try:
                kind, ts, sender = self.inbox.get(timeout=0.1)
            except queue.Empty:
                continue
            reply_ts = None
            with self.lock:
                self.clock.update(ts)
                if kind == "REQUEST":
                    # we go first if we hold the section, or asked earlier than the sender
                    we_go_first = (self.state == "WANTED"
                                   and (self.request_ts, self.id) < (ts, sender))
                    if self.state == "HELD" or we_go_first:
                        self.deferred.append(sender)          # answer later
                    else:
                        reply_ts = self.clock.tick()          # answer now
                else:                                         # REPLY
                    self.replies += 1
                    if self.replies == len(self.peers):       # everyone agreed
                        self.state = "HELD"
                        self.all_replies.set()
            if reply_ts is not None:
                self._send(sender, "REPLY", reply_ts)

    def stop(self):
        self.running = False


def create_network(n):
    """Create n nodes and connect each one to all the others."""
    nodes = [Node(i) for i in range(n)]
    for node in nodes:
        node.peers = {o.id: o for o in nodes if o is not node}
    return nodes


if __name__ == "__main__":
    nodes = create_network(3)
    inside = 0
    violations = 0

    def worker(node):
        global inside, violations
        for _ in range(2):
            node.request_cs()
            inside += 1                       # --- critical section ---
            if inside > 1:
                violations += 1
            print(f"Counter {node.id} ENTERS the critical section")
            time.sleep(0.05)
            inside -= 1
            print(f"Counter {node.id} LEAVES the critical section")
            node.release_cs()                 # --- end of critical section ---

    threads = [threading.Thread(target=worker, args=(n,)) for n in nodes]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print("Two counters inside at the same time:", violations, "times")
    for n in nodes:
        n.stop()
