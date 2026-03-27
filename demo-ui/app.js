// ============================================================
// TartufAI — Operations Dashboard
// Frontend Application
// ============================================================

const DEMO_QUERY = "Four Seasons New York needs 300g white Alba truffle and 1kg black winter truffle, delivery to Manhattan by March 28, budget USD 4500";

const PIPE_IDS = ['pipe-intake', 'pipe-invoice', 'pipe-compliance', 'pipe-anomaly', 'pipe-procurement'];

const AGENT_CLASS_MAP = {
  'OrderIntake':       'intake',
  'InvoiceGenerator':  'invoice',
  'ComplianceChecker': 'compliance',
  'AnomalyDetector':   'anomaly',
  'PaymentTracker':    'payment',
  'ProcurementAgent':  'procurement',
  'Procurement':       'procurement',
  'Human':             'human',
  'human_decision':    'human',
};

// ============================================================
// NAVIGATION
// ============================================================

function switchView(viewName) {
  // Hide all views
  document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
  // Show target
  const target = document.getElementById('view-' + viewName);
  if (target) target.classList.add('active');
  // Update nav
  document.querySelectorAll('.nav-btn').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.view === viewName);
  });
  // Load data for view
  if (viewName === 'dashboard') loadDashboard();
  if (viewName === 'alerts') loadAlerts();
  if (viewName === 'orders') loadOrders();
  if (viewName === 'agents') loadAgentLog();
  if (viewName === 'procurement') loadProcurement();
  if (viewName === 'invoices') loadInvoices();
  if (viewName === 'chat') document.getElementById('chat-input').focus();
}

// Nav button click handlers
document.querySelectorAll('.nav-btn').forEach(btn => {
  btn.addEventListener('click', () => switchView(btn.dataset.view));
});

// ============================================================
// UTILITIES
// ============================================================

function formatCurrency(amount) {
  if (amount == null) return '—';
  return 'EUR ' + Number(amount).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function formatRelativeTime(isoDate) {
  if (!isoDate) return '';
  const diff = Date.now() - new Date(isoDate).getTime();
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return 'just now';
  if (mins < 60) return mins + ' min ago';
  const hours = Math.floor(mins / 60);
  if (hours < 24) return hours + 'h ago';
  const days = Math.floor(hours / 24);
  return days + 'd ago';
}

function formatTime(isoDate) {
  if (!isoDate) return '';
  const d = new Date(isoDate);
  return d.toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit', second: '2-digit' });
}

function formatDuration(ms) {
  if (ms == null) return '';
  if (ms < 1000) return ms + 'ms';
  return (ms / 1000).toFixed(2) + 's';
}

function agentClass(agentName) {
  return AGENT_CLASS_MAP[agentName] || 'intake';
}

function agentDisplayName(name) {
  const map = {
    'OrderIntake': 'Order Intake',
    'InvoiceGenerator': 'Invoice Generator',
    'ComplianceChecker': 'Compliance Checker',
    'AnomalyDetector': 'Anomaly Detector',
    'PaymentTracker': 'Payment Tracker',
    'ProcurementAgent': 'Procurement',
    'Procurement': 'Procurement',
    'Human': 'Human',
    'human_decision': 'Human Decision',
  };
  return map[name] || name;
}

function escapeHtml(str) {
  if (!str) return '';
  return String(str).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

function formatOptionLabel(opt) {
  return opt.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
}

// ============================================================
// VIEW 5: LIVE DEMO
// ============================================================

function loadDemoQuery() {
  document.getElementById('demo-textarea').value = DEMO_QUERY;
  document.getElementById('demo-textarea').focus();
}

function resetPipeline() {
  PIPE_IDS.forEach(id => {
    const el = document.getElementById(id);
    el.dataset.state = 'waiting';
    el.querySelector('.pipeline-step-status').textContent = 'WAITING';
  });
  document.getElementById('demo-results').innerHTML = '';
}

async function processOrder() {
  const textarea = document.getElementById('demo-textarea');
  const query = textarea.value.trim();
  if (!query) { textarea.focus(); return; }

  const btn = document.getElementById('btn-process');
  btn.disabled = true;
  btn.innerHTML = '<span class="loading-spinner"></span>Processing...';

  resetPipeline();

  // Set first step to running
  setPipelineState(0, 'running', 'RUNNING...');

  try {
    const resp = await fetch('/api/demo/run', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ order_text: query })
    });
    const data = await resp.json();

    if (data.error) {
      setPipelineState(0, 'error', 'ERROR');
      document.getElementById('demo-results').innerHTML =
        '<div class="empty-state" style="color:var(--accent-red)">Error: ' + escapeHtml(data.error) + '</div>';
      return;
    }

    // Animate steps sequentially
    await animatePipeline(data);

  } catch (err) {
    setPipelineState(0, 'error', 'ERROR');
    document.getElementById('demo-results').innerHTML =
      '<div class="empty-state" style="color:var(--accent-red)">Connection error. Is the server running?</div>';
  } finally {
    btn.disabled = false;
    btn.textContent = 'Process Order';
  }
}

function setPipelineState(index, state, label) {
  const el = document.getElementById(PIPE_IDS[index]);
  if (!el) return;
  el.dataset.state = state;
  el.querySelector('.pipeline-step-status').textContent = label || state.toUpperCase();
}

async function animatePipeline(data) {
  const resultsEl = document.getElementById('demo-results');
  resultsEl.innerHTML = '<div class="demo-results-label">Results</div>';

  const steps = data.steps || [];

  for (let i = 0; i < steps.length; i++) {
    const step = steps[i];

    // Set current step to running
    setPipelineState(i, 'running', 'RUNNING...');

    // Wait for visual effect
    await delay(400);

    // Determine final state
    const state = step.status === 'error' ? 'error' :
                  step.requires_human ? 'flagged' : 'complete';
    const stateLabel = step.status === 'error' ? 'ERROR' :
                       step.requires_human ? 'FLAGGED' : 'COMPLETE';
    setPipelineState(i, state, stateLabel);

    // Render result card
    resultsEl.innerHTML += renderDemoStep(step, i);

    // Set next step to running (if exists)
    if (i < steps.length - 1) {
      setPipelineState(i + 1, 'running', 'RUNNING...');
    }

    await delay(400);
  }

  // Show summary
  if (data.summary) {
    resultsEl.innerHTML += `
      <div class="demo-summary">
        <span class="summary-text">${escapeHtml(data.summary)}</span>
        <span class="summary-id">${escapeHtml(data.pipeline_id)}</span>
      </div>`;
  }

  // Show human actions required
  if (data.human_actions_required && data.human_actions_required.length > 0) {
    let actionsHtml = '<div style="margin-top:16px"><div class="demo-results-label">Human Actions Required</div>';
    data.human_actions_required.forEach(action => {
      const orderId = action.order_id || data.order_id || '';
      actionsHtml += `
        <div class="alert-card" data-type="${action.agent === 'ComplianceChecker' ? 'compliance' : 'order'}" style="margin-bottom:12px">
          <div class="alert-header">
            <span class="alert-type-badge ${action.agent === 'ComplianceChecker' ? 'compliance' : 'order'}">ACTION NEEDED</span>
            <span class="alert-source">${escapeHtml(action.agent)}</span>
            <span class="alert-entity">${escapeHtml(orderId)}</span>
          </div>
          <div class="alert-body">
            <p class="alert-summary">${escapeHtml(action.reason)}</p>
          </div>
          <div class="alert-actions" id="actions-${orderId}-${action.agent}">
            ${(action.options || []).map(opt =>
              `<button class="btn-action" onclick="handleDemoAction('${orderId}', '${opt}')">${formatOptionLabel(opt)}</button>`
            ).join('')}
          </div>
        </div>`;
    });
    actionsHtml += '</div>';
    resultsEl.innerHTML += actionsHtml;
  }

  // Refresh agent bar
  refreshAgentBar();
}

