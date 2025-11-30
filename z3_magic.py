from z3 import Solver, Int, sat, Distinct, Sum

s = Solver()
s_size = 3
t_sum = 15

X = []
for i in range(s_size):
    for j in range(s_size):
        X.append(Int(f"x_{i}{j}"))

for x in X:
    s.add(x > 0, x <= 10)
s.add(Distinct(X))

# row sum
for i in range(s_size):
    s.add(Sum(X[i * s_size + j] for j in range(s_size)) == t_sum)

# column sum
for j in range(s_size):
    s.add(Sum(X[i * s_size + j] for i in range(s_size)) == t_sum)

# diagonal sum
dia_1 = []
dia_2 = []
for i in range(s_size):
    dia_1.append(X[i * s_size + i])
    dia_2.append(X[i * s_size + (s_size - i - 1)])

s.add(Sum(dia_1) == t_sum)
s.add(Sum(dia_2) == t_sum)

if s.check() == sat:
    m = s.model()
    print([m.evaluate(x) for x in X])
    for i in range(s_size):
        for j in range(s_size):
            print(f"{m.evaluate(X[i * s_size + j])} ", end="")
        print("\n")
