WEB_UI_HTML = """<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Учёт успеваемости студентов</title>
  <style>
    * { box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    body { margin: 0; background: #f5f7fa; color: #1b2430; }
    header { background: #1e293b; color: #fff; padding: 16px 24px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; }
    header h1 { margin: 0; font-size: 20px; }
    .badge { background: #0f766e; color: #fff; padding: 4px 10px; border-radius: 12px; font-size: 13px; }
    .container { max-width: 1180px; margin: 20px auto; padding: 0 16px 40px; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 16px; margin-bottom: 20px; }
    .card { background: #fff; border: 1px solid #d9e2ec; border-radius: 8px; padding: 16px; }
    .card h2 { margin: 0 0 12px; font-size: 16px; color: #0f172a; border-bottom: 1px solid #e2e8f0; padding-bottom: 6px; }
    label { display: block; font-size: 13px; margin: 8px 0 4px; color: #334155; }
    input, select { width: 100%; padding: 8px 10px; border: 1px solid #cbd5e1; border-radius: 6px; font-size: 14px; }
    button { margin-top: 10px; padding: 8px 14px; border: 0; border-radius: 6px; background: #2563eb; color: #fff; cursor: pointer; font-size: 14px; }
    button.secondary { background: #475569; margin-left: 6px; }
    button:hover { opacity: 0.92; }
    .status { margin: 12px 0; padding: 10px 14px; border-radius: 6px; background: #e2e8f0; font-size: 14px; }
    .status.ok { background: #dcfce7; color: #166534; }
    .status.err { background: #fee2e2; color: #991b1b; }
    table { width: 100%; border-collapse: collapse; font-size: 13px; margin-top: 8px; }
    th, td { border: 1px solid #cbd5e1; padding: 6px 8px; text-align: left; }
    th { background: #f1f5f9; }
    a { color: #93c5fd; text-decoration: none; }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Учёт успеваемости студентов</h1>
      <div style="font-size:13px;color:#cbd5e1;margin-top:4px;">Московский Политех, гр. 241-372 | <a href="/docs">Swagger API (/docs)</a> | <a href="/health">/health</a></div>
    </div>
    <div>
      <span id="healthBadge" class="badge">Проверка /health...</span>
      <span id="versionBadge" class="badge" style="background:#334155;margin-left:6px;">Версия...</span>
    </div>
  </header>

  <div class="container">
    <div id="statusBar" class="status">Готово к работе. Для добавления записей выполните регистрацию или вход.</div>

    <div class="grid">
      <div class="card">
        <h2>Авторизация преподавателя</h2>
        <div id="authState" style="font-size:13px;color:#475569;margin-bottom:8px;">Не авторизован</div>
        <label>Логин</label>
        <input id="authUser" placeholder="teacher_241" />
        <label>Пароль (от 8 символов)</label>
        <input id="authPass" type="password" placeholder="Минимум 8 символов" />
        <button onclick="doRegister()">Регистрация</button>
        <button class="secondary" onclick="doLogin()">Войти</button>
      </div>

      <div class="card">
        <h2>1. Учебные группы</h2>
        <label>Код группы</label>
        <input id="grpCode" placeholder="241-372" />
        <label>Факультет</label>
        <input id="grpFaculty" placeholder="ФИТ" />
        <label>Год поступления</label>
        <input id="grpYear" type="number" value="2024" />
        <button onclick="createGroup()">Добавить группу</button>
      </div>

      <div class="card">
        <h2>2. Студенты</h2>
        <label>ФИО студента</label>
        <input id="stuName" placeholder="Иванов Иван Иванович" />
        <label>Номер студбилета</label>
        <input id="stuCard" placeholder="MP-241372-01" />
        <label>ID группы</label>
        <input id="stuGroup" type="number" placeholder="1" />
        <button onclick="createStudent()">Добавить студента</button>
      </div>

      <div class="card">
        <h2>3. Дисциплины</h2>
        <label>Код дисциплины</label>
        <input id="discCode" placeholder="DEVOPS-5" />
        <label>Название</label>
        <input id="discTitle" placeholder="Методология и практики DevOps" />
        <label>Зачётные единицы (1..12)</label>
        <input id="discCredits" type="number" value="4" />
        <button onclick="createDiscipline()">Добавить дисциплину</button>
      </div>

      <div class="card">
        <h2>4. Учебный план</h2>
        <label>ID группы</label>
        <input id="curGroup" type="number" placeholder="1" />
        <label>ID дисциплины</label>
        <input id="curDisc" type="number" placeholder="1" />
        <label>Семестр (1..12)</label>
        <input id="curSem" type="number" value="5" />
        <label>Тип контроля</label>
        <select id="curType">
          <option value="exam">Экзамен (exam)</option>
          <option value="credit">Зачёт (credit)</option>
          <option value="diff_credit">Диф. зачёт (diff_credit)</option>
        </select>
        <button onclick="createCurriculum()">Добавить в учебный план</button>
      </div>

      <div class="card">
        <h2>5. Выставление оценки</h2>
        <label>ID студента</label>
        <input id="grdStu" type="number" placeholder="1" />
        <label>ID пункта учебного плана</label>
        <input id="grdCur" type="number" placeholder="1" />
        <label>Оценка (2..5)</label>
        <input id="grdScore" type="number" min="2" max="5" value="5" />
        <label>Комментарий</label>
        <input id="grdComment" placeholder="Сдано в основную сессию" />
        <button onclick="createGrade()">Выставить оценку</button>
      </div>
    </div>

    <div class="card">
      <h2>Текущие данные в базе</h2>
      <button onclick="refreshAll()" style="margin-top:0;margin-bottom:10px;">Обновить таблицы</button>
      <div class="grid">
        <div>
          <strong>Группы</strong>
          <table id="tblGroups"><thead><tr><th>ID</th><th>Код</th><th>Факультет</th><th>Год</th></tr></thead><tbody></tbody></table>
        </div>
        <div>
          <strong>Студенты</strong>
          <table id="tblStudents"><thead><tr><th>ID</th><th>ФИО</th><th>Билет</th><th>Группа</th></tr></thead><tbody></tbody></table>
        </div>
        <div>
          <strong>Дисциплины</strong>
          <table id="tblDisciplines"><thead><tr><th>ID</th><th>Код</th><th>Название</th><th>З.Е.</th></tr></thead><tbody></tbody></table>
        </div>
        <div>
          <strong>Учебный план</strong>
          <table id="tblCurriculum"><thead><tr><th>ID</th><th>Группа</th><th>Дисц.</th><th>Сем.</th><th>Контроль</th></tr></thead><tbody></tbody></table>
        </div>
      </div>
      <strong>Журнал оценок</strong>
      <table id="tblGrades"><thead><tr><th>ID</th><th>Студент</th><th>План ID</th><th>Оценка</th><th>Попытка</th><th>Комментарий</th></tr></thead><tbody></tbody></table>
    </div>
  </div>

  <script>
    let token = sessionStorage.getItem("grades_token") || "";
    function setStatus(msg, kind) {
      const el = document.getElementById("statusBar");
      el.textContent = msg;
      el.className = "status " + (kind || "");
    }
    async function api(path, method="GET", body=null) {
      const headers = {"Content-Type": "application/json"};
      if (token) headers["Authorization"] = "Bearer " + token;
      const res = await fetch(path, {method, headers, body: body ? JSON.stringify(body) : null});
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.detail || ("HTTP " + res.status));
      return data;
    }
    async function doRegister() {
      try {
        const u = document.getElementById("authUser").value.trim();
        const p = document.getElementById("authPass").value;
        await api("/auth/register", "POST", {username: u, password: p, role: "teacher"});
        setStatus("Пользователь зарегистрирован, выполняем вход...", "ok");
        await doLogin();
      } catch (e) { setStatus("Ошибка регистрации: " + e.message, "err"); }
    }
    async function doLogin() {
      try {
        const u = document.getElementById("authUser").value.trim();
        const p = document.getElementById("authPass").value;
        const data = await api("/auth/login", "POST", {username: u, password: p});
        token = data.access_token;
        sessionStorage.setItem("grades_token", token);
        document.getElementById("authState").textContent = "Авторизован: " + data.username + " (" + data.role + ")";
        setStatus("Вход выполнен успешно", "ok");
      } catch (e) { setStatus("Ошибка входа: " + e.message, "err"); }
    }
    async function createGroup() {
      try {
        await api("/groups", "POST", {
          code: document.getElementById("grpCode").value.trim(),
          faculty: document.getElementById("grpFaculty").value.trim(),
          admission_year: Number(document.getElementById("grpYear").value)
        });
        setStatus("Группа добавлена", "ok"); refreshAll();
      } catch (e) { setStatus("Ошибка: " + e.message, "err"); }
    }
    async function createStudent() {
      try {
        await api("/students", "POST", {
          full_name: document.getElementById("stuName").value.trim(),
          student_card: document.getElementById("stuCard").value.trim(),
          group_id: Number(document.getElementById("stuGroup").value)
        });
        setStatus("Студент добавлен", "ok"); refreshAll();
      } catch (e) { setStatus("Ошибка: " + e.message, "err"); }
    }
    async function createDiscipline() {
      try {
        await api("/disciplines", "POST", {
          code: document.getElementById("discCode").value.trim(),
          title: document.getElementById("discTitle").value.trim(),
          credits: Number(document.getElementById("discCredits").value)
        });
        setStatus("Дисциплина добавлена", "ok"); refreshAll();
      } catch (e) { setStatus("Ошибка: " + e.message, "err"); }
    }
    async function createCurriculum() {
      try {
        await api("/curriculum", "POST", {
          group_id: Number(document.getElementById("curGroup").value),
          discipline_id: Number(document.getElementById("curDisc").value),
          semester: Number(document.getElementById("curSem").value),
          control_type: document.getElementById("curType").value
        });
        setStatus("Пункт учебного плана добавлен", "ok"); refreshAll();
      } catch (e) { setStatus("Ошибка: " + e.message, "err"); }
    }
    async function createGrade() {
      try {
        const c = document.getElementById("grdComment").value.trim();
        await api("/grades", "POST", {
          student_id: Number(document.getElementById("grdStu").value),
          curriculum_item_id: Number(document.getElementById("grdCur").value),
          score: Number(document.getElementById("grdScore").value),
          comment: c || null
        });
        setStatus("Оценка выставлена", "ok"); refreshAll();
      } catch (e) { setStatus("Ошибка: " + e.message, "err"); }
    }
    function fill(id, rows) {
      const tb = document.querySelector("#" + id + " tbody");
      tb.innerHTML = "";
      for (const r of rows) {
        const tr = document.createElement("tr");
        for (const v of r) {
          const td = document.createElement("td");
          td.textContent = v == null ? "" : String(v);
          tr.appendChild(td);
        }
        tb.appendChild(tr);
      }
    }
    async function refreshAll() {
      try {
        const [h, v, g, s, d, c, gr] = await Promise.all([
          api("/health"), api("/version"), api("/groups"), api("/students"),
          api("/disciplines"), api("/curriculum"), api("/grades")
        ]);
        document.getElementById("healthBadge").textContent = "Health: " + h.status + " (" + h.environment + ")";
        document.getElementById("versionBadge").textContent = "v: " + String(v.version).slice(0, 12) + " | " + v.instance;
        fill("tblGroups", g.map(x => [x.id, x.code, x.faculty, x.admission_year]));
        fill("tblStudents", s.map(x => [x.id, x.full_name, x.student_card, x.group_id]));
        fill("tblDisciplines", d.map(x => [x.id, x.code, x.title, x.credits]));
        fill("tblCurriculum", c.map(x => [x.id, x.group_id, x.discipline_id, x.semester, x.control_type]));
        fill("tblGrades", gr.map(x => [x.id, x.student_id, x.curriculum_item_id, x.score, x.attempt, x.comment || ""]));
      } catch (e) { setStatus("Ошибка загрузки: " + e.message, "err"); }
    }
    refreshAll();
  </script>
</body>
</html>
"""