function renderDemoStep(step, index) {
  const r = step.result || {};
  const agentName = agentDisplayName(step.agent);
  const duration = formatDuration(step.duration_ms);

  // Determine status label for badge
  let statusLabel, statusClass;
  if (step.status === 'error') {
    statusLabel = 'ERROR'; statusClass = 'error';
  } else if (step.requires_human) {
    statusLabel = 'FLAGGED'; statusClass = 'flagged';
  } else if (step.agent === 'OrderIntake') {
    statusLabel = r.status ? r.status.toUpperCase() : 'COMPLETE';
    statusClass = r.status || 'approved';
  } else if (step.agent === 'ComplianceChecker') {
    statusLabel = r.compliance_status ? r.compliance_status.toUpperCase() : 'COMPLETE';
    statusClass = r.compliance_status || 'compliant';
  } else if (step.agent === 'AnomalyDetector') {
    statusLabel = r.severity === 'none' ? 'NO FLAGS' : (r.severity || 'COMPLETE').toUpperCase();
    statusClass = r.severity === 'none' ? 'none' : (r.severity === 'high' ? 'error' : 'flagged');
  } else {
    statusLabel = 'AUTO'; statusClass = 'auto';
  }

  let bodyHtml = '';

  // Agent-specific rendering
  switch (step.agent) {
    case 'OrderIntake':
      bodyHtml = renderOrderIntakeResult(r);
      break;
    case 'InvoiceGenerator':
      bodyHtml = renderInvoiceResult(r);
      break;
    case 'ComplianceChecker':
      bodyHtml = renderComplianceResult(r);
      break;
    case 'AnomalyDetector':
      bodyHtml = renderAnomalyResult(r);
      break;
    case 'PaymentTracker':
      bodyHtml = renderPaymentResult(r);
      break;
    case 'Procurement':
      bodyHtml = renderProcurementResult(r);
      break;
    default:
      bodyHtml = `<pre style="font-size:12px;color:var(--text-secondary)">${escapeHtml(JSON.stringify(r, null, 2))}</pre>`;
  }

  // Reasoning
  const reasoning = r.agent_reasoning
    ? `<div class="result-step-reasoning"><strong>Agent:</strong> ${escapeHtml(r.agent_reasoning)}</div>`
    : '';

  // Flags
  const flags = r.flags && r.flags.length > 0
    ? `<div class="result-flags">${r.flags.map(f => `<span class="flag-badge">${escapeHtml(typeof f === 'string' ? f : f.type || '')}</span>`).join('')}</div>`
    : '';

  return `
    <div class="result-step">
      <div class="result-step-header">
        <span class="result-step-title">STEP ${index + 1}: ${escapeHtml(agentName)}</span>
        <div class="result-step-meta">
          <span class="result-step-duration">${duration}</span>
          <span class="result-step-status ${statusClass}">${statusLabel}</span>
        </div>
      </div>
      <div class="result-step-body">
        ${bodyHtml}
        ${flags}
      </div>
      ${reasoning}
    </div>`;
}

function renderOrderIntakeResult(r) {
  const items = (r.items || []).map(item => `
    <tr>
      <td>${escapeHtml(item.species)}</td>
      <td class="mono">${item.quantity_g}g</td>
      <td class="mono">${formatCurrency(item.unit_price_kg)}/kg</td>
      <td class="mono">${formatCurrency(item.line_total)}</td>
    </tr>
  `).join('');

  return `
    <div class="data-row"><span class="data-label">Client</span><span class="data-value">${escapeHtml(r.client_name)} (${escapeHtml(r.client_id)})</span></div>
    <div class="data-row"><span class="data-label">Order ID</span><span class="data-value mono">${escapeHtml(r.order_id)}</span></div>
    <table class="items-table">
      <thead><tr><th>Species</th><th>Qty</th><th>Unit Price</th><th>Total</th></tr></thead>
      <tbody>${items}</tbody>
    </table>
    <div class="data-row"><span class="data-label">Subtotal</span><span class="data-value mono">${formatCurrency(r.subtotal)}</span></div>
    <div class="data-row"><span class="data-label">Destination</span><span class="data-value">${escapeHtml(r.destination)}</span></div>
    <div class="data-row"><span class="data-label">Delivery</span><span class="data-value">${escapeHtml(r.delivery_date)}</span></div>
    ${r.special_instructions ? `<div class="data-row"><span class="data-label">Instructions</span><span class="data-value">${escapeHtml(r.special_instructions)}</span></div>` : ''}
  `;
}

function renderInvoiceResult(r) {
  return `
    <div class="data-row"><span class="data-label">Invoice ID</span><span class="data-value mono">${escapeHtml(r.invoice_id)}</span></div>
    <div class="data-row"><span class="data-label">Client</span><span class="data-value">${escapeHtml(r.client_name)}</span></div>
    <div class="data-row"><span class="data-label">Subtotal</span><span class="data-value mono">${formatCurrency(r.subtotal)}</span></div>
    <div class="data-row"><span class="data-label">Discount</span><span class="data-value mono">${formatCurrency(r.discount)}</span></div>
    <div class="data-row"><span class="data-label">Tax (IVA)</span><span class="data-value mono">${formatCurrency(r.tax)}</span></div>
    <div class="data-row"><span class="data-label">Shipping</span><span class="data-value mono">${formatCurrency(r.shipping)}</span></div>
    <div class="data-row" style="font-weight:600"><span class="data-label">Total</span><span class="data-value mono" style="color:var(--text-primary)">${formatCurrency(r.total)}</span></div>
    <div class="data-row"><span class="data-label">Terms</span><span class="data-value">${escapeHtml(r.payment_terms)}</span></div>
    <div class="data-row"><span class="data-label">Due Date</span><span class="data-value">${escapeHtml(r.due_date)}</span></div>
  `;
}

function renderComplianceResult(r) {
  const checks = (r.checks || []).map(c => {
    const isOk = c.status === 'ok' || c.status === 'valid' || c.status === 'pass';
    const isFx = c.check === 'fx_exposure';
    const cls = isOk ? 'check-pass' : c.status === 'expired' || c.status === 'action_required' ? 'check-fail' : 'check-warn';
    const icon = isOk ? '&#10003;' : c.status === 'expired' || c.status === 'action_required' ? '&#10007;' : '&#9888;';

    if (isFx) {
      // Special FX exposure rendering
      const riskColor = c.requires_human ? 'var(--accent-red)' : 'var(--accent-amber)';
      return `<li class="${cls}" style="margin-bottom:8px">
        ${icon} <strong>FX Exposure (${escapeHtml(c.transaction_currency || '')})</strong>
        <div style="margin:6px 0 0 20px;font-size:12px;line-height:1.6">
          <div>Rate: <strong>${c.fx_rate}</strong> | Order value: <strong>${c.transaction_currency} ${c.order_value_foreign?.toLocaleString()}</strong></div>
          <div>Volatility: <strong>${escapeHtml(c.volatility || '')}</strong> | Trend: <strong>${escapeHtml(c.trend || '')}</strong></div>
          <div style="color:${riskColor};font-weight:600">Risk: EUR ${c.fx_risk_eur?.toFixed(2)} ${c.requires_human ? '— CFO decision required' : '— monitoring'}</div>
          <div style="color:var(--text-secondary);margin-top:4px">${escapeHtml(c.detail || '')}</div>
        </div>
      </li>`;
    }

    return `<li class="${cls}">${icon} <strong>${escapeHtml(c.check || c.type || '')}</strong>: ${escapeHtml(c.detail || c.value || '')} — ${(c.status || '').toUpperCase()}</li>`;
  }).join('');

  const docs = (r.documents_prepared || []).length > 0
    ? `<div class="data-row"><span class="data-label">Documents</span><span class="data-value">${r.documents_prepared.map(d => escapeHtml(d)).join(', ')}</span></div>`
    : '';

  const distType = r.distribution_type ? r.distribution_type.replace(/_/g, ' ') : '';
  const incoterms = r.incoterms_suggestion || '';

  return `
    <div class="data-row"><span class="data-label">Destination</span><span class="data-value">${escapeHtml(r.destination)}</span></div>
    <div class="data-row"><span class="data-label">Region</span><span class="data-value">${escapeHtml(r.region)}</span></div>
    ${distType ? `<div class="data-row"><span class="data-label">Distribution</span><span class="data-value">${escapeHtml(distType)}</span></div>` : ''}
    ${incoterms ? `<div class="data-row"><span class="data-label">Incoterms</span><span class="data-value"><strong>${escapeHtml(incoterms)}</strong></span></div>` : ''}
    <div class="data-row"><span class="data-label">Status</span><span class="data-value"><span class="status-badge ${r.compliance_status}">${(r.compliance_status || '').toUpperCase()}</span></span></div>
    <ul class="checks-list">${checks}</ul>
    ${docs}
  `;
}

