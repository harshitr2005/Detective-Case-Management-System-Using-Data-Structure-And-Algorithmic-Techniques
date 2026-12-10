from flask import Flask, render_template, request, jsonify
from logic.case_list import CaseList
from logic.queue import Queue
from logic.stack import Stack
from logic.expr_eval import evaluate_expression
from logic.bst import BST
from logic.case_tree import CaseTree
from logic.graph import Graph
from logic.sorting import merge_sort, insertion_sort
from logic.searching import linear_search, binary_search
from logic.greedy import assign_detectives
from logic.dp import best_evidence
from logic.backtracking import solve_alibis
from logic.demo_scenario import (
    DEMO_CASES, DEMO_CLUES, DEMO_CONNECTIONS, DEMO_HIERARCHY, DEMO_ALIBIS
)

app = Flask(__name__)

case_list = CaseList()
pending_queue = Queue()
clue_stacks = {}  # case_id -> Stack of clues: {"text", "strength", "hours"}
case_bst = BST()  # case_id -> Case object
case_tree = CaseTree()
suspect_graph = Graph()
alibis = []  # each: {"name", "location", "with"}

PRIORITIES = ["Low", "Medium", "High"]
STATUSES = ["Open", "Under Investigation", "Closed"]
PRIORITY_RANK = {"Low": 1, "Medium": 2, "High": 3}
LOCATIONS = ["Home", "Bar", "Office", "Gym", "Park"]

DETECTIVES = [
    {"name": "Rao", "load": 1},
    {"name": "Mehta", "load": 0},
    {"name": "D'Souza", "load": 2},
    {"name": "Khan", "load": 0}
]
DETECTIVE_CAPACITY = 4


def case_to_dict(c):
    return {
        "case_id": c.case_id,
        "suspect_name": c.suspect_name,
        "status": c.status,
        "priority": c.priority,
        "date_opened": c.date_opened
    }


def rebuild_bst():
    global case_bst
    case_bst = BST()
    for c in case_list.traverse():
        case_bst.insert(c.case_id, c)


def rate_evidence(total):
    if total == 0:
        return "No evidence yet"
    if total < 10:
        return "Weak"
    if total < 20:
        return "Moderate"
    return "Strong"


@app.route("/")
def home():
    return render_template("index.html")


# ---------- Cases (linked list + BST) ----------

@app.route("/add_case", methods=["POST"])
def add_case():
    data = request.get_json()
    try:
        case_id = int(data["case_id"])
    except (KeyError, ValueError, TypeError):
        return jsonify({"ok": False, "error": "Case ID must be a number."})
    suspect_name = str(data.get("suspect_name", "")).strip()
    if suspect_name == "":
        return jsonify({"ok": False, "error": "Enter the suspect's name."})
    priority = data.get("priority", "Medium")
    if priority not in PRIORITIES:
        priority = "Medium"
    if case_bst.search(case_id) is not None:
        return jsonify({"ok": False, "error": "A case with that ID already exists."})

    new_case = case_list.insert(case_id, suspect_name, priority=priority)
    pending_queue.enqueue(case_id)
    clue_stacks[case_id] = Stack()
    case_bst.insert(case_id, new_case)
    return jsonify({"ok": True})


@app.route("/get_cases", methods=["GET"])
def get_cases():
    return jsonify([case_to_dict(c) for c in case_list.traverse()])


@app.route("/get_case", methods=["GET"])
def get_case():
    case_id = request.args.get("case_id", type=int)
    case = case_bst.search(case_id)
    if case is None:
        return jsonify({"found": False})

    stack_items = clue_stacks[case_id].items if case_id in clue_stacks else []
    clues = list(reversed(stack_items))  # newest first

    # Build an expression like "7 + 4 + 9" and evaluate it with the stack evaluator
    expression = " + ".join(str(c["strength"]) for c in stack_items)
    total = evaluate_expression(expression) if expression != "" else 0

    return jsonify({
        "found": True,
        "case": case_to_dict(case),
        "clues": clues,
        "score": {
            "expression": expression,
            "value": total,
            "rating": rate_evidence(total)
        }
    })


@app.route("/update_case", methods=["POST"])
def update_case():
    data = request.get_json()
    case = case_bst.search(int(data["case_id"]))
    if case is None:
        return jsonify({"ok": False, "error": "Case not found."})
    if "priority" in data:
        if data["priority"] not in PRIORITIES:
            return jsonify({"ok": False, "error": "Invalid priority."})
        case.priority = data["priority"]
    if "status" in data:
        if data["status"] not in STATUSES:
            return jsonify({"ok": False, "error": "Invalid status."})
        case.status = data["status"]
    return jsonify({"ok": True})


