// ==========================================================================
// Cold Case Bureau — Client Logic & Visualizations
// ==========================================================================

function $(id) { return document.getElementById(id); }

function esc(s) {
  return String(s || "").replace(/[&<>"']/g, function (c) {
    return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
  });
}

async function get(url) {
  const r = await fetch(url);
  return r.json();
}

async function post(url, body) {
  const r = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body || {})
  });
  return r.json();
}

function say(id, text, ok) {
  const el = $(id);
  if (!el) return;
  el.textContent = text;
  el.className = "msg-box " + (ok ? "ok" : "err");
}

// Global network instances
let networkGraphInstance = null;
let hierarchyTreeInstance = null;
let activeCaseId = null;

// ---------- Telemetry Update ----------
async function updateTelemetry() {
  try {
    const data = await get("/get_telemetry");
    if ($("telem-cases")) $("telem-cases").textContent = data.total_cases;
    if ($("telem-queue")) $("telem-queue").textContent = data.pending_queue;
    if ($("telem-clues")) $("telem-clues").textContent = data.total_clues;
    if ($("telem-suspects")) $("telem-suspects").textContent = data.suspect_nodes;
  } catch (e) {
    console.error("Telemetry error", e);
  }
}

// ---------- Tab Switching ----------
function switchTab(tabName) {
  const allNavButtons = document.querySelectorAll("#sidebar button");
  allNavButtons.forEach(function (x) {
    if (x.dataset.tab === tabName) x.classList.add("active");
    else x.classList.remove("active");
  });
  document.querySelectorAll(".tab").forEach(function (t) {
    if (t.id === tabName) t.classList.add("active");
    else t.classList.remove("active");
  });
  if (tabName === "board") loadBoard();
  if (tabName === "forensics") loadForensicsTab();
  if (tabName === "queue") loadQueue();
  if (tabName === "alibi") loadAlibis();
  if (tabName === "hierarchy") renderHierarchy();
  if (tabName === "network") renderNetwork();
  updateTelemetry();
}

const tabButtons = document.querySelectorAll("#sidebar button");
tabButtons.forEach(function (b) {
  b.addEventListener("click", function () {
    switchTab(b.dataset.tab);
  });
});

// ---------- Top Actions (Demo & Reset) ----------
$("btn-load-demo").addEventListener("click", async function () {
  const res = await post("/load_demo");
  if (res.ok) {
    loadBoard();
    if ($("forensic-case-select")) loadForensicsTab();
    updateTelemetry();
    alert("Operation Blackwood (Mystery Case) loaded successfully!");
  }
});

$("btn-reset-sys").addEventListener("click", async function () {
  if (!confirm("Are you sure you want to clear all cases, clues, network connections, and alibis?")) return;
  const res = await post("/reset_data");
  if (res.ok) {
    loadBoard();
    updateTelemetry();
    if ($("case-detail")) $("case-detail").style.display = "none";
    if ($("forensic-panel")) $("forensic-panel").style.display = "none";
    if ($("forensic-case-select")) loadForensicsTab();
  }
});

// ---------- Case Board ----------
function caseRow(c) {
  const prio = ["Low", "Medium", "High"].map(function (p) {
    return "<option" + (p === c.priority ? " selected" : "") + ">" + p + "</option>";
  }).join("");

  const stat = ["Open", "Under Investigation", "Closed"].map(function (s) {
    return "<option" + (s === c.status ? " selected" : "") + ">" + s + "</option>";
  }).join("");

  return "<tr>" +
    "<td><strong>#" + c.case_id + "</strong></td>" +
    "<td>" + esc(c.suspect_name) + "</td>" +
    "<td><span class='tag " + c.priority + "'>" + c.priority + "</span> " +
    "<select class='select-field' style='padding:2px 4px; font-size:11px;' onchange=\"updateCase(" + c.case_id + ", 'priority', this.value)\">" + prio + "</select></td>" +
    "<td><select class='select-field' style='padding:2px 4px; font-size:11px;' onchange=\"updateCase(" + c.case_id + ", 'status', this.value)\">" + stat + "</select></td>" +
    "<td><span style='color:var(--text-dim); font-size:12px;'>" + esc(c.date_opened) + "</span></td>" +
    "<td>" +
      "<button class='btn btn-primary btn-sm' onclick='openCase(" + c.case_id + ")'>🔬 Evidence & Lab</button> " +
      "<button class='btn btn-secondary btn-sm' onclick='openDossier(" + c.case_id + ")'>Dossier</button> " +
      "<button class='btn red btn-sm' onclick='deleteCase(" + c.case_id + ")'>Delete</button>" +
    "</td>" +
    "</tr>";
}

