"""Campus graph: 12 buildings (nodes with x/y coordinates in metres) and 19 walking paths.

Extracted unchanged from notebooks/smart_campus_ai_planning.ipynb so the
algorithms can be imported and tested. The notebook is the primary write-up.
"""

# ── Node Definitions ──────────────────────────────────────────────────────────
#   key : (x, y)   coordinates in metres
NODES = {
    'MG':  (0,   100),   # Main Gate
    'ADM': (80,  140),   # Administration Building
    'LIB': (180, 150),   # Central Library
    'SC':  (120,  80),   # Student Centre
    'CAF': (200,  90),   # Campus Cafeteria
    'CS':  (280, 160),   # Computer Science Building
    'ENG': (270,  70),   # Engineering Hall
    'LAB': (360, 140),   # Advanced Research Lab
    'SPT': (350,  40),   # Sports Complex
    'MED': (160,  20),   # Medical & Health Centre
    'PKN': (60,  220),   # North Parking
    'PKS': (240,  10),   # South Parking
}

NODE_LABELS = {
    'MG': 'Main Gate', 'ADM': 'Admin', 'LIB': 'Library',
    'SC': 'Student\nCentre', 'CAF': 'Cafeteria', 'CS': 'CS Building',
    'ENG': 'Engineering', 'LAB': 'Research Lab', 'SPT': 'Sports',
    'MED': 'Medical', 'PKN': 'Parking N', 'PKS': 'Parking S',
}

# ── Edge Definitions ──────────────────────────────────────────────────────────
#   (node_A, node_B, walking_distance_metres)
#   Every weight ≥ Euclidean distance → heuristic is admissible and consistent
EDGES = [
    ('MG',  'ADM', 100),
    ('MG',  'SC',  135),
    ('MG',  'PKN', 150),
    ('ADM', 'PKN',  95),
    ('ADM', 'LIB', 115),
    ('SC',  'ADM',  80),
    ('SC',  'CAF',  90),
    ('SC',  'MED',  80),
    ('SC',  'ENG', 190),   # direct cross-campus path (the 'edge-count trap' edge)
    ('LIB', 'CS',  115),
    ('LIB', 'CAF',  70),
    ('CAF', 'ENG',  85),
    ('CAF', 'CS',  120),
    ('CS',  'LAB',  95),
    ('ENG', 'LAB', 130),
    ('ENG', 'SPT',  95),
    ('MED', 'PKS',  90),
    ('PKS', 'SPT', 130),
    ('LAB', 'SPT', 115),
]

# Adjacency list: node -> [(neighbour, distance), ...]
ADJ = {u: [] for u in NODES}
for u, v, w in EDGES:
    ADJ[u].append((v, w))
    ADJ[v].append((u, w))