@app.route("/delete_case", methods=["POST"])
def delete_case():
    data = request.get_json()
    case_id = int(data["case_id"])
    deleted = case_list.delete(case_id)
    if deleted:
        clue_stacks.pop(case_id, None)
        rebuild_bst()
    return jsonify({"deleted": deleted})


@app.route("/search_case_by_id", methods=["GET"])
def search_case_by_id():
    case_id = request.args.get("case_id", type=int)
    case = case_bst.search(case_id)
    if case is None:
        return jsonify({"found": False})
    return jsonify({
        "found": True,
        "data": {"suspect_name": case.suspect_name, "priority": case.priority, "status": case.status}
    })


# ---------- Queue ----------

@app.route("/get_queue", methods=["GET"])
def get_queue():
    waiting = []
    for case_id in pending_queue.items:
        case = case_bst.search(case_id)
        if case is not None:  # skip cases deleted while waiting
            waiting.append(case_to_dict(case))
    return jsonify(waiting)


@app.route("/next_case", methods=["GET"])
def next_case():
    while True:
        case_id = pending_queue.dequeue()
        if case_id is None:
            return jsonify({"message": "The queue is empty."})
        case = case_bst.search(case_id)
        if case is not None:
            case.status = "Under Investigation"
            return jsonify({"case_id": case_id, "suspect_name": case.suspect_name})


# ---------- Clues (stack) ----------

@app.route("/add_clue", methods=["POST"])
def add_clue():
    data = request.get_json()
    try:
        case_id = int(data["case_id"])
        strength = int(data["strength"])
        hours = int(data["hours"])
    except (KeyError, ValueError, TypeError):
        return jsonify({"ok": False, "error": "Strength and lab hours must be whole numbers."})
    if case_id not in clue_stacks:
        return jsonify({"ok": False, "error": "Case not found."})
    clue_text = str(data.get("clue_text", "")).strip()
    if clue_text == "":
        return jsonify({"ok": False, "error": "Describe the clue first."})
    if strength < 1 or strength > 10:
        return jsonify({"ok": False, "error": "Strength must be from 1 to 10."})
    if hours < 1 or hours > 8:
        return jsonify({"ok": False, "error": "Lab hours must be from 1 to 8."})
    clue_stacks[case_id].push({"text": clue_text, "strength": strength, "hours": hours})
    return jsonify({"ok": True})


@app.route("/undo_clue", methods=["POST"])
def undo_clue():
    data = request.get_json()
    case_id = int(data["case_id"])
    if case_id not in clue_stacks:
        return jsonify({"removed": None})
    return jsonify({"removed": clue_stacks[case_id].pop()})


# ---------- Hierarchy (binary tree) ----------

@app.route("/set_root_case", methods=["POST"])
def set_root_case():
    data = request.get_json()
    case_tree.insert_root(int(data["case_id"]), data["suspect_name"])
    return jsonify({"message": "Root case set"})


@app.route("/add_sub_case", methods=["POST"])
def add_sub_case():
    data = request.get_json()
    success = case_tree.add_child(
        int(data["parent_id"]), int(data["case_id"]), data["suspect_name"], data["side"]
    )
    return jsonify({"added": success})


@app.route("/view_hierarchy", methods=["GET"])
def view_hierarchy():
    order = request.args.get("order", default="inorder")
    if order == "preorder":
        result = case_tree.preorder()
    elif order == "postorder":
        result = case_tree.postorder()
    else:
        result = case_tree.inorder()
    return jsonify(result)


@app.route("/get_tree_structure", methods=["GET"])
def get_tree_structure():
    return jsonify(case_tree.to_graph())


# ---------- Suspect network (graph) ----------

@app.route("/add_connection", methods=["POST"])
def add_connection():
    data = request.get_json()
    suspect_graph.add_connection(data["person1"], data["person2"])
    return jsonify({"message": "Connection added"})


@app.route("/check_connection", methods=["GET"])
def check_connection():
    p1 = request.args.get("person1")
    p2 = request.args.get("person2")
    res = suspect_graph.bfs(p1, p2, return_trace=True)
    if res is None or res[0] is None:
        trace = res[1] if res else []
        return jsonify({"connected": False, "trace": trace})
    path, trace = res
    return jsonify({"connected": True, "path": path, "trace": trace})


@app.route("/get_graph", methods=["GET"])
def get_graph():
    return jsonify(suspect_graph.get_network())


# ---------- Sorting and searching ----------