function drawCases(cases) {
  const body = $("case-rows");
  if (!body) return;
  if (!cases || cases.length === 0) {
    body.innerHTML = "<tr><td colspan='6' class='algo-note' style='text-align:center;'>No active cases registered. Click 'Load Mystery Case (Demo)' or add a case above.</td></tr>";
    return;
  }
  body.innerHTML = cases.map(caseRow).join("");
}

async function loadBoard() {
  const by = $("sort-by").value;
  const order = $("sort-order").value;
  const algo = $("sort-algo").value;
  const data = await get("/sort_cases?by=" + by + "&order=" + order + "&algo=" + algo);
  drawCases(data.cases);
  $("sort-note").textContent = data.note;
  updateTelemetry();
}

$("sort-btn").addEventListener("click", loadBoard);

$("add-btn").addEventListener("click", async function () {
  const idVal = $("add-id").value;
  const nameVal = $("add-name").value;
  const prioVal = $("add-priority").value;
  const res = await post("/add_case", {
    case_id: idVal,
    suspect_name: nameVal,
    priority: prioVal
  });
  if (res.ok) {
    say("add-msg", "Case #" + idVal + " successfully registered into Linked List & BST index.", true);
    $("add-id").value = "";
    $("add-name").value = "";
    loadBoard();
  } else {
    say("add-msg", res.error, false);
  }
});

async function updateCase(caseId, field, value) {
  const payload = { case_id: caseId };
  payload[field] = value;
  const res = await post("/update_case", payload);
  if (res.ok) {
    updateTelemetry();
  }
}

async function deleteCase(caseId) {
  if (!confirm("Delete Case #" + caseId + "? This removes it from the Linked List and BST.")) return;
  const res = await post("/delete_case", { case_id: caseId });
  if (res.deleted) {
    if (activeCaseId === caseId) {
      $("case-detail").style.display = "none";
      activeCaseId = null;
    }
    loadBoard();
  }
}

