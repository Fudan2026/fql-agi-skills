import random
r=random.Random(7)
print(sum(r.random() for _ in range(100)))
