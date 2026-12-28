import sys
from assistant import index, answer, PDF

db = index(sys.argv[1] if len(sys.argv)>1 else PDF)
q = "What is a foundation model?"
print(answer(db,q,lambda _:1))
assert answer(db,q,lambda _:0) is None
assert answer(db,q,lambda _:99) is None
assert answer(db,"zzzzzxyz",lambda _:1) is None
