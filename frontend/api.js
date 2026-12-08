document.addEventListener("DOMContentLoaded", () => {
  const sidebar = document.querySelector(".sidebar");
  if (!sidebar) return;

  // Create mobile top bar with hamburger button
  const topbar = document.createElement("header");
  topbar.className = "mobile-topbar";
  topbar.innerHTML = `
    <button type="button" class="menu-toggle" aria-label="Open menu">☰</button>
    <span class="mobile-brand">FleetFlow</span>
  `;
  document.body.prepend(topbar);

  // Create dark backdrop overlay when sidebar is open
  const backdrop = document.createElement("div");
  backdrop.className = "sidebar-backdrop";
  document.body.appendChild(backdrop);

  const toggleBtn = topbar.querySelector(".menu-toggle");

  function openDrawer() {
    sidebar.classList.add("open");
    backdrop.classList.add("open");
    document.body.style.overflow = "hidden";
  }

  function closeDrawer() {
    sidebar.classList.remove("open");
    backdrop.classList.remove("open");
    document.body.style.overflow = "";
  }

  toggleBtn.addEventListener("click", () => {
    sidebar.classList.contains("open") ? closeDrawer() : openDrawer();
  });

  backdrop.addEventListener("click", closeDrawer);

  sidebar.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", closeDrawer);
  });
});
if (!document.querySelector('meta[name="viewport"]')) {
  const meta = document.createElement("meta");
  meta.name = "viewport";
  meta.content = "width=device-width, initial-scale=1.0";
  document.head.appendChild(meta);
}
if (!document.querySelector('link[rel*="icon"]')) {
  const link = document.createElement("link");
  link.rel = "icon";
  link.type = "image/svg+xml";
  link.href = "/favicon.svg";
  document.head.appendChild(link);
}
const API = "/api";

const FLEETFLOW_SVG = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="30" height="30"><defs><linearGradient id="ffGrad" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#38bdf8"/><stop offset="100%" stop-color="#818cf8"/></linearGradient></defs><rect x="4" y="4" width="56" height="56" rx="14" fill="#0f172a" stroke="url(#ffGrad)" stroke-width="3"/><path d="M20 42V22h24v4.5H25.5v4.2H40v4.5H25.5V42H20z" fill="url(#ffGrad)"/><circle cx="43" cy="41" r="3.5" fill="#38bdf8"/></svg>`;

function requireAuth() {
  if (localStorage.getItem("ff_logged_in") !== "true") {
    window.location.href = "login.html";
  }
}

function logout() {
  localStorage.removeItem("ff_logged_in");
  window.location.href = "login.html";
}

function showToast(msg, isError = false) {
  let el = document.getElementById("toast");
  if (!el) {
    el = document.createElement("div");
    el.id = "toast";
    document.body.appendChild(el);
  }
  el.style.borderColor = isError ? "#ef4444" : "#38bdf8";
  el.innerText = msg;
  el.style.display = "block";
  clearTimeout(window._toastTimer);
  window._toastTimer = setTimeout(() => {
    el.style.display = "none";
  }, 3000);
}

function renderSidebar(activePage) {
  const navItems = [
    ["index.html", "Overview"],
    ["dashboard.html", "Dashboard"],
    ["vehicles.html", "Vehicles"],
    ["drivers.html", "Drivers"],
    ["trips.html", "Trips"],
    ["fuel.html", "Fuel"],
    ["maintenance.html", "Maintenance"],
    ["salary.html", "Salary"],
    ["attendance.html", "Attendance"],
  ];

  const linksHtml = navItems
    .map(
      ([href, label]) =>
        `<a href="${href}" class="${activePage === href ? "active" : ""}">${label}</a>`
    )
    .join("");

  const sidebar = document.querySelector(".sidebar");
  if (sidebar) {
    sidebar.innerHTML = `
      <div class="brand">
        ${FLEETFLOW_SVG}
        <span class="brand-title">FleetFlow</span>
      </div>
      <div class="nav-links">${linksHtml}</div>
      <button onclick="logout()" class="logout-btn">Sign Out</button>
    `;
  }
}

async function apiRequest(path, options = {}, params = null) {
  let url = API + path;
  if (params) {
    const qs = new URLSearchParams();
    for (const [k, v] of Object.entries(params)) {
      if (v !== undefined && v !== null) qs.append(k, String(v));
    }
    url += "?" + qs.toString();
  }
  const res = await fetch(url, options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const msg = data.detail || data.error || "Request failed";
    showToast(msg, true);
    throw new Error(msg);
  }
  return data;
}

function formatMoney(num) {
  return "₹" + (Number(num) || 0).toLocaleString("en-IN");
}