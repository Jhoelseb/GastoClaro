const CATEGORIES = ["Alimentación", "Transporte", "Vivienda", "Salud", "Educación"];
const CATEGORY_META = {
  "Alimentación": { color: "#a78bfa", icon: "◉", tint: "#a78bfa22" },
  "Transporte": { color: "#e7a1e9", icon: "⌁", tint: "#e7a1e922" },
  "Vivienda": { color: "#8ce5e8", icon: "⌂", tint: "#8ce5e822" },
  "Salud": { color: "#a8e6bd", icon: "✚", tint: "#a8e6bd22" },
  "Educación": { color: "#f4c27a", icon: "▤", tint: "#f4c27a22" },
};
const money = new Intl.NumberFormat("es-BO", { style: "currency", currency: "BOB", minimumFractionDigits: 2 });
const number = new Intl.NumberFormat("es-BO", { maximumFractionDigits: 2 });
const $ = (selector) => document.querySelector(selector);
const state = { summary: null, expenses: [], selectedMonth: "", toastTimer: null };

function localISODate(date = new Date()) {
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, "0");
  const d = String(date.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}
function moneyText(value) {
  const n = Number(value ?? 0);
  return money.format(Number.isFinite(n) ? n : 0).replace("BOB", "Bs");
}
function monthLabel(value) {
  const [year, month] = value.split("-").map(Number);
  return new Intl.DateTimeFormat("es-BO", { month: "long", year: "numeric" }).format(new Date(year, month - 1, 1));
}
function monthBounds(value) {
  const [year, month] = value.split("-").map(Number);
  const lastDay = new Date(year, month, 0).getDate();
  return { year, month, start: `${year}-${String(month).padStart(2, "0")}-01`, end: `${year}-${String(month).padStart(2, "0")}-${lastDay}` };
}
function escapeHTML(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[char]));
}
function categoryMeta(category) {
  return CATEGORY_META[category] || { color: "#a78bfa", icon: "•", tint: "#a78bfa22" };
}
function setApiStatus(status, message) {
  const node = $("#apiStatus");
  node.className = `api-status ${status}`;
  node.querySelector("span").textContent = message;
}
async function apiRequest(url, options = {}) {
  const response = await fetch(url, {
    ...options,
    headers: { ...(options.body ? { "Content-Type": "application/json" } : {}), ...(options.headers || {}) },
  });
  const text = await response.text();
  let payload = null;
  try { payload = text ? JSON.parse(text) : null; } catch { payload = text; }
  if (!response.ok) {
    const detail = payload && typeof payload === "object" ? payload.detail : null;
    throw new Error(Array.isArray(detail) ? detail.map((item) => item.msg || JSON.stringify(item)).join(", ") : (detail || `Error HTTP ${response.status}`));
  }
  return payload;
}
function showToast(message) {
  const toast = $("#toast");
  toast.textContent = message;
  toast.classList.add("show");
  clearTimeout(state.toastTimer);
  state.toastTimer = setTimeout(() => toast.classList.remove("show"), 3200);
}
function openModal(id) {
  const modal = document.getElementById(id);
  modal.classList.add("open");
  modal.setAttribute("aria-hidden", "false");
}
function closeModal(modal) {
  modal.classList.remove("open");
  modal.setAttribute("aria-hidden", "true");
}
function openBudgetModal(category = "") {
  const form = $("#budgetForm");

  form.reset();
  $("#budgetError").textContent = "";

  const categorySelect = form.elements.namedItem("category");

  if (category && categorySelect) {
    categorySelect.value = category;
  }

  openModal("budgetModal");
}
function setupCategorySelects() {
  document.querySelectorAll('select[name="category"]').forEach((select) => {
    select.innerHTML = CATEGORIES.map((category) => `<option value="${escapeHTML(category)}">${escapeHTML(category)}</option>`).join("");
  });
}
function renderStats(summary) {
  const rows = summary.categories || [];
  const totalSpent = rows.reduce((sum, item) => sum + Number(item.total_spent || 0), 0);
  const budgetRows = rows.filter((item) => item.budget_amount !== null && item.budget_amount !== undefined);
  const totalBudget = budgetRows.reduce((sum, item) => sum + Number(item.budget_amount || 0), 0);
  const available = budgetRows.reduce((sum, item) => sum + Number(item.remaining || 0), 0);
  const exceeded = rows.filter((item) => String(item.status).toUpperCase() === "EXCEDIDO").length;
  $("#totalSpent").textContent = moneyText(totalSpent);
  $("#totalBudget").textContent = moneyText(totalBudget);
  $("#availableBudget").textContent = moneyText(available);
  $("#availableBudget").classList.toggle("negative-value", available < 0);
  $("#availableCaption").textContent = budgetRows.length ? "En categorías con presupuesto" : "Todavía no hay límites definidos";
  $("#exceededCount").textContent = String(exceeded).padStart(2, "0");
  $("#headingPeriod").textContent = monthLabel(state.selectedMonth);
  $("#trendTotal").textContent = moneyText(totalSpent);
  $("#donutTotal").textContent = moneyText(totalSpent);
}
function renderDonut(rows) {
  const spentRows = rows.filter((item) => Number(item.total_spent || 0) > 0);
  const total = spentRows.reduce((sum, item) => sum + Number(item.total_spent), 0);
  const chart = $("#donutChart");
  if (!total) {
    chart.style.background = "conic-gradient(#343541 0 100%)";
    $("#categoryLegend").innerHTML = '<div class="empty-note">Todavía no hay gastos registrados en este período.</div>';
    return;
  }
  let cursor = 0;
  const stops = [];
  for (const item of spentRows) {
    const start = cursor;
    cursor += Number(item.total_spent) / total * 100;
    stops.push(`${categoryMeta(item.category).color} ${start}% ${cursor}%`);
  }
  chart.style.background = `conic-gradient(${stops.join(",")})`;
  $("#categoryLegend").innerHTML = spentRows
    .sort((a, b) => Number(b.total_spent) - Number(a.total_spent))
    .map((item) => {
      const meta = categoryMeta(item.category);
      return `<div class="legend-item"><span class="legend-swatch" style="background:${meta.color}"></span><span class="legend-name">${escapeHTML(item.category)}</span><strong class="legend-value">${number.format(Number(item.total_spent) / total * 100)}%</strong></div>`;
    }).join("");
}

