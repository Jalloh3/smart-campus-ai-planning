"""
Correctness tests for the search, local-search and CSP algorithms.

Each test checks the project's own code against an independent answer:
networkx's Dijkstra for shortest paths, brute force for the tour, and a direct
constraint check for every timetable.

Run:  python -m pytest -q
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import networkx as nx
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import csp  # noqa: E402
from src.campus_graph import EDGES, NODES  # noqa: E402
from src.search import graph_search, h_euclidean, h_manhattan, h_weak, h_zero  # noqa: E402
from src.tour import DIST, STOPS, hill_climbing, random_restart_hc, tour_cost  # noqa: E402

G = nx.Graph()
G.add_weighted_edges_from(EDGES)
PAIRS = list(itertools.combinations(NODES, 2))


# ---------------------------------------------------------------- graph
def test_graph_size_and_connectivity():
    assert len(NODES) == 12 and len(EDGES) == 19
    assert nx.is_connected(G)


# ---------------------------------------------------------------- search
@pytest.mark.parametrize("heuristic", [h_zero, h_euclidean, h_weak])
def test_admissible_searches_are_optimal_for_all_66_pairs(heuristic):
    for s, g in PAIRS:
        assert graph_search(s, g, heuristic)["cost"] == pytest.approx(nx.dijkstra_path_length(G, s, g))


def test_euclidean_heuristic_is_admissible_and_consistent():
    for s, g in PAIRS:
        assert h_euclidean(s, g) <= nx.dijkstra_path_length(G, s, g) + 1e-9      # admissible
    for u, v, w in EDGES:
        for goal in NODES:                                                       # consistent
            assert h_euclidean(u, goal) <= w + h_euclidean(v, goal) + 1e-9
            assert h_euclidean(v, goal) <= w + h_euclidean(u, goal) + 1e-9


def test_astar_never_expands_more_than_ucs():
    for s, g in PAIRS:
        assert graph_search(s, g, h_euclidean)["expanded"] <= graph_search(s, g, h_zero)["expanded"]


def test_manhattan_overestimates_on_some_edges():
    over = [(u, v) for u, v, w in EDGES if h_manhattan(u, v) > w]
    assert len(over) == 13  # inadmissible: documented in the notebook


def test_fewest_hops_is_not_cheapest_for_11_pairs():
    anomalies = 0
    for s, g in PAIRS:
        hop_costs = [nx.path_weight(G, p, "weight") for p in nx.all_shortest_paths(G, s, g)]
        anomalies += min(hop_costs) > nx.dijkstra_path_length(G, s, g)
    assert anomalies == 11


def test_edge_trap_example():
    res = graph_search("ENG", "SC", h_euclidean)
    assert res["path"] == ["ENG", "CAF", "SC"] and res["cost"] == 175


def test_unknown_route_returns_none_when_disconnected():
    from src import search
    saved = {k: list(v) for k, v in search.ADJ.items()}
    try:
        for n in search.ADJ:  # isolate SPT
            search.ADJ[n] = [(m, w) for m, w in search.ADJ[n] if m != "SPT" and n != "SPT"]
        assert graph_search("MG", "SPT", h_euclidean) is None
    finally:
        search.ADJ.clear()
        search.ADJ.update(saved)


# ---------------------------------------------------------------- tour
def _brute_force_best():
    inner = [s for s in STOPS if s != "MG"]
    return min(tour_cost(["MG", *p]) for p in itertools.permutations(inner))


def test_distance_matrix_matches_dijkstra():
    for u, v in itertools.permutations(STOPS, 2):
        assert DIST[(u, v)] == pytest.approx(nx.dijkstra_path_length(G, u, v))


def test_random_restart_finds_global_optimum():
    assert _brute_force_best() == 945
    _, best = random_restart_hc(n_restarts=5, seed=42)
    assert best["final_cost"] == 945


def test_hill_climbing_never_gets_worse():
    tour, cost, _, history = hill_climbing(["MG", "SPT", "LIB", "ENG", "CS"])
    assert all(a > b for a, b in zip(history, history[1:]))
    assert sorted(tour) == sorted(STOPS) and cost >= _brute_force_best()


# ---------------------------------------------------------------- CSP
def _valid(solution):
    assert solution is not None and set(solution) == set(csp.VARIABLES)
    for var, slot in solution.items():
        assert slot in csp.UNARY_CONSTRAINTS.get(var, csp.DOMAIN_VALUES)
    for a, b in csp.BINARY_CONFLICTS:
        assert solution[a] != solution[b]
    return True


@pytest.mark.parametrize("kwargs", [{}, {"use_degree": True, "use_lcv": True},
                                    {"use_degree": True, "use_lcv": True, "forward_check": True}])
def test_smart_backtracking_returns_valid_timetables(kwargs):
    assert _valid(csp.bt_smart({}, csp.Metrics(), **kwargs))


def test_plain_backtracking_valid_but_slower():
    m_plain, m_smart = csp.Metrics(), csp.Metrics()
    assert _valid(csp.bt_plain(csp.WORST_ORDER, {}, m_plain))
    csp.bt_smart({}, m_smart, use_degree=True, use_lcv=True, forward_check=True)
    assert m_plain.assignments_tried > m_smart.assignments_tried
    assert m_smart.backtracks == 0


def test_two_timeslots_are_impossible():
    """AI, Data Structures and Machine Learning all conflict (a triangle), so 3 slots are needed."""
    tri = {("E_AI", "E_DS"), ("E_AI", "E_ML"), ("E_DS", "E_ML")}
    assert tri <= set(csp.BINARY_CONFLICTS)
    found = any(
        all(sol[a] != sol[b] for a, b in csp.BINARY_CONFLICTS)
        for sol in (dict(zip(csp.VARIABLES, slots)) for slots in itertools.product(["T1", "T3"], repeat=7))
    )
    assert not found
