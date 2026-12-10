def solve_alibis(statements, return_trace=False):
    # statements: list of {"name", "location", "with"}
    # Rule: exactly one suspect is the culprit, and only the culprit may lie.
    names = []
    by_name = {}
    for s in statements:
        names.append(s["name"])
        by_name[s["name"]] = s

    roles = {}
    solutions = []
    stats = {"visited": 0, "backtracks": 0, "trace": []}

    def check_consistency():
        for name in roles:
            if roles[name] != "truthful":
                continue
            partner = by_name[name]["with"]
            if partner == "" or partner not in roles:
                continue  # no partner named, or partner not decided yet
            if roles[partner] == "culprit":
                return False, f"{name} is truthful and claims to be with {partner}, but {partner} is the culprit."
            if by_name[partner]["location"] != by_name[name]["location"]:
                return False, f"{name} and {partner} claim to be together but give conflicting locations ({by_name[name]['location']} vs {by_name[partner]['location']})."
        return True, "Consistent so far"

    def search(i, culprit_count):
        if i == len(names):
            if culprit_count == 1:
                for n in names:
                    if roles[n] == "culprit":
                        solutions.append(n)
                        stats["trace"].append({
                            "type": "solution",
                            "culprit": n,
                            "snapshot": dict(roles)
                        })
            return

        current_name = names[i]
        for role in ("truthful", "culprit"):
            if role == "culprit" and culprit_count == 1:
                continue

            roles[current_name] = role
            stats["visited"] += 1
            is_valid, reason = check_consistency()

            stats["trace"].append({
                "type": "explore",
                "suspect": current_name,
                "role": role,
                "valid": is_valid,
                "reason": reason,
                "depth": i + 1
            })

            if is_valid:
                search(i + 1, culprit_count + (1 if role == "culprit" else 0))
            else:
                stats["backtracks"] += 1  # dead end, prune and backtrack
                stats["trace"].append({
                    "type": "prune",
                    "suspect": current_name,
                    "role": role,
                    "reason": reason
                })

            del roles[current_name]

    search(0, 0)
    return solutions, stats
