from z3 import *

"""
Find 5 distinct numbers between 1 and 10 that sums to 20
"""

s = Solver()
X = [Int(f"x_{i}") for i in range(5)]

for x in X:
    s.add(x > 0, x <= 10)

s.add(Distinct(X))
s.add(Sum(X) == 20)

if s.check() == sat:
    m = s.model()
    print([m.evaluate(x) for x in X])