// ---------- Evidence Drawer & Forensic Lab (Stack & 0/1 Knapsack) ----------
function buildEvidenceHtml(data, isDrawer) {
  const c = data.case;
  const clues = data.clues;
  const score = data.score;

  let cluesListHtml = clues.length === 0
    ? "<p class='algo-note'>No evidence logged in the stack yet.</p>"
    : clues.map(function (cl, idx) {
        return "<li style='padding:6px 0; border-bottom:1px solid rgba(55,65,81,0.5); display:flex; justify-content:space-between;'>" +
          "<span><strong>#" + (clues.length - idx) + "</strong> " + esc(cl.text) + "</span>" +
          "<span>Strength: <span style='color:var(--accent-gold); font-weight:bold;'>" + cl.strength + "/10</span> | Lab Time: <span style='color:var(--accent-cyan); font-weight:bold;'>" + cl.hours + " hrs</span></span>" +
          "</li>";
      }).join("");

  const closeBtn = isDrawer
    ? "<button class='btn btn-secondary btn-sm' onclick=\"$('case-detail').style.display='none'\">✕ Close</button>"
    : "";

  return "<div style='display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid var(--border-color); padding-bottom:12px; margin-bottom:16px;'>" +
      "<div>" +
        "<h3 style='margin:0; font-size:18px;'>Case #" + c.case_id + ": " + esc(c.suspect_name) + "</h3>" +
        "<span style='color:var(--text-dim); font-size:12px;'>Forensic Clues Stack (LIFO: Last In, First Out) & Lab Hours (0/1 Knapsack)</span>" +
      "</div>" +
      closeBtn +
    "</div>" +

    "<div class='grid-2col'>" +
      "<div>" +
        "<h4 class='card-title'>Add Forensic Evidence (Evidence Stack)</h4>" +
        "<div class='form-row'>" +
          "<input id='clue-text' type='text' placeholder='Evidence description (e.g. CCTV tape)' class='input-field' style='flex:1; min-width:180px;'>" +
          "<input id='clue-str' type='number' min='1' max='10' placeholder='Strength (1-10)' class='input-field' style='width:120px;'>" +
          "<input id='clue-hrs' type='number' min='1' max='8' placeholder='Lab hrs (1-8)' class='input-field' style='width:120px;'>" +
          "<button class='btn btn-primary' onclick='addClue(" + c.case_id + ")'>+ Add Evidence</button>" +
          "<button class='btn btn-outline-danger' onclick='undoClue(" + c.case_id + ")'>↺ Undo Last (Pop)</button>" +
        "</div>" +
        "<div id='clue-msg' class='msg-box'></div>" +

        "<h4 class='card-title' style='margin-top:20px;'>Logged Evidence (Newest Clue at Top)</h4>" +
        "<ul style='list-style:none; max-height:200px; overflow-y:auto;'>" + cluesListHtml + "</ul>" +

        "<div style='margin-top:14px; padding:10px; background:var(--bg-deep); border-radius:var(--radius-sm); border:1px solid var(--border-color);'>" +
          "<div style='font-size:12px; color:var(--text-muted);'>Cumulative Evidence Score (Operator Precedence Evaluator):</div>" +
          "<div style='font-family:var(--font-mono); font-size:14px; margin-top:4px;'>" +
            (score.expression ? esc(score.expression) + " = <strong>" + score.value + "</strong>" : "0 (No clues)") +
            " <span class='tag " + (score.rating === "Strong" ? "High" : (score.rating === "Moderate" ? "Medium" : "Low")) + "' style='margin-left:8px;'>" + score.rating + "</span>" +
          "</div>" +
        "</div>" +
      "</div>" +

      "<div>" +
        "<h4 class='card-title'>Lab Hours Optimizer (0/1 Knapsack Algorithm)</h4>" +
        "<p style='font-size:12.5px; color:var(--text-muted); margin-bottom:10px;'>Selects the highest-impact evidence combination that fits within your lab technician hours.</p>" +
        "<div class='form-row'>" +
          "<input id='opt-budget' type='number' min='1' max='40' placeholder='Lab Hours Budget (e.g. 6)' class='input-field' value='6'>" +
          "<button class='btn btn-accent' onclick='runOptimizer(" + c.case_id + ")'>⚡ Find Best Evidence Combo</button>" +
        "</div>" +
        "<div id='opt-result' style='margin-top:12px;'></div>" +
      "</div>" +
    "</div>";
}

async function openForensicPanel(caseId) {
  activeCaseId = caseId;
  const data = await get("/get_case?case_id=" + caseId);
  const panel = $("forensic-panel");
  if (!panel) return;
  if (!data.found) {
    panel.style.display = "none";
    return;
  }
  panel.style.display = "block";
  panel.innerHTML = buildEvidenceHtml(data, false);
}

async function loadForensicsTab(selectedCaseId) {
  const cases = await get("/get_cases");
  const select = $("forensic-case-select");
  const emptyNote = $("forensic-empty-note");
  const panel = $("forensic-panel");
  if (!select) return;

  if (!cases || cases.length === 0) {
    select.innerHTML = "<option value=''>No active cases</option>";
    if (emptyNote) emptyNote.style.display = "block";
    if (panel) panel.style.display = "none";
    return;
  }

  if (emptyNote) emptyNote.style.display = "none";
  select.innerHTML = cases.map(function (c) {
    return "<option value='" + c.case_id + "'>#" + c.case_id + " — " + esc(c.suspect_name) + " (" + c.priority + " Priority)</option>";
  }).join("");

  const targetId = selectedCaseId || activeCaseId || cases[0].case_id;
  select.value = String(targetId);
  await openForensicPanel(Number(targetId));
}

