We have taked an example of Ticket Booking with Distributed Mutual Exclusion

The real-life case

A concert has 10 tickets left, sold by 3 independent sales counters (the nodes or process). Each counter checks the shared stock and then sells a ticket. 
If two counters check at the same moment, both see "1 ticket left" and both sell it, so the concert is overbooked. 
The same problem happens with bank withdrawals, seat reservations or shared printers.

Mutual exclusion means only one counter at a time may check and update the stock (the "critical section"). 
Counters are separate machines with no shared memory, so they must coordinate by sending messages. 
I use the Ricart-Agrawala algorithm (messages only, no central server), which relies on the Lamport clocks from your earlier course.

Plan: 5 small Python files, each tested before moving on. Only the standard library is used.

Step 1: show the problem (overbooking)

I write the stock and run 3 counters in parallel with no coordination. The sale does "check, short delay, update", 
and the delay simulates network or processing time, which is what lets two counters collide.

The project is finished

Each file was tested as I went, and the final comparison runs without errors.

How to run

Put the 5 files in one folder, then:

python main.py

You need no installation, because only the standard library is used. Each step file can also be run on its own, to present the project step by step.

Result of the comparison

	                           Without mutual exclusion	             With Ricart-Agrawala
Tickets sold (stock = 10)	   12 (overbooked)	                     10
Stock left	                 -2	                                   0
Messages exchanged	         0	                                   60

Summary of the files
Step	File	Role

Step1_problem_overbooking.py	Shows the problem: overselling without coordination

Step2_lamport_clock.py	Logical clock to order requests

Step3_ricart_agrawala.py	The mutual exclusion algorithm, with nodes that only exchange messages

Step4_ticket_booking.py	Applies the algorithm to the ticket stock

Main.py	Side-by-side comparison
