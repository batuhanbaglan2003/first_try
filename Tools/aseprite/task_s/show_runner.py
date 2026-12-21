import json, sys
out = sys.argv[3]
from runner_a import *
s = lambda fr: [''.join(''.join(r) for r in f) for f in fr]
json.dump([{'t': 'Yandan', 'c': 'a', 'f': s(walk + [a, b])}, {'t': 'Önden', 'c': 'a', 'f': s(walk_d + [c, d])}, {'t': 'Arkadan', 'c': 'a', 'f': s(walk_u + [e, g])}, {'t': 'Ölüm', 'c': 'a', 'f': s(death + [hit, hit_d])}], open(out, 'w', encoding='utf-8'), ensure_ascii=False)
