from app import app

client = app.test_client()
passed = 0
failed = 0


def check(name, got, expected):
    global passed, failed
    if got == expected:
        passed += 1
        print("PASS  " + name)
    else:
        failed += 1
        print("FAIL  " + name)
        print("      expected:", expected)
        print("      got:     ", got)


def post(url, body=None):
    return client.post(url, json=body or {}).get_json()


def get(url):
    return client.get(url).get_json()


def names(cases):
    return [c["suspect_name"] for c in cases]


# ---------- add the 7 sample cases ----------
sample = [(1, "Ravi", "High"), (2, "Rina", "Low"), (3, "Zoya", "Medium"),
          (4, "Aman", "High"), (5, "Rana", "Low"), (6, "Meera", "Medium"), (7, "Sam", "High")]
for cid, name, pri in sample:
    post("/add_case", {"case_id": cid, "suspect_name": name, "priority": pri})
check("7 cases added", len(get("/get_cases")), 7)

# ---------- Phase 3: sorting ----------
r = get("/sort_cases?by=priority&order=desc&algo=merge")
check("merge sort by priority: order", names(r["cases"]), ["Sam", "Aman", "Ravi", "Meera", "Zoya", "Rana", "Rina"])
check("merge sort by priority: 13 comparisons", "using 13 comparisons" in r["note"], True)

r = get("/sort_cases?by=priority&order=desc&algo=insertion")
check("insertion sort by priority: order", names(r["cases"]), ["Sam", "Aman", "Ravi", "Meera", "Zoya", "Rana", "Rina"])
check("insertion sort by priority: 12 comparisons", "using 12 comparisons" in r["note"], True)

r = get("/sort_cases?by=name&order=asc&algo=merge")
check("sort by name ascending", names(r["cases"]), ["Aman", "Meera", "Rana", "Ravi", "Rina", "Sam", "Zoya"])

# ---------- Phase 3: searching ----------
r = get("/search_cases?q=ra&method=linear")
check("linear search 'ra': matches", sorted(names(r["cases"])), ["Rana", "Ravi"])
check("linear search 'ra': 7 comparisons", "7 comparisons" in r["note"], True)

r = get("/search_cases?q=ra&method=binary")
check("binary search 'ra': matches", sorted(names(r["cases"])), ["Rana", "Ravi"])
check("binary search 'ra': sort 13 and search 3", "(13 comparisons)" in r["note"] and "in 3 comparisons" in r["note"], True)

r = get("/search_cases?q=zzz&method=linear")
check("search 'zzz': no matches", r["cases"], [])

# ---------- Phase 4: greedy detective assignment ----------
r = get("/assign_detectives")
d = {x["name"]: x for x in r["detectives"]}
check("greedy: Rao", names(d["Rao"]["cases"]), ["Sam", "Rina"])
check("greedy: Mehta", names(d["Mehta"]["cases"]), ["Ravi", "Zoya", "Rana"])
check("greedy: D'Souza", names(d["D'Souza"]["cases"]), [])
check("greedy: Khan", names(d["Khan"]["cases"]), ["Aman", "Meera"])
check("greedy: final caseloads", [d[n]["end_load"] for n in ("Rao", "Mehta", "D'Souza", "Khan")], [3, 3, 2, 2])
check("greedy: nobody left unassigned", r["unassigned"], [])

# ---------- Phase 4: dynamic programming ----------
clues = [("Footprint", 4, 3), ("Fingerprint", 8, 4), ("CCTV", 7, 3), ("Receipt", 3, 2)]
for text, strength, hours in clues:
    post("/add_clue", {"case_id": 1, "clue_text": text, "strength": strength, "hours": hours})

c = get("/get_case?case_id=1")
check("evidence score expression", c["score"]["expression"], "4 + 8 + 7 + 3")
check("evidence score value", c["score"]["value"], 22)
check("evidence score rating", c["score"]["rating"], "Strong")

r = post("/optimize_evidence", {"case_id": 1, "budget": 6})
check("optimizer budget 6: clues", [x["text"] for x in r["chosen"]], ["Footprint", "CCTV"])
check("optimizer budget 6: strength, hours, cells", (r["total_strength"], r["hours_used"], r["table_cells"]), (11, 6, 28))

r = post("/optimize_evidence", {"case_id": 1, "budget": 5})
check("optimizer budget 5: clues", [x["text"] for x in r["chosen"]], ["CCTV", "Receipt"])
check("optimizer budget 5: strength, hours, cells", (r["total_strength"], r["hours_used"], r["table_cells"]), (10, 5, 24))

r = post("/optimize_evidence", {"case_id": 1, "budget": 1})
check("optimizer budget 1: no clue fits", (r["chosen"], r["total_strength"], r["table_cells"]), ([], 0, 8))

# ---------- Phase 4: backtracking alibi checker ----------
def alibi(name, location, partner):
    post("/add_alibi", {"name": name, "location": location, "with": partner})

post("/clear_alibis")
alibi("Ravi", "Bar", "Rina")
alibi("Rina", "Bar", "Ravi")
alibi("Zoya", "Home", "")
alibi("Aman", "Gym", "Zoya")
r = get("/solve_alibis")
check("alibis 1: possible culprit", r["possible"], ["Aman"])
check("alibis 1: cleared", sorted(r["cleared"]), ["Ravi", "Rina", "Zoya"])
check("alibis 1: 10 choices, 4 dead ends", (r["visited"], r["backtracks"]), (10, 4))

post("/clear_alibis")
alibi("Zoya", "Home", "")
alibi("Sam", "Park", "")
r = get("/solve_alibis")
check("alibis 2: both possible", sorted(r["possible"]), ["Sam", "Zoya"])
check("alibis 2: nobody cleared", r["cleared"], [])

post("/clear_alibis")
alibi("Ravi", "Bar", "Rina")
alibi("Rina", "Home", "Ravi")
r = get("/solve_alibis")
check("alibis 3: no consistent story", r["possible"], [])

print()
print(str(passed) + " passed, " + str(failed) + " failed")