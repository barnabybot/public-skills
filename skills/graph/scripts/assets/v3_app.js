(function() {
  const DATA = window.GRAPH_DATA;
  const NODES = DATA.nodes || {};
  const STAGES = DATA.stages || [];
  const EDGES = DATA.edges || [];
  const EVENTS = DATA.events || [];
  const STATE_NAME = DATA.state_name || 'programme.state.yaml';

  let activeView = DATA.default_view || 'dag';
  let activeFilter = 'all';
  let searchQuery = '';
  let selectedId = pickDefaultNode();
  let hoveredId = null;
  let edgeMode = 'all';
  let showCritical = true;
  let focusCone = false;
  let simStale = false;
  let simSlip = false;
  let replayIdx = EVENTS.length;
  const collapsedStages = new Set();
  const collapsedBranches = new Set();
  const stagedDecisions = new Map();

  Object.values(NODES).forEach(n => {
    if (n.children && n.children.length && n.collapsed !== false) collapsedBranches.add(n.id);
  });

  function pickDefaultNode() {
    const vals = Object.values(NODES);
    if (!vals.length) return null;
    for (const st of ['running', 'gate', 'stale', 'fail']) {
      const hit = vals.find(n => (n.effective_status || n.status) === st);
      if (hit) return hit.id;
    }
    const front = vals.find(n => n.is_frontier);
    if (front) return front.id;
    const crit = vals.filter(n => n.is_critical).sort((a, b) => (b.depth || 0) - (a.depth || 0))[0];
    return crit ? crit.id : vals[0].id;
  }

  function esc(s) {
    return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function svgChevron(open) {
    const d = open ? 'M6 9l6 6 6-6' : 'M9 6l6 6-6 6';
    return `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${d}"/></svg>`;
  }

  function statusAtReplay(nid) {
    const nd = NODES[nid];
    if (!nd) return 'queue';
    if (replayIdx >= EVENTS.length || !EVENTS.length) return nd.effective_status || nd.status;
    let st = null;
    for (let i = 0; i <= replayIdx && i < EVENTS.length; i++) {
      if (EVENTS[i].node === nid) st = EVENTS[i].to;
    }
    return st || 'queue';
  }

  function getCone(id) {
    const up = new Set();
    const down = new Set();
    if (!id || !NODES[id]) return { up, down };
    const uStack = [...(NODES[id].dependencies || [])];
    while (uStack.length) {
      const cur = uStack.pop();
      if (NODES[cur] && !up.has(cur)) {
        up.add(cur);
        (NODES[cur].dependencies || []).forEach(d => uStack.push(d));
      }
    }
    const dStack = [...(NODES[id].dependents || [])];
    while (dStack.length) {
      const cur = dStack.pop();
      if (NODES[cur] && !down.has(cur)) {
        down.add(cur);
        (NODES[cur].dependents || []).forEach(d => dStack.push(d));
      }
    }
    return { up, down };
  }

  function simAffectedSet() {
    if (!selectedId || !NODES[selectedId]) return new Set();
    const s = new Set([selectedId]);
    getCone(selectedId).down.forEach(d => s.add(d));
    return s;
  }

  function effectiveStatus(nid) {
    if (simStale && simAffectedSet().has(nid)) return 'stale';
    return statusAtReplay(nid);
  }

  function spanCols(nd, rowLen) {
    if (rowLen === 1) {
      if (nd.span === 'full') return 12;
      if (nd.span === 'wide') return 10;
      if (nd.span === 'mid') return 8;
      return 7;
    }
    return Math.max(3, Math.floor(12 / rowLen));
  }

  function matchesFilter(nd) {
    const st = effectiveStatus(nd.id);
    if (focusCone && selectedId) {
      const cone = getCone(selectedId);
      if (nd.id !== selectedId && !cone.up.has(nd.id) && !cone.down.has(nd.id)) return false;
    }
    if (activeFilter === 'frontier') {
      if (!nd.is_frontier) return false;
    } else if (activeFilter !== 'all' && st !== activeFilter) {
      return false;
    }
    if (searchQuery) {
      const acc = Array.isArray(nd.acceptance) ? nd.acceptance.join(' ') : (nd.acceptance || '');
      const tch = Array.isArray(nd.touches) ? nd.touches.join(' ') : '';
      const hay = `${nd.id} ${nd.label} ${nd.sub || ''} ${nd.note || ''} ${nd.owner || ''} ${acc} ${nd.spec || ''} ${tch}`.toLowerCase();
      return hay.includes(searchQuery);
    }
    return true;
  }

  function updateBanner() {
    const b = document.getElementById('sim-banner');
    const txt = document.getElementById('sim-text');
    const met = document.getElementById('sim-metric');
    if (!b || !txt || !met) return;
    b.className = 'banner-note';
    const aff = simAffectedSet();
    const maxD = Math.max(0, ...Object.values(NODES).map(n => Number(n.depth || 0)));
    const critCount = Object.values(NODES).filter(n => n.is_critical).length;
    if (simStale && selectedId) {
      b.classList.add('alert-err');
      txt.innerHTML = `<strong>Transitive stale simulation:</strong> modifying inputs on <strong>${esc(selectedId)}</strong> invalidates <strong>${aff.size} node${aff.size === 1 ? '' : 's'}</strong> downstream until re-verified.`;
      met.textContent = `${aff.size} stale`;
    } else if (simSlip && selectedId) {
      b.classList.add('alert-warn');
      txt.innerHTML = `<strong>What-if slip (+14d):</strong> a delay on <strong>${esc(selectedId)}</strong> cascades across <strong>${aff.size} node${aff.size === 1 ? '' : 's'}</strong> in its downstream cone.`;
      met.textContent = `${aff.size} impacted (+14d)`;
    } else if (focusCone && selectedId) {
      const cone = getCone(selectedId);
      txt.innerHTML = `<strong>Focus cone on ${esc(selectedId)}:</strong> isolating ${cone.up.size} upstream prerequisite${cone.up.size === 1 ? '' : 's'} and ${cone.down.size} downstream dependent${cone.down.size === 1 ? '' : 's'}.`;
      met.textContent = `Up ${cone.up.size} · Down ${cone.down.size}`;
    } else {
      txt.innerHTML = `Critical path ${showCritical ? 'active' : 'hidden'}: ${critCount} node${critCount === 1 ? '' : 's'} across ${maxD + 1} topological layer${maxD === 0 ? '' : 's'}. Click any node to inspect its 3-tier verification ladder and blast radius.`;
      met.textContent = `CPM depth: ${maxD + 1} layers`;
    }
  }

  function renderNodeCard(nd, rowLen, isChild, inDag) {
    const hasKids = nd.children && nd.children.length > 0;
    const isFolded = hasKids && collapsedBranches.has(nd.id);
    const cols = isChild ? Math.max(6, Math.floor(12 / rowLen)) : spanCols(nd, rowLen);
    const kidList = hasKids ? nd.children.flat() : [];
    const kidDone = kidList.filter(k => effectiveStatus(k.id) === 'done').length;
    const effSt = effectiveStatus(nd.id);
    const staged = stagedDecisions.get(nd.id);
    const isFront = Boolean(nd.is_frontier && effSt !== 'done' && !simStale && replayIdx >= EVENTS.length);
    const isSlipped = simSlip && simAffectedSet().has(nd.id);
    const badges = [];
    if (staged) badges.push(`<span class="badge badge-st-done">staged: ${esc(staged.ruling)}</span>`);
    else badges.push(`<span class="badge badge-st-${esc(effSt)}">${esc(effSt)}</span>`);
    if (isFront) badges.push(`<span class="badge badge-frontier">frontier</span>`);
    if (nd.executor) badges.push(`<span class="badge">${esc(nd.executor)}</span>`);
    if (hasKids && !inDag) {
      const lbl = isFolded ? `+${kidList.length} (${kidDone}/${kidList.length})` : `fold ${kidList.length}`;
      badges.push(`<button type="button" class="badge badge-branch" data-toggle-branch="${esc(nd.id)}">${lbl}</button>`);
    }
    let drawerHtml = '';
    if (hasKids && !isFolded && !inDag) {
      const childRowsHtml = nd.children.map(crow =>
        `<div class="node-row">${crow.map(c => renderNodeCard(NODES[c.id] || c, crow.length, true, false)).join('')}</div>`
      ).join('');
      drawerHtml = `<div class="branch-drawer">
        <div class="branch-drawer-hdr">
          <span>${esc(nd.branch_label || (nd.id + ' Sub-Branch'))}</span>
          <button type="button" class="ctrl-btn" data-toggle-branch="${esc(nd.id)}">Fold</button>
        </div>
        ${childRowsHtml}
      </div>`;
    }
    const rightTag = isSlipped ? '+14d' : (nd.downstream_count > 0 ? `out ${nd.downstream_count}` : 'leaf');
    const dimCls = matchesFilter(nd) ? '' : 'dimmed';
    const critCls = showCritical && nd.is_critical ? 'crit-ring' : '';
    const card = `<article class="node-card st-${esc(effSt)} ${critCls} ${selectedId === nd.id ? 'selected' : ''}" id="card-${esc(nd.id)}" data-select-node="${esc(nd.id)}">
      <div class="node-top">
        <div class="node-badges">${badges.join('')}</div>
        <span class="mono num" style="font-size:10.5px;color:var(--g-faint)">${esc(rightTag)}</span>
      </div>
      <div class="node-label" title="${esc(nd.label)}">${esc(nd.label)}</div>
      ${nd.sub ? `<div class="node-sub" title="${esc(nd.sub)}">${esc(nd.sub)}</div>` : ''}
      <div class="node-foot">
        <span class="mono">${esc(nd.id)}</span>
        ${nd.owner ? `<span>${esc(nd.owner)}</span>` : ''}
      </div>
    </article>`;
    if (inDag) return `<div class="dag-item ${dimCls}" data-node-id="${esc(nd.id)}">${card}</div>`;
    return `<div class="node-wrap ${dimCls}" id="wrap-${esc(nd.id)}" data-node-id="${esc(nd.id)}" style="grid-column: span ${cols}">${card}${drawerHtml}</div>`;
  }

  function renderStages(board) {
    const html = STAGES.map((st, idx) => {
      const isCollapsed = collapsedStages.has(idx);
      const doneCnt = st.node_ids.filter(id => effectiveStatus(id) === 'done').length;
      const pct = st.total ? Math.round((doneCnt / st.total) * 100) : 0;
      const bodyHtml = isCollapsed
        ? `<div class="stage-collapsed-pill" id="stage-pill-${idx}" data-toggle-stage="${idx}">
             <span><b>${esc(st.title)}</b> — ${doneCnt}/${st.total} done (${pct}%)</span>
             <span class="badge">Expand</span>
           </div>`
        : `<div class="stage-rows">
             ${st.rows.map(row => `<div class="node-row">${row.map(nid => renderNodeCard(NODES[nid], row.length, false, false)).join('')}</div>`).join('')}
           </div>`;
      return `<section class="stage-block" data-stage-idx="${idx}">
        <div class="stage-gutter" data-toggle-stage="${idx}">
          <div class="stage-title">${svgChevron(!isCollapsed)}<span>${esc(st.short_title)}</span></div>
          <div class="stage-meta">${doneCnt}/${st.total} done (${pct}%)</div>
          <div class="stage-bar-track"><div class="stage-bar-fill" style="width:${pct}%"></div></div>
        </div>
        ${bodyHtml}
      </section>`;
    }).join('');
    board.innerHTML = `<svg class="edge-layer" id="edge-layer"></svg>` + html;
    requestAnimationFrame(drawEdges);
  }

  function renderDagLayers(board) {
    const byDepth = new Map();
    Object.values(NODES).forEach(nd => {
      const d = Number(nd.depth || 0);
      if (!byDepth.has(d)) byDepth.set(d, []);
      byDepth.get(d).push(nd);
    });
    const layers = [...byDepth.keys()].sort((a, b) => a - b);
    const colsHtml = layers.map(d => {
      const list = byDepth.get(d);
      return `<div class="dag-col">
        <div class="dag-col-hdr"><span>Layer ${d}</span><span class="num">${list.length}</span></div>
        ${list.map(nd => renderNodeCard(nd, 1, false, true)).join('')}
      </div>`;
    }).join('');
    board.innerHTML = `<svg class="edge-layer" id="edge-layer"></svg><div class="dag-layers" style="--layer-cols:${layers.length}">${colsHtml}</div>`;
    requestAnimationFrame(drawEdges);
  }

  function renderLedger(board) {
    const rows = Object.values(NODES).filter(matchesFilter);
    if (!rows.length) {
      board.innerHTML = `<div style="padding:24px;text-align:center;color:var(--g-muted)">No nodes match the active filter.</div>`;
      return;
    }
    const trHtml = rows.map(nd => {
      const st = effectiveStatus(nd.id);
      const staged = stagedDecisions.get(nd.id);
      return `<tr class="${selectedId === nd.id ? 'selected' : ''}" data-select-node="${esc(nd.id)}">
        <td><code>${esc(nd.id)}</code></td>
        <td><strong>${esc(nd.label)}</strong>${nd.sub ? `<div class="cell-sub">${esc(nd.sub)}</div>` : ''}</td>
        <td><span class="badge badge-st-${esc(st)}">${esc(staged ? 'staged:' + staged.ruling : st)}</span></td>
        <td>${esc(nd.executor || nd.owner || 'unassigned')}</td>
        <td><code>L${nd.depth || 0}${nd.is_critical ? ' · CPM' : ''}</code></td>
        <td><code>${nd.downstream_count || 0}</code></td>
      </tr>`;
    }).join('');
    board.innerHTML = `<div class="ledger-wrap"><table class="ledger-tbl">
      <thead><tr><th>ID</th><th>Node</th><th>Status</th><th>Executor / Owner</th><th>Layer</th><th>Unlocks</th></tr></thead>
      <tbody>${trHtml}</tbody>
    </table></div>`;
  }

  function renderBoard() {
    const board = document.getElementById('graph-board');
    if (!board) return;
    if (activeView === 'dag') renderDagLayers(board);
    else if (activeView === 'ledger') renderLedger(board);
    else renderStages(board);
    updateBanner();
  }

  function drawEdges() {
    insp.drawEdges({
      activeView, edgeMode, hoveredId, selectedId, showCritical, focusCone, simStale, simSlip, collapsedStages,
      aff: simAffectedSet()
    });
  }

  const insp = window.__GRAPH_INSPECTOR({
    NODES, EDGES, EVENTS, STATE_NAME, esc, effectiveStatus, getCone, stagedDecisions,
    onStateChange: () => { renderBoard(); insp.renderInspector(selectedId, selectNode); }
  });

  function selectNode(id) {
    selectedId = id || pickDefaultNode();
    renderBoard();
    insp.renderInspector(selectedId, selectNode);
  }

  document.addEventListener('click', e => {
    const viewBtn = e.target.closest('[data-view]');
    if (viewBtn) {
      activeView = viewBtn.getAttribute('data-view');
      document.querySelectorAll('[data-view]').forEach(b => b.classList.toggle('active', b === viewBtn));
      renderBoard();
      return;
    }
    const fBtn = e.target.closest('[data-filter]');
    if (fBtn) {
      activeFilter = fBtn.getAttribute('data-filter');
      document.querySelectorAll('[data-filter]').forEach(b => b.classList.toggle('active', b === fBtn));
      renderBoard();
      return;
    }
    const brBtn = e.target.closest('[data-toggle-branch]');
    if (brBtn) {
      e.stopPropagation();
      const bid = brBtn.getAttribute('data-toggle-branch');
      if (collapsedBranches.has(bid)) collapsedBranches.delete(bid);
      else collapsedBranches.add(bid);
      renderBoard();
      return;
    }
    const stEl = e.target.closest('[data-toggle-stage]');
    if (stEl) {
      const idx = Number(stEl.getAttribute('data-toggle-stage'));
      if (collapsedStages.has(idx)) collapsedStages.delete(idx);
      else collapsedStages.add(idx);
      renderBoard();
      return;
    }
    const selEl = e.target.closest('[data-select-node]');
    if (selEl) {
      selectNode(selEl.getAttribute('data-select-node'));
    }
  });

  document.addEventListener('mouseover', e => {
    const card = e.target.closest('.node-card');
    const nid = card ? card.getAttribute('data-select-node') : null;
    if (nid !== hoveredId) {
      hoveredId = nid;
      drawEdges();
    }
  });

  const sInp = document.getElementById('search-input');
  if (sInp) sInp.addEventListener('input', () => { searchQuery = sInp.value.trim().toLowerCase(); renderBoard(); });
  const btnCrit = document.getElementById('btn-crit');
  if (btnCrit) btnCrit.onclick = () => { showCritical = !showCritical; btnCrit.setAttribute('aria-pressed', String(showCritical)); renderBoard(); };
  const btnCone = document.getElementById('btn-cone');
  if (btnCone) btnCone.onclick = () => { focusCone = !focusCone; btnCone.setAttribute('aria-pressed', String(focusCone)); renderBoard(); };
  const btnStale = document.getElementById('btn-sim-stale');
  if (btnStale) btnStale.onclick = () => {
    simStale = !simStale;
    if (simStale) { simSlip = false; if (btnSlip) btnSlip.setAttribute('aria-pressed', 'false'); }
    btnStale.setAttribute('aria-pressed', String(simStale));
    renderBoard();
    insp.renderInspector(selectedId, selectNode);
  };
  const btnSlip = document.getElementById('btn-sim-slip');
  if (btnSlip) btnSlip.onclick = () => {
    simSlip = !simSlip;
    if (simSlip) { simStale = false; if (btnStale) btnStale.setAttribute('aria-pressed', 'false'); }
    btnSlip.setAttribute('aria-pressed', String(simSlip));
    renderBoard();
    insp.renderInspector(selectedId, selectNode);
  };
  const btnFold = document.getElementById('btn-fold-done');
  if (btnFold) btnFold.onclick = () => {
    STAGES.forEach((st, idx) => {
      if (st.total > 0 && st.node_ids.every(id => effectiveStatus(id) === 'done')) collapsedStages.add(idx);
    });
    renderBoard();
  };
  const btnExp = document.getElementById('btn-expand-all');
  if (btnExp) btnExp.onclick = () => { collapsedStages.clear(); collapsedBranches.clear(); renderBoard(); };
  const btnEdge = document.getElementById('btn-edge-mode');
  if (btnEdge) btnEdge.onclick = () => {
    edgeMode = edgeMode === 'all' ? 'focus' : 'all';
    btnEdge.textContent = edgeMode === 'all' ? 'Edges: All' : 'Edges: Focus';
    drawEdges();
  };
  const btnCopy = document.getElementById('btn-copy-patch');
  if (btnCopy) btnCopy.onclick = () => {
    const text = (document.getElementById('patch-cmd') || {}).textContent || '';
    if (navigator.clipboard && text) navigator.clipboard.writeText(text);
    btnCopy.textContent = 'Copied';
    setTimeout(() => { btnCopy.textContent = 'Copy Apply Command'; }, 1200);
  };
  const btnClear = document.getElementById('btn-clear-patch');
  if (btnClear) btnClear.onclick = () => { stagedDecisions.clear(); insp.updatePatchBar(); selectNode(selectedId); };

  window.addEventListener('resize', () => requestAnimationFrame(drawEdges));
  insp.initReplay(idx => { replayIdx = idx; });
  renderBoard();
  insp.renderInspector(selectedId, selectNode);
})();