if ($("forensic-case-select")) {
  $("forensic-case-select").addEventListener("change", function () {
    openForensicPanel(Number(this.value));
  });
}
if ($("forensic-refresh-btn")) {
  $("forensic-refresh-btn").addEventListener("click", function () {
    loadForensicsTab(Number($("forensic-case-select").value));
  });
}

async function openCase(caseId) {
  activeCaseId = caseId;
  // Automatically switch to the Forensic Lab tab for instant visibility
  switchTab("forensics");
  await loadForensicsTab(caseId);
}

async function addClue(caseId) {
  const text = $("clue-text").value;
  const str = $("clue-str").value;
  const hrs = $("clue-hrs").value;
  const res = await post("/add_clue", {
    case_id: caseId,
    clue_text: text,
    strength: str,
    hours: hrs
  });
  if (res.ok) {
    say("clue-msg", "Clue pushed to stack.", true);
    await openForensicPanel(caseId);
    updateTelemetry();
  } else {
    say("clue-msg", res.error, false);
  }
}

async function undoClue(caseId) {
  const res = await post("/undo_clue", { case_id: caseId });
  if (res.removed) {
    say("clue-msg", "Popped clue: " + res.removed.text, true);
    await openForensicPanel(caseId);
    updateTelemetry();
  } else {
    say("clue-msg", "Clue stack is empty.", false);
  }
}

async function runOptimizer(caseId) {
  const budget = $("opt-budget").value;
  const res = await post("/optimize_evidence", { case_id: caseId, budget: budget });
  const container = $("opt-result");
  if (!res.ok) {
    container.innerHTML = "<div class='msg-box err'>" + esc(res.error) + "</div>";
    return;
  }

  let chosenHtml = res.chosen.length === 0
    ? "<em>No evidence fits within the allocated budget.</em>"
    : res.chosen.map(function (c) {
        return "<span class='tag High' style='margin-right:6px;'>" + esc(c.text) + " (+str: " + c.strength + ", " + c.hours + "h)</span>";
      }).join("");

  let tableHtml = "";
  if (res.dp_table && res.dp_table.length > 0 && res.budget <= 15) {
    tableHtml = "<div style='margin-top:12px; overflow-x:auto;'>" +
      "<div style='font-size:11px; color:var(--text-dim); margin-bottom:4px;'>DP State Grid [Clue i × Lab Hours w]:</div>" +
      "<table class='knapsack-table'>" +
      "<thead><tr><th>Clue i</th>";
    for (let w = 0; w <= res.budget; w++) tableHtml += "<th>w=" + w + "</th>";
    tableHtml += "</tr></thead><tbody>";

    for (let i = 0; i < res.dp_table.length; i++) {
      const clueLabel = i === 0 ? "0 (Base)" : esc(res.clues[i - 1].text.substring(0, 10));
      tableHtml += "<tr><td><strong>" + clueLabel + "</strong></td>";
      for (let w = 0; w <= res.budget; w++) {
        const val = res.dp_table[i][w];
        tableHtml += "<td>" + val + "</td>";
      }
      tableHtml += "</tr>";
    }
    tableHtml += "</tbody></table></div>";
  }

  container.innerHTML =
    "<div class='algo-note'>" +
      "<div><strong>Max Total Strength:</strong> <span style='color:#fff; font-size:15px;'>" + res.total_strength + "</span> | <strong>Hours Used:</strong> " + res.hours_used + "/" + res.budget + " hrs</div>" +
      "<div style='margin-top:6px;'><strong>Selected Optimal Clues:</strong> " + chosenHtml + "</div>" +
      "<div style='font-size:11px; color:var(--text-dim); margin-top:4px;'>Evaluated " + res.table_cells + " DP state subproblems in O(n·W) time.</div>" +
    "</div>" + tableHtml;
}

