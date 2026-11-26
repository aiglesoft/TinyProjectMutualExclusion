"""Step 4: ticket counters use Ricart-Agrawala before touching the shared stock."""
import threading

from step1_problem_overbooking import Stock
from step3_ricart_agrawala import create_network


def run_with_mutex(total_tickets=10, n_counters=3, customers_each=5):
    stock = Stock(total_tickets)
    nodes = create_network(n_counters)
    sold = [0] * n_counters

    def counter(i):
        for _ in range(customers_each):
            nodes[i].request_cs()             # ask permission from the other counters
            try:
                if stock.sell_one():          # critical section: now safe
                    sold[i] += 1
            finally:
                nodes[i].release_cs()         # let the others continue

    threads = [threading.Thread(target=counter, args=(i,)) for i in range(n_counters)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    messages = sum(n.messages_sent for n in nodes)
    for n in nodes:
        n.stop()
    return {"sold": sum(sold), "per_counter": sold, "left": stock.tickets, "messages": messages}


if __name__ == "__main__":
    result = run_with_mutex()
    print("Tickets available at start : 10")
    print("Tickets sold per counter   :", result["per_counter"])
    print("Total sold                 :", result["sold"])
    print("Stock left                 :", result["left"])
    print("Messages exchanged         :", result["messages"])