function renderAnomalyResult(r) {
  const health = r.client_health || {};
  const scoreColor = r.anomaly_score > 0.7 ? 'var(--accent-red)' :
                     r.anomaly_score > 0.4 ? 'var(--accent-amber)' : 'var(--accent-green)';

  return `
    <div class="data-row"><span class="data-label">Anomaly Score</span><span class="data-value mono" style="color:${scoreColor};font-size:18px;font-weight:700">${r.anomaly_score}</span></div>
    <div class="data-row"><span class="data-label">Severity</span><span class="data-value"><span class="status-badge ${r.severity === 'none' ? 'none' : r.severity === 'high' ? 'critical' : 'overdue'}">${(r.severity || '').toUpperCase()}</span></span></div>
    <div class="health-grid">
      <div class="health-item">
        <div class="health-label">Reliability</div>
        <div class="health-value">${health.payment_reliability != null ? (health.payment_reliability * 100).toFixed(0) + '%' : '—'}</div>
      </div>
      <div class="health-item">
        <div class="health-label">Trend</div>
        <div class="health-value">${escapeHtml(health.order_trend || '—')}</div>
      </div>
      <div class="health-item">
        <div class="health-label">Risk</div>
        <div class="health-value">${escapeHtml(health.risk_level || '—')}</div>
      </div>
      <div class="health-item">
        <div class="health-label">LTV</div>
        <div class="health-value">${health.lifetime_value != null ? formatCurrency(health.lifetime_value) : '—'}</div>
      </div>
    </div>
  `;
}

function renderPaymentResult(r) {
  const ps = r.payment_status || {};
  const alerts = r.alerts || [];
  const overdueAlerts = alerts.filter(a => a.type === 'overdue' || a.type === 'overdue_critical');

  return `
    <div class="data-row"><span class="data-label">Outstanding</span><span class="data-value mono">${formatCurrency(ps.total_outstanding)}</span></div>
    <div class="data-row"><span class="data-label">Overdue</span><span class="data-value mono" style="color:${ps.overdue_count > 0 ? 'var(--accent-red)' : 'var(--accent-green)'}">${ps.overdue_count || 0} invoice(s) — ${formatCurrency(ps.overdue_total)}</span></div>
    <div class="data-row"><span class="data-label">Collected (month)</span><span class="data-value mono" style="color:var(--accent-green)">${formatCurrency(ps.collected_this_month)}</span></div>
    ${overdueAlerts.length > 0 ? `<div style="margin-top:8px;font-size:12px;color:var(--accent-amber)">${overdueAlerts.length} overdue alert(s) flagged</div>` : ''}
  `;
}

function renderProcurementResult(r) {
  const matches = r.supplier_matches || [];
  const alerts = r.alerts || [];

  if (matches.length === 0) {
    return '<div class="empty-state">No supply needed — all items in stock.</div>';
  }

  let html = '<div style="font-size:11px;color:var(--text-muted);margin-bottom:8px">Matching suppliers for ordered items:</div>';
  matches.forEach(group => {
    const orderIds = (group.order_ids || []).join(', ');
    html += `<div style="margin-bottom:12px">
      <div style="font-size:12px;color:var(--accent-blue);font-weight:600">${escapeHtml(group.species)} — ${group.total_needed_g}g needed ${orderIds ? `<span style="color:var(--text-muted);font-weight:400">(${escapeHtml(orderIds)})</span>` : ''}</div>`;
    (group.top_suppliers || []).slice(0, 3).forEach((s, i) => {
      const rank = i === 0 ? ' style="color:var(--accent-green)"' : '';
      html += `<div class="data-row" style="margin-left:12px">
        <span class="data-label"${rank}>${i === 0 ? '★ ' : ''}${escapeHtml(s.supplier_name)} <span style="color:var(--text-muted);font-size:10px">${escapeHtml(s.type || '')}, ${escapeHtml(s.zone || '')}</span></span>
        <span class="data-value mono">${formatCurrency(s.price_per_kg)}/kg — score ${(s.match_score || 0).toFixed(2)}</span>
      </div>`;
    });
    html += '</div>';
  });
  if (alerts.length > 0) {
    html += `<div style="font-size:12px;color:var(--accent-amber);margin-top:8px">${alerts.length} supplier alert(s): ${alerts.map(a => escapeHtml(a.detail || a.type)).join('; ')}</div>`;
  }
  return html;
}

function delay(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

// ============================================================
// VIEW 3: ALERTS & DECISIONS
// ============================================================

async function loadAlerts() {
  const container = document.getElementById('alerts-container');
  container.innerHTML = '<div class="empty-state"><span class="loading-spinner"></span> Loading alerts...</div>';

  try {
    const resp = await fetch('/api/alerts');
    const data = await resp.json();
    const alerts = data.alerts || [];

    document.getElementById('alerts-count').textContent = data.total_pending + ' pending';
    updateAlertsBadge(data.total_pending);

    if (alerts.length === 0) {
      container.innerHTML = '<div class="empty-state">No pending alerts. All clear.</div>';
      return;
    }

    container.innerHTML = alerts.map(renderAlertCard).join('');
  } catch (err) {
    container.innerHTML = '<div class="empty-state" style="color:var(--accent-red)">Failed to load alerts.</div>';
  }
}

function renderAlertCard(alert) {
  const typeClass = alert.type || 'order';
  const buttons = (alert.options || []).map(opt => {
    const btnClass = opt === 'reject' || opt === 'write_off' ? 'btn-danger' :
                     opt === 'call_first' || opt === 'escalate' || opt === 'contact_client' ? 'btn-warn' :
                     opt === 'approve' ? 'btn-approve' : 'btn-action';
    return `<button class="${btnClass}" onclick="resolveAlert('${alert.id}', '${opt}')">${formatOptionLabel(opt)}</button>`;
  }).join('');

  const entityId = alert.related_entity || '';
  const isOrder = entityId.startsWith('ORD');
  const entityClick = isOrder ? `onclick="openOrderModal('${entityId}')" class="clickable"` : '';

  return `
    <div class="alert-card" data-type="${typeClass}" id="alert-${alert.id}">
      <div class="alert-header">
        <span class="alert-type-badge ${typeClass}">${escapeHtml(alert.type).toUpperCase()}</span>
        <span class="alert-source">${escapeHtml(alert.source_agent)}</span>
        <span class="alert-entity" ${entityClick} style="${isOrder ? 'cursor:pointer' : ''}">${escapeHtml(entityId)}</span>
      </div>
      <div class="alert-body">
        <p class="alert-summary">${escapeHtml(alert.summary)}</p>
        ${alert.detail && alert.detail !== alert.summary ? `<p class="alert-detail">${escapeHtml(alert.detail)}</p>` : ''}
      </div>
      <div class="alert-time">${formatRelativeTime(alert.created_at)}</div>
      <div class="alert-actions">${buttons}</div>
    </div>`;
}

async function resolveAlert(alertId, decision) {
  try {
    const resp = await fetch('/api/alerts/' + alertId + '/resolve', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ decision: decision })
    });

    if (resp.ok) {
      const card = document.getElementById('alert-' + alertId);
      if (card) {
        card.classList.add('resolved');
        setTimeout(() => card.remove(), 600);
      }
      // Update count
      const countEl = document.getElementById('alerts-count');
      const current = parseInt(countEl.textContent) || 0;
      if (current > 0) {
        countEl.textContent = (current - 1) + ' pending';
        updateAlertsBadge(current - 1);
      }
      refreshAllViews();
      showToast(`Alert ${alertId} resolved: ${decision}`);
    }
  } catch (err) {
    console.error('Failed to resolve alert:', err);
  }
}