function renderBudgets(rows) {
  const host = $("#budgetGrid");

  if (!rows.length) {
    host.innerHTML =
      '<div class="empty-note">No hay categorías para mostrar.</div>';
    return;
  }

  host.innerHTML = rows.map((item) => {
    const meta = categoryMeta(item.category);
    const spent = Number(item.total_spent || 0);
    const budget =
      item.budget_amount == null
        ? null
        : Number(item.budget_amount);

    const percent =
      budget !== null && budget > 0
        ? (spent / budget) * 100
        : 0;

    const exceeded =
      String(item.status).toUpperCase() === "EXCEDIDO" ||
      (budget !== null && spent > budget);

    const warning =
      !exceeded && budget !== null && percent >= 80;

    const statusClass =
      budget === null
        ? "status-no-budget"
        : exceeded
          ? "status-exceeded"
          : warning
            ? "status-warning"
            : "status-ok";

    const statusText =
      budget === null
        ? "Sin presupuesto"
        : exceeded
          ? "Excedido"
          : warning
            ? "Cerca del límite"
            : "En control";

    const fillClass =
      exceeded ? "exceeded" : warning ? "warning" : "";

    const width =
      budget === null ? 0 : Math.min(percent, 100);

    const budgetAction =
      budget === null
        ? `<button
            type="button"
            class="budget-add-button"
            data-budget-category="${escapeHTML(item.category)}"
            aria-label="Crear presupuesto para ${escapeHTML(item.category)}"
          >＋</button>`
        : `<span>${
            exceeded
              ? `−${moneyText(Math.abs(Number(item.remaining || 0)))}`
              : `${moneyText(Number(item.remaining || 0))} restante`
          }</span>`;

    return `
      <article class="budget-card">

        <div class="budget-card-top">
          <div class="category-ident">
            <span
              class="category-icon"
              style="color:${meta.color};background:${meta.tint}"
            >${meta.icon}</span>

            <span class="category-name">
              ${escapeHTML(item.category)}
            </span>
          </div>

          <span class="budget-status ${statusClass}">
            ${statusText}
          </span>
        </div>

        <div class="budget-amounts">
          <strong>${moneyText(spent)}</strong>
          <span>
            ${budget === null ? "Sin límite" : `de ${moneyText(budget)}`}
          </span>
        </div>

        <div class="progress-track">
          <div
            class="progress-fill ${fillClass}"
            style="width:${width}%"
          ></div>
        </div>

        <div class="budget-foot">
          <span>
            ${budget === null
              ? "Define un presupuesto"
              : `${number.format(percent)}% utilizado`}
          </span>

          ${budgetAction}
        </div>

      </article>
    `;
  }).join("");
}

