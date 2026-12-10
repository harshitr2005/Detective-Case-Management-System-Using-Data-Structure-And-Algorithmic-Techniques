def assign_detectives(cases, detectives, capacity):
    # cases must already be sorted, most urgent first
    loads = {}
    assigned = {}
    for d in detectives:
        loads[d["name"]] = d["load"]
        assigned[d["name"]] = []
    unassigned = []

    for case in cases:
        # greedy choice: the detective with the lightest caseload who still has room
        best = None
        for d in detectives:
            name = d["name"]
            if loads[name] < capacity:
                if best is None or loads[name] < loads[best]:
                    best = name
        if best is None:
            unassigned.append(case)
        else:
            assigned[best].append(case)
            loads[best] += 1

    return assigned, unassigned, loads