function updateAlertsBadge(count) {
  const badge = document.getElementById('alerts-badge');
  if (count > 0) {
    badge.textContent = count;
    badge.style.display = '';
  } else {
    badge.style.display = 'none';
  }
}

// ============================================================
// VIEW: ORDERS
// ============================================================

async function loadOrders() {
  try {
    const resp = await fetch('/api/orders');
    const data = await resp.json();
    const orders = data.orders || [];

    document.getElementById('orders-count').textContent = orders.length + ' orders';

    // Group by status
    const groups = { new: [], processing: [], pending_review: [], completed: [] };
    orders.forEach(o => {
      const status = o.status || 'new';
      if (status === 'new') groups.new.push(o);
      else if (status === 'processing') groups.processing.push(o);
      else if (status === 'pending_review') groups.pending_review.push(o);
      else groups.completed.push(o); // approved, rejected, delivered, invoiced all go to completed
    });

    // Render into columns
    renderKanbanColumn('col-new', 'count-new', groups.new, 'new');
    renderKanbanColumn('col-processing', 'count-processing', groups.processing, 'processing');
    renderKanbanColumn('col-review', 'count-review', groups.pending_review, 'pending_review');
    renderKanbanColumn('col-completed', 'count-completed', groups.completed, 'approved');

  } catch (err) {
    console.error('Failed to load orders:', err);
  }
}

function renderKanbanColumn(colId, countId, orders, status) {
  const col = document.getElementById(colId);
  const countEl = document.getElementById(countId);
  countEl.textContent = orders.length;

  // Remove old cards (keep header)
  const header = col.querySelector('.kanban-header');
  col.innerHTML = '';
  col.appendChild(header);

  orders.forEach(order => {
    col.innerHTML += renderOrderCard(order);
  });

  if (orders.length === 0) {
    col.innerHTML += '<div class="empty-state" style="padding:24px 8px;font-size:12px">No orders</div>';
  }
}

function renderOrderCard(order) {
  const firstItem = (order.items && order.items[0]) || {};
  const itemCount = (order.items || []).length;
  const itemDesc = itemCount > 0 ? `${itemCount} item${itemCount > 1 ? 's' : ''}` : '';

  const flags = (order.flags || []).map(f =>
    `<span class="flag-badge">${escapeHtml(typeof f === 'string' ? f : f.type || '')}</span>`
  ).join('');

  // Delivery urgency
  let deliveryHtml = '';
  if (order.delivery_date) {
    const today = new Date();
    const delivery = new Date(order.delivery_date);
    const daysLeft = Math.ceil((delivery - today) / 86400000);
    const urgencyClass = daysLeft < 0 ? 'overdue' : daysLeft <= 2 ? 'urgent' : daysLeft <= 5 ? 'soon' : 'ok';
    const urgencyLabel = daysLeft < 0 ? `${Math.abs(daysLeft)}d late` : daysLeft === 0 ? 'Today' : `${daysLeft}d left`;
    deliveryHtml = `<div class="delivery-info"><span class="delivery-badge ${urgencyClass}">${urgencyLabel}</span> ${escapeHtml(order.destination || '')}</div>`;
  }

  const clientName = order.client_name || order.client_id || '';

  const actions = order.status === 'pending_review' ? `
    <div class="card-actions" onclick="event.stopPropagation()">
      <button class="btn-approve btn-small" onclick="approveOrder('${order.order_id}')">Approve</button>
      <button class="btn-warn btn-small" onclick="approveOrder('${order.order_id}')">Call First</button>
      <button class="btn-danger btn-small" onclick="rejectOrder('${order.order_id}')">Reject</button>
    </div>` : '';

  return `
    <div class="order-card" data-status="${order.status}" onclick="openOrderModal('${order.order_id}')" style="cursor:pointer">
      <div class="card-header">
        <span class="order-id">${escapeHtml(order.order_id)}</span>
        <span class="status-badge ${order.status}">${(order.status || '').replace('_', ' ').toUpperCase()}</span>
      </div>
      <div class="client-name">${escapeHtml(clientName)}</div>
      <div class="card-meta">
        <span class="amount">${formatCurrency(order.subtotal)}</span>
        <span>${escapeHtml(itemDesc)}</span>
      </div>
      ${deliveryHtml}
      <div class="card-time">${formatRelativeTime(order.created_at)}</div>
      ${flags ? `<div class="card-flags">${flags}</div>` : ''}
      ${actions}
    </div>`;
}

async function approveOrder(orderId) {
  try {
    const resp = await fetch('/api/orders/' + orderId + '/approve', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ decision: 'approve' })
    });
    const data = await resp.json();
    loadOrders();
    refreshAllViews();
    // Show toast
    showToast(`Order ${orderId} approved.${data.invoice ? ' Invoice ' + data.invoice.invoice_id + ' generated.' : ''}`);
  } catch (err) {
    console.error('Failed to approve order:', err);
  }
}

async function rejectOrder(orderId) {
  try {
    await fetch('/api/orders/' + orderId + '/reject', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
    });
    loadOrders();
    refreshAllViews();
    showToast(`Order ${orderId} rejected.`);
  } catch (err) {
    console.error('Failed to reject order:', err);
  }
}

function showToast(message) {
  const toast = document.createElement('div');
  toast.className = 'toast-notification';
  toast.textContent = message;
  document.body.appendChild(toast);
  setTimeout(() => toast.classList.add('show'), 10);
  setTimeout(() => {
    toast.classList.remove('show');
    setTimeout(() => toast.remove(), 300);
  }, 3000);
}

// ============================================================
// VIEW: AGENT LOG
// ============================================================

let _agentLogData = [];
let _agentLogFilter = 'All';

async function loadAgentLog() {
  const container = document.getElementById('agent-log-container');
  container.innerHTML = '<div class="empty-state"><span class="loading-spinner"></span> Loading...</div>';

  try {
    const resp = await fetch('/api/agents/log?limit=100');
    const data = await resp.json();
    _agentLogData = data.log || [];

    // Build filter bar
    const agents = ['All', ...new Set(_agentLogData.map(e => e.agent).filter(Boolean))];
    const filterBar = document.getElementById('agent-filter-bar');
    filterBar.innerHTML = agents.map(a => {
      const count = a === 'All' ? _agentLogData.length : _agentLogData.filter(e => e.agent === a).length;
      const cls = agentClass(a);
      return `<button class="filter-pill ${a === _agentLogFilter ? 'active' : ''} ${cls}" onclick="filterAgentLog('${a}')">${a === 'All' ? 'All' : agentDisplayName(a)} <span class="pill-count">${count}</span></button>`;
    }).join('');

    renderFilteredLog();
  } catch (err) {
    container.innerHTML = '<div class="empty-state" style="color:var(--accent-red)">Failed to load agent log.</div>';
  }
}

function filterAgentLog(agent) {
  _agentLogFilter = agent;
  // Update active pill
  document.querySelectorAll('.filter-pill').forEach(p => p.classList.remove('active'));
  event.target.closest('.filter-pill').classList.add('active');
  renderFilteredLog();
}

