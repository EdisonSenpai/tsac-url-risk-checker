const API_BASE = "";

let token = localStorage.getItem("token") || "";
let currentUser = null;

const loginTab = document.getElementById("loginTab");
const registerTab = document.getElementById("registerTab");
const dashboardTab = document.getElementById("dashboardTab");

const loginView = document.getElementById("loginView");
const registerView = document.getElementById("registerView");
const dashboardView = document.getElementById("dashboardView");

const messageBox = document.getElementById("messageBox");

const loginForm = document.getElementById("loginForm");
const registerForm = document.getElementById("registerForm");
const urlForm = document.getElementById("urlForm");

const currentUserEmail = document.getElementById("currentUserEmail");
const currentUserRole = document.getElementById("currentUserRole");

const logoutBtn = document.getElementById("logoutBtn");
const refreshHistoryBtn = document.getElementById("refreshHistoryBtn");

const resultCard = document.getElementById("resultCard");
const classificationBadge = document.getElementById("classificationBadge");
const scoreValue = document.getElementById("scoreValue");
const checkedUrl = document.getElementById("checkedUrl");
const reasonsList = document.getElementById("reasonsList");

const historyList = document.getElementById("historyList");

const adminPanel = document.getElementById("adminPanel");
const loadUsersBtn = document.getElementById("loadUsersBtn");
const loadAllChecksBtn = document.getElementById("loadAllChecksBtn");
const adminUsersList = document.getElementById("adminUsersList");
const adminChecksList = document.getElementById("adminChecksList");
const adminCreateUserForm = document.getElementById("adminCreateUserForm");

function showMessage(message, type = "success") {
  messageBox.textContent = message;
  messageBox.className = `message-box ${type}`;

  setTimeout(() => {
    messageBox.classList.add("hidden");
  }, 4500);
}

function clearMessage() {
  messageBox.className = "message-box hidden";
  messageBox.textContent = "";
}

function showView(viewName) {
  clearMessage();

  loginView.classList.remove("active-view");
  registerView.classList.remove("active-view");
  dashboardView.classList.remove("active-view");

  loginTab.classList.remove("active");
  registerTab.classList.remove("active");
  dashboardTab.classList.remove("active");

  if (viewName === "login") {
    loginView.classList.add("active-view");
    loginTab.classList.add("active");
  }

  if (viewName === "register") {
    registerView.classList.add("active-view");
    registerTab.classList.add("active");
  }

  if (viewName === "dashboard") {
    dashboardView.classList.add("active-view");
    dashboardTab.classList.add("active");
  }
}

function authHeaders() {
  return {
    "Content-Type": "application/json",
    Authorization: `Bearer ${token}`,
  };
}

async function apiRequest(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, options);

  let data = null;

  try {
    data = await response.json();
  } catch (error) {
    data = null;
  }

  if (!response.ok) {
    const detail = data && data.detail ? data.detail : "A aparut o eroare.";
    throw new Error(detail);
  }

  return data;
}

function setAuthenticatedUi(isAuthenticated) {
  if (isAuthenticated) {
    dashboardTab.classList.remove("hidden");
  } else {
    dashboardTab.classList.add("hidden");

    if (adminPanel) {
      adminPanel.classList.add("hidden");
    }
  }
}

async function loadProfile() {
  const data = await apiRequest("/users/me", {
    method: "GET",
    headers: authHeaders(),
  });

  currentUser = data;
  currentUserEmail.textContent = data.email;
  currentUserRole.textContent = data.role;

  setAuthenticatedUi(true);

  if (adminPanel) {
    if (data.role === "admin") {
      adminPanel.classList.remove("hidden");
    } else {
      adminPanel.classList.add("hidden");
    }
  }

  return data;
}

function renderResult(data) {
  resultCard.classList.remove("hidden");

  classificationBadge.textContent = data.classification;
  classificationBadge.className = "risk-badge";

  if (data.classification === "SAFE") {
    classificationBadge.classList.add("risk-safe");
  } else if (data.classification === "SUSPICIOUS") {
    classificationBadge.classList.add("risk-suspicious");
  } else {
    classificationBadge.classList.add("risk-dangerous");
  }

  scoreValue.textContent = `${data.score}/100`;
  checkedUrl.textContent = data.url;

  reasonsList.innerHTML = "";

  if (!data.reasons || data.reasons.length === 0) {
    const li = document.createElement("li");
    li.textContent = "Nu au fost identificate motive de risc.";
    reasonsList.appendChild(li);
    return;
  }

  data.reasons.forEach((reason) => {
    const li = document.createElement("li");
    li.textContent = reason;
    reasonsList.appendChild(li);
  });
}

function renderHistory(items) {
  historyList.innerHTML = "";

  if (!items || items.length === 0) {
    historyList.innerHTML = `<div class="list-item"><p>Nu exista verificari in istoric.</p></div>`;
    return;
  }

  items.forEach((item) => {
    const div = document.createElement("div");
    div.className = "list-item";

    div.innerHTML = `
      <strong>${item.url}</strong>
      <p>Clasificare: ${item.classification} | Scor: ${item.score}/100</p>
      <p>${new Date(item.created_at).toLocaleString()}</p>
    `;

    historyList.appendChild(div);
  });
}

