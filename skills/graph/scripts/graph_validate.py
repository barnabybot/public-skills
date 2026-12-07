"""DAG validation, cycle detection, and conflict-free wave scheduling."""

from collections import deque

VALID_STATUSES = frozenset({"done", "ready", "running", "queue", "block", "gate", "fail", "stale"})


def compute_conflict_free_waves(entries, overlap_fn):
    waves = []
    for item in entries:
        placed = False
        for wave in waves:
            if not any(
                overlap_fn(p1, p2)
                for existing in wave
                for p1 in existing["touches"]
                for p2 in item["touches"]
            ):
                wave.append(item)
                placed = True
                break
        if not placed:
            waves.append([item])
    return [[node["id"] for node in wave] for wave in waves]


def find_cycles(nodes_map):
    state = {}
    stack = []
    cycles = []

    def dfs(u):
        state[u] = 1
        stack.append(u)
        for v in nodes_map[u].get("dependents", []):
            if v not in nodes_map:
                continue
            st = state.get(v, 0)
            if st == 1:
                idx = stack.index(v)
                cycles.append(stack[idx:] + [v])
            elif st == 0:
                dfs(v)
        stack.pop()
        state[u] = 2

    for nid in nodes_map:
        if state.get(nid, 0) == 0:
            dfs(nid)
    return cycles


def validate_graph_structure(st, iter_nodes_fn, build_model_fn, model=None):
    errors = []
    seen = set()
    known = set()
    for nd in iter_nodes_fn(st.get("layout")):
        nid = nd.get("id")
        if nid is not None:
            nid_s = str(nid)
            if nid_s in seen:
                errors.append(f"duplicate node id: {nid_s!r}")
            seen.add(nid_s)
            known.add(nid_s)
        status = str(nd.get("status", "queue"))
        if status not in VALID_STATUSES:
            errors.append(f"node {nid or nd.get('label')!r} has invalid status {status!r}")

    for nd in iter_nodes_fn(st.get("layout")):
        nid = str(nd.get("id") or nd.get("label") or "?")
        for dep in nd.get("dependencies") or []:
            dep_s = str(dep)
            if dep_s == nid:
                errors.append(f"node {nid!r} cannot depend on itself")
            elif dep_s not in known:
                errors.append(f"node {nid!r} references missing dependency {dep_s!r}")

    for idx, edge in enumerate(st.get("edges") or []):
        if not isinstance(edge, dict):
            continue
        src = str(edge.get("from", ""))
        dst = str(edge.get("to", ""))
        if src and src not in known:
            errors.append(f"edges[{idx}] references missing source {src!r}")
        if dst and dst not in known:
            errors.append(f"edges[{idx}] references missing target {dst!r}")

    if model is None:
        model = build_model_fn(st)
    for cyc in find_cycles(model["nodes"]):
        errors.append(f"dependency cycle detected: {' -> '.join(cyc)}")
    return errors


def annotate_topology(nodes_map):
    indeg = {nid: 0 for nid in nodes_map}
    for nid, rec in nodes_map.items():
        for dep in rec["dependencies"]:
            if dep in nodes_map:
                indeg[nid] += 1
    q = deque(nid for nid, deg in indeg.items() if deg == 0)
    order = []
    depth = {nid: 0 for nid in nodes_map}
    while q:
        u = q.popleft()
        order.append(u)
        for v in nodes_map[u]["dependents"]:
            if v not in nodes_map:
                continue
            depth[v] = max(depth[v], depth[u] + 1)
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)

    max_depth = max(depth.values(), default=0)
    crit = set()
    if len(order) == len(nodes_map) and nodes_map:
        stack = [nid for nid, d in depth.items() if d == max_depth]
        while stack:
            cur = stack.pop()
            if cur in crit:
                continue
            crit.add(cur)
            for dep in nodes_map[cur]["dependencies"]:
                if dep in nodes_map and depth[dep] == depth[cur] - 1:
                    stack.append(dep)

    def downstream_closure(start):
        visited = set()
        walk = list(nodes_map[start]["dependents"])
        while walk:
            nxt = walk.pop()
            if nxt in nodes_map and nxt not in visited:
                visited.add(nxt)
                walk.extend(nodes_map[nxt]["dependents"])
        return visited

    for nid, rec in nodes_map.items():
        rec["depth"] = depth[nid]
        rec["is_critical"] = nid in crit
        rec["downstream_count"] = len(downstream_closure(nid))


def propagate_transitive_staleness(nodes_map):
    stale_roots = [nid for nid, rec in nodes_map.items() if rec["effective_status"] == "stale"]
    visited = set(stale_roots)
    q = deque(stale_roots)
    while q:
        u = q.popleft()
        for v in nodes_map[u]["dependents"]:
            if v not in nodes_map or v in visited:
                continue
            visited.add(v)
            if nodes_map[v]["effective_status"] == "done":
                nodes_map[v]["effective_status"] = "stale"
                nodes_map[v]["stale_transitive"] = True
                q.append(v)
            else:
                nodes_map[v]["blocked_by_stale"] = True