function renderFilteredLog() {
  const container = document.getElementById('agent-log-container');
  const filtered = _agentLogFilter === 'All' ? _agentLogData : _agentLogData.filter(e => e.agent === _agentLogFilter);
  if (filtered.length === 0) {
    container.innerHTML = '<div class="empty-state">No entries for this filter.</div>';
    return;
  }
  container.innerHTML = filtered.map(renderLogEntry).join('');
}

function renderLogEntry(entry) {
  const cls = agentClass(entry.agent);
  const resultCls = entry.requires_human ? 'result-human' :
                    entry.result === 'error' ? 'result-error' : 'result-auto';
  const resultText = entry.requires_human ? 'Escalated to human' :
                     entry.result === 'error' ? 'Error' : (entry.result || 'Auto-processed');

  const orderRef = entry.order_id
    ? `<span class="log-ref clickable" onclick="openOrderModal('${entry.order_id}')">${escapeHtml(entry.order_id)}</span>`
    : '';

  return `
    <div class="log-entry">
      <div class="log-header">
        <span class="log-time">${formatTime(entry.timestamp)}</span>
        <span class="log-agent agent-${cls}">${escapeHtml(entry.agent)}</span>
        ${orderRef}
        <span class="log-duration">${formatDuration(entry.duration_ms)}</span>
      </div>
      <div class="log-body">
        <p class="log-action">${escapeHtml(entry.action)}</p>
        <p class="log-detail">${escapeHtml(entry.detail || '')}</p>
        <p class="log-result ${resultCls}">${escapeHtml(resultText)}</p>
      </div>
    </div>`;
}

// ============================================================
// VIEW: PROCUREMENT
// ============================================================

async function loadProcurement() {
  const demandContainer = document.getElementById('demand-container');
  const supplierContainer = document.getElementById('supplier-container');
  const alertsContainer = document.getElementById('procurement-alerts');
  supplierContainer.innerHTML = '<div class="empty-state"><span class="loading-spinner"></span> Loading...</div>';

  try {
    const resp = await fetch('/api/procurement');
    const data = await resp.json();

    // Demand summary
    const demand = data.demand_summary || {};
    const demandKeys = Object.keys(demand);
    if (demandKeys.length === 0) {
      demandContainer.innerHTML = '<div class="empty-state">No open demand.</div>';
    } else {
      demandContainer.innerHTML = demandKeys.map(species => {
        const d = demand[species];
        return `<div class="demand-row">
          <span class="order-ref">${(d.order_ids || []).join(', ')}</span>
          <span>${d.total_g}g</span>
          <span>${escapeHtml(species)}</span>
        </div>`;
      }).join('');
    }

    // Supplier matches (grouped by species, each with top_suppliers)
    const matches = data.supplier_matches || [];
    if (matches.length === 0) {
      supplierContainer.innerHTML = '<div class="empty-state">No supplier matches found.</div>';
    } else {
      let html = '';
      matches.forEach(group => {
        html += `<div style="margin-bottom:20px">
          <div style="font-size:13px;color:var(--accent-blue);font-weight:600;margin-bottom:10px;text-transform:uppercase;letter-spacing:0.5px">
            ${escapeHtml(group.species)} — ${group.total_needed_g}g needed — Benchmark: ${formatCurrency(group.benchmark_price_kg)}/kg
          </div>`;
        (group.top_suppliers || []).forEach(s => {
          html += renderSupplierCard(s, group.benchmark_price_kg);
        });
        html += '</div>';
      });
      supplierContainer.innerHTML = html;
    }

    // Alerts
    const alerts = data.alerts || [];
    if (alerts.length === 0) {
      alertsContainer.innerHTML = '<div class="empty-state">No procurement alerts.</div>';
    } else {
      alertsContainer.innerHTML = alerts.map(a => {
        const isExpired = a.type === 'expired_certification';
        const color = isExpired ? 'var(--accent-red)' : 'var(--accent-amber)';
        const icon = isExpired ? '!' : 'i';
        return `<div class="demand-row" style="border-left:3px solid ${color}">
          <span style="color:${color};font-weight:700">[${icon}]</span>
          <span>${escapeHtml(a.detail)}</span>
          <span style="color:var(--text-muted);margin-left:auto">${escapeHtml(a.supplier)}</span>
        </div>`;
      }).join('');
    }

  } catch (err) {
    supplierContainer.innerHTML = '<div class="empty-state" style="color:var(--accent-red)">Failed to load procurement data.</div>';
  }
}

function renderSupplierCard(s, benchmarkPrice) {
  const priceDiff = benchmarkPrice && s.price_per_kg
    ? ((s.price_per_kg - benchmarkPrice) / benchmarkPrice * 100).toFixed(1)
    : null;
  const priceNote = priceDiff !== null
    ? `<span class="stat-note ${priceDiff < 0 ? 'good' : priceDiff > 5 ? 'bad' : 'warn'}">${priceDiff > 0 ? '+' : ''}${priceDiff}% vs benchmark</span>`
    : '';
  const scores = s.dimension_scores || {};

  return `
    <div class="supplier-card">
      <div class="card-header">
        <span class="supplier-name">${escapeHtml(s.supplier_name || 'Unknown')}</span>
        <span class="supplier-type">${escapeHtml(s.type || '')}</span>
        <span class="match-score">${(s.match_score || 0).toFixed(2)}</span>
      </div>
      <div class="supplier-meta">
        <span>${escapeHtml(s.zone || '')}, ${escapeHtml(s.region || '')}</span>
      </div>
      <div class="supplier-stats">
        <div class="stat">
          <span class="stat-label">Price</span>
          <span class="stat-value">${s.price_per_kg ? formatCurrency(s.price_per_kg) + '/kg' : '—'}</span>
          ${priceNote}
        </div>
        <div class="stat">
          <span class="stat-label">Reliability</span>
          <span class="stat-value">${scores.reliability != null ? (scores.reliability * 100).toFixed(0) + '%' : '—'}</span>
        </div>
        <div class="stat">
          <span class="stat-label">Certification</span>
          <span class="stat-value">${scores.certification != null ? (scores.certification * 100).toFixed(0) + '%' : '—'}</span>
        </div>
        <div class="stat">
          <span class="stat-label">Recency</span>
          <span class="stat-value">${scores.recency != null ? (scores.recency * 100).toFixed(0) + '%' : '—'}</span>
        </div>
      </div>
    </div>`;
}

async function scanSuppliers() {
  try {
    await fetch('/api/procurement/scan', { method: 'POST' });
    loadProcurement();
  } catch (err) {
    console.error('Failed to scan suppliers:', err);
  }
}

// ============================================================
// VIEW: INVOICES
// ============================================================

