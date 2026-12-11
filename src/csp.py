"""Exam timetabling as a constraint satisfaction problem: 7 exams, 3 timeslots,
plain backtracking and backtracking with MRV, Degree, LCV and Forward Checking.

Extracted unchanged from notebooks/smart_campus_ai_planning.ipynb so the
algorithms can be imported and tested. The notebook is the primary write-up.
"""

VARIABLES = ['E_AI', 'E_DS', 'E_DB', 'E_OS', 'E_NET', 'E_SE', 'E_ML']


DOMAIN_VALUES = ['T1', 'T2', 'T3']


UNARY_CONSTRAINTS = {
    'E_ML':  ['T2', 'T3'],   # GPU lab not available T1
    'E_OS':  ['T2', 'T3'],   # Professor unavailable T1
    'E_SE':  ['T1', 'T2'],   # Hall unavailable T3
}


BINARY_CONFLICTS = [
    ('E_AI', 'E_DS'),
    ('E_AI', 'E_ML'),
    ('E_AI', 'E_OS'),
    ('E_DS', 'E_DB'),
    ('E_DS', 'E_OS'),
    ('E_DS', 'E_ML'),
    ('E_DB', 'E_SE'),
    ('E_OS', 'E_NET'),
    ('E_NET', 'E_SE'),
]

NEIGHBORS = {v: set() for v in VARIABLES}
for u, v in BINARY_CONFLICTS:
    NEIGHBORS[u].add(v)
    NEIGHBORS[v].add(u)


def is_consistent(var, val, assignment):
    """Check val for var against unary constraints and already-assigned neighbours."""
    if var in UNARY_CONSTRAINTS and val not in UNARY_CONSTRAINTS[var]:
        return False
    for nbr in NEIGHBORS[var]:
        if nbr in assignment and assignment[nbr] == val:
            return False
    return True


def get_legal_values(var, assignment, domains):
    """Return values in domains[var] that are consistent with current assignment."""
    return [v for v in domains[var] if is_consistent(var, v, assignment)]


class Metrics:
    def __init__(self):
        self.assignments_tried   = 0
        self.consistency_failures = 0
        self.backtracks          = 0
        self.domain_wipeouts     = 0
        self.max_depth           = 0


WORST_ORDER = ['E_DS', 'E_DB', 'E_NET', 'E_ML', 'E_OS', 'E_AI', 'E_SE']


def bt_plain(var_order, assignment, metrics):
    """Plain chronological backtracking — no heuristics, no inference."""
    metrics.max_depth = max(metrics.max_depth, len(assignment))
    if len(assignment) == len(var_order):
        return dict(assignment)   # solution found

    # pick next unassigned variable (static order)
    var = next(v for v in var_order if v not in assignment)

    for val in DOMAIN_VALUES:
        metrics.assignments_tried += 1
        if is_consistent(var, val, assignment):
            assignment[var] = val
            result = bt_plain(var_order, assignment, metrics)
            if result is not None:
                return result
            del assignment[var]
            metrics.backtracks += 1
        else:
            metrics.consistency_failures += 1

    return None


def bt_smart(assignment, metrics,
             use_degree=False, use_lcv=False, forward_check=False,
             cur_domains=None):
    """
    Backtracking with optional MRV, Degree tie-breaking, LCV, and Forward Checking.
    cur_domains: live domain dict (modified by FC); initialised from UNARY_CONSTRAINTS.
    """
    metrics.max_depth = max(metrics.max_depth, len(assignment))
    if len(assignment) == len(VARIABLES):
        return dict(assignment)

    # Initialise domains on first call
    if cur_domains is None:
        cur_domains = {v: list(UNARY_CONSTRAINTS.get(v, DOMAIN_VALUES)) for v in VARIABLES}

    unassigned = [v for v in VARIABLES if v not in assignment]

    # ── Variable Selection: MRV ± Degree ─────────────────────────────────────
    def var_key(v):
        remaining = len(get_legal_values(v, assignment, cur_domains))
        if use_degree:
            # degree = number of UNASSIGNED neighbours (tie-break: prefer higher)
            deg = len([nbr for nbr in NEIGHBORS[v] if nbr not in assignment])
            return (remaining, -deg)
        return remaining

    var = min(unassigned, key=var_key)

    # ── Value Ordering: LCV ───────────────────────────────────────────────────
    vals = get_legal_values(var, assignment, cur_domains)

    if use_lcv:
        def lcv_key(val):
            # count how many options this value rules out for unassigned neighbours
            ruled_out = 0
            for nbr in NEIGHBORS[var]:
                if nbr not in assignment:
                    if val in cur_domains[nbr]:
                        ruled_out += 1
            return ruled_out          # prefer value that rules out least
        vals = sorted(vals, key=lcv_key)

    # ── Try each value ────────────────────────────────────────────────────────
    for val in vals:
        metrics.assignments_tried += 1
        if is_consistent(var, val, assignment):
            assignment[var] = val

            if forward_check:
                # Save current domains for restoration on backtrack
                saved = {v: list(cur_domains[v]) for v in unassigned if v != var}
                wipeout = False

                # Remove val from domains of unassigned neighbours
                for nbr in NEIGHBORS[var]:
                    if nbr not in assignment and val in cur_domains[nbr]:
                        cur_domains[nbr].remove(val)
                        if not cur_domains[nbr]:
                            wipeout = True
                            metrics.domain_wipeouts += 1
                            break

                if not wipeout:
                    result = bt_smart(assignment, metrics,
                                      use_degree, use_lcv, forward_check, cur_domains)
                    if result is not None:
                        return result

                # Restore domains on backtrack
                for v, d in saved.items():
                    cur_domains[v] = d
            else:
                result = bt_smart(assignment, metrics,
                                  use_degree, use_lcv, forward_check, cur_domains)
                if result is not None:
                    return result

            del assignment[var]
            metrics.backtracks += 1
        else:
            metrics.consistency_failures += 1

    return None
