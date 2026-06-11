/* ============================================================================
   Dashboard front-end (vanilla JS, no build step).
   Handles navigation, data fetching, skeleton/empty/error states, modal forms,
   client-side validation and toasts. Talks to the JSON API at /api.
   ========================================================================== */
(function () {
  "use strict";

  var shell = document.querySelector(".app-shell");
  var CSRF = shell ? shell.getAttribute("data-csrf") : "";

  /* ---- Resource metadata: columns + form field definitions --------------- */
  var RESOURCES = {
    customers: {
      title: "Customers",
      endpoint: "/api/customers",
      columns: [
        { key: "id", label: "ID" },
        { key: "customer_name", label: "Customer" },
        { key: "product_name", label: "Product" },
        { key: "created_at", label: "Created", type: "date" }
      ],
      fields: [
        { name: "customer_name", label: "Customer name", type: "text", required: true },
        { name: "product_name", label: "Product name", type: "text", required: true }
      ]
    },
    products: {
      title: "Products",
      endpoint: "/api/products",
      columns: [
        { key: "id", label: "ID" },
        { key: "seller_name", label: "Seller" },
        { key: "product_type", label: "Type" },
        { key: "product_brand", label: "Brand" },
        { key: "products_available", label: "Stock" }
      ],
      fields: [
        { name: "seller_name", label: "Seller name", type: "text", required: true },
        { name: "product_type", label: "Product type", type: "text", required: true },
        { name: "product_brand", label: "Product brand", type: "text", required: true },
        { name: "products_available", label: "Products available", type: "number", required: true, min: 0 }
      ]
    },
    orders: {
      title: "Orders",
      endpoint: "/api/orders",
      columns: [
        { key: "id", label: "ID" },
        { key: "customer_name", label: "Customer" },
        { key: "product_name", label: "Product" },
        { key: "demanding_quantity", label: "Qty" }
      ],
      fields: [
        { name: "customer_name", label: "Customer name", type: "text", required: true },
        { name: "product_name", label: "Product name", type: "text", required: true },
        { name: "demanding_quantity", label: "Quantity", type: "number", required: true, min: 1 }
      ]
    },
    "order-details": {
      title: "Deliveries",
      endpoint: "/api/order-details",
      columns: [
        { key: "id", label: "ID" },
        { key: "customer_name", label: "Customer" },
        { key: "mobile_number", label: "Mobile" },
        { key: "address", label: "Address" },
        { key: "date_to_deliver", label: "Deliver by", type: "date" }
      ],
      fields: [
        { name: "customer_name", label: "Customer name", type: "text", required: true },
        { name: "mobile_number", label: "Mobile number", type: "tel", required: true },
        { name: "address", label: "Address", type: "textarea", required: true },
        { name: "date_to_deliver", label: "Delivery date", type: "date", required: true }
      ]
    },
    cancellations: {
      title: "Cancellations",
      endpoint: "/api/cancellations",
      columns: [
        { key: "id", label: "ID" },
        { key: "customer_name", label: "Customer" },
        { key: "order_number", label: "Order #" },
        { key: "products_contained", label: "Products" },
        { key: "confirmed", label: "Confirmed", type: "bool" }
      ],
      fields: [
        { name: "customer_name", label: "Customer name", type: "text", required: true },
        { name: "order_number", label: "Order number", type: "text", required: true },
        { name: "products_contained", label: "Products contained", type: "text", required: true },
        { name: "reason_for_cancelling", label: "Reason for cancelling", type: "textarea", required: true },
        { name: "confirmed", label: "Confirm cancellation", type: "checkbox" }
      ]
    }
  };

  var STAT_META = [
    { key: "customers", label: "Customers", icon: "👥", accent: "var(--accent-1)" },
    { key: "products", label: "Products", icon: "📦", accent: "var(--accent-3)" },
    { key: "orders", label: "Orders", icon: "🛒", accent: "var(--accent-2)" },
    { key: "total_stock", label: "Total stock", icon: "🏷️", accent: "var(--accent-4)" },
    { key: "cancellations", label: "Cancellations", icon: "✖️", accent: "var(--danger)" }
  ];

  /* ---- Small DOM helpers ------------------------------------------------- */
  function el(tag, attrs, html) {
    var node = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) { node.setAttribute(k, attrs[k]); });
    if (html != null) node.innerHTML = html;
    return node;
  }
  function escapeHtml(value) {
    return String(value == null ? "" : value)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }
  function fmtCell(value, col) {
    if (col.type === "bool") {
      return value
        ? '<span class="badge badge--yes">Yes</span>'
        : '<span class="badge badge--no">No</span>';
    }
    if (col.type === "date" && value) return escapeHtml(String(value).slice(0, 10));
    return escapeHtml(value);
  }

  /* ---- Toasts ------------------------------------------------------------ */
  function toast(message, kind) {
    var stack = document.getElementById("toast-stack");
    var node = el("div", { class: "toast toast--" + (kind || "success"), role: "status" }, escapeHtml(message));
    stack.appendChild(node);
    setTimeout(function () {
      node.style.opacity = "0";
      node.style.transition = "opacity .3s";
      setTimeout(function () { node.remove(); }, 300);
    }, 3200);
  }

  /* ---- API client -------------------------------------------------------- */
  function apiGet(url) {
    return fetch(url, { headers: { Accept: "application/json" } }).then(function (r) {
      if (r.status === 401) { window.location.href = "/login"; throw new Error("auth"); }
      if (!r.ok) throw new Error("Request failed (" + r.status + ")");
      return r.json();
    });
  }
  function apiPost(url, body) {
    return fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CSRF-Token": CSRF },
      body: JSON.stringify(body)
    }).then(function (r) {
      return r.json().then(function (data) {
        if (!r.ok) throw new Error(data && data.error ? data.error : "Request failed");
        return data;
      });
    });
  }

  /* ---- Rendering states -------------------------------------------------- */
  function showSkeleton(key) {
    var state = document.querySelector('[data-state="' + key + '"]');
    var table = document.querySelector('[data-table="' + key + '"]');
    table.classList.add("is-hidden");
    state.innerHTML = "";
    for (var i = 0; i < 5; i++) state.appendChild(el("div", { class: "skeleton skeleton-row" }));
  }
  function showEmpty(key) {
    var state = document.querySelector('[data-state="' + key + '"]');
    document.querySelector('[data-table="' + key + '"]').classList.add("is-hidden");
    state.innerHTML =
      '<div class="state"><span class="state__icon">🗂️</span>' +
      '<div class="state__title">No records yet</div>' +
      '<div>Click “Add” above to create your first entry.</div></div>';
  }
  function showError(key, message) {
    var state = document.querySelector('[data-state="' + key + '"]');
    document.querySelector('[data-table="' + key + '"]').classList.add("is-hidden");
    state.innerHTML =
      '<div class="state state--error"><span class="state__icon">⚠️</span>' +
      '<div class="state__title">Could not load data</div>' +
      "<div>" + escapeHtml(message) + "</div></div>";
  }

  function renderTable(key) {
    var meta = RESOURCES[key];
    showSkeleton(key);
    return apiGet(meta.endpoint).then(function (rows) {
      var state = document.querySelector('[data-state="' + key + '"]');
      var table = document.querySelector('[data-table="' + key + '"]');
      state.innerHTML = "";
      if (!rows.length) { showEmpty(key); return; }

      var thead = table.querySelector("thead");
      var tbody = table.querySelector("tbody");
      thead.innerHTML = "<tr>" + meta.columns.map(function (c) {
        return "<th>" + escapeHtml(c.label) + "</th>";
      }).join("") + "</tr>";
      tbody.innerHTML = rows.map(function (row) {
        return "<tr>" + meta.columns.map(function (c) {
          return "<td>" + fmtCell(row[c.key], c) + "</td>";
        }).join("") + "</tr>";
      }).join("");
      table.classList.remove("is-hidden");
    }).catch(function (err) {
      if (err.message !== "auth") showError(key, err.message);
    });
  }

  /* ---- Stats ------------------------------------------------------------- */
  function renderStats() {
    var grid = document.getElementById("stat-grid");
    grid.innerHTML = "";
    for (var i = 0; i < STAT_META.length; i++) {
      grid.appendChild(el("div", { class: "skeleton skeleton-stat" }));
    }
    apiGet("/api/stats").then(function (stats) {
      grid.innerHTML = "";
      STAT_META.forEach(function (meta, idx) {
        var card = el("div", { class: "stat-card", style: "--accent:" + meta.accent + ";animation-delay:" + (idx * 50) + "ms" });
        card.innerHTML =
          '<span class="stat-card__icon">' + meta.icon + "</span>" +
          '<div class="stat-card__label">' + escapeHtml(meta.label) + "</div>" +
          '<div class="stat-card__value">' + escapeHtml(stats[meta.key] != null ? stats[meta.key] : 0) + "</div>";
        grid.appendChild(card);
      });
    }).catch(function () {
      grid.innerHTML = '<div class="state state--error"><span class="state__icon">⚠️</span>' +
        '<div class="state__title">Stats unavailable</div></div>';
    });
  }

  /* ---- Navigation -------------------------------------------------------- */
  function switchView(view) {
    document.querySelectorAll(".nav-link[data-view]").forEach(function (b) {
      b.classList.toggle("is-active", b.getAttribute("data-view") === view);
    });
    document.querySelectorAll(".panel").forEach(function (p) {
      p.classList.toggle("is-hidden", p.getAttribute("data-panel") !== view);
    });
    var titleMap = { overview: "Overview" };
    Object.keys(RESOURCES).forEach(function (k) { titleMap[k] = RESOURCES[k].title; });
    document.getElementById("view-title").textContent = titleMap[view] || "Overview";
    shell.classList.remove("nav-open");

    if (view === "overview") { renderStats(); }
    else if (RESOURCES[view]) { renderTable(view); }
  }

  /* ---- Modal form -------------------------------------------------------- */
  var backdrop = document.getElementById("modal-backdrop");
  var form = document.getElementById("modal-form");
  var modalTitle = document.getElementById("modal-title");
  var activeKey = null;

  function buildField(field) {
    var wrap = el("div", { class: "field" });
    var id = "f_" + field.name;
    if (field.type === "checkbox") {
      wrap.innerHTML =
        '<label style="display:flex;align-items:center;gap:10px;cursor:pointer">' +
        '<input type="checkbox" id="' + id + '" name="' + field.name + '" style="width:auto">' +
        escapeHtml(field.label) + "</label>";
      return wrap;
    }
    var control = field.type === "textarea"
      ? '<textarea id="' + id + '" name="' + field.name + '"' + (field.required ? " required" : "") + "></textarea>"
      : '<input id="' + id + '" name="' + field.name + '" type="' + field.type + '"' +
        (field.required ? " required" : "") +
        (field.min != null ? ' min="' + field.min + '"' : "") + ">";
    wrap.innerHTML = '<label for="' + id + '">' + escapeHtml(field.label) +
      (field.required ? ' <span style="color:var(--danger)">*</span>' : "") + "</label>" + control;
    return wrap;
  }

  function openModal(key) {
    var meta = RESOURCES[key];
    activeKey = key;
    modalTitle.textContent = "Add — " + meta.title;
    form.innerHTML = "";
    meta.fields.forEach(function (f) { form.appendChild(buildField(f)); });
    var actions = el("div", { class: "field" });
    actions.innerHTML =
      '<button type="submit" class="btn btn--primary btn--block">Save</button>';
    form.appendChild(actions);
    backdrop.classList.remove("is-hidden");
    var first = form.querySelector("input,textarea");
    if (first) first.focus();
  }

  function closeModal() {
    backdrop.classList.add("is-hidden");
    activeKey = null;
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (!activeKey) return;
    var meta = RESOURCES[activeKey];
    var body = {};
    var valid = true;
    meta.fields.forEach(function (f) {
      var node = form.querySelector('[name="' + f.name + '"]');
      if (!node) return;
      if (f.type === "checkbox") { body[f.name] = node.checked; return; }
      var value = node.value.trim();
      if (f.required && !value) { valid = false; node.focus(); }
      body[f.name] = value;
    });
    if (!valid) { toast("Please fill all required fields.", "error"); return; }

    var submitBtn = form.querySelector('button[type="submit"]');
    submitBtn.disabled = true;
    submitBtn.textContent = "Saving…";
    apiPost(meta.endpoint, body).then(function () {
      toast(meta.title.replace(/s$/, "") + " saved.", "success");
      closeModal();
      renderTable(activeKey || "");
      renderStats();
    }).catch(function (err) {
      toast(err.message, "error");
    }).finally(function () {
      submitBtn.disabled = false;
      submitBtn.textContent = "Save";
    });
  });

  /* ---- Wire up ----------------------------------------------------------- */
  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".nav-link[data-view]").forEach(function (btn) {
      btn.addEventListener("click", function () { switchView(btn.getAttribute("data-view")); });
    });
    document.querySelectorAll("[data-add]").forEach(function (btn) {
      btn.addEventListener("click", function () { openModal(btn.getAttribute("data-add")); });
    });
    document.getElementById("modal-close").addEventListener("click", closeModal);
    backdrop.addEventListener("click", function (e) { if (e.target === backdrop) closeModal(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeModal(); });

    var toggle = document.getElementById("sidebar-toggle");
    if (toggle) toggle.addEventListener("click", function () { shell.classList.toggle("nav-open"); });

    switchView("overview");
  });
})();
