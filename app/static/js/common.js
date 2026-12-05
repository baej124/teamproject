// =============================================================
// app/static/js/common.js  →  모든 화면이 함께 쓰는 도구
//  - api(): 오늘 만든 API(/api/v1/...)를 부르는 함수 (토큰 자동 첨부, 만료 시 자동 재발급)
//  - requireLogin(): 로그인 안 했으면 /login 으로 보내기
//  - renderHeader(): 상단 메뉴(홈, 환자 관리, 회원 관리, 로그아웃) 그리기
// =============================================================
const API = "/api/v1";

// 화면에 보여 줄 한글 이름 (DB 값 → 한글)
const LABEL = {
  department: { MEDICAL: "의료진", DEV: "개발팀", RESEARCH: "연구팀" },
  gender: { M: "남성", F: "여성" },
  role: { PENDING: "대기자", STAFF: "스태프", ADMIN: "어드민" },
};

// 입력칸 이름 (422 오류 메시지를 한글로 보여 줄 때 사용)
const FIELD_LABEL = {
  email: "이메일", password: "비밀번호", name: "이름", department: "부서",
  gender: "성별", phone_number: "전화번호", old_password: "현재 비밀번호",
  new_password: "새 비밀번호", role: "권한",
};

// ---------- access 토큰 보관 (브라우저 localStorage) ----------
const Auth = {
  get() { try { return localStorage.getItem("access_token"); } catch { return null; } },
  set(token) { try { localStorage.setItem("access_token", token); } catch {} },
  clear() { try { localStorage.removeItem("access_token"); } catch {} },
};

// refresh 토큰(HttpOnly 쿠키)으로 새 access 토큰 받기. 성공하면 true
async function refreshAccessToken() {
  const res = await fetch(`${API}/auth/token/refresh`, { method: "POST", credentials: "same-origin" });
  if (!res.ok) return false;
  const data = await res.json();
  Auth.set(data.access_token);
  return true;
}

// 422 오류 한 개를 한글 문장으로
function validationText(err) {
  const field = FIELD_LABEL[(err.loc || []).at(-1)] || "입력값";
  const ctx = err.ctx || {};
  switch (err.type) {
    case "missing": return `${field}: 입력해 주세요.`;
    case "string_too_short": return `${field}: ${ctx.min_length}자 이상 입력해 주세요.`;
    case "string_too_long": return `${field}: ${ctx.max_length}자 이하로 입력해 주세요.`;
    case "enum": return `${field}: 목록에서 골라 주세요.`;
    case "value_error": return `${field}: 형식이 올바르지 않아요.`;
    default: return `${field}: ${err.msg}`;
  }
}

// 서버 오류 응답 → 사람이 읽을 메시지
function errorMessage(data, status) {
  const detail = data && data.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) return detail.map(validationText).join(" ");
  return `요청을 처리하지 못했어요. (오류 ${status})`;
}

// API 부르기: api("/users/me"), api("/auth/login", { method: "POST", body: {...}, auth: false })
async function api(path, { method = "GET", body, auth = true, retry = true } = {}) {
  const headers = {};
  if (body !== undefined) headers["Content-Type"] = "application/json";
  const token = Auth.get();
  if (auth && token) headers.Authorization = `Bearer ${token}`;   // Swagger 의 Authorize 와 같은 역할

  const res = await fetch(API + path, {
    method, headers, credentials: "same-origin",
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  // access 토큰 만료(401) → refresh 쿠키로 한 번만 재발급 후 다시 시도
  if (res.status === 401 && auth && retry && await refreshAccessToken()) {
    return api(path, { method, body, auth, retry: false });
  }

  let data = null;
  if (res.status !== 204) {
    const text = await res.text();
    try { data = text ? JSON.parse(text) : null; } catch { data = { detail: text }; }
  }
  if (!res.ok) {
    const error = new Error(errorMessage(data, res.status));
    error.status = res.status;
    throw error;
  }
  return data;
}

// 로그인한 사람 정보 가져오기. 로그인 안 했으면 /login 으로 이동
async function requireLogin() {
  if (!Auth.get()) { location.href = "/login"; return null; }
  try {
    return await api("/users/me");
  } catch (e) {
    if (e.status === 401) { Auth.clear(); location.href = "/login"; return null; }
    throw e;
  }
}

async function logout() {
  try { await api("/auth/logout", { method: "POST", retry: false }); } catch {}   // 토큰이 만료돼도 그냥 진행
  Auth.clear();
  location.href = "/login";
}

// HTML 요소 만들기 도우미: el("td", { class: "muted" }, "글자")
// 글자는 textContent 로 넣어서, 사용자가 입력한 값에 <script> 가 있어도 실행되지 않아요(XSS 방지)
function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (value === undefined || value === null || value === false) continue;
    if (key === "class") node.className = value;
    else if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else if (value === true) node.setAttribute(key, "");
    else node.setAttribute(key, value);
  }
  for (const child of children.flat()) {
    if (child === null || child === undefined || child === false) continue;
    node.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return node;
}

// 상단 메뉴. active: "home" | "patients" | "users" | "my-page"
function renderHeader(me, active) {
  const header = document.getElementById("app-header");
  if (!header) return;
  const link = (href, key, text) =>
    el("a", { href, class: active === key ? "nav-link active" : "nav-link" }, text);

  header.replaceChildren(
    el("div", { class: "header-inner" },
      el("a", { href: "/home", class: "logo" }, "AI Health"),
      el("nav", { class: "nav" },
        link("/home", "home", "홈"),
        link("/patients", "patients", "환자 관리"),
        me.role === "ADMIN" ? link("/admin/users", "users", "회원 관리") : null,
      ),
      el("div", { class: "header-right" },
        el("a", { href: "/my-page", class: "user-chip", title: "마이페이지" },
          `${me.name}(${LABEL.department[me.department] || me.department})`),
        el("button", { class: "btn btn-outline-danger", type: "button", onclick: logout }, "로그아웃"),
      ),
    ),
  );
}

// 결과 메시지 표시. type: "success" | "error" | "info"
function showMessage(id, text, type = "info") {
  const box = document.getElementById(id);
  if (!box) return;
  box.textContent = text;
  box.className = `message ${type}`;
  box.hidden = !text;
}

// select 에 옵션 채우기: fillSelect(selectEl, LABEL.department, "MEDICAL", "전체")
function fillSelect(select, labels, selected, emptyText) {
  const options = Object.entries(labels).map(([value, text]) =>
    el("option", { value, selected: value === selected }, text));
  if (emptyText) options.unshift(el("option", { value: "" }, emptyText));
  select.replaceChildren(...options);
}
