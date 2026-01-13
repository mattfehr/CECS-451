import sorobn as hh
import pandas as pd
import random 

bn = hh.BayesNet(
    ('C', ['S', 'R']),
    ('S', 'W'),
    ('R', 'W')
)

bn.P['C'] = pd.Series({True: 0.5, False: 0.5})
bn.P['S'] = pd.Series({
    (True, True): 0.1, (True, False): 0.9,
    (False, True): 0.5, (False, False): 0.5
})
bn.P['R'] = pd.Series({
    (True, True): 0.8, (True, False): 0.2,
    (False, True): 0.2, (False, False): 0.8
})
bn.P['W'] = pd.Series({
    (True, True, True): 0.99, (True, True, False): 0.01,
    (True, False, True): 0.9, (True, False, False): 0.1,
    (False, True, True): 0.95, (False, True, False): 0.05,
    (False, False, True): 0.05, (False, False, False): 0.95
})

bn.prepare()

result = bn.query('C', event={'S': False, 'W': True})
resFalse, resTrue = result[False], result[True]
# print(result)
# print(resFalse, resTrue)

#Part A
print(
"""
Part A. The sampling probabilities
P(C|-s,r) = <0.8780, 0.1220>
P(C|-s,-r) = <0.3103, 0.6897>
P(R|c,-s,w) = <0.9863, 0.0137>
P(R|-c,-s,w) = <0.8182, 0.1818>
"""
)

#Part B
transitions =[
    [0.9321, 0.0068, 0.0610, 0.0000],
    [0.4932, 0.1620, 0.0000, 0.3449],
    [0.4390, 0.0000, 0.4701, 0.0909],
    [0.0000, 0.1551, 0.4091, 0.4358]
]
print(
"""
Part B. The transition probability matrix
    S1     S2     S3     S4
S1  0.9321 0.0068 0.0610 0.0000
S2  0.4932 0.1620 0.0000 0.3449
S3  0.4390 0.0000 0.4701 0.0909
S4  0.0000 0.1552 0.4091 0.4358
"""
)

#Part C
nums = [1000, 10000, 100000, 1000000]
states = [0, 1, 2, 3]
expecteds = []
errors = []

for n in nums:
    curr = 0 #start in S1
    visits = [0, 0, 0, 0]

    #sampling
    for i in range(n):
        probs = transitions[curr]
        curr = random.choices(states, weights=probs)[0]
        visits[curr] += 1

    total = sum(visits)
    expected = (visits[0] + visits[1])/total
    expecteds.append(expected)   #solution is sum of state 1 and state 2 probs
    errors.append(abs((resTrue-expected)/resTrue)*100)

print("Part C. The probability for the query P(C|-s,w)")
print(f"Exact probability: <{resTrue:.4f}, {resFalse:.4f}>")
for i, n in enumerate(nums):
    power = len(str(n)) - 1
    p_true = expecteds[i]
    p_false = 1 - p_true
    print(f"n = 10 ^ {power}: <{p_true:.4f}, {p_false:.4f}>, error = {errors[i]:.2f} %")
# print(expecteds)
# print(errors)