async function loadHistory() {
  const data = await apiRequest("/url/history", {
    method: "GET",
    headers: authHeaders(),
  });

  renderHistory(data);
}

function renderAdminUsers(users) {
  adminUsersList.innerHTML = "";

  if (!users || users.length === 0) {
    adminUsersList.innerHTML = `<div class="list-item"><p>Nu exista useri.</p></div>`;
    return;
  }

  users.forEach((user) => {
    const div = document.createElement("div");
    div.className = "list-item";
    div.innerHTML = `
      <strong>${user.email}</strong>
      <p>ID: ${user.id} | Rol: ${user.role}</p>
    `;

    adminUsersList.appendChild(div);
  });
}

function renderAdminChecks(items) {
  adminChecksList.innerHTML = "";

  if (!items || items.length === 0) {
    adminChecksList.innerHTML = `<div class="list-item"><p>Nu exista verificari globale.</p></div>`;
    return;
  }

  items.forEach((item) => {
    const div = document.createElement("div");
    div.className = "list-item";

    div.innerHTML = `
      <strong>${item.url}</strong>
      <p>User: ${item.user_email}</p>
      <p>Clasificare: ${item.classification} | Scor: ${item.score}/100</p>
      <p>${new Date(item.created_at).toLocaleString()}</p>
    `;

    adminChecksList.appendChild(div);
  });
}

loginTab.addEventListener("click", () => showView("login"));
registerTab.addEventListener("click", () => showView("register"));
dashboardTab.addEventListener("click", () => showView("dashboard"));

registerForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const email = document.getElementById("registerEmail").value.trim();
  const password = document.getElementById("registerPassword").value;

  try {
    await apiRequest("/auth/register", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        email,
        password,
      }),
    });

    showMessage("Cont creat cu succes. Te poti autentifica acum.", "success");
    registerForm.reset();
    showView("login");
  } catch (error) {
    showMessage(error.message, "error");
  }
});

loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const email = document.getElementById("loginEmail").value.trim();
  const password = document.getElementById("loginPassword").value;

  try {
    const data = await apiRequest("/auth/login", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        email,
        password,
      }),
    });

    token = data.access_token;
    localStorage.setItem("token", token);

    await loadProfile();
    await loadHistory();

    showView("dashboard");
    showMessage("Autentificare reusita.", "success");
  } catch (error) {
    showMessage(error.message, "error");
  }
});

logoutBtn.addEventListener("click", () => {
  token = "";
  currentUser = null;
  localStorage.removeItem("token");

  resultCard.classList.add("hidden");
  historyList.innerHTML = "";
  adminUsersList.innerHTML = "";
  adminChecksList.innerHTML = "";

  loginForm.reset();
  registerForm.reset();
  urlForm.reset();

  if (adminCreateUserForm) {
    adminCreateUserForm.reset();
  }

  setAuthenticatedUi(false);
  showView("login");
  showMessage("Ai fost delogat.", "success");
});

urlForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const url = document.getElementById("urlInput").value.trim();

  try {
    const data = await apiRequest("/url/check", {
      method: "POST",
      headers: authHeaders(),
      body: JSON.stringify({
        url,
      }),
    });

    renderResult(data);
    await loadHistory();

    showMessage("URL verificat cu succes.", "success");
  } catch (error) {
    showMessage(error.message, "error");
  }
});

refreshHistoryBtn.addEventListener("click", async () => {
  try {
    await loadHistory();
    showMessage("Istoricul a fost reincarcat.", "success");
  } catch (error) {
    showMessage(error.message, "error");
  }
});

loadUsersBtn.addEventListener("click", async () => {
  try {
    const users = await apiRequest("/admin/users", {
      method: "GET",
      headers: authHeaders(),
    });

    renderAdminUsers(users);
    showMessage("Lista utilizatorilor a fost incarcata.", "success");
  } catch (error) {
    showMessage(error.message, "error");
  }
});

loadAllChecksBtn.addEventListener("click", async () => {
  try {
    const checks = await apiRequest("/admin/url-checks", {
      method: "GET",
      headers: authHeaders(),
    });

    renderAdminChecks(checks);
    showMessage("Verificarile globale au fost incarcate.", "success");
  } catch (error) {
    showMessage(error.message, "error");
  }
});

async function bootstrap() {
  if (!token) {
    setAuthenticatedUi(false);
    showView("login");
    return;
  }

  try {
    await loadProfile();
    await loadHistory();
    showView("dashboard");
  } catch (error) {
    token = "";
    localStorage.removeItem("token");
    setAuthenticatedUi(false);
    showView("login");
  }
}

adminCreateUserForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const email = document.getElementById("adminCreateEmail").value.trim();
  const password = document.getElementById("adminCreatePassword").value;
  const role = document.getElementById("adminCreateRole").value;

  try {
    await apiRequest("/admin/users", {
      method: "POST",
      headers: authHeaders(),
      body: JSON.stringify({
        email,
        password,
        role,
      }),
    });

    adminCreateUserForm.reset();

    const users = await apiRequest("/admin/users", {
      method: "GET",
      headers: authHeaders(),
    });

    renderAdminUsers(users);
    showMessage("Cont creat cu succes de catre admin.", "success");
  } catch (error) {
    showMessage(error.message, "error");
  }
});

bootstrap();
