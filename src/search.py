"""Uniform-Cost Search and A* on the campus graph, with four heuristics.

Extracted unchanged from notebooks/smart_campus_ai_planning.ipynb so the
algorithms can be imported and tested. The notebook is the primary write-up.
"""
import heapq
import math

from .campus_graph import ADJ, NODES


def h_euclidean(node, goal):
    """Admissible and consistent straight-line Euclidean distance heuristic."""
    x1, y1 = NODES[node]
    x2, y2 = NODES[goal]
    return math.hypot(x1 - x2, y1 - y2)


def h_zero(node, goal):
    """Null heuristic — reduces A* to UCS."""
    return 0.0


def h_weak(node, goal):
    """Weakened heuristic (50% of Euclidean) — still admissible but less informed."""
    return 0.5 * h_euclidean(node, goal)


def h_manhattan(node, goal):
    """Manhattan distance — may OVERESTIMATE (inadmissible) on our graph."""
    x1, y1 = NODES[node]
    x2, y2 = NODES[goal]
    return abs(x1 - x2) + abs(y1 - y2)


def graph_search(start, goal, heuristic=h_zero):
    """
    General graph search using a priority queue.
    When heuristic=h_zero  → Uniform-Cost Search (UCS).
    When heuristic=h_euclidean → A* Search.

    Returns a dict with:
        path          – list of node names from start to goal
        cost          – total path cost
        expanded      – number of nodes popped from the frontier
        max_frontier  – peak frontier size
        trace         – step-by-step log for manual inspection
    """
    # Priority queue entries: (f_cost, g_cost, tie_breaker, node, path)
    counter = 0
    start_h = heuristic(start, goal)
    frontier = [(start_h, 0.0, counter, start, [start])]
    explored = set()
    best_g = {start: 0.0}
    max_frontier = 1
    states_expanded = 0
    trace = []

    while frontier:
        max_frontier = max(max_frontier, len(frontier))
        f_val, g_val, _, current, path = heapq.heappop(frontier)

        if current in explored:
            continue

        explored.add(current)
        states_expanded += 1
        h_val = heuristic(current, goal)

        trace.append({
            'step':     states_expanded,
            'node':     current,
            'g':        round(g_val, 2),
            'h':        round(h_val, 2),
            'f':        round(f_val, 2),
            'explored': list(explored),
            'path':     list(path),
            'frontier_size': len(frontier),
        })

        if current == goal:
            return {
                'path':         path,
                'cost':         round(g_val, 2),
                'expanded':     states_expanded,
                'max_frontier': max_frontier,
                'trace':        trace,
            }

        for neighbour, weight in ADJ[current]:
            new_g = g_val + weight
            if neighbour not in explored and new_g < best_g.get(neighbour, float('inf')):
                best_g[neighbour] = new_g
                new_h = heuristic(neighbour, goal)
                new_f = new_g + new_h
                counter += 1
                heapq.heappush(frontier, (new_f, new_g, counter, neighbour, path + [neighbour]))

    return None
