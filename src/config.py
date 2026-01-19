N = 12
AGENTS_CREDENTIALS = [
    ("agent0@localhost", "pass0"),
    ("agent1@localhost", "pass1"),
    ("agent2@localhost", "pass2"),
    ("agent3@localhost", "pass3"),
    ("agent4@localhost", "pass4"),
    ("agent5@localhost", "pass5"),
    ("agent6@localhost", "pass6"),
    ("agent7@localhost", "pass7"),
    ("agent8@localhost", "pass8"),
    ("agent9@localhost", "pass9"),
    ("agent10@localhost", "pass10"),
    ("agent11@localhost", "pass11")
]
CENTER_JID = "center@example.org"
EPS = 0.05
ITERATIONS = 75
PERIOD = 0.5
PER_ITER_TIMEOUT = 1.0
ALPHA = 0.1

NOISE_LEVEL = 0.1
LINK_PROBABILITY = 0.8
AGENT_UP_PROBABILITY = 0.9

INITIAL_VALUES = [5, 12, 7, 9, 3, 15, 0, 10, 8, 22, 14, 6]
TRUE_AVG = sum(INITIAL_VALUES) / len(INITIAL_VALUES)

NEIGHBORS = [
    [1, 5, 6],
    [0, 2],
    [1, 3, 8],
    [2, 4],
    [3, 5, 10],
    [0, 4],
    [0, 7, 11],
    [6, 8],
    [2, 7, 9],
    [8, 10],
    [4, 9, 11],
    [6, 10]
]