// ---------- Intake Queue ----------
async function loadQueue() {
  const data = await get("/get_queue");
  const body = $("queue-rows");
  if (!body) return;
  if (data.length === 0) {
    body.innerHTML = "<tr><td colspan='5' class='algo-note' style='text-align:center;'>Investigation waiting queue is currently empty.</td></tr>";
    return;
  }
  body.innerHTML = data.map(function (c, idx) {
    return "<tr>" +
      "<td><span style='font-family:var(--font-mono); color:var(--accent-cyan); font-weight:bold;'>#" + (idx + 1) + "</span></td>" +
      "<td>#" + c.case_id + "</td>" +
      "<td>" + esc(c.suspect_name) + "</td>" +
      "<td><span class='tag " + c.priority + "'>" + c.priority + "</span></td>" +
      "<td><span class='status-badge status-" + c.status.replace(/\s+/g, '') + "'>" + c.status + "</span></td>" +
      "</tr>";
  }).join("");
}

$("next-btn").addEventListener("click", async function () {
  const res = await get("/next_case");
  if (res.message) {
    say("next-msg", res.message, false);
  } else {
    say("next-msg", "Dequeued Case #" + res.case_id + " (" + res.suspect_name + ") → Status updated to 'Under Investigation'.", true);
    loadQueue();
    updateTelemetry();
  }
});

// ---------- Detective Assignment ----------
$("assign-btn").addEventListener("click", async function () {
  const data = await get("/assign_detectives");
  const grid = $("assign-grid");
  const unassigned = $("assign-unassigned");

  $("assign-summary").textContent = "Greedy allocation completed. Balanced " + data.total + " urgent open cases across " + data.detectives.length + " detectives (Max capacity: " + data.capacity + ").";

  grid.innerHTML = data.detectives.map(function (d) {
    const pct = Math.min(100, Math.round((d.end_load / data.capacity) * 100));
    const caseItems = d.cases.length === 0
      ? "<li style='color:var(--text-dim);'>No cases assigned in this run</li>"
      : d.cases.map(function (c) {
          return "<li>#" + c.case_id + " <strong>" + esc(c.suspect_name) + "</strong> <span class='tag " + c.priority + "' style='font-size:9px;'>" + c.priority + "</span></li>";
        }).join("");

    return "<div class='det-card'>" +
      "<h4>Detective " + esc(d.name) + "</h4>" +
      "<div style='font-size:12px; color:var(--text-dim);'>Caseload: " + d.end_load + " / " + data.capacity + "</div>" +
      "<div class='progress-bar-wrap'><div class='progress-bar-fill' style='width:" + pct + "%'></div></div>" +
      "<ul class='det-cases-list'>" + caseItems + "</ul>" +
      "</div>";
  }).join("");

  if (data.unassigned.length > 0) {
    unassigned.innerHTML = "<div class='algo-note' style='border-left-color:var(--accent-ruby); background:rgba(239,68,68,0.1);'>" +
      "<strong>Warning: Capacity Exceeded!</strong> " + data.unassigned.length + " cases could not be assigned due to full detective roster: " +
      data.unassigned.map(function (u) { return "#" + u.case_id + " " + esc(u.suspect_name); }).join(", ") +
      "</div>";
  } else {
    unassigned.innerHTML = "";
  }
});

// ---------- Alibi Solver (Backtracking) ----------
async function loadAlibis() {
  const data = await get("/get_alibis");
  const body = $("alibi-rows");
  if (!body) return;
  if (data.length === 0) {
    body.innerHTML = "<tr><td colspan='3' class='algo-note' style='text-align:center;'>No alibi statements filed yet.</td></tr>";
    return;
  }
  body.innerHTML = data.map(function (a) {
    return "<tr>" +
      "<td><strong>" + esc(a.name) + "</strong></td>" +
      "<td>" + esc(a.location) + "</td>" +
      "<td>" + (a.with ? esc(a.with) : "<span style='color:var(--text-dim)'>Alone</span>") + "</td>" +
      "</tr>";
  }).join("");
}

$("alibi-add").addEventListener("click", async function () {
  const name = $("alibi-name").value;
  const loc = $("alibi-location").value;
  const comp = $("alibi-with").value;
  const res = await post("/add_alibi", { name: name, location: loc, with: comp });
  if (res.ok) {
    say("alibi-msg", "Alibi recorded for " + name + ".", true);
    $("alibi-name").value = "";
    $("alibi-with").value = "";
    loadAlibis();
    updateTelemetry();
  } else {
    say("alibi-msg", res.error, false);
  }
});