function renderTransactions(expenses) {
  const sorted = [...expenses].sort((a, b) => String(b.expense_date).localeCompare(String(a.expense_date)));
  $("#movementCount").textContent = `${sorted.length} ${sorted.length === 1 ? "movimiento" : "movimientos"}`;
  if (!sorted.length) {
    $("#transactionsBody").innerHTML = '<tr><td colspan="4" class="empty-cell">No hay gastos registrados en este período.</td></tr>';
    return;
  }
  $("#transactionsBody").innerHTML = sorted.slice(0, 10).map((item) => {
    const meta = categoryMeta(item.category);
    const date = new Date(`${item.expense_date}T12:00:00`);
    const dateText = new Intl.DateTimeFormat("es-BO", { day: "2-digit", month: "short", year: "numeric" }).format(date);
    return `<tr>
      <td><div class="transaction-title"><span class="transaction-symbol" style="color:${meta.color};background:${meta.tint}">${meta.icon}</span>${escapeHTML(item.description)}</div></td>
      <td><span class="category-pill">${escapeHTML(item.category)}</span></td>
      <td>${dateText}</td>
      <td class="amount-cell">${moneyText(item.amount)}</td>
    </tr>`;
  }).join("");
}
function renderTrend(expenses) {
  const { year, month } = monthBounds(state.selectedMonth);
  const days = new Date(year, month, 0).getDate();
  const daily = Array(days).fill(0);
  expenses.forEach((item) => {
    const day = Number(String(item.expense_date).slice(-2));
    if (day >= 1 && day <= days) daily[day - 1] += Number(item.amount || 0);
  });
  const max = Math.max(...daily, 1);
  const width = 720, height = 180, left = 8, right = 8, top = 15, bottom = 25;
  const plotW = width - left - right, plotH = height - top - bottom;
  const points = daily.map((value, index) => ({
    x: left + (days === 1 ? 0 : index / (days - 1)) * plotW,
    y: top + plotH - (value / max) * plotH,
  }));
  const path = points.map((p, i) => `${i ? "L" : "M"} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(" ");
  const area = `${path} L ${points[points.length - 1].x} ${top + plotH} L ${points[0].x} ${top + plotH} Z`;
  const grid = [0, .33, .66, 1].map((ratio) => {
    const y = top + plotH - ratio * plotH;
    return `<line x1="${left}" y1="${y}" x2="${width-right}" y2="${y}" stroke="#ffffff0d" stroke-dasharray="3 6"/>`;
  }).join("");
  const ticks = [1, Math.ceil(days / 4), Math.ceil(days / 2), Math.ceil(days * 3 / 4), days]
    .filter((value, index, array) => array.indexOf(value) === index)
    .map((day) => {
      const x = left + (days === 1 ? 0 : (day - 1) / (days - 1)) * plotW;
      return `<text x="${x}" y="${height-3}" fill="#777887" font-size="10" text-anchor="middle">${day}</text>`;
    }).join("");
  const dots = points.filter((p, index) => daily[index] > 0).map((p) => `<circle cx="${p.x}" cy="${p.y}" r="3.5" fill="#c7b5ff" stroke="#242035" stroke-width="2"/>`).join("");
  $("#trendChart").innerHTML = `<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="Gráfico diario de gastos">
    <defs><linearGradient id="areaFill" x1="0" x2="0" y1="0" y2="1"><stop offset="0%" stop-color="#a78bfa" stop-opacity=".28"/><stop offset="100%" stop-color="#a78bfa" stop-opacity="0"/></linearGradient></defs>
    ${grid}<path d="${area}" fill="url(#areaFill)"/><path d="${path}" fill="none" stroke="#b9a5ff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>${dots}${ticks}
  </svg>`;
}
async function loadDashboard() {
  const picker = $("#monthPicker");
  const selected = picker.value || localISODate().slice(0, 7);
  state.selectedMonth = selected;
  const { year, month, start, end } = monthBounds(selected);
  $("#headingPeriod").textContent = monthLabel(selected);
  setApiStatus("", "Actualizando...");
  try {
    const [summary, expenses] = await Promise.all([
      apiRequest(`/api/summary/monthly?year=${year}&month=${month}`),
      apiRequest(`/api/expenses?start_date=${start}&end_date=${end}`),
    ]);
    state.summary = summary;
    state.expenses = expenses;
    renderStats(summary);
    renderDonut(summary.categories || []);
    renderBudgets(summary.categories || []);
    renderTransactions(expenses);
    renderTrend(expenses);
    setApiStatus("online", "API conectada");
  } catch (error) {
    setApiStatus("offline", "Sin conexión");
    showToast(`No se pudieron cargar los datos: ${error.message}`);
    $("#trendChart").innerHTML = '<div class="chart-placeholder">No fue posible cargar el gráfico.</div>';
    $("#categoryLegend").innerHTML = '<div class="empty-note">No se pudieron cargar las categorías.</div>';
    $("#budgetGrid").innerHTML = '<div class="empty-note">No se pudieron cargar los presupuestos.</div>';
    $("#transactionsBody").innerHTML = `<tr><td colspan="4" class="empty-cell">${escapeHTML(error.message)}</td></tr>`;
  }
}
async function submitExpense(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const button = $("#saveExpenseButton");
  const errorNode = $("#expenseError");
  errorNode.textContent = "";
  button.disabled = true;
  button.textContent = "Guardando...";
  const data = new FormData(form);
  const payload = {
    amount: String(data.get("amount")),
    category: String(data.get("category")),
    expense_date: String(data.get("expense_date")),
    description: String(data.get("description")).trim(),
  };
  try {
    const result = await apiRequest("/api/expenses", { method: "POST", body: JSON.stringify(payload) });
    closeModal($("#expenseModal"));
    form.reset();
    form.elements.expense_date.value = localISODate();
    await loadDashboard();
    showToast(result.alert ? `Gasto guardado. Alerta: ${result.alert}` : "Gasto registrado correctamente.");
  } catch (error) {
    errorNode.textContent = error.message;
  } finally {
    button.disabled = false;
    button.textContent = "Guardar gasto";
  }
}
async function submitBudget(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const button = $("#saveBudgetButton");
  const errorNode = $("#budgetError");
  errorNode.textContent = "";
  button.disabled = true;
  button.textContent = "Guardando...";
  const data = new FormData(form);
  const payload = { category: String(data.get("category")), monthly_amount: String(data.get("monthly_amount")) };
  try {
    await apiRequest("/api/budgets", { method: "POST", body: JSON.stringify(payload) });
    closeModal($("#budgetModal"));
    form.reset();
    await loadDashboard();
    showToast("Presupuesto guardado correctamente.");
  } catch (error) {
    errorNode.textContent = error.message;
  } finally {
    button.disabled = false;
    button.textContent = "Guardar presupuesto";
  }
}
function setupEvents() {
  $("#monthPicker").addEventListener("change", loadDashboard);
  $("#openExpenseModal").addEventListener("click", () => openModal("expenseModal"));
  $("#openBudgetModal").addEventListener("click", () => {
  openBudgetModal();
});
$("#budgetGrid").addEventListener("click", (event) => {
  const button = event.target.closest("[data-budget-category]");

  if (!button) return;

  const category = button.dataset.budgetCategory;

  openBudgetModal(category);
});
  $("#expenseForm").addEventListener("submit", submitExpense);
  $("#budgetForm").addEventListener("submit", submitBudget);
  document.querySelectorAll("[data-close-modal]").forEach((button) => button.addEventListener("click", () => {
    const modal = button.closest(".modal-backdrop");
    if (modal) closeModal(modal);
  }));
  document.querySelectorAll(".modal-backdrop").forEach((modal) => modal.addEventListener("click", (event) => {
    if (event.target === modal) closeModal(modal);
  }));
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") document.querySelectorAll(".modal-backdrop.open").forEach(closeModal);
  });
  document.querySelectorAll(".nav-link").forEach((link) => link.addEventListener("click", () => {
    document.querySelectorAll(".nav-link").forEach((item) => item.classList.remove("active"));
    link.classList.add("active");
    $("#sidebar").classList.remove("open");
  }));
  $("#mobileMenu").addEventListener("click", () => $("#sidebar").classList.toggle("open"));
}
function initialize() {
  const currentMonth = localISODate().slice(0, 7);
  $("#monthPicker").value = currentMonth;
  $("#todayLabel").textContent = new Intl.DateTimeFormat("es-BO", { weekday: "long", day: "numeric", month: "long" }).format(new Date());
  $("#yearNow").textContent = new Date().getFullYear();
  $("#expenseForm").elements.expense_date.value = localISODate();
  setupCategorySelects();
  setupEvents();
  loadDashboard();
}
document.addEventListener("DOMContentLoaded", initialize);
