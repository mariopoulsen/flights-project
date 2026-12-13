# Flight Comparator - AI 230 Capstone: Algorithms in the Wild
# RUN IT:  python flights.py     (also: python flights.py JFK MAD  |  python flights.py demo) for the demo trips.
#How to use?
# Pick two airports and it shows three routes: fewest stops (BFS), cheapest and
# fastest (Dijkstra). You can also ask for the list of airports.
# Menu pieces: BFS, Dijkstra (my own code), a heap, hash tables.
# NOTE: routes, prices (USD, one way) and times are SAMPLE data, not real quotes.

import sys
import heapq
from collections import deque

LAYOVER = 90   # minutes of waiting added at every stop

AIRPORTS = {
    "JFK": "New York (JFK), USA",
    "BOS": "Boston, USA",
    "IAD": "Washington (Dulles), USA",
    "ATL": "Atlanta, USA",
    "MIA": "Miami, USA",
    "ORD": "Chicago (O'Hare), USA",
    "DFW": "Dallas, USA",
    "LAX": "Los Angeles, USA",
    "SFO": "San Francisco, USA",
    "MAD": "Madrid, Spain",
    "BCN": "Barcelona, Spain",
    "AGP": "Malaga, Spain",
    "PMI": "Palma de Mallorca, Spain",
    "LIS": "Lisbon, Portugal",
    "LHR": "London (Heathrow), UK",
    "CDG": "Paris (Charles de Gaulle), France",
    "DUB": "Dublin, Ireland",
    "AST": "Asturias, Spain",
}

# origin  destination  price(USD)  minutes      (each flight works both ways)
ROUTES = """
JFK BOS  90  75
JFK IAD 110  80
JFK ATL 150 140
JFK MIA 160 180
JFK ORD 140 150
JFK DFW 190 220
JFK LAX 260 360
JFK SFO 280 375
BOS ORD 130 150
BOS ATL 150 165
BOS MIA 170 190
IAD ATL 110 110
IAD ORD 120 125
IAD SFO 270 340
ATL MIA 100 115
ATL DFW 130 135
ATL LAX 220 270
ORD DFW 130 155
ORD LAX 200 265
ORD SFO 210 280
DFW LAX 160 180
DFW MIA 150 180
LAX SFO  90  85
JFK MAD 520 430
JFK BCN 540 450
BOS MAD 500 410
BOS BCN 520 435
MIA MAD 560 510
IAD MAD 540 465
ORD MAD 580 480
DFW MAD 640 540
LAX MAD 720 660
ATL MAD 610 480
JFK LIS 380 400
BOS LIS 360 370
MIA LIS 450 480
JFK LHR 450 420
BOS LHR 440 400
ORD LHR 520 510
IAD LHR 470 450
LAX LHR 600 630
SFO LHR 650 630
JFK CDG 470 450
BOS CDG 460 435
ATL CDG 560 510
LAX CDG 650 660
SFO CDG 650 645
LIS MAD  70  75
LIS BCN  80 120
LIS AGP  55  70
LIS LHR 110 160
LIS CDG 100 155
LHR MAD 110 150
LHR BCN 100 130
LHR AGP 120 170
LHR PMI 130 155
LHR CDG  90  80
CDG MAD 110 130
CDG BCN  90 115
CDG AGP 120 160
MAD BCN  70  80
MAD AGP  60  60
MAD PMI  70  80
BCN PMI  50  55
BCN AGP  65  90
DUB JFK 420 400
DUB BOS 380 330
DUB ORD 470 420
DUB IAD 440 390
DUB LAX 560 600
DUB LHR  70  80
DUB CDG  90 110
DUB MAD 100 170
DUB BCN  95 170
DUB LIS  85 170
DUB AGP 105 200
DUB PMI 110 180
DUB AST  90 120
AST MAD  90  90
AST BCN  80  90
AST AGP  70  80
AST PMI  75  85
AST LIS  95 120
AST LHR 110 150
AST CDG 100 140
"""

DEMO_TRIPS = [("JFK", "MAD"), ("JFK", "PMI"), ("SFO", "AGP")]


def build_graph():
    # A hash table of hash tables: graph["JFK"]["MAD"] = (price, minutes)
    graph = {code: {} for code in AIRPORTS}
    for line in ROUTES.strip().splitlines():
        a, b, price, minutes = line.split()
        graph[a][b] = graph[b][a] = (int(price), int(minutes))   # flights go both ways
    return graph