def sort_key_for(field):
    if field == "priority":
        return lambda c: PRIORITY_RANK[c["priority"]]
    if field == "date":
        return lambda c: c["date_opened"]
    if field == "name":
        return lambda c: c["suspect_name"].lower()
    return lambda c: c["case_id"]


@app.route("/sort_cases", methods=["GET"])
def sort_cases():
    field = request.args.get("by", "priority")
    order = request.args.get("order", "desc")
    algo = request.args.get("algo", "merge")

    cases = [case_to_dict(c) for c in case_list.traverse()]
    key = sort_key_for(field)

    if algo == "insertion":
        result, comparisons = insertion_sort(cases, key)
        algo_name = "Insertion sort"
    else:
        result, comparisons = merge_sort(cases, key)
        algo_name = "Merge sort"

    if order == "desc":
        result.reverse()

    note = algo_name + " sorted " + str(len(cases)) + " cases by " + field + " using " + str(comparisons) + " comparisons."
    return jsonify({"cases": result, "note": note, "comparisons": comparisons, "algo": algo_name})


@app.route("/search_cases", methods=["GET"])
def search_cases():
    query = request.args.get("q", "").strip()
    method = request.args.get("method", "linear")
    cases = [case_to_dict(c) for c in case_list.traverse()]

    if query == "":
        return jsonify({"cases": cases, "note": "Showing all cases.", "comparisons": 0})

    if method == "binary":
        by_name, sort_comparisons = merge_sort(cases, lambda c: c["suspect_name"].lower())
        matches, comparisons = binary_search(by_name, query)
        note = ("Binary search: sorted by name first (" + str(sort_comparisons) +
                " comparisons), then searched in " + str(comparisons) + " comparisons.")
    else:
        matches, comparisons = linear_search(cases, query)
        note = "Linear search: checked cases one by one, " + str(comparisons) + " comparisons."

    return jsonify({"cases": matches, "note": note, "comparisons": comparisons, "method": method})


# ---------- Greedy, dynamic programming, backtracking ----------

@app.route("/assign_detectives", methods=["GET"])
def run_assignment():
    open_cases = [case_to_dict(c) for c in case_list.traverse() if c.status != "Closed"]
    # most urgent first: sort by negative priority rank (merge sort keeps ties in order)
    ordered, _ = merge_sort(open_cases, lambda c: -PRIORITY_RANK[c["priority"]])
    assigned, unassigned, loads = assign_detectives(ordered, DETECTIVES, DETECTIVE_CAPACITY)

    detectives = []
    for d in DETECTIVES:
        detectives.append({
            "name": d["name"],
            "start_load": d["load"],
            "end_load": loads[d["name"]],
            "cases": assigned[d["name"]]
        })
    return jsonify({
        "detectives": detectives,
        "unassigned": unassigned,
        "capacity": DETECTIVE_CAPACITY,
        "total": len(open_cases)
    })


@app.route("/optimize_evidence", methods=["POST"])
def optimize_evidence():
    data = request.get_json()
    try:
        case_id = int(data["case_id"])
        budget = int(data["budget"])
    except (KeyError, ValueError, TypeError):
        return jsonify({"ok": False, "error": "Enter the lab hours budget as a whole number."})
    if budget < 1 or budget > 100:
        return jsonify({"ok": False, "error": "The budget must be from 1 to 100 hours."})
    if case_id not in clue_stacks:
        return jsonify({"ok": False, "error": "Case not found."})

    clues = clue_stacks[case_id].items
    if len(clues) == 0:
        return jsonify({"ok": False, "error": "This case has no clues yet."})

    chosen, total, table = best_evidence(clues, budget, return_table=True)
    used = sum(c["hours"] for c in chosen)
    return jsonify({
        "ok": True,
        "chosen": chosen,
        "total_strength": total,
        "hours_used": used,
        "budget": budget,
        "table_cells": len(clues) * (budget + 1),
        "dp_table": table,
        "clues": clues
    })


@app.route("/get_alibis", methods=["GET"])
def get_alibis():
    return jsonify(alibis)


@app.route("/add_alibi", methods=["POST"])
def add_alibi():
    data = request.get_json()
    name = str(data.get("name", "")).strip()
    location = data.get("location", "")
    partner = str(data.get("with", "")).strip()
    if name == "":
        return jsonify({"ok": False, "error": "Enter the suspect's name."})
    if location not in LOCATIONS:
        return jsonify({"ok": False, "error": "Choose a location."})
    if partner.lower() == name.lower():
        return jsonify({"ok": False, "error": "A suspect cannot be with themselves."})

    for a in alibis:  # a new alibi from the same suspect replaces the old one
        if a["name"].lower() == name.lower():
            a["location"] = location
            a["with"] = partner
            return jsonify({"ok": True})
    alibis.append({"name": name, "location": location, "with": partner})
    return jsonify({"ok": True})