async function loadInvoices() {
  const container = document.getElementById('invoices-container');
  if (!container) return;
  container.innerHTML = '<div class="empty-state"><span class="loading-spinner"></span> Loading invoices...</div>';

  try {
    const resp = await fetch('/api/invoices');
    const data = await resp.json();
    const invoices = data.invoices || [];
    const summary = data.summary || {};

    // KPI row
    const kpiRow = document.getElementById('invoice-kpi-row');
    if (kpiRow) {
      kpiRow.innerHTML = `
        <div class="kpi-card"><div class="kpi-value">${formatCurrency(summary.total_outstanding || 0)}</div><div class="kpi-label">Outstanding</div></div>
        <div class="kpi-card" style="border-color:var(--accent-red)"><div class="kpi-value" style="color:var(--accent-red)">${formatCurrency(summary.total_overdue || 0)}</div><div class="kpi-label">Overdue</div></div>
        <div class="kpi-card" style="border-color:var(--accent-green)"><div class="kpi-value" style="color:var(--accent-green)">${formatCurrency(summary.total_paid || 0)}</div><div class="kpi-label">Collected</div></div>
        <div class="kpi-card"><div class="kpi-value">${invoices.length}</div><div class="kpi-label">Total Invoices</div></div>
      `;
    }

    if (invoices.length === 0) {
      container.innerHTML = '<div class="empty-state">No invoices yet.</div>';
      return;
    }

    let html = '<table class="invoices-table"><thead><tr><th>Invoice</th><th>Order</th><th>Client</th><th>Total</th><th>Paid</th><th>Status</th><th>Due Date</th><th>Overdue</th></tr></thead><tbody>';
    invoices.forEach(inv => {
      const statusCls = inv.status === 'paid' ? 'complete' :
                        inv.status === 'overdue_critical' ? 'critical' :
                        inv.status === 'overdue' ? 'overdue' :
                        inv.status === 'issued' ? 'flagged' : 'auto';
      const daysOverdue = inv.days_overdue || 0;
      const overdueHtml = daysOverdue > 0
        ? `<span style="color:var(--accent-red);font-weight:600">${daysOverdue}d</span>`
        : '<span style="color:var(--text-muted)">—</span>';
      const orderClick = inv.order_id ? `onclick="openOrderModal('${inv.order_id}')" class="clickable"` : '';

      html += `<tr>
        <td class="mono">${escapeHtml(inv.invoice_id)}</td>
        <td class="mono" ${orderClick} style="${inv.order_id ? 'cursor:pointer' : ''}">${escapeHtml(inv.order_id || '')}</td>
        <td>${escapeHtml(inv.client_name || inv.client_id || '')}</td>
        <td class="mono">${formatCurrency(inv.total)}</td>
        <td class="mono">${formatCurrency(inv.paid_amount || 0)}</td>
        <td><span class="status-badge ${statusCls}">${(inv.status || '').replace('_', ' ').toUpperCase()}</span></td>
        <td>${escapeHtml(inv.due_date || '')}</td>
        <td>${overdueHtml}</td>
      </tr>`;
    });
    html += '</tbody></table>';
    container.innerHTML = html;
  } catch (err) {
    container.innerHTML = '<div class="empty-state" style="color:var(--accent-red)">Failed to load invoices.</div>';
  }
}

// ============================================================
// DEMO ACTION HANDLER — Cascade on approval
// ============================================================

async function handleDemoAction(orderId, decision) {
  const resultsEl = document.getElementById('demo-results');

  // Show cascade animation
  resultsEl.innerHTML += `
    <div class="cascade-indicator" id="cascade-loading">
      <span class="loading-spinner"></span>
      <strong>Human decided: ${formatOptionLabel(decision)}</strong> — cascading to agents...
    </div>`;

  // Disable all action buttons
  document.querySelectorAll('.alert-actions button').forEach(btn => btn.disabled = true);

  try {
    const resp = await fetch('/api/orders/' + orderId + '/approve', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ decision: decision, notes: 'Demo decision: ' + decision })
    });
    const data = await resp.json();

    // Remove loading indicator
    const loadingEl = document.getElementById('cascade-loading');
    if (loadingEl) loadingEl.remove();

    // Render cascade results
    renderCascadeResults(data, resultsEl);

    // Refresh other views
    refreshAllViews();

  } catch (err) {
    const loadingEl = document.getElementById('cascade-loading');
    if (loadingEl) loadingEl.innerHTML = '<span style="color:var(--accent-red)">Cascade failed: ' + err.message + '</span>';
  }
}

function renderCascadeResults(data, container) {
  let html = '<div style="margin-top:16px"><div class="demo-results-label">Cascade Results</div>';

  // Stock updates
  const stockUpdates = data.stock_updates || [];
  if (stockUpdates.length > 0) {
    html += `
      <div class="result-step">
        <div class="result-step-header">
          <span class="result-step-title">STOCK UPDATE</span>
          <div class="result-step-meta">
            <span class="result-step-status complete">UPDATED</span>
          </div>
        </div>
        <div class="result-step-body">
          ${stockUpdates.map(s => `
            <div class="data-row">
              <span class="data-label">${escapeHtml(s.product_id)}</span>
              <span class="data-value mono">${s.old_stock_g}g → ${s.new_stock_g}g <span style="color:var(--accent-amber)">(-${s.quantity_g}g)</span></span>
            </div>
          `).join('')}
        </div>
      </div>`;
  }

  // Invoice
  if (data.invoice) {
    html += `
      <div class="result-step">
        <div class="result-step-header">
          <span class="result-step-title">INVOICE GENERATED</span>
          <div class="result-step-meta">
            <span class="result-step-status complete">ISSUED</span>
          </div>
        </div>
        <div class="result-step-body">
          ${renderInvoiceResult(data.invoice)}
        </div>
      </div>`;
  }

  // Compliance
  if (data.compliance) {
    html += `
      <div class="result-step">
        <div class="result-step-header">
          <span class="result-step-title">COMPLIANCE CHECK</span>
          <div class="result-step-meta">
            <span class="result-step-status ${data.compliance.compliance_status === 'compliant' ? 'complete' : 'flagged'}">${(data.compliance.compliance_status || '').toUpperCase()}</span>
          </div>
        </div>
        <div class="result-step-body">
          ${renderComplianceResult(data.compliance)}
        </div>
        ${data.compliance.agent_reasoning ? `<div class="result-step-reasoning"><strong>Agent:</strong> ${escapeHtml(data.compliance.agent_reasoning)}</div>` : ''}
      </div>`;
  }

  // Anomaly
  if (data.anomaly) {
    html += `
      <div class="result-step">
        <div class="result-step-header">
          <span class="result-step-title">ANOMALY CHECK</span>
          <div class="result-step-meta">
            <span class="result-step-status ${data.anomaly.severity === 'none' ? 'complete' : 'flagged'}">${(data.anomaly.severity || 'NONE').toUpperCase()}</span>
          </div>
        </div>
        <div class="result-step-body">
          ${renderAnomalyResult(data.anomaly)}
        </div>
      </div>`;
  }

  // New alerts
  const alerts = data.alerts_created || [];
  if (alerts.length > 0) {
    html += '<div class="demo-results-label" style="margin-top:12px">New Alerts Created</div>';
    alerts.forEach(a => {
      html += `
        <div class="alert-card" data-type="${a.type || 'order'}" style="margin-bottom:8px">
          <div class="alert-header">
            <span class="alert-type-badge ${a.type || 'order'}">${(a.type || '').toUpperCase()}</span>
            <span class="alert-source">${escapeHtml(a.source_agent || '')}</span>
          </div>
          <div class="alert-body">
            <p class="alert-summary">${escapeHtml(a.summary || '')}</p>
          </div>
        </div>`;
    });
  }

  // Summary
  html += `
    <div class="demo-summary" style="margin-top:12px">
      <span class="summary-text">Cascade complete. Order ${data.order?.status || 'processed'}. ${stockUpdates.length} stock update(s). ${alerts.length} new alert(s).</span>
    </div>`;

  html += '</div>';
  container.innerHTML += html;
}

// ============================================================
// VIEW: DASHBOARD
// ============================================================

