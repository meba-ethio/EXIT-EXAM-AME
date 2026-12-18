const TOKEN_KEY = "access_token";
const rawFetch = window.fetch.bind(window);
function getDeviceId() {
  let id = localStorage.getItem("device_id");
  if (!id || id.length < 16) {
    id = (window.crypto && crypto.randomUUID ? crypto.randomUUID() : Date.now().toString(36) + Math.random().toString(36).slice(2) + Math.random().toString(36).slice(2)).replace(/[^a-zA-Z0-9-]/g, "");
    localStorage.setItem("device_id", id);
  }
  return id;
}
window.fetch = (url, opts = {}) => {
  const t = localStorage.getItem(TOKEN_KEY);
  const headers = { ...opts.headers, "X-Device-Id": getDeviceId(), ...(t ? { "X-Access-Token": t } : {}) };
  return rawFetch(url, { ...opts, headers }).then((res) => {
    if (t && res.status === 401 && localStorage.getItem(TOKEN_KEY) === t) {
      localStorage.removeItem(TOKEN_KEY);
      alert("ክፍለ ጊዜዎ አብቅቷል ወይም አካውንትዎ በሌላ መሣሪያ ተከፍቷል። እንደገና ይግቡ።");
      location.reload();
    }
    return res;
  });
};
setInterval(() => localStorage.getItem(TOKEN_KEY) && fetch("/api/me"), 30000);

async function showPaywall() {
  if (document.getElementById("paywall")) return;
  const { status } = await (await fetch("/api/me")).json();
  const note = { pending: "⏳ ደረሰኝዎ እየተረጋገጠ ነው።", rejected: "❌ ደረሰኝዎ ውድቅ ሆኗል። እንደገና ይላኩ።", approved: "✅ ተከፍቷል። ገጹን ያድሱ (Refresh)።" }[status] || "";
  const box = document.createElement("div");
  box.id = "paywall";
  box.innerHTML = `<div class="pw-card">
    <h2>🔒 ይህ ክፍል ተቆልፏል</h2>
    <p>ሙሉ የፈተና ጥያቄዎችን ለመክፈት 200 ETB በCBE Birr / Commercial Bank of Ethiopia ይክፈሉ።</p>
    <div class="pw-bank">Mengistu Birhan<strong>1000474209637</strong>200 ብር</div>
    <p>ከከፈሉ በኋላ ደረሰኙን ወይም Screenshot ከታች ይላኩ።</p>
    <b>${note}</b>
    <input id="pw-name" placeholder="ሙሉ ስም">
    <input id="pw-phone" placeholder="ስልክ ቁጥር" inputmode="tel">
    <input id="pw-tx" placeholder="Transaction No (ካለ)">
    <input id="pw-file" type="file" accept=".png,.jpg,.jpeg,.pdf">
    <button class="btn primary" id="pw-send">Submit Receipt</button>
    <p id="pw-msg"></p>
    <button class="btn ghost" id="pw-close">ዝጋ</button>
    <small>© 2019 E.C. Developed by Mengistu Birhan. የቅጂ መብቱ የተጠበቀ ነው።</small>
    </div>`;
  document.body.appendChild(box);
  const $ = (id) => box.querySelector("#" + id);
  $("pw-close").onclick = () => box.remove();
  $("pw-send").onclick = () => {
    const file = $("pw-file").files[0];
    if (!file || file.size > 5 * 1024 * 1024) return ($("pw-msg").textContent = "እስከ 5MB የሆነ ፋይል ይምረጡ");
    const reader = new FileReader();
    reader.onload = async () => {
      $("pw-send").disabled = true;
      try {
        const res = await fetch("/api/payment", { method: "POST", body: JSON.stringify({
          student_name: $("pw-name").value, phone: $("pw-phone").value, tx_ref: $("pw-tx").value,
          file_data: reader.result.split(",")[1] }) });
        const out = await res.json();
        if (!res.ok) throw new Error(out.error);
        $("pw-msg").textContent = "✅ ተልኳል። Admin ካረጋገጠ በኋላ ገጹን ያድሱ።";
      } catch (e) {
        $("pw-msg").textContent = e.message;
        $("pw-send").disabled = false;
      }
    };
    reader.readAsDataURL(file);
  };
}