@app.route("/clear_alibis", methods=["POST"])
def clear_alibis():
    alibis.clear()
    return jsonify({"ok": True})


@app.route("/solve_alibis", methods=["GET"])
def run_alibi_solver():
    if len(alibis) < 2:
        return jsonify({"ok": False, "error": "Add at least two alibis first."})

    canonical = {}
    for a in alibis:
        canonical[a["name"].lower()] = a["name"]
    statements = []
    for a in alibis:
        statements.append({
            "name": a["name"],
            "location": a["location"],
            "with": canonical.get(a["with"].lower(), "")
        })

    possible, stats = solve_alibis(statements, return_trace=True)
    names = [a["name"] for a in alibis]
    cleared = [n for n in names if n not in possible]
    return jsonify({
        "ok": True,
        "possible": possible,
        "cleared": cleared,
        "visited": stats["visited"],
        "backtracks": stats["backtracks"],
        "trace": stats.get("trace", [])
    })


# ---------- Demo, Reset & Dossier Export ----------

@app.route("/load_demo", methods=["POST"])
def load_demo():
    global case_list, pending_queue, clue_stacks, case_bst, case_tree, suspect_graph, alibis
    case_list = CaseList()
    pending_queue = Queue()
    clue_stacks = {}
    case_bst = BST()
    case_tree = CaseTree()
    suspect_graph = Graph()
    alibis = []

    for c in DEMO_CASES:
        new_case = case_list.insert(c["case_id"], c["suspect_name"], status=c["status"], priority=c["priority"])
        case_bst.insert(c["case_id"], new_case)
        if c["status"] == "Open":
            pending_queue.enqueue(c["case_id"])
        clue_stacks[c["case_id"]] = Stack()

    for cid, clues in DEMO_CLUES.items():
        if cid in clue_stacks:
            for cl in clues:
                clue_stacks[cid].push(cl)

    for p1, p2 in DEMO_CONNECTIONS:
        suspect_graph.add_connection(p1, p2)

    case_tree.insert_root(DEMO_HIERARCHY["root"]["case_id"], DEMO_HIERARCHY["root"]["suspect_name"])
    for ch in DEMO_HIERARCHY["children"]:
        case_tree.add_child(ch["parent_id"], ch["case_id"], ch["suspect_name"], ch["side"])

    for a in DEMO_ALIBIS:
        alibis.append(dict(a))

    return jsonify({"ok": True, "message": "The Midnight Syndicate demo case loaded successfully."})


@app.route("/reset_data", methods=["POST"])
def reset_data():
    global case_list, pending_queue, clue_stacks, case_bst, case_tree, suspect_graph, alibis
    case_list = CaseList()
    pending_queue = Queue()
    clue_stacks = {}
    case_bst = BST()
    case_tree = CaseTree()
    suspect_graph = Graph()
    alibis = []
    return jsonify({"ok": True, "message": "All database registers and data structures cleared."})


@app.route("/export_dossier", methods=["GET"])
def export_dossier():
    case_id = request.args.get("case_id", type=int)
    case = case_bst.search(case_id)
    if case is None:
        return jsonify({"ok": False, "error": "Case not found."})

    stack_items = clue_stacks.get(case_id, Stack()).items
    expression = " + ".join(str(c["strength"]) for c in stack_items)
    total = evaluate_expression(expression) if expression != "" else 0
    connections = suspect_graph.adjacency_list.get(case.suspect_name, [])

    return jsonify({
        "ok": True,
        "dossier": {
            "case": case_to_dict(case),
            "clues": list(reversed(stack_items)),
            "evidence_count": len(stack_items),
            "evidence_score": total,
            "evidence_rating": rate_evidence(total),
            "known_associates": connections,
            "bureau_jurisdiction": "Major Crimes & Cold Case Division"
        }
    })


@app.route("/get_telemetry", methods=["GET"])
def get_telemetry():
    all_cases = case_list.traverse()
    total_clues = sum(len(s.items) for s in clue_stacks.values())
    total_suspects = len(suspect_graph.adjacency_list)
    return jsonify({
        "total_cases": len(all_cases),
        "pending_queue": len(pending_queue.items),
        "total_clues": total_clues,
        "suspect_nodes": total_suspects,
        "active_alibis": len(alibis)
    })


if __name__ == "__main__":
    app.run(debug=True)