async function loadDashboard() {
  const kpiRow = document.getElementById('kpi-row');
  const catalogContainer = document.getElementById('catalog-container');
  const activityContainer = document.getElementById('recent-activity');

  // Load KPIs
  try {
    const resp = await fetch('/api/dashboard');
    const stats = await resp.json();
    kpiRow.innerHTML = `
      <div class="kpi-card"><div class="kpi-value">${stats.total_orders || 0}</div><div class="kpi-label">Total Orders</div></div>
      <div class="kpi-card" style="border-color:var(--accent-green)"><div class="kpi-value" style="color:var(--accent-green)">${formatCurrency(stats.revenue_total || 0)}</div><div class="kpi-label">Revenue (Invoiced)</div></div>
      <div class="kpi-card"><div class="kpi-value">${stats.total_clients || 0}</div><div class="kpi-label">Active Clients</div></div>
      <div class="kpi-card" style="border-color:${stats.pending_alerts > 0 ? 'var(--accent-amber)' : 'var(--accent-green)'}"><div class="kpi-value" style="color:${stats.pending_alerts > 0 ? 'var(--accent-amber)' : 'var(--accent-green)'}">${stats.pending_alerts || 0}</div><div class="kpi-label">Pending Alerts</div></div>
    `;
  } catch (err) {
    kpiRow.innerHTML = '<div class="empty-state">Failed to load stats</div>';
  }

  // Load product catalog with editable prices
  try {
    const resp = await fetch('/api/products');
    const data = await resp.json();
    const products = data.products || [];

    let html = '<table class="invoices-table"><thead><tr><th>Product</th><th>Grade</th><th>Stock</th><th>Add Stock</th><th>Price A</th><th>Price B</th><th>Price C</th><th></th></tr></thead><tbody>';
    products.forEach(p => {
      const price = p.price_per_kg || {};
      const stockColor = p.current_stock_g > 500 ? 'var(--accent-green)' : p.current_stock_g > 100 ? 'var(--accent-amber)' : 'var(--accent-red)';
      html += `<tr id="product-row-${p.product_id}">
        <td><strong>${escapeHtml(p.common_name)}</strong><br><span style="color:var(--text-muted);font-size:11px">${escapeHtml(p.species)}</span></td>
        <td>${escapeHtml(p.grade)}</td>
        <td style="color:${stockColor};font-weight:600">${p.current_stock_g}g</td>
        <td><div style="display:flex;gap:4px"><input type="number" class="price-input" id="stock-${p.product_id}" placeholder="g" step="100" style="width:60px"><button class="btn-approve btn-small" onclick="addStock('${p.product_id}')" style="font-size:10px">+Add</button></div></td>
        <td><input type="number" class="price-input" id="price-${p.product_id}-A" value="${price.A || 0}" step="10"></td>
        <td><input type="number" class="price-input" id="price-${p.product_id}-B" value="${price.B || 0}" step="10"></td>
        <td><input type="number" class="price-input" id="price-${p.product_id}-C" value="${price.C || 0}" step="10"></td>
        <td><button class="btn-action btn-small" onclick="saveProductPrice('${p.product_id}')">Save</button></td>
      </tr>`;
    });
    html += '</tbody></table>';
    catalogContainer.innerHTML = html;
  } catch (err) {
    catalogContainer.innerHTML = '<div class="empty-state">Failed to load catalog</div>';
  }

  // Load today's production summary
  const prodContainer = document.getElementById('production-today');
  try {
    const resp = await fetch('/api/agents/log');
    const data = await resp.json();
    const log = data.log || [];
    const today = new Date().toISOString().split('T')[0];
    const prodEntries = log.filter(e => e.result === 'production_logged' && e.timestamp && e.timestamp.startsWith(today));

    if (prodEntries.length === 0) {
      prodContainer.innerHTML = '<div style="color:var(--text-muted);font-size:13px;padding:8px 0">No production logged today. Use the catalog below to add stock.</div>';
    } else {
      let totalG = 0;
      let html = '<div class="production-entries">';
      prodEntries.forEach(e => {
        const match = (e.detail || '').match(/Added (\d+)g of (.+?)\./);
        if (match) {
          totalG += parseInt(match[1]);
          html += `<div class="activity-entry">
            <span class="log-time">${formatTime(e.timestamp)}</span>
            <span style="color:var(--accent-green);font-weight:600">+${match[1]}g</span>
            <span class="activity-detail">${escapeHtml(match[2])}</span>
          </div>`;
        }
      });
      html += '</div>';
      html = `<div style="display:flex;align-items:center;gap:16px;margin-bottom:12px">
        <div class="kpi-card" style="flex:0 0 auto;padding:12px 20px;border-color:var(--accent-green)">
          <div class="kpi-value" style="color:var(--accent-green)">${(totalG / 1000).toFixed(1)}kg</div>
          <div class="kpi-label">Produced Today</div>
        </div>
        <div style="flex:1">${html}</div>
      </div>`;
      prodContainer.innerHTML = html;
    }
  } catch (err) {
    prodContainer.innerHTML = '<div class="empty-state">Failed to load production data</div>';
  }

  // Load recent activity (more entries)
  try {
    const resp = await fetch('/api/agents/log');
    const data = await resp.json();
    const log = data.log || [];
    if (log.length === 0) {
      activityContainer.innerHTML = '<div class="empty-state">No recent activity</div>';
    } else {
      activityContainer.innerHTML = log.slice(0, 15).map(entry => {
        const cls = agentClass(entry.agent);
        const orderRef = entry.order_id ? `<span class="clickable" onclick="openOrderModal('${entry.order_id}')">${escapeHtml(entry.order_id)}</span>` : '';
        return `<div class="activity-entry">
          <span class="log-time">${formatTime(entry.timestamp)}</span>
          <span class="log-agent agent-${cls}">${escapeHtml(entry.agent)}</span>
          ${orderRef}
          <span class="activity-detail">${escapeHtml(entry.action || entry.detail || '')}</span>
        </div>`;
      }).join('');
    }
  } catch (err) {
    activityContainer.innerHTML = '<div class="empty-state">Failed to load activity</div>';
  }
}

async function addStock(productId) {
  const input = document.getElementById(`stock-${productId}`);
  const qty = parseInt(input.value);
  if (!qty || qty <= 0) { input.focus(); return; }

  try {
    const resp = await fetch(`/api/products/${productId}/add-stock`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ quantity_g: qty })
    });
    const data = await resp.json();
    if (resp.ok) {
      showToast(`Added ${qty}g to ${productId}. Stock: ${data.old_stock_g}g → ${data.new_stock_g}g`);
      input.value = '';
      loadDashboard();
    }
  } catch (err) {
    showToast('Failed to add stock');
  }
}

async function saveProductPrice(productId) {
  const priceA = parseFloat(document.getElementById(`price-${productId}-A`).value) || 0;
  const priceB = parseFloat(document.getElementById(`price-${productId}-B`).value) || 0;
  const priceC = parseFloat(document.getElementById(`price-${productId}-C`).value) || 0;

  try {
    const resp = await fetch(`/api/products/${productId}/update-price`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ price_per_kg: { A: priceA, B: priceB, C: priceC } })
    });
    if (resp.ok) {
      showToast(`Prices updated for ${productId}`);
      refreshAllViews();
    }
  } catch (err) {
    showToast('Failed to update price');
  }
}

// ============================================================
// ORDER DETAIL MODAL
// ============================================================

