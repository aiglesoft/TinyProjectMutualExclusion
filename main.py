"""Step 5: main program - compare ticket selling with and without mutual exclusion."""
from step1_problem_overbooking import run_without_mutex
from step4_ticket_booking import run_with_mutex

TICKETS, COUNTERS, CUSTOMERS = 10, 3, 5


def report(title, result):
    oversold = max(0, result["sold"] - TICKETS)
    status = f"OVERSOLD by {oversold}" if oversold else "OK"
    print(f"\n{title}")
    print(f"  Sold per counter : {result['per_counter']}")
    print(f"  Total sold       : {result['sold']} / {TICKETS}")
    print(f"  Stock left       : {result['left']}")
    print(f"  Messages         : {result['messages']}")
    print(f"  Result           : {status}")


def main():
    print(f"Scenario: {COUNTERS} ticket counters, {CUSTOMERS} customers each, "
          f"{TICKETS} tickets in stock")
    report("1) WITHOUT mutual exclusion",
           run_without_mutex(TICKETS, COUNTERS, CUSTOMERS))
    report("2) WITH Ricart-Agrawala mutual exclusion",
           run_with_mutex(TICKETS, COUNTERS, CUSTOMERS))
    print("\nConclusion: coordination costs messages, but it prevents overbooking.")


if __name__ == "__main__":
    main()
