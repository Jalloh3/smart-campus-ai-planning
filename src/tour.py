"""Multi-stop inspection tour (a small travelling-salesman problem) solved with
2-opt hill climbing and random-restart hill climbing.

Extracted unchanged from notebooks/smart_campus_ai_planning.ipynb so the
algorithms can be imported and tested. The notebook is the primary write-up.
"""
import random

from .search import graph_search, h_zero

STOPS = ['MG', 'LIB', 'CS', 'ENG', 'SPT']


def dijkstra_cost(start, goal):
    res = graph_search(start, goal, h_zero)
    return res['cost'] if res else float('inf')


# All-pairs shortest walking distances between the stops
DIST = {(u, v): (0 if u == v else dijkstra_cost(u, v)) for u in STOPS for v in STOPS}


def tour_cost(tour):
    cost = 0
    n = len(tour)
    for i in range(n):
        cost += DIST[(tour[i], tour[(i + 1) % n])]
    return cost


def two_opt_neighbours(tour):
    """Generate all 2-opt swap neighbours."""
    best = list(tour)
    best_cost = tour_cost(best)
    improved = False
    for i in range(1, len(tour) - 1):
        for j in range(i + 1, len(tour)):
            neighbour = tour[:i] + tour[i:j+1][::-1] + tour[j+1:]
            nc = tour_cost(neighbour)
            if nc < best_cost:
                best = neighbour
                best_cost = nc
                improved = True
    return best, best_cost, improved


def hill_climbing(initial_tour, label="HC"):
    current = list(initial_tour)
    current_cost = tour_cost(current)
    history = [current_cost]
    iterations = 0
    while True:
        best_neighbour, best_cost, improved = two_opt_neighbours(current)
        iterations += 1
        if improved:
            current = best_neighbour
            current_cost = best_cost
            history.append(current_cost)
        else:
            break
    return current, current_cost, iterations, history


def random_restart_hc(n_restarts=5, seed=42):
    rng = random.Random(seed)
    all_results = []
    for r in range(n_restarts):
        inner = [s for s in STOPS if s != 'MG']
        rng.shuffle(inner)
        init_tour = ['MG'] + inner
        tour, cost, iters, hist = hill_climbing(init_tour, label=f"Restart {r+1}")
        all_results.append({
            'restart': r + 1,
            'initial_tour': ['MG'] + inner,
            'initial_cost': tour_cost(['MG'] + inner),
            'final_tour': tour,
            'final_cost': cost,
            'iterations': iters,
            'history': hist,
        })
    best = min(all_results, key=lambda x: x['final_cost'])
    return all_results, best
