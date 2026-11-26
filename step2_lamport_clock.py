"""Step 2: Lamport logical clock, used to order the requests of the counters."""


class LamportClock:
    def __init__(self):
        self.time = 0

    def tick(self):
        """Local event or message sent: the clock moves forward by 1."""
        self.time += 1
        return self.time

    def update(self, received_time):
        """Message received: jump past the sender's time if it is ahead."""
        self.time = max(self.time, received_time) + 1
        return self.time


if __name__ == "__main__":
    counter_a, counter_b = LamportClock(), LamportClock()
    t = counter_a.tick()
    print("Counter A sends a request with time", t)
    print("Counter B receives it, its clock becomes", counter_b.update(t))
    print("Counter B sends a reply with time", counter_b.tick())
