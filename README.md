# ⚡ Cold Case Bureau — Algorithmic Investigation Engine

[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.14-blue.svg?logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.x-black.svg?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Tests](https://img.shields.io/badge/Tests-31%2F31%20Passing-brightgreen.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> An immersive, full-stack forensic investigation platform powered by **13 classic Data Structures and Algorithmic paradigms** implemented from scratch.

---

## 🔍 Overview

**Cold Case Bureau** transforms theoretical Computer Science foundations into an operational cyber-noir detective terminal. Instead of abstract toy exercises, fundamental data structures and algorithmic paradigms are directly mapped to critical criminal investigation problems:

* **Singly Linked Lists** maintain the active case log.
* **Binary Search Trees (BST)** provide $O(\log n)$ case lookup indexes.
* **Queues & Stacks** handle incident triage and forensic evidence with undo functionality.
* **Dynamic Programming (0/1 Knapsack)** optimizes forensic lab hours to maximize evidence conviction scores.
* **Backtracking (CSP)** evaluates contradictory suspect alibis and prunes impossible branching states.
* **Graphs & BFS** detect syndicate relationship chains and compute shortest criminal ties with interactive visual animation.
* **Sorting & Searching** run live comparative telemetry (comparisons count and Big-O verification).

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    Client["Cyber-Noir Web Client\n(HTML5 / CSS3 / JavaScript / Vis.js)"]
    API["Flask REST API Engine\n(app.py)"]
    
    subgraph DSA ["Core Algorithmic Domain (logic/)"]
        LL["CaseList\n(Singly Linked List)"]
        BST["BST Index\n(Binary Search Tree)"]
        Q["PendingQueue\n(FIFO Queue)"]
        STK["ClueTracker\n(LIFO Stack)"]
        EVAL["ExprEvaluator\n(Stack Operator Precedence)"]
        BTREE["CaseTree\n(Binary Tree Traversals)"]
        GRAPH["SuspectGraph\n(Graph & BFS Pathfinding)"]
        SORT["Merge & Insertion Sort\n(Comparison Counters)"]
        SEARCH["Linear & Binary Search\n(Prefix Benchmarks)"]
        GREEDY["DetectiveAssigner\n(Greedy Urgency Allocation)"]
        DP["KnapsackOptimizer\n(0/1 Dynamic Programming)"]
        BACKTRACK["AlibiSolver\n(Backtracking CSP & Branch Pruning)"]
    end

    Client <-->|JSON REST Endpoints| API
    API <--> LL
    API <--> BST
    API <--> Q
    API <--> STK
    API <--> EVAL
    API <--> BTREE
    API <--> GRAPH
    API <--> SORT
    API <--> SEARCH
    API <--> GREEDY
    API <--> DP
    API <--> BACKTRACK
```

---

## 📊 Algorithmic Complexity Reference Matrix

| # | Data Structure / Algorithm | Source Module | Time Complexity | Auxiliary Space | Investigation Domain Role |
|:---:|---|---|---|---|---|
| **1** | **Singly Linked List** | `logic/case_list.py` | Insert: $O(1)$ / Delete: $O(n)$ / Traverse: $O(n)$ | $O(n)$ | Master in-memory chronological case registry |
| **2** | **Binary Search Tree** | `logic/bst.py` | Search: $O(\log n)$ avg, $O(n)$ worst | $O(n)$ | Instant numeric case ID lookup index |
| **3** | **FIFO Queue** | `logic/queue.py` | Enqueue: $O(1)$ / Dequeue: $O(n)$ | $O(n)$ | Incident intake triage and dispatch queue |
| **4** | **LIFO Stack** | `logic/stack.py` | Push: $O(1)$ / Pop: $O(1)$ / Peek: $O(1)$ | $O(n)$ | Chronological forensic clue logger with undo |
| **5** | **Expression Evaluator** | `logic/expr_eval.py` | $O(n)$ | $O(n)$ | Operator precedence evaluation of total evidence weight |
| **6** | **Binary Tree Traversals** | `logic/case_tree.py` | Traversals: $O(n)$ | $O(h)$ | Syndicate hierarchy modeling (Inorder, Preorder, Postorder) |
| **7** | **Graph & BFS** | `logic/graph.py` | Pathfinding: $O(V + E)$ | $O(V)$ | Suspect network & shortest relationship link discovery |
| **8** | **Merge Sort** | `logic/sorting.py` | Guaranteed $O(n \log n)$ | $O(n)$ | Stable sorting of cases with exact comparison telemetry |
| **9** | **Insertion Sort** | `logic/sorting.py` | $O(n^2)$ worst, $O(n)$ best | $O(1)$ | Adaptive in-place sorting with comparison telemetry |
| **10** | **Linear & Binary Search**| `logic/searching.py` | Linear: $O(n)$ / Binary: $O(\log n)$ | $O(1)$ | Suspect prefix search with comparison benchmarks |
| **11** | **Greedy Allocation** | `logic/greedy.py` | $O(n \cdot m)$ | $O(n + m)$ | Workload balancing assigning urgent cases to detectives |
| **12** | **0/1 Knapsack (DP)** | `logic/dp.py` | $O(n \cdot W)$ | $O(n \cdot W)$ | Maximizing evidence strength within limited lab hours |
| **13** | **Backtracking & CSP** | `logic/backtracking.py` | $O(2^n)$ worst-case | $O(n)$ | Alibi contradiction solver with state-space branch pruning |

---

## ⚡ Key Features & Interactive Modules

### 1. Master Case Board & Sorter
* Register and track cases with real-time priority badges (`High`, `Medium`, `Low`) and statuses (`Open`, `Under Investigation`, `Closed`).
* **Live Sorting Telemetry**: Compare Merge Sort vs. Insertion Sort side-by-side with exact comparison counters logged in real time.

### 2. Forensic Evidence Stack & Evaluator
* Push forensic items onto the clue stack (with strength $1-10$ and lab processing hours $1-8$).
* Undo mistaken evidence with LIFO popping.
* Evaluates total evidence strength using stack-based operator parsing.

### 3. Dynamic Programming Lab Optimizer
* Formulated as a **0/1 Knapsack Problem**.
* Enter a lab hour budget to calculate the mathematically optimal set of clues.
* Features an interactive **2D DP Grid Visualizer** displaying state transitions ($table[i][w]$).

### 4. Backtracking Alibi Solver
* Implements a **Constraint Satisfaction Problem (CSP)**: *Exactly one suspect is the culprit; only the culprit lies.*
* Automatically identifies the potential culprit, clears verified truthful suspects, and outputs a step-by-step **Branch Pruning Trace** showing explored states and pruned dead-ends.

### 5. Interactive Suspect Graph & Animated BFS
* Physics-driven node graph powered by Vis.js.
* Add edges between suspects and trace the shortest connection path between any two individuals using Breadth-First Search (BFS) with animated node highlighting.

### 6. Syndicate Hierarchy Tree
* Organize lead cases into an interactive hierarchical tree.
* Run and visually animate **Inorder**, **Preorder**, and **Postorder** traversals.

### 7. Pre-Seeded Mystery Dossier & Printable Export
* **One-Click Demo ("Operation Blackwood")**: Pre-populates a rich criminal syndicate scenario with 7 interconnected cases, forensic evidence, conflicting alibis, and graph ties.
* **Confidential Case Dossier**: View and print/export formal FBI/Interpol-style confidential dossiers for any active case.

---

## 🚀 Quickstart & Installation

### Option A: Local Python Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/cold-case-bureau.git
   cd cold-case-bureau
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Launch the application**:
   ```bash
   python app.py
   ```
   Open your browser at `http://127.0.0.1:5000`.

---

### Option B: Docker Container

Run with Docker Compose:
```bash
docker-compose up --build
```
Navigate to `http://localhost:5000`.

---

## 🧪 Automated Test Suite

A rigorous verification test suite tests every algorithm and REST endpoint:

```bash
python test_checks.py
```

**Expected Output:**
```text
PASS  7 cases added
PASS  merge sort by priority: order
PASS  merge sort by priority: 13 comparisons
PASS  insertion sort by priority: order
PASS  insertion sort by priority: 12 comparisons
PASS  sort by name ascending
PASS  linear search 'ra': matches
PASS  linear search 'ra': 7 comparisons
PASS  binary search 'ra': matches
PASS  binary search 'ra': sort 13 and search 3
PASS  search 'zzz': no matches
PASS  greedy: Rao
PASS  greedy: Mehta
PASS  greedy: D'Souza
PASS  greedy: Khan
PASS  greedy: final caseloads
PASS  greedy: nobody left unassigned
PASS  evidence score expression
PASS  evidence score value
PASS  evidence score rating
PASS  optimizer budget 6: clues
PASS  optimizer budget 6: strength, hours, cells
PASS  optimizer budget 5: clues
PASS  optimizer budget 5: strength, hours, cells
PASS  optimizer budget 1: no clue fits
PASS  alibis 1: possible culprit
PASS  alibis 1: cleared
PASS  alibis 1: 10 choices, 4 dead ends
PASS  alibis 2: both possible
PASS  alibis 2: nobody cleared
PASS  alibis 3: no consistent story

31 passed, 0 failed
```

---

## 📂 Project Directory Structure

```text
cold-case-bureau/
├── .github/
│   └── workflows/
│       └── test.yml          # GitHub Actions CI workflow
├── logic/                    # Core Data Structures & Algorithms
│   ├── backtracking.py       # Alibi CSP solver with branch pruning
│   ├── bst.py                # Binary Search Tree index
│   ├── case_list.py          # Singly Linked List case register
│   ├── case_tree.py          # Binary Tree for syndicate hierarchy
│   ├── demo_scenario.py      # Pre-seeded "Operation Blackwood" dataset
│   ├── dp.py                 # 0/1 Knapsack evidence optimizer
│   ├── expr_eval.py          # Stack operator precedence evaluator
│   ├── graph.py              # Suspect relationship graph & BFS
│   ├── greedy.py             # Greedy detective workload balancer
│   ├── queue.py              # FIFO intake queue
│   ├── searching.py          # Linear and Binary search engines
│   ├── sorting.py            # Merge Sort and Insertion Sort with telemetry
│   └── stack.py              # LIFO forensic clue stack
├── static/
│   ├── script.js             # Client UI logic & Vis.js visualization bindings
│   └── style.css             # Cyber-noir responsive detective terminal theme
├── templates/
│   └── index.html            # Main SPA dashboard template
├── app.py                    # Flask REST API server
├── test_checks.py            # Comprehensive algorithmic test suite
├── Dockerfile                # Production Docker container definition
├── docker-compose.yml        # Docker compose configuration
├── requirements.txt          # Python dependencies
├── .gitignore                # Git ignore rules
└── README.md                 # Complete project documentation
```

---

## 📜 License

This project is licensed under the [MIT License](LICENSE).