$("alibi-clear").addEventListener("click", async function () {
  await post("/clear_alibis");
  loadAlibis();
  $("alibi-result").innerHTML = "";
  $("alibi-trace-container").style.display = "none";
  updateTelemetry();
});

$("alibi-solve").addEventListener("click", async function () {
  const res = await get("/solve_alibis");
  const resultDiv = $("alibi-result");
  const traceDiv = $("alibi-trace");
  const traceContainer = $("alibi-trace-container");

  if (!res.ok) {
    resultDiv.innerHTML = "<div class='msg-box err'>" + esc(res.error) + "</div>";
    traceContainer.style.display = "none";
    return;
  }

  let possibleHtml = res.possible.length === 0
    ? "<span style='color:var(--accent-ruby);'>No single culprit hypothesis satisfies the statements (contradiction in all permutations).</span>"
    : res.possible.map(function (p) { return "<span class='tag High' style='font-size:13px; margin:2px 4px;'>" + esc(p) + "</span>"; }).join("");

  let clearedHtml = res.cleared.length === 0
    ? "<span style='color:var(--text-dim);'>None</span>"
    : res.cleared.map(function (c) { return "<span class='tag Low' style='font-size:13px; margin:2px 4px;'>🛡️ " + esc(c) + "</span>"; }).join("");

  resultDiv.innerHTML =
    "<div class='algo-note' style='margin-top:14px;'>" +
      "<div style='font-size:15px; margin-bottom:6px;'><strong>Suspect Identified as Potential Culprit (Lying):</strong> " + possibleHtml + "</div>" +
      "<div><strong>Cleared Suspects (Confirmed Truthful):</strong> " + clearedHtml + "</div>" +
      "<div style='font-size:11px; color:var(--text-dim); margin-top:6px;'>Backtracking Search Metrics: <strong>" + res.visited + " states explored</strong> | <strong>" + res.backtracks + " branches pruned</strong> on constraint violations.</div>" +
    "</div>";

  // Decision trace
  if (res.trace && res.trace.length > 0) {
    traceContainer.style.display = "block";
    traceDiv.innerHTML = res.trace.map(function (t) {
      if (t.type === "solution") {
        return "<div class='trace-item trace-solution'>★ VALID SOLUTION: Identified Culprit [" + esc(t.culprit) + "]</div>";
      } else if (t.type === "prune") {
        return "<div class='trace-item trace-prune'>✂ PRUNED BRANCH at depth " + (t.suspect || "") + ": " + esc(t.reason) + "</div>";
      } else {
        return "<div class='trace-item trace-explore'>→ Check " + esc(t.suspect) + " as " + t.role + " (" + esc(t.reason) + ")</div>";
      }
    }).join("");
  }
});

// ---------- Search & BST Lookup ----------
$("find-btn").addEventListener("click", async function () {
  const q = $("find-q").value;
  const method = $("find-method").value;
  const data = await get("/search_cases?q=" + encodeURIComponent(q) + "&method=" + method);

  $("find-note").textContent = data.note;
  const body = $("find-rows");

  if (!data.cases || data.cases.length === 0) {
    body.innerHTML = "<tr><td colspan='5' class='algo-note' style='text-align:center;'>No suspect matches found for '" + esc(q) + "'.</td></tr>";
    return;
  }

  body.innerHTML = data.cases.map(function (c) {
    return "<tr>" +
      "<td>#" + c.case_id + "</td>" +
      "<td><strong>" + esc(c.suspect_name) + "</strong></td>" +
      "<td><span class='tag " + c.priority + "'>" + c.priority + "</span></td>" +
      "<td><span class='status-badge status-" + c.status.replace(/\s+/g, '') + "'>" + c.status + "</span></td>" +
      "<td>" + esc(c.date_opened) + "</td>" +
      "</tr>";
  }).join("");
});