function showAuth(initialView = "login") {
  const box = document.createElement("div");
  box.id = "paywall";
  document.body.appendChild(box);
  const views = {
    register: ["Student ይመዝገቡ", ["name", "email", "password"], "Register", { login: "Student Login" }],
    login: ["Student Login", ["email", "password"], "Login", { register: "Student አካውንት ክፈት", forgot: "Forgot password?", admin: "Admin Login" }],
    admin: ["Admin Login", ["email", "password"], "Admin Login", { login: "Student Login" }],
    forgot: ["Forgot Password / Password ረሱ?", ["email"], "Send reset code to my email", { login: "Back to Login" }],
    reset: ["Enter email code and create a new password", ["email", "code", "password"], "Reset Password", { forgot: "Resend code", login: "Back to Login" }],
    verify: ["Verify your email / Email ያረጋግጡ", ["email", "code"], "Verify Email", { resend: "Resend verification code", login: "Back to Login" }],
    resend: ["Resend verification code", ["email"], "Resend code", { verify: "Enter verification code", login: "Back to Login" }],
  };
  const hints = { name: "ሙሉ ስም", email: "Email", password: "Password (ቢያንስ 8)", code: "6-digit verification / reset code" };
  const show = (view, message = "", email = "") => {
    const [title, fields, action, links] = views[view];
    box.innerHTML = `<form class="pw-card"><h2>${title}</h2>
      ${fields.map((f) => `<input name="${f}" type="${f === "email" || f === "password" ? f : "text"}" placeholder="${hints[f]}" required>`).join("")}
      ${view !== "admin" ? '<p><b>Student access — ይህ ሲስተም ለ Software Engineering ተማሪዎች ብቻ ነው።</b></p>' : '<p><b>Authorized administrators only.</b></p>'}
      ${view === "register" ? '<label><input type="checkbox" name="se" value="yes" required style="width:auto"> የ Software Engineering ተማሪ ነኝ</label>' : ""}
      ${view === "forgot" ? '<p>Enter the Gmail address used during registration. A 6-digit reset code will be emailed to you and expires in 15 minutes. Check Inbox and Spam.</p>' : ""}
      ${view === "reset" ? '<p>Enter the 6-digit code sent to your email and choose a new password (at least 8 characters).</p>' : ""}
      ${view === "verify" ? '<p>Enter the 6-digit code sent to your email. The code expires in 15 minutes.</p>' : ""}
      <button class="btn primary">${action}</button><p class="pw-note"></p>
      ${view === "login" ? '<button type="button" class="btn ghost" id="auth-back-home">← Back to System Home</button>' : ''}
      ${Object.entries(links).map(([v, label]) => `<button type="button" class="btn ghost" data-view="${v}">${label}</button>`).join("")}
      <small>© 2019 E.C. Developed by Mengistu Birhan.</small></form>`;
    const form = box.querySelector("form"), note = form.querySelector(".pw-note");
    const backHome = form.querySelector("#auth-back-home");
    if (backHome) backHome.onclick = () => { box.remove(); document.body.classList.add("on-home"); };
    note.textContent = message;
    form.elements.email.value = email;
    form.querySelectorAll("[data-view]").forEach((b) => (b.onclick = () => show(b.dataset.view, "", form.elements.email.value)));
    form.onsubmit = async (e) => {
      e.preventDefault();
      const body = Object.fromEntries(new FormData(form));
      if (view !== "admin") body.deviceId = getDeviceId();
      const endpoint = view === "admin" ? "/api/admin/login" : view === "verify" ? "/api/verify-email" : view === "resend" ? "/api/resend-verification" : "/api/" + view;
      const res = await rawFetch(endpoint, { method: "POST", body: JSON.stringify(body) });
      const out = await res.json();
      if (!res.ok) return (note.textContent = out.error);
      if (view === "forgot") return show("reset", out.message, body.email);
      if (view === "register" && out.token) { localStorage.setItem(TOKEN_KEY, out.token); location.reload(); return; }
      if (view === "register") return show("verify", out.message || "Verification code sent. Check Inbox and Spam.", body.email);
      if (view === "resend") return show("verify", out.message, body.email);
      if (view === "verify") { localStorage.setItem(TOKEN_KEY, out.token); location.reload(); return; }
      if (view === "admin") {
        sessionStorage.setItem("admin_access_token", out.token);
        location.href = "/admin";
        return;
      }
      localStorage.setItem(TOKEN_KEY, out.token);
      location.reload();
    };
  };
  show(initialView);
}
window.showAuth = showAuth;
document.addEventListener("click", (event) => {
  const authButton = event.target.closest("[data-auth-view]");
  if (authButton) { event.preventDefault(); showAuth(authButton.dataset.authView || "login"); }
  if (event.target.closest("#btn-free-sample, #btn-free-sample-bottom, #btn-free-sample-price")) {
    event.preventDefault();
    if (typeof window.startFreeSample === "function") window.startFreeSample();
  }
});

(async () => {
  const res = await fetch("/api/me");
  if (res.status === 401) return;
  const out = document.createElement("button");
  out.className = "btn ghost";
  const me = await res.json();
  out.textContent = `${me.name} · Logout`;
  const mark = document.createElement("div");
  mark.className = "watermark";
  for (let i = 0; i < 40; i++) mark.appendChild(document.createElement("span")).textContent = me.email;
  document.body.appendChild(mark);
  for (const type of ["copy", "cut", "contextmenu"])
    document.addEventListener(type, (e) => e.target.closest("input") || e.preventDefault());
  out.onclick = () => { localStorage.removeItem(TOKEN_KEY); location.reload(); };
  const authActions = document.querySelector("#screen-home .landing-auth-actions");
  if (authActions) {
    authActions.innerHTML = "";
    out.className = "btn landing-login";
    out.style.cursor = "pointer";
    authActions.appendChild(out);
  } else {
    document.querySelector("#screen-home .studio-footer").prepend(out);
  }
})();
