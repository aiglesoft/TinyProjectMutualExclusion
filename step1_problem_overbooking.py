"""Step 1: the problem. Several ticket counters sell from the same stock
WITHOUT any coordination, so tickets get oversold."""
import random
import threading
import time


class Stock:
    """The shared ticket stock (the resource that needs protection)."""

    def __init__(self, tickets):
        self.tickets = tickets

    def sell_one(self):
        """Sell one ticket if available. Returns True if sold.
        The three lines below are the CRITICAL SECTION."""
        if self.tickets > 0:                        # 1. check
            time.sleep(random.uniform(0.001, 0.01))  # 2. processing / network delay
            self.tickets -= 1                       # 3. update
            return True
        return False


def run_without_mutex(total_tickets=10, n_counters=3, customers_each=5):
    stock = Stock(total_tickets)
    sold = [0] * n_counters

    def counter(i):
        for _ in range(customers_each):
            if stock.sell_one():
                sold[i] += 1

    threads = [threading.Thread(target=counter, args=(i,)) for i in range(n_counters)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return {"sold": sum(sold), "per_counter": sold, "left": stock.tickets, "messages": 0}


if __name__ == "__main__":
    result = run_without_mutex()
    print("Tickets available at start : 10")
    print("Tickets sold per counter   :", result["per_counter"])
    print("Total sold                 :", result["sold"])
    print("Stock left                 :", result["left"])
    if result["sold"] > 10:
        print(f"OVERBOOKING: {result['sold'] - 10} tickets sold that do not exist!")
