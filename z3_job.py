from z3 import Optimize, Int, Or, sat

o = Optimize()

t1 = Int("t1")
t2 = Int("t2")
t3 = Int("t3")

d1, d2, d3 = 3, 5, 2

t1_end = t1 + d1
t2_end = t2 + d2
t3_end = t3 + d3

o.add(t1 > 0, t2 > 0, t3 > 0)
o.add(t3 > t1_end)

o.add(Or(t1 >= t2_end, t2 >= t1_end))

makespan = Int("makespan")

o.add(makespan >= t1_end)
o.add(makespan >= t2_end)
o.add(makespan >= t3_end)

o.minimize(makespan)

if o.check() == sat:
    m = o.model()
    print(f"Optimal Makespan: {m[makespan]}")
    print(f"Task 1: {m[t1]} -> {m.evaluate(t1_end)}")
    print(f"Task 2: {m[t2]} -> {m.evaluate(t2_end)}")
    print(f"Task 3: {m[t3]} -> {m.evaluate(t3_end)}")
else:
    print("Unsatisfiable")