$("id-btn").addEventListener("click", async function () {
  const cid = $("id-q").value;
  if (!cid) return;
  const data = await get("/search_case_by_id?case_id=" + cid);
  if (data.found) {
    say("id-result", "BST Found Case #" + cid + ": Suspect '" + data.data.suspect_name + "' | Priority: " + data.data.priority + " | Status: " + data.data.status, true);
  } else {
    say("id-result", "Case #" + cid + " not found in Binary Search Tree.", false);
  }
});

// ---------- Syndicate Tree (Binary Tree) ----------
$("root-btn").addEventListener("click", async function () {
  const idVal = $("root-id").value;
  const nameVal = $("root-name").value;
  const res = await post("/set_root_case", { case_id: idVal, suspect_name: nameVal });
  say("tree-msg", res.message, true);
  renderHierarchy();
});

$("sub-btn").addEventListener("click", async function () {
  const pId = $("sub-parent").value;
  const cId = $("sub-id").value;
  const name = $("sub-name").value;
  const side = $("sub-side").value;
  const res = await post("/add_sub_case", { parent_id: pId, case_id: cId, suspect_name: name, side: side });
  if (res.added) {
    say("tree-msg", "Sub-case #" + cId + " attached to parent #" + pId + " (" + side + ").", true);
    renderHierarchy();
  } else {
    say("tree-msg", "Failed to attach: Parent case #" + pId + " not found.", false);
  }
});

$("tree-btn").addEventListener("click", async function () {
  const order = $("tree-order").value;
  const data = await get("/view_hierarchy?order=" + order);
  $("tree-result").textContent = order.toUpperCase() + " Traversal Order: [ " + data.join(" → ") + " ]";

  // Animate node sequence in Vis.js
  if (hierarchyTreeInstance && data.length > 0) {
    let i = 0;
    function highlightNext() {
      if (i >= data.length) return;
      hierarchyTreeInstance.selectNodes([data[i]]);
      i++;
      setTimeout(highlightNext, 700);
    }
    highlightNext();
  }
});

async function renderHierarchy() {
  const container = $("tree-canvas");
  if (!container) return;

  const graphData = await get("/get_tree_structure");
  if (!window.vis) {
    container.innerHTML = "<div class='algo-note' style='margin:20px;'>Vis.js library loading...</div>";
    return;
  }

  const nodes = new vis.DataSet(graphData.nodes.map(function (n) {
    return {
      id: n.id,
      label: n.label,
      color: { background: "#1f2937", border: "#f59e0b", highlight: { background: "#d97706", border: "#fff" } },
      font: { color: "#fff", face: "monospace" },
      shape: "box",
      margin: 10
    };
  }));

  const edges = new vis.DataSet(graphData.edges.map(function (e) {
    return {
      from: e.from,
      to: e.to,
      label: e.label,
      font: { color: "#9ca3af", size: 11 },
      arrows: "to",
      color: { color: "#4b5563", highlight: "#f59e0b" }
    };
  }));

  const options = {
    layout: {
      hierarchical: {
        direction: "UD",
        sortMethod: "directed",
        nodeSpacing: 160,
        levelSeparation: 110
      }
    },
    physics: false
  };

  hierarchyTreeInstance = new vis.Network(container, { nodes: nodes, edges: edges }, options);
}

// ---------- Suspect Network (Graph & BFS) ----------
$("net-add").addEventListener("click", async function () {
  const a = $("net-a").value;
  const b = $("net-b").value;
  if (!a || !b) return;
  const res = await post("/add_connection", { person1: a, person2: b });
  say("net-msg", res.message + " (" + a + " ⟷ " + b + ")", true);
  $("net-a").value = "";
  $("net-b").value = "";
  renderNetwork();
  updateTelemetry();
});

$("chk-btn").addEventListener("click", async function () {
  const a = $("chk-a").value;
  const b = $("chk-b").value;
  if (!a || !b) return;
  const res = await get("/check_connection?person1=" + encodeURIComponent(a) + "&person2=" + encodeURIComponent(b));

  if (!res.connected) {
    say("net-msg", "No connection path exists between " + a + " and " + b + ".", false);
    return;
  }

  say("net-msg", "Shortest Connection Path (BFS): " + res.path.join(" ➔ "), true);

  // Vis.js animation of BFS path
  if (networkGraphInstance) {
    networkGraphInstance.selectNodes(res.path);
  }
});