def build_route(came_from, goal):
    """Follow the breadcrumbs back from the goal to the start."""
    if goal not in came_from:
        return None               # the search never reached it: no route
    route = []
    while goal is not None:
        route.append(goal)
        goal = came_from[goal]
    return route[::-1]            # we walked backwards, flip the list


def fewest_stops(graph, start, goal):
    """BFS (the ripple). Every flight counts as one step, so the first time
    the ripple reaches the goal it got there with the fewest flights."""
    came_from = {start: None}     # breadcrumbs, marks airports already seen
    queue = deque([start])        #  oldest airports first
    while queue:
        here = queue.popleft()    # take the oldest airport in line
        if here == goal:
            break
        for nxt in graph[here]:   # every airport one flight away
            if nxt not in came_from:
                came_from[nxt] = here
                queue.append(nxt)
    return build_route(came_from, goal)


def dijkstra(graph, start, goal, by):
    """Dijkstra with a heap: always expand the airport that is cheapest to
    reach so far. by = "price" (dollars) or "time" (minutes)."""
    best = {start: 0}             # cheapest known cost to reach each airport
    came_from = {start: None}
    heap = [(0, start)]           # (cost so far, airport) it gives the chepest
    while heap:
        cost, here = heapq.heappop(heap)
        if cost > best[here]:     # old entry: found a better way here
            continue
        if here == goal:          # the cheapest airport left is the goal
            break
        for nxt, (price, minutes) in graph[here].items():
            wait = LAYOVER if here != start else 0       # layover at every stop
            step = price if by == "price" else minutes + wait
            if nxt not in best or cost + step < best[nxt]:
                best[nxt] = cost + step
                came_from[nxt] = here
                heapq.heappush(heap, (cost + step, nxt))
    return build_route(came_from, goal)


def totals(graph, route):
    """Add up the price and the time of a route."""
    legs = [graph[a][b] for a, b in zip(route, route[1:])]    # (price, minutes) x flight
    price = sum(p for p, m in legs)
    minutes = sum(m for p, m in legs) + LAYOVER * (len(route) - 2)   # one layover x stop
    return price, minutes


def show(graph, title, route):
    if route is None:
        print(f"  {title:<22}no route found")
        return
    price, minutes = totals(graph, route)
    print(f"  {title:<22}{' -> '.join(route)}")
    print(f"  {'':<22}stops: {len(route) - 2} | price: ${price} | time: {minutes // 60}h{minutes % 60:02d}")


def run_trip(graph, start, goal):
    start, goal = start.upper(), goal.upper()
    for code in (start, goal):
        if code not in AIRPORTS:
            print(f"  Unknown airport {code!r}. Type 'list' to see the codes.")
            return
    if start == goal:
        print("  You are already there!")
        return
    print(f"\n{AIRPORTS[start]}  ->  {AIRPORTS[goal]}\n")
    show(graph, "Fewest stops (BFS)", fewest_stops(graph, start, goal))
    show(graph, "Cheapest (Dijkstra)", dijkstra(graph, start, goal, "price"))
    show(graph, "Fastest (Dijkstra)", dijkstra(graph, start, goal, "time"))
    print()


def main():
    graph = build_graph()
    args = sys.argv[1:]

    if args == ["demo"]:                     
        for start, goal in DEMO_TRIPS:
            run_trip(graph, start, goal)
        return
    if len(args) == 2:                       
        run_trip(graph, args[0], args[1])
        return

    print("FLIGHT COMPARATOR: fewest stops vs cheapest vs fastest")
    print("(sample data: prices and times are rough demo numbers, not real quotes)")
    print("Type two airport codes, like  JFK MAD   |  list = all airports  |  q = quit\n")
    while True:
        try:
            words = input("Trip > ").upper().split()
        except EOFError:
            break
        if not words:
            continue
        if words in (["Q"], ["QUIT"], ["EXIT"]):
            break
        if words == ["LIST"]:
            for code in sorted(AIRPORTS):
                print(f"  {code}  {AIRPORTS[code]}")
        elif len(words) != 2:
            print("  Type two airport codes, like: JFK MAD")
        else:
            run_trip(graph, words[0], words[1])


if __name__ == "__main__":
    main()