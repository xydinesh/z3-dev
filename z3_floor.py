from z3 import Optimize, Int, Ints, Or, sat

o = Optimize()


x1, y1 = Ints("x1 y1")
x2, y2 = Ints("x2 y2")

w1, h1 = 3, 3
w2, h2 = 4, 2

o.add(x1 >= 0, y1 >= 0)
o.add(x2 >= 0, y2 >= 0)
o.add(Or(x2 >= x1 + w1, x1 >= x2 + w2, y2 >= y1 + h1, y1 >= y2 + h2))
o.add(x2 >= x1)

wtot = Int("wtot")
htot = Int("htot")

o.add(wtot >= x1 + w1, wtot >= x2 + w2)
o.add(htot >= y1 + h1, htot >= y2 + h2)

o.minimize(wtot + htot)

if o.check() == sat:
    m = o.model()
    print("Found Layout:")
    print(f"Machine A: ({m[x1]}, {m[y1]})")
    print(f"Machine B: ({m[x2]}, {m[y2]})")
    print(f"Total Bound: {m[wtot]} x {m[htot]}")
else:
    print("Unsatisfiable")