async function renderNetwork() {
  const container = $("network-canvas");
  if (!container) return;

  const data = await get("/get_graph");
  if (!window.vis) {
    container.innerHTML = "<div class='algo-note' style='margin:20px;'>Vis.js library loading...</div>";
    return;
  }

  const nodes = new vis.DataSet(data.nodes.map(function (n) {
    return {
      id: n.id,
      label: n.label,
      color: { background: "#111827", border: "#3b82f6", highlight: { background: "#ef4444", border: "#f59e0b" } },
      font: { color: "#f3f4f6", size: 14, face: "sans-serif" },
      shape: "dot",
      size: 20
    };
  }));

  const edges = new vis.DataSet(data.edges.map(function (e) {
    return {
      from: e.from,
      to: e.to,
      color: { color: "#374151", highlight: "#ef4444" },
      width: 2
    };
  }));

  const options = {
    physics: {
      barnesHut: { gravitationalConstant: -3000, springLength: 120 }
    }
  };

  networkGraphInstance = new vis.Network(container, { nodes: nodes, edges: edges }, options);
}

// ---------- Case Dossier Modal ----------
async function openDossier(caseId) {
  const res = await get("/export_dossier?case_id=" + caseId);
  if (!res.ok) {
    alert(res.error);
    return;
  }

  const d = res.dossier;
  const c = d.case;

  $("dossier-title").textContent = "DOSSIER: " + c.suspect_name.toUpperCase();
  $("dossier-subtitle").textContent = "Case File #" + c.case_id + " | Opened: " + c.date_opened;

  let associatesHtml = d.known_associates.length === 0
    ? "<em style='color:var(--text-dim)'>No known associates on file</em>"
    : d.known_associates.map(function (a) { return "<span class='tag Medium' style='margin-right:6px;'>" + esc(a) + "</span>"; }).join("");

  let evidenceRows = d.clues.length === 0
    ? "<tr><td colspan='3' style='color:var(--text-dim)'>No physical evidence logged</td></tr>"
    : d.clues.map(function (cl) {
        return "<tr>" +
          "<td>" + esc(cl.text) + "</td>" +
          "<td>" + cl.strength + "/10</td>" +
          "<td>" + cl.hours + " hrs</td>" +
          "</tr>";
      }).join("");

  $("dossier-body").innerHTML =
    "<div style='margin-bottom:16px;'>" +
      "<div style='display:flex; gap:16px; margin-bottom:12px;'>" +
        "<div><span style='color:var(--text-dim); font-size:12px;'>CASE STATUS:</span><br><strong style='color:var(--accent-cyan);'>" + c.status + "</strong></div>" +
        "<div><span style='color:var(--text-dim); font-size:12px;'>THREAT PRIORITY:</span><br><span class='tag " + c.priority + "'>" + c.priority + "</span></div>" +
        "<div><span style='color:var(--text-dim); font-size:12px;'>EVIDENCE WEIGHT:</span><br><strong>" + d.evidence_score + " (" + d.evidence_rating + ")</strong></div>" +
      "</div>" +

      "<div style='margin-bottom:12px;'>" +
        "<span style='color:var(--text-dim); font-size:12px;'>KNOWN NETWORK ASSOCIATES:</span><br>" +
        "<div style='margin-top:4px;'>" + associatesHtml + "</div>" +
      "</div>" +

      "<div>" +
        "<span style='color:var(--text-dim); font-size:12px;'>FORENSIC EVIDENCE REGISTER:</span>" +
        "<table class='data-table' style='margin-top:6px;'>" +
          "<thead><tr><th>Evidence Item</th><th>Forensic Strength</th><th>Lab Time</th></tr></thead>" +
          "<tbody>" + evidenceRows + "</tbody>" +
        "</table>" +
      "</div>" +
    "</div>";

  $("dossier-modal").style.display = "flex";
}

function closeDossier() {
  $("dossier-modal").style.display = "none";
}

// Initial boot
document.addEventListener("DOMContentLoaded", function () {
  loadBoard();
  updateTelemetry();
});
