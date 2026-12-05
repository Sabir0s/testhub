from fastapi.responses import HTMLResponse

from app.main import app

# Страница входа. Браузер понимает только HTML, поэтому она лежит здесь строкой.
PAGE = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TestHub · Вход</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap" rel="stylesheet">
<style>
  :root { --main:#4F46E5; --dark:#312E81; --light:#E0E7FF; --text:#14213D; --muted:#5B6479; --bg:#F6F7FB; --line:#CBCDE0; --error:#B42318; }
  body.student { --main:#0F766E; --dark:#115E59; --light:#CCFBF1; }
  * { box-sizing:border-box; margin:0; padding:0; }
  body { font-family:Inter, Arial, sans-serif; color:var(--text); display:flex; min-height:100vh; background:#fff; font-size:15px; }
  .side { width:41%; background:var(--dark); color:#fff; padding:56px; display:flex; flex-direction:column; justify-content:space-between; gap:32px; }
  .logo { display:flex; align-items:center; gap:12px; font-size:24px; font-weight:800; }
  .logo span { width:40px; height:40px; border-radius:10px; background:#fff; color:var(--main); display:grid; place-items:center; }
  .side h2 { font-size:40px; line-height:1.4; margin-bottom:24px; }
  .side p { color:var(--light); font-size:17px; line-height:1.5; margin-bottom:24px; }
  .side li { list-style:none; font-weight:600; margin-bottom:24px; }
  .side small { color:var(--light); }
  main { flex:1; display:flex; align-items:center; justify-content:center; padding:32px 24px; }
  .box { width:100%; max-width:650px; }
  .mobile-logo { display:none; margin-bottom:24px; }
  .mobile-logo span { background:var(--main); color:#fff; }
  .tabs { display:flex; background:var(--bg); border-radius:12px; padding:3px; margin-bottom:32px; }
  .tabs button { flex:1; border:0; background:none; padding:12px; border-radius:10px; font:600 14px Inter, Arial, sans-serif; color:var(--muted); cursor:pointer; }
  .tabs button.active { background:#fff; color:var(--main); }
  h1 { font-size:30px; font-weight:800; margin-bottom:12px; }
  .sub { color:var(--muted); margin-bottom:28px; }
  label.field { display:block; font-weight:600; font-size:14px; margin-bottom:20px; }
  label.field input { display:block; width:100%; margin-top:8px; padding:13px; border:1px solid var(--line); border-radius:10px; font:400 15px Inter, Arial, sans-serif; color:var(--text); }
  label.field input:focus { outline:2px solid var(--main); border-color:transparent; }
  .row { display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; color:var(--muted); margin-bottom:24px; font-size:14px; }
  a { color:var(--main); font-weight:600; text-decoration:none; font-size:14px; cursor:pointer; }
  .main-btn { width:100%; padding:14px; border:0; border-radius:10px; background:var(--main); color:#fff; font:600 15px Inter, Arial, sans-serif; cursor:pointer; margin-bottom:24px; }
  .message { min-height:20px; margin-top:16px; font-weight:600; }
  .message.error { color:var(--error); }
  .note { color:var(--muted); font-size:13px; margin-top:20px; }
  @media (max-width:800px) {
    .side { display:none; }
    main { align-items:flex-start; }
    .mobile-logo { display:flex; }
  }
</style>
</head>
<body>
  <aside class="side">
    <div class="logo"><span>▤</span>TestHub</div>
    <div>
      <h2 id="slogan">Знания становятся видимыми.</h2>
      <p id="about">Создавайте тесты, следите за прогрессом и помогайте каждому ученику расти.</p>
      <ul id="list"></ul>
    </div>
    <small>TestHub · Пространство для знаний</small>
  </aside>

  <main>
    <div class="box">
      <div class="logo mobile-logo"><span>▤</span>TestHub</div>
      <div class="tabs">
        <button type="button" id="tab-teacher" class="active">Я учитель</button>
        <button type="button" id="tab-student">Я ученик</button>
      </div>
      <h1 id="title">Вход для учителя</h1>
      <div class="sub" id="subtitle">Рады видеть вас снова. Продолжим обучение?</div>

      <form id="form">
        <label class="field"><span id="login-label">Электронная почта</span>
          <input id="login" required autocomplete="username" placeholder="anna@school.ru">
        </label>
        <label class="field">Пароль
          <input id="password" type="password" required autocomplete="current-password" placeholder="••••••••">
        </label>
        <div class="row">
          <label><input type="checkbox" id="remember"> Запомнить меня</label>
          <a id="forgot">Забыли пароль?</a>
        </div>
        <button class="main-btn">Войти</button>
      </form>

      <a id="signup">Нет аккаунта? Зарегистрироваться</a>
      <div class="message" id="message"></div>
      <div class="note">Помощь · Политика конфиденциальности</div>
    </div>
  </main>

<script>
const texts = {
  teacher: {
    title: "Вход для учителя",
    subtitle: "Рады видеть вас снова. Продолжим обучение?",
    loginLabel: "Электронная почта",
    placeholder: "anna@school.ru",
    slogan: "Знания становятся видимыми.",
    about: "Создавайте тесты, следите за прогрессом и помогайте каждому ученику расти.",
    list: ["Все тесты в одном месте", "Результаты без ручной проверки", "Удобно для всего класса"],
    signup: "Нет аккаунта? Зарегистрироваться"
  },
  student: {
    title: "Вход для ученика",
    subtitle: "Войдите, чтобы открыть задания своего класса.",
    loginLabel: "Логин или электронная почта",
    placeholder: "ivan.petrov",
    slogan: "Каждый тест — шаг вперёд.",
    about: "Проверяйте знания, замечайте свой прогресс и учитесь на понятных результатах.",
    list: ["Все задания под рукой", "Понятный темп прохождения", "Подробный разбор ответов"],
    signup: "Нет аккаунта? Обратитесь к учителю"
  }
};

let role = "teacher";
const el = id => document.getElementById(id);

function showMessage(text, isError) {
  el("message").textContent = text;
  el("message").className = isError ? "message error" : "message";
}

function setRole(newRole) {
  role = newRole;
  const t = texts[role];
  document.body.className = role;
  el("tab-teacher").classList.toggle("active", role === "teacher");
  el("tab-student").classList.toggle("active", role === "student");
  el("title").textContent = t.title;
  el("subtitle").textContent = t.subtitle;
  el("login-label").textContent = t.loginLabel;
  el("login").placeholder = t.placeholder;
  el("slogan").textContent = t.slogan;
  el("about").textContent = t.about;
  el("list").innerHTML = t.list.map(item => "<li>✓ " + item + "</li>").join("");
  el("signup").textContent = t.signup;
  showMessage("", false);
}

el("tab-teacher").onclick = () => setRole("teacher");
el("tab-student").onclick = () => setRole("student");
el("forgot").onclick = el("signup").onclick = () => showMessage("Эта функция пока не готова.", false);

el("form").onsubmit = async event => {
  event.preventDefault();
  showMessage("Входим…", false);
  try {
    const response = await fetch("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ login: el("login").value.trim(), password: el("password").value, role })
    });
    if (response.status === 401) return showMessage("Неверный логин или пароль", true);
    if (!response.ok) return showMessage("Ошибка сервера: " + response.status, true);
    const data = await response.json();
    localStorage.removeItem("token");
    sessionStorage.removeItem("token");
    (el("remember").checked ? localStorage : sessionStorage).setItem("token", data.token);
    showMessage("Вы вошли: " + data.name, false);
  } catch (error) {
    showMessage("Нет связи с сервером. Проверьте, что uvicorn запущен.", true);
  }
};

setRole("teacher");
</script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home():
    return PAGE