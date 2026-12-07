(function () {
  var raw = document.getElementById("portfolio-data");
  if (!raw) return;
  var DATA = JSON.parse(raw.textContent);
  var state = {
    tab: "gates",
    scope: "all",
    mineOnly: false,
    query: "",
    selectedKey: null,
    ruling: "approve",
    note: ""
  };

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function shQuote(s) {
    return "'" + String(s).replace(/'/g, "'\"'\"'") + "'";
  }

  function itemKey(it) {
    return it.state_file + "::" + it.id;
  }

  function isMine(owner) {
    var o = String(owner || "").toLowerCase();
    return o === "" || o.indexOf("owner") !== -1 || o.indexOf("human") !== -1 || o.indexOf("user") !== -1;
  }

  function matchesFilter(it) {
    if (state.scope !== "all" && it.scope !== state.scope) return false;
    if (state.mineOnly && !isMine(it.owner)) return false;
    if (state.query) {
      var hay = [it.label, it.id, it.programme, it.owner, it.scope, it.sub, it.note].join(" ").toLowerCase();
      if (hay.indexOf(state.query) === -1) return false;
    }
    return true;
  }

  function matchesProg(p) {
    if (state.scope !== "all" && p.scope !== state.scope) return false;
    if (state.query) {
      var hay = [p.title, p.scope, p.relative_path].join(" ").toLowerCase();
      if (hay.indexOf(state.query) === -1) return false;
    }
    return true;
  }

  function decideCmd(it) {
    var cmd = "python3 scripts/b_graph.py decide " + shQuote(it.state_file) + " " + it.id + " --ruling " + state.ruling + " --actor owner";
    if (state.note.trim()) cmd += " --note " + shQuote(state.note.trim());
    return cmd;
  }

  function copyText(text, btn) {
    function done() {
      var old = btn.textContent;
      btn.textContent = "Copied";
      setTimeout(function () { btn.textContent = old; }, 1200);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(done);
    } else {
      var ta = document.createElement("textarea");
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand("copy"); } catch (e) {}
      document.body.removeChild(ta);
      done();
    }
  }

  function renderGates() {
    var listEl = document.getElementById("gate-list");
    var countEl = document.getElementById("gate-list-count");
    var inspEl = document.getElementById("gate-inspector");
    var items = DATA.gates.filter(matchesFilter);
    countEl.textContent = items.length + " open";
    if (!items.length) {
      listEl.innerHTML = '<li class="empty">No open gates match the current filters.</li>';
      inspEl.innerHTML = '<div class="empty">Select a gate to inspect evidence and stage a ruling.</div>';
      return;
    }
    var selected = items.find(function (x) { return itemKey(x) === state.selectedKey; }) || items[0];
    state.selectedKey = itemKey(selected);

    listEl.innerHTML = items.map(function (it) {
      var cur = itemKey(it) === state.selectedKey ? ' aria-current="true"' : "";
      var crit = it.is_critical ? '<span class="tag t-crit">critical</span>' : "";
      var unlock = '<span class="unlock-num num">+' + it.downstream_count + '</span>';
      return (
        '<li><button type="button" class="gate-row"' + cur + ' data-key="' + esc(itemKey(it)) + '">' +
        '<div class="row-top"><span class="row-title-wrap"><span class="sel-dot"></span><span class="row-title">' + esc(it.label) + '</span></span>' + unlock + '</div>' +
        '<div class="row-meta">' +
        '<span class="tag t-scope">' + esc(it.scope) + '</span>' +
        crit +
        '<span>' + esc(it.programme) + '</span>' +
        (it.owner ? '<span>' + esc(it.owner) + '</span>' : "") +
        '</div></button></li>'
      );
    }).join("");

    listEl.querySelectorAll(".gate-row").forEach(function (btn) {
      btn.addEventListener("click", function () {
        state.selectedKey = btn.getAttribute("data-key");
        state.ruling = "approve";
        state.note = "";
        renderGates();
      });
    });

    var cmd = decideCmd(selected);
    var frontCmd = "b graph frontier " + shQuote(selected.state_file);
    var noteHtml = selected.note
      ? '<div class="note-quote">' + esc(selected.note) + '</div>'
      : "";
    inspEl.innerHTML =
      '<div class="inspector-body">' +
      '<div>' +
      '<div class="status-line">' +
      '<span class="tag t-scope">' + esc(selected.scope) + '</span>' +
      '<span class="tag t-gate">open gate</span>' +
      (selected.is_critical ? '<span class="tag t-crit">critical path</span>' : "") +
      '</div>' +
      '<h2 class="insp-title">' + esc(selected.label) + '</h2>' +
      '<p class="insp-sub">' + esc(selected.programme) + (selected.sub ? " · " + esc(selected.sub) : "") + '</p>' +
      '</div>' +
      '<div class="kv-grid">' +
      '<div><span class="kv-lbl">Node</span><span class="kv-val mono">' + esc(selected.id) + '</span></div>' +
      '<div><span class="kv-lbl">Owner</span><span class="kv-val">' + esc(selected.owner || "Unassigned") + '</span></div>' +
      '<div><span class="kv-lbl">Unlocks</span><span class="kv-val num">+' + selected.downstream_count + ' downstream nodes</span></div>' +
      '<div><span class="kv-lbl">Stage</span><span class="kv-val">' + esc(selected.stage || "Root") + '</span></div>' +
      '<div style="grid-column:1/-1"><span class="kv-lbl">State file</span><span class="kv-val mono">' + esc(selected.relative_path) + '</span></div>' +
      '</div>' +
      noteHtml +
      '<div class="ruling-section">' +
      '<span class="kv-lbl">Stage ruling</span>' +
      '<div class="ruling-bar">' +
      ["approve", "hold", "rework"].map(function (r) {
        var lbl = r.charAt(0).toUpperCase() + r.slice(1);
        return '<button type="button" class="ruling-btn" data-ruling="' + r + '" aria-pressed="' + (state.ruling === r) + '">' + lbl + '</button>';
      }).join("") +
      '</div>' +
      '<input id="ruling-note" class="note-input" type="text" placeholder="Optional ruling note" value="' + esc(state.note) + '">' +
      '</div>' +
      '<div class="action-foot">' +
      '<button type="button" class="copy-btn primary" id="copy-decide">Copy ruling CLI</button>' +
      '<button type="button" class="copy-btn" id="copy-front">Copy frontier CLI</button>' +
      '</div>' +
      '<details class="cli-fold">' +
      '<summary>Inspect CLI command</summary>' +
      '<pre class="cmd-code" id="decide-cmd">' + esc(cmd) + '</pre>' +
      '</details>' +
      '</div>';

    inspEl.querySelectorAll(".ruling-btn").forEach(function (b) {
      b.addEventListener("click", function () {
        state.ruling = b.getAttribute("data-ruling");
        renderGates();
      });
    });
    var noteInput = document.getElementById("ruling-note");
    if (noteInput) {
      noteInput.addEventListener("input", function () {
        state.note = noteInput.value;
        var out = document.getElementById("decide-cmd");
        if (out) out.textContent = decideCmd(selected);
      });
    }
    var cd = document.getElementById("copy-decide");
    if (cd) cd.addEventListener("click", function () { copyText(decideCmd(selected), cd); });
    var cf = document.getElementById("copy-front");
    if (cf) cf.addEventListener("click", function () { copyText(frontCmd, cf); });
  }

  function renderDrift() {
    var body = document.getElementById("drift-tbody");
    var items = DATA.running.concat(DATA.stale).filter(matchesFilter);
    if (!items.length) {
      body.innerHTML = '<tr><td colspan="5" class="empty">No stale hashes or active worker leases match the current filters.</td></tr>';
      return;
    }
    body.innerHTML = items.map(function (it, idx) {
      return (
        '<tr>' +
        '<td><strong>' + esc(it.label) + '</strong><div class="row-meta" style="padding-left:0"><span class="mono">' + esc(it.id) + '</span>' +
        (it.owner ? '<span>' + esc(it.owner) + '</span>' : "") + '</div></td>' +
        '<td><span class="tag t-scope">' + esc(it.scope) + '</span> ' + esc(it.programme) + '</td>' +
        '<td><span class="tag t-' + esc(it.status) + '">' + esc(it.status) + '</span></td>' +
        '<td class="num">+' + it.downstream_count + '</td>' +
        '<td><button type="button" class="copy-btn drift-copy" data-idx="' + idx + '">Copy CLI</button></td>' +
        '</tr>'
      );
    }).join("");
    body.querySelectorAll(".drift-copy").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var it = items[Number(btn.getAttribute("data-idx"))];
        var cmd = it.status === "stale"
          ? "b graph check " + shQuote(it.state_file)
          : "b graph frontier " + shQuote(it.state_file);
        copyText(cmd, btn);
      });
    });
  }

  function renderProgrammes() {
    var body = document.getElementById("prog-tbody");
    var progs = DATA.programmes.filter(matchesProg);
    if (!progs.length) {
      body.innerHTML = '<tr><td colspan="5" class="empty">No active programmes match the current filters.</td></tr>';
    } else {
      body.innerHTML = progs.map(function (p, idx) {
        var pct = p.total ? Math.round((p.done / p.total) * 100) : 0;
        var marks = [];
        if (p.gates) marks.push('<span class="tag t-gate">' + p.gates + ' gate' + (p.gates === 1 ? "" : "s") + '</span>');
        if (p.stale) marks.push('<span class="tag t-stale">' + p.stale + ' stale</span>');
        if (p.running) marks.push('<span class="tag t-running">' + p.running + ' active</span>');
        if (!marks.length) marks.push('<span class="tag t-ok">clear</span>');
        return (
          '<tr>' +
          '<td><strong>' + esc(p.title) + '</strong><div class="row-meta mono" style="padding-left:0">' + esc(p.relative_path) + '</div></td>' +
          '<td><span class="tag t-scope">' + esc(p.scope) + '</span></td>' +
          '<td class="num"><span class="prog-bar"><span class="prog-fill" style="width:' + pct + '%"></span></span>' + p.done + '/' + p.total + '</td>' +
          '<td>' + marks.join(" · ") + '</td>' +
          '<td><button type="button" class="copy-btn prog-copy" data-idx="' + idx + '">Copy render</button></td>' +
          '</tr>'
        );
      }).join("");
      body.querySelectorAll(".prog-copy").forEach(function (btn) {
        btn.addEventListener("click", function () {
          var p = progs[Number(btn.getAttribute("data-idx"))];
          copyText("b graph render " + shQuote(p.state_file), btn);
        });
      });
    }

    var doneFold = document.getElementById("done-fold");
    var doneBody = document.getElementById("done-tbody");
    var doneProgs = (DATA.completed_programmes || []).filter(matchesProg);
    if (!doneProgs.length) {
      doneFold.classList.add("hidden");
    } else {
      doneFold.classList.remove("hidden");
      doneFold.querySelector("summary").textContent = "Completed programmes (" + doneProgs.length + ")";
      doneBody.innerHTML = doneProgs.map(function (p) {
        return (
          '<tr>' +
          '<td><strong>' + esc(p.title) + '</strong><div class="row-meta mono" style="padding-left:0">' + esc(p.relative_path) + '</div></td>' +
          '<td><span class="tag t-scope">' + esc(p.scope) + '</span></td>' +
          '<td class="num">' + p.done + '/' + p.total + '</td>' +
          '</tr>'
        );
      }).join("");
    }
  }

  function renderAll() {
    document.querySelectorAll(".tab-btn").forEach(function (b) {
      b.setAttribute("aria-selected", String(b.getAttribute("data-tab") === state.tab));
    });
    document.getElementById("panel-gates").classList.toggle("hidden", state.tab !== "gates");
    document.getElementById("panel-drift").classList.toggle("hidden", state.tab !== "drift");
    document.getElementById("panel-progs").classList.toggle("hidden", state.tab !== "progs");
    document.querySelectorAll("[data-scope]").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-scope") === state.scope));
    });
    var mineBtn = document.getElementById("mine-toggle");
    if (mineBtn) mineBtn.setAttribute("aria-pressed", String(state.mineOnly));
    renderGates();
    renderDrift();
    renderProgrammes();
  }

  document.querySelectorAll(".tab-btn").forEach(function (b) {
    b.addEventListener("click", function () {
      state.tab = b.getAttribute("data-tab");
      renderAll();
    });
  });
  document.querySelectorAll("[data-scope]").forEach(function (b) {
    b.addEventListener("click", function () {
      state.scope = b.getAttribute("data-scope");
      renderAll();
    });
  });
  var mineBtn = document.getElementById("mine-toggle");
  if (mineBtn) {
    mineBtn.addEventListener("click", function () {
      state.mineOnly = !state.mineOnly;
      renderAll();
    });
  }
  var search = document.getElementById("search-input");
  if (search) {
    search.addEventListener("input", function () {
      state.query = search.value.trim().toLowerCase();
      renderAll();
    });
  }

  renderAll();
})();