async function openOrderModal(orderId) {
  const modal = document.getElementById('order-modal');
  const body = document.getElementById('modal-body');
  const title = document.getElementById('modal-title');

  title.textContent = `Order ${orderId}`;
  body.innerHTML = '<div class="empty-state"><span class="loading-spinner"></span> Loading...</div>';
  modal.style.display = 'flex';

  try {
    const resp = await fetch(`/api/orders/${orderId}`);
    const data = await resp.json();
    const order = data.order || {};
    const invoice = data.invoice;
    const client = data.client;
    const logEntries = data.log_entries || [];

    const items = (order.items || []);
    const flags = (order.flags || []);

    let html = '';

    // Status + dates
    html += `<div class="modal-section">
      <div class="data-row"><span class="data-label">Status</span><span class="data-value"><span class="status-badge ${order.status}">${(order.status || '').replace('_',' ').toUpperCase()}</span></span></div>
      <div class="data-row"><span class="data-label">Created</span><span class="data-value">${escapeHtml(order.created_at || '')}</span></div>
      <div class="data-row"><span class="data-label">Delivery</span><span class="data-value">${escapeHtml(order.delivery_date || '—')} to ${escapeHtml(order.destination || '—')}</span></div>
    </div>`;

    // Client info
    if (client) {
      html += `<div class="modal-section">
        <div class="modal-section-title">Client</div>
        <div class="data-row"><span class="data-label">Name</span><span class="data-value">${escapeHtml(client.name)}</span></div>
        <div class="data-row"><span class="data-label">Tier</span><span class="data-value"><strong>${escapeHtml(client.tier)}</strong></span></div>
        <div class="data-row"><span class="data-label">Contact</span><span class="data-value">${escapeHtml(client.contact_person || '')}</span></div>
        <div class="data-row"><span class="data-label">Payment Terms</span><span class="data-value">${escapeHtml(client.payment_terms || '')}</span></div>
        <div class="data-row"><span class="data-label">Reliability</span><span class="data-value">${client.payment_reliability ? (client.payment_reliability * 100).toFixed(0) + '%' : '—'}</span></div>
      </div>`;
    }

    // Items
    if (items.length > 0) {
      html += `<div class="modal-section">
        <div class="modal-section-title">Items</div>
        <table class="invoices-table"><thead><tr><th>Product</th><th>Species</th><th>Qty</th><th>Price/kg</th><th>Total</th></tr></thead><tbody>`;
      items.forEach(item => {
        html += `<tr>
          <td>${escapeHtml(item.product_id || '')}</td>
          <td>${escapeHtml(item.species || '')}</td>
          <td class="mono">${item.quantity_g || 0}g</td>
          <td class="mono">${formatCurrency(item.unit_price_kg)}</td>
          <td class="mono">${formatCurrency(item.line_total)}</td>
        </tr>`;
      });
      html += `</tbody></table>
        <div class="data-row" style="margin-top:8px;font-weight:600"><span class="data-label">Subtotal</span><span class="data-value mono">${formatCurrency(order.subtotal)}</span></div>
      </div>`;
    }

    // Flags
    if (flags.length > 0) {
      html += `<div class="modal-section">
        <div class="modal-section-title">Flags</div>
        <div class="card-flags">${flags.map(f => `<span class="flag-badge">${escapeHtml(typeof f === 'string' ? f : f.type || '')}</span>`).join('')}</div>
      </div>`;
    }

    // Agent reasoning
    if (order.agent_reasoning) {
      html += `<div class="modal-section">
        <div class="modal-section-title">Agent Analysis</div>
        <div class="result-step-reasoning"><strong>Agent:</strong> ${escapeHtml(order.agent_reasoning)}</div>
      </div>`;
    }

    // Related invoice
    if (invoice) {
      html += `<div class="modal-section">
        <div class="modal-section-title">Invoice</div>
        <div class="data-row"><span class="data-label">Invoice ID</span><span class="data-value clickable mono" onclick="closeOrderModal(); switchView('invoices')">${escapeHtml(invoice.invoice_id)}</span></div>
        <div class="data-row"><span class="data-label">Total</span><span class="data-value mono">${formatCurrency(invoice.total)}</span></div>
        <div class="data-row"><span class="data-label">Status</span><span class="data-value"><span class="status-badge ${invoice.status}">${(invoice.status || '').toUpperCase()}</span></span></div>
        <div class="data-row"><span class="data-label">Due</span><span class="data-value">${escapeHtml(invoice.due_date || '')}</span></div>
      </div>`;
    }

    // Agent log for this order
    if (logEntries.length > 0) {
      html += `<div class="modal-section">
        <div class="modal-section-title">Agent Activity</div>`;
      logEntries.slice(0, 10).forEach(entry => {
        const cls = agentClass(entry.agent);
        html += `<div class="activity-entry">
          <span class="log-time">${formatTime(entry.timestamp)}</span>
          <span class="log-agent agent-${cls}">${escapeHtml(entry.agent)}</span>
          <span class="activity-detail">${escapeHtml(entry.detail || entry.action || '')}</span>
        </div>`;
      });
      html += '</div>';
    }

    // Actions for pending orders
    if (order.status === 'pending_review') {
      html += `<div class="modal-section" style="border-top:1px solid var(--bg-hover);padding-top:16px">
        <div class="card-actions">
          <button class="btn-approve" onclick="approveOrder('${orderId}'); closeOrderModal()">Approve</button>
          <button class="btn-warn" onclick="approveOrder('${orderId}'); closeOrderModal()">Call First</button>
          <button class="btn-danger" onclick="rejectOrder('${orderId}'); closeOrderModal()">Reject</button>
        </div>
      </div>`;
    }

    body.innerHTML = html;
  } catch (err) {
    body.innerHTML = `<div class="empty-state" style="color:var(--accent-red)">Failed to load order: ${err.message}</div>`;
  }
}

function closeOrderModal() {
  document.getElementById('order-modal').style.display = 'none';
}

// Close modal on overlay click
document.addEventListener('click', (e) => {
  if (e.target.id === 'order-modal') closeOrderModal();
});

// Close modal on Escape
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') closeOrderModal();
});

// ============================================================
// VIEW: CHAT ASSISTANT
// ============================================================

async function sendChat() {
  const input = document.getElementById('chat-input');
  const container = document.getElementById('chat-container');
  const message = input.value.trim();
  if (!message) return;

  // Add user message
  container.innerHTML += `<div class="chat-message user"><div class="chat-bubble">${escapeHtml(message)}</div></div>`;
  input.value = '';
  container.scrollTop = container.scrollHeight;

  // Show typing indicator
  container.innerHTML += `<div class="chat-message assistant" id="chat-typing"><div class="chat-bubble"><span class="loading-spinner"></span> Thinking...</div></div>`;
  container.scrollTop = container.scrollHeight;

  try {
    const resp = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message })
    });
    const data = await resp.json();

    // Remove typing indicator
    const typing = document.getElementById('chat-typing');
    if (typing) typing.remove();

    // Add assistant response
    const responseHtml = (data.response || 'No response').replace(/\n/g, '<br>');
    container.innerHTML += `<div class="chat-message assistant"><div class="chat-bubble">${responseHtml}</div></div>`;
    container.scrollTop = container.scrollHeight;
  } catch (err) {
    const typing = document.getElementById('chat-typing');
    if (typing) typing.remove();
    container.innerHTML += `<div class="chat-message assistant"><div class="chat-bubble" style="color:var(--accent-red)">Connection error. Is the server running?</div></div>`;
  }
}

// ============================================================
// CROSS-VIEW SYNC
// ============================================================

function refreshAllViews() {
  // Refresh alert badge
  fetch('/api/alerts').then(r => r.json()).then(data => {
    updateAlertsBadge(data.total_pending || 0);
  }).catch(() => {});

  // Refresh agent bar
  refreshAgentBar();

  // Refresh active view
  const activeBtn = document.querySelector('.nav-btn.active');
  if (activeBtn) {
    const view = activeBtn.dataset.view;
    if (view === 'alerts') loadAlerts();
    if (view === 'orders') loadOrders();
    if (view === 'agents') loadAgentLog();
  }
}

// ============================================================
// AGENT BAR (Footer Ticker)
// ============================================================

async function refreshAgentBar() {
  try {
    const resp = await fetch('/api/agents/log?limit=3');
    const data = await resp.json();
    const log = data.log || [];
    const bar = document.getElementById('agent-bar');

    if (log.length === 0) {
      bar.innerHTML = '<span class="agent-bar-entry" style="color:var(--text-muted)">No agent activity yet</span>';
      return;
    }

    bar.innerHTML = log.map(entry => {
      const cls = agentClass(entry.agent);
      return `
        <span class="agent-bar-entry">
          <span class="bar-time">${formatTime(entry.timestamp)}</span>
          <span class="bar-agent ${cls}">${escapeHtml(entry.agent)}:</span>
          <span>${escapeHtml(entry.action || entry.detail || '')}</span>
        </span>`;
    }).join('');

  } catch (err) {
    // Silently fail — bar is non-critical
  }
}

// ============================================================
// INIT
// ============================================================

async function init() {
  // Load dashboard as default view
  loadDashboard();

  // Load agent bar
  refreshAgentBar();

  // Load alerts badge count
  try {
    const resp = await fetch('/api/alerts');
    const data = await resp.json();
    updateAlertsBadge(data.total_pending || 0);
  } catch (e) {}

  // Auto-refresh agent bar every 5 seconds
  setInterval(refreshAgentBar, 5000);
}

// Start
window.addEventListener('DOMContentLoaded', init);
