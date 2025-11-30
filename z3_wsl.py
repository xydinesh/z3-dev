from z3 import (
    Optimize,
    Solver,
    Int,
    Implies,
    sat,
    unknown,
    Sum,
    If,
    And,
    Array,
    IntSort,
    Store,
    Select,
)

dist_map = Array("dist_map", IntSort(), IntSort())


def set_dist(i, j, d):
    global dist_map
    key = i * 100 + j
    dist_map = Store(dist_map, key, d)


dist_matrix = [
    [0, 49, 938, 1009, 710, 842, 1013, 776, 1612, 1148, 1393, 1345],
    [49, 0, 981, 1050, 753, 885, 1056, 819, 1655, 1192, 1927, 1389],
    [938, 981, 0, 308, 330, 97, 597, 563, 1074, 897, 1416, 1055],
    [1009, 1050, 308, 0, 529, 370, 833, 762, 1302, 1117, 1636, 1275],
    [710, 753, 330, 529, 0, 194, 385, 234, 983, 667, 1273, 841],
    [842, 885, 97, 370, 194, 0, 528, 427, 996, 812, 1331, 971],
    [1013, 1056, 597, 833, 385, 528, 0, 238, 600, 306, 889, 458],
    [776, 819, 563, 762, 234, 427, 238, 0, 837, 435, 1126, 633],
    [1612, 1655, 1074, 1302, 983, 996, 600, 837, 0, 542, 344, 388],
    [1148, 1192, 897, 1117, 667, 812, 306, 435, 542, 0, 736, 199],
    [1393, 1927, 1416, 1636, 1273, 1331, 889, 1126, 344, 736, 0, 551],
    [1345, 1389, 1055, 1275, 841, 971, 458, 633, 388, 199, 551, 0],
]

teams = [
    "CAN",
    "ICE",
    "SWE",
    "RUS",
    "DEN",
    "JAP",
    "ANT",
    "AUS",
    "CHI",
    "ARG",
    "TAH",
    "FIJ",
]
num_teams = 12
num_weeks = 9
BYE = 12

# s = Solver()
s = Optimize()

# Matrix: opponent[week][team] = opponent_index
opponent = [[Int(f"opp_{w}_{t}") for t in range(num_teams)] for w in range(num_weeks)]

# 1. Basic Domain
for w in range(num_weeks):
    for t in range(num_teams):
        # You play a valid team (0-11) or have a BYE (12)
        s.add(opponent[w][t] >= 0, opponent[w][t] <= 12)
        # You cannot play yourself
        s.add(opponent[w][t] != t)
    for t in range(num_teams):
        # You play a valid team (0-11) or have a BYE (12)
        s.add(opponent[w][t] >= 0, opponent[w][t] <= 12)
        # You cannot play yourself
        s.add(opponent[w][t] != t)

for w in range(num_weeks):
    for i in range(num_teams):
        for j in range(num_teams):
            if i == j:
                continue
            s.add(Implies(opponent[w][i] == j, opponent[w][j] == i))

north = [0, 1, 2, 3, 4, 5]
south = [6, 7, 8, 9, 10, 11]
divisions = [north, south]

for div in divisions:
    for t1 in div:
        for t2 in div:
            if t1 == t2:
                continue
            # Count how many weeks t1 plays t2
            # We want this Sum to be exactly 1
            matches = Sum([If(opponent[w][t1] == t2, 1, 0) for w in range(num_weeks)])
            s.add(matches == 1)

for t in range(num_teams):
    # Count non-BYE games
    total_games = Sum([If(opponent[w][t] != BYE, 1, 0) for w in range(num_weeks)])
    s.add(total_games == 8)
    total_byes = Sum([If(opponent[w][t] == BYE, 1, 0) for w in range(num_weeks)])
    s.add(total_byes == 1)

AWAY, HOME, BYE_VEN = 0, 1, 2
venue = [[Int(f"ven_{w}_{t}") for t in range(num_teams)] for w in range(num_weeks)]
for w in range(num_weeks):
    for t in range(num_teams):
        # Basic Domain: Venue must be 0, 1, or 2
        s.add(venue[w][t] >= 0, venue[w][t] <= 2)

        # LINK: If Opponent is BYE, Venue MUST be BYE (and vice versa)
        # We use strict equality (==) logic here
        s.add((opponent[w][t] == BYE) == (venue[w][t] == BYE_VEN))

        # LINK: If playing a real opponent, link the venues
        for opp in range(num_teams):
            if t == opp:
                continue
            # If 't' plays 'opp', then 't' and 'opp' must have opposite venues (Sum to 1)
            # Logic: Implies( t plays opp, venue[t] + venue[opp] == 1 )
            s.add(Implies(opponent[w][t] == opp, venue[w][t] + venue[w][opp] == 1))

# 3. SEASON TOTALS (4 Home, 4 Away)
for t in range(num_teams):
    home_count = Sum([If(venue[w][t] == HOME, 1, 0) for w in range(num_weeks)])
    s.add(home_count == 4)
    away_count = Sum([If(venue[w][t] == AWAY, 1, 0) for w in range(num_weeks)])
    s.add(away_count == 4)
    is_road_trip = [
        If(And(venue[w][t] == AWAY, venue[w + 1][t] == AWAY), 1, 0)
        for w in range(num_weeks - 1)
    ]
    # Sum them up
    trips_total = Sum(is_road_trip)
    # Rule 1: Max 1 road trip total
    s.add(trips_total <= 1)
    # Rule 2: Cannot start with one (Week 0-1)
    s.add(is_road_trip[0] == 0)
    # Rule 3: Cannot end with one (Week 7-8)
    s.add(is_road_trip[num_weeks - 2] == 0)

for i in range(num_teams):
    for j in range(num_teams):
        set_dist(i, j, dist_matrix[i][j])

total_distance = Int("total_distance")
travel_steps = []

for t in range(num_teams):
    for w in range(num_weeks - 1):
        curr_loc = If(venue[w][t] == AWAY, opponent[w][t], t)
        next_loc = If(venue[w + 1][t] == AWAY, opponent[w + 1][t], t)
        step_distance = Select(dist_map, curr_loc * 100 + next_loc)
        travel_steps.append(step_distance)

s.add(total_distance == Sum(travel_steps))
s.minimize(total_distance)
s.set("timeout", 1200000)  # 2 minutes (in milliseconds)
print("Starting optimization...")
result = s.check()

if result == sat or result == unknown:
    try:
        m = s.model()
        print(f"Schedule Found! Total Travel: {m[total_distance]}")

        # PRINT READABLE SCHEDULE
        print("\n   " + "".join([f"{t:>4}" for t in teams]))
        for w in range(num_weeks):
            line = f"W{w+1} "
            for t in range(num_teams):
                opp = m[opponent[w][t]].as_long()
                ven = m[venue[w][t]].as_long()

                # Format: @ABC or vsABC
                if ven == 2:  # BYE
                    symbol = "--"
                    opp_name = "BYE"
                else:
                    symbol = "@" if ven == 0 else "v"
                    opp_name = teams[opp]

                line += f"{symbol}{opp_name:<3}"
            print(line)

    except Exception as e:
        print(f"No model available: {e}")
else:
    print("Unsatisfiable")
