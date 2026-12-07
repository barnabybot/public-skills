window.__GRAPH_INSPECTOR = function(ctx) {
  const { NODES, EDGES, EVENTS, STATE_NAME, esc, effectiveStatus, getCone, stagedDecisions, onStateChange } = ctx;

  function updatePatchBar() {
    const bar = document.getElementById('patch-bar');
    if (!bar) return;
    if (!stagedDecisions.size) {
      bar.style.display = 'none';
      return;
    }
    bar.style.display = 'flex';
    document.getElementById('staged-count').textContent = String(stagedDecisions.size);
    const cmds = [];
    stagedDecisions.forEach((d, id) => {
      const noteArg = d.note ? ` --note ${JSON.stringify(d.note)}` : '';
      cmds.push(`python3 scripts/b_graph.py decide ${JSON.stringify(STATE_NAME)} ${id} --ruling ${d.ruling} --actor owner${noteArg}`);
    });
    document.getElementById('patch-cmd').textContent = cmds.join(' && ');
  }

  function buildChecks(nd, st) {
    const out = [];
    const results = Array.isArray(nd.verify_results) ? nd.verify_results : [];
    if (results.length) {
      results.forEach(r => {
        out.push({
          tier: r.tier || r.kind || 'Check',
          state: r.state || 'wait',
          desc: r.desc || r.message || ''
        });
      });
      return out;
    }
    (nd.verify || []).forEach((v, idx) => {
      const kind = String(v.kind || 'script');
      const tier = v.tier || (kind === 'script' ? '1 · Script' : (kind === 'reference' ? '2 · Reference' : (kind === 'judge' ? '3 · Judge' : kind)));
      const state = v.result || (st === 'done' ? 'pass' : (st === 'fail' ? 'fail' : 'wait'));
      const desc = v.desc || v.cmd || v.rubric || `Check ${idx + 1}`;
      out.push({ tier, state, desc });
    });
    if (st === 'gate') {
      out.push({ tier: 'Human Gate', state: 'wait', desc: nd.note || 'Requires explicit human GO via b graph decide.' });
    }
    if (!out.length && Array.isArray(nd.acceptance) && nd.acceptance.length) {
      nd.acceptance.forEach(a => out.push({ tier: 'Acceptance', state: st === 'done' ? 'pass' : 'wait', desc: a }));
    }
    return out;
  }

  function dispatchCmd(nd, st) {
    if (st === 'gate') {
      return `python3 scripts/b_graph.py decide ${STATE_NAME} ${nd.id} --ruling approve --actor owner --note "Approved"`;
    }
    if (nd.executor === 'judge') {
      return `b graph workflow judge-packet ${STATE_NAME} ${nd.id} --json`;
    }
    if (nd.verify && nd.verify.length) {
      return `b graph workflow verify ${STATE_NAME} ${nd.id} --json`;
    }
    return `b graph claim ${STATE_NAME} ${nd.id} --worker agent --ttl 45`;
  }

  function renderInspector(id, selectNode) {
    const insp = document.getElementById('inspector');
    if (!insp) return;
    const targetId = (id && NODES[id]) ? id : Object.keys(NODES)[0];
    if (!targetId || !NODES[targetId]) {
      insp.innerHTML = `<div class="dag-hdr"><span>Node inspector</span></div><div class="insp-body"><p class="insp-sub">No nodes loaded.</p></div>`;
      return;
    }
    const nd = NODES[targetId];
    const st = effectiveStatus(targetId);
    const cone = getCone(targetId);
    const deps = [...cone.up].map(d => `<span class="chip" data-select-node="${esc(d)}">${esc(d)} (${esc(effectiveStatus(d))})</span>`).join('');
    const outs = [...cone.down].map(d => `<span class="chip" data-select-node="${esc(d)}">${esc(d)} (${esc(effectiveStatus(d))})</span>`).join('');
    const touches = (nd.touches && nd.touches.length) ? nd.touches.join(', ') : (nd.output || 'None declared');
    const leaseText = nd.lease && nd.lease.worker
      ? `Claimed · ${nd.lease.worker} (TTL ${nd.lease.ttl_min || 45}m)`
      : (st === 'done' ? 'Closed' : (st === 'gate' ? 'Awaiting human GO' : 'Unclaimed'));
    const retryText = nd.retries ? ` · Retries ${nd.retries}/${nd.max_retries || 2}` : '';
    const checks = buildChecks(nd, st);
    const verHtml = checks.length
      ? `<ul class="verify-list">${checks.map(c => {
          const cls = c.state === 'pass' ? 'badge-pass' : ((c.state === 'fail' || c.state === 'warn') ? 'badge-fail' : 'badge-wait');
          return `<li class="verify-item"><div class="verify-row"><span>${esc(c.tier)}</span><span class="badge ${cls}">${esc(c.state)}</span></div><div class="verify-desc">${esc(c.desc)}</div></li>`;
        }).join('')}</ul>`
      : `<div class="insp-sub">No executable verification checks declared yet.</div>`;

    const staged = stagedDecisions.get(targetId);
    const gateBlock = st === 'gate'
      ? `<div class="insp-decision">
           <div class="sec-h" style="margin:0">Stage Human Gate Ruling (${cone.down.size} downstream)</div>
           <input type="text" id="dec-note-input" placeholder="Decision note or condition" value="${esc(staged ? staged.note : '')}">
           <div class="dec-row">
             <button type="button" class="ctrl-btn" aria-pressed="true" data-stage-ruling="approve">Stage GO</button>
             <button type="button" class="ctrl-btn" data-stage-ruling="hold">Stage Hold</button>
             <button type="button" class="ctrl-btn" data-stage-ruling="rework">Request Rework</button>
           </div>
         </div>`
      : '';

    const nodeEvents = EVENTS.filter(ev => ev.node === targetId).slice(-5).reverse();
    const evHtml = nodeEvents.length
      ? nodeEvents.map(ev => `<div style="margin-top:4px;font-size:11.5px"><code>${esc(ev.ts || '')}</code> ${esc(ev.from || 'init')} -> <b>${esc(ev.to)}</b> (${esc(ev.actor || '')})</div>`).join('')
      : '';

    insp.innerHTML = `
      <div class="dag-hdr">
        <span>Node inspector</span>
        <span class="mono">${esc(nd.id)} · L${nd.depth || 0}</span>
      </div>
      <div class="insp-body">
        <div class="insp-head">
          <span class="badge badge-st-${esc(st)}">${esc(st)}</span>
          ${nd.executor ? `<span class="badge">${esc(nd.executor)}</span>` : ''}
          ${nd.is_critical ? '<span class="badge badge-st-gate">critical path</span>' : ''}
          <h2>${esc(nd.label)}</h2>
          ${nd.sub ? `<p class="insp-sub">${esc(nd.sub)}</p>` : ''}
        </div>
        ${gateBlock}
        <div>
          <h3 class="sec-h">Agent lease &amp; ownership</h3>
          <div class="lease-box">
            <div><strong>Owner:</strong> ${esc(nd.owner || 'Unassigned')}</div>
            <div><strong>Lease:</strong> ${esc(leaseText + retryText)}</div>
            <div><strong>Touches:</strong> <span class="mono">${esc(touches)}</span></div>
          </div>
        </div>
        <div>
          <h3 class="sec-h">Verification ladder (Script -> Reference -> Judge)</h3>
          ${verHtml}
        </div>
        <div>
          <h3 class="sec-h">Topology</h3>
          <div class="insp-sub" style="margin-bottom:4px"><strong>Upstream (${cone.up.size})</strong></div>
          <div class="chip-list">${deps || '<span class="insp-sub">None (root)</span>'}</div>
          <div class="insp-sub" style="margin:6px 0 4px"><strong>Downstream blast radius (${cone.down.size})</strong></div>
          <div class="chip-list">${outs || '<span class="insp-sub">None (terminal)</span>'}</div>
        </div>
        <div>
          <h3 class="sec-h">Self-contained CLI command</h3>
          <div class="cmd-box">${esc(dispatchCmd(nd, st))}</div>
        </div>
        ${evHtml ? `<div><h3 class="sec-h">Recent transitions</h3>${evHtml}</div>` : ''}
      </div>
    `;
    insp.querySelectorAll('[data-stage-ruling]').forEach(btn => {
      btn.onclick = () => {
        const note = (document.getElementById('dec-note-input') || {}).value || '';
        stagedDecisions.set(targetId, { ruling: btn.getAttribute('data-stage-ruling'), note: note.trim() });
        updatePatchBar();
        selectNode(targetId);
      };
    });
  }

  function initReplay(setReplayIdx) {
    const bar = document.getElementById('replay-bar');
    if (!bar || !EVENTS.length) return;
    bar.style.display = 'flex';
    const range = document.getElementById('replay-range');
    range.max = String(EVENTS.length);
    range.value = String(EVENTS.length);
    const updateLabel = idx => {
      const pos = document.getElementById('replay-pos');
      const stamp = document.getElementById('replay-stamp');
      if (idx >= EVENTS.length) {
        pos.textContent = `Live (${EVENTS.length}/${EVENTS.length})`;
        const last = EVENTS[EVENTS.length - 1];
        stamp.textContent = `${last.ts || ''} · ${last.node}: ${last.from || 'init'} -> ${last.to}`;
      } else {
        const ev = EVENTS[idx];
        pos.textContent = `Event ${idx + 1}/${EVENTS.length}`;
        stamp.textContent = `${ev.ts || ''} · ${ev.node}: ${ev.from || 'init'} -> ${ev.to} (${ev.actor || ''})`;
      }
    };
    range.oninput = () => {
      const idx = Number(range.value);
      setReplayIdx(idx);
      updateLabel(idx);
      onStateChange();
    };
    updateLabel(EVENTS.length);
  }

  function drawEdges(opts) {
    const { activeView, edgeMode, hoveredId, selectedId, showCritical, focusCone, simStale, simSlip, collapsedStages, aff } = opts;
    const svg = document.getElementById('edge-layer');
    const board = document.getElementById('graph-board');
    if (!svg || !board) return;
    const br = board.getBoundingClientRect();
    if (br.width < 10) return;
    svg.setAttribute('viewBox', `0 0 ${Math.round(br.width)} ${Math.round(br.height)}`);
    const focusId = hoveredId || selectedId;
    const cone = focusId ? getCone(focusId) : { up: new Set(), down: new Set() };
    const paths = [];
    const seen = new Set();

    function anchor(nid) {
      const el = document.getElementById('card-' + nid);
      if (el && el.getBoundingClientRect().width > 0) return el;
      const nd = NODES[nid];
      if (nd && nd.parent_id) {
        const pel = document.getElementById('card-' + nd.parent_id);
        if (pel && pel.getBoundingClientRect().width > 0) return pel;
      }
      if (nd && nd.stage_idx !== undefined && collapsedStages.has(nd.stage_idx)) {
        const sel = document.getElementById('stage-pill-' + nd.stage_idx);
        if (sel && sel.getBoundingClientRect().width > 0) return sel;
      }
      return null;
    }

    EDGES.forEach(e => {
      const inUp = focusId && (e.to === focusId || (cone.up.has(e.to) && cone.up.has(e.from)));
      const inDown = focusId && (e.from === focusId || (cone.down.has(e.from) && cone.down.has(e.to)));
      const isFocus = inUp || inDown;
      if (edgeMode === 'focus' && !isFocus) return;
      const uEl = anchor(e.from);
      const vEl = anchor(e.to);
      if (!uEl || !vEl || uEl === vEl) return;
      const key = uEl.id + '->' + vEl.id;
      if (seen.has(key)) return;
      seen.add(key);

      const ur = uEl.getBoundingClientRect();
      const vr = vEl.getBoundingClientRect();
      let dPath;
      if (activeView === 'dag') {
        const x1 = Math.round(ur.right - br.left);
        const y1 = Math.round(ur.top + ur.height / 2 - br.top);
        const x2 = Math.round(vr.left - br.left);
        const y2 = Math.round(vr.top + vr.height / 2 - br.top);
        const dx = Math.max(20, Math.round(Math.abs(x2 - x1) * 0.45));
        dPath = `M ${x1} ${y1} C ${x1 + dx} ${y1}, ${x2 - dx} ${y2}, ${x2} ${y2}`;
      } else {
        const x1 = Math.round(ur.left + ur.width / 2 - br.left);
        const y1 = Math.round(ur.bottom - br.top);
        const x2 = Math.round(vr.left + vr.width / 2 - br.left);
        const y2 = Math.round(vr.top - br.top);
        const dy = Math.max(18, Math.round(Math.abs(y2 - y1) * 0.45));
        dPath = `M ${x1} ${y1} C ${x1} ${y1 + dy}, ${x2} ${y2 - dy}, ${x2} ${y2}`;
      }
      const isCrit = showCritical && NODES[e.from] && NODES[e.to] && NODES[e.from].is_critical && NODES[e.to].is_critical;
      const isStaleEdge = simStale && aff.has(e.from) && aff.has(e.to);
      const isSlipEdge = simSlip && aff.has(e.from) && aff.has(e.to);
      const isDim = focusCone && !isFocus;
      let stroke = 'var(--g-line-s)';
      let width = 1.4;
      let opacity = isDim ? 0.14 : 0.78;
      if (isStaleEdge) { stroke = 'var(--g-err)'; width = 2.2; opacity = 1; }
      else if (isSlipEdge) { stroke = 'var(--g-warn)'; width = 2.2; opacity = 1; }
      else if (isFocus) { stroke = 'var(--g-primary)'; width = 2.1; opacity = 1; }
      else if (isCrit) { stroke = 'var(--g-warn-line)'; width = 2.0; opacity = 0.95; }
      paths.push(`<path d="${dPath}" fill="none" stroke="${stroke}" stroke-width="${width}" opacity="${opacity}"/>`);
    });
    svg.innerHTML = paths.join('');
  }

  return { updatePatchBar, renderInspector, initReplay, drawEdges };
};
