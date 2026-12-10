from fastapi.responses import HTMLResponse

from app.main import app
from app.extra import router as extra_router
from app.extra2 import router as extra2_router

app.include_router(extra_router)
app.include_router(extra2_router)

PAGE = r"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>TestHub</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box}
body{margin:0;font-family:Inter,system-ui,Segoe UI,Arial,sans-serif;color:#14213D;background:#F6F7FB;font-size:15px;--a:#4F46E5;--al:#EEF0FF;--ab:#E0E4FF;--hero:#312E81}
body.student{--a:#0F766E;--al:#EFFCF9;--ab:#CCFBF1;--hero:#115E59}
h1{font-size:30px;font-weight:800;margin:0 0 6px}h2{font-size:20px;font-weight:800;margin:24px 0 12px}
.mut{color:#6B7388;margin:0}small{color:#6B7388}.ac{color:var(--a)}.err{color:#B42318}
.btn{background:var(--a);color:#fff;border:0;border-radius:12px;padding:12px 20px;font:600 15px Inter,sans-serif;cursor:pointer}
.btn.w{background:#fff;color:#14213D;border:1px solid #D5D8E6}.btn.d{background:#14213D}.btn.g{background:#E8EAF2;color:#5B6478}
.btn:disabled{opacity:.5;cursor:default}
.in{width:100%;padding:12px 14px;border:1px solid #D0D4E4;border-radius:10px;font:inherit;background:#fff}
.in:focus{outline:0;border-color:var(--a)}
label{display:block;font-weight:600;font-size:13px;margin:14px 0 6px}
.card{background:#fff;border:1px solid #E6E8F2;border-radius:20px;padding:22px;margin-bottom:16px}
.tint{background:var(--al)}
.badge{display:inline-block;padding:6px 14px;border-radius:99px;font-size:12px;font-weight:600;background:#EDEEF3;color:#5B6478;white-space:nowrap}
.badge.on{background:var(--ab);color:var(--a)}
.auth{display:grid;grid-template-columns:1fr 1.2fr;min-height:100vh}
.hero{background:var(--hero);color:#fff;padding:56px;display:flex;flex-direction:column;justify-content:space-between}
.hero h1{font-size:40px;line-height:1.2}.hero p{color:#dcdcff}.hero small{color:#c9c9f5}
.hero li{list-style:none;margin:12px 0;font-weight:600}
.logo{display:flex;align-items:center;gap:10px;font-size:22px;font-weight:800}
.lg{width:38px;height:38px;border-radius:10px;background:var(--a);display:inline-flex;align-items:center;justify-content:center}
.hero .lg{background:#fff}.hero .lg svg{fill:var(--hero)}.lg svg{fill:#fff}
.box{max-width:580px;margin:auto;width:100%;padding:32px}
.tabs{display:flex;background:#F2F3F8;border-radius:14px;padding:5px;margin-bottom:32px}
.tabs div{flex:1;text-align:center;padding:12px;border-radius:10px;font-weight:600;color:#5B6478;cursor:pointer}
.tabs .on{background:#fff;color:var(--a)}
.shell{display:flex;min-height:100vh}
.side{width:230px;background:#fff;border-right:1px solid #E6E8F2;padding:24px 16px;display:flex;flex-direction:column;gap:6px;position:sticky;top:0;height:100vh}
.side .cap{font-size:11px;margin:18px 0 8px 6px;letter-spacing:.04em}
.nav{padding:12px 14px;border-radius:12px;font-weight:600;color:#5B6478;cursor:pointer}.nav.on{background:var(--al);color:var(--a)}
.me{margin-top:auto;background:#F6F7FB;border-radius:12px;padding:12px}
.main{flex:1;padding:32px;max-width:1100px}
.top,.between{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:20px 0}
.stat{background:#fff;border:1px solid #E6E8F2;border-radius:20px;padding:20px}.stat b{font-size:30px;font-weight:800;display:block}
.list{border:1px solid #E6E8F2;border-radius:16px;overflow:hidden}
.row{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:16px 18px;border-bottom:1px solid #E6E8F2;background:#fff;cursor:pointer}
.row:last-child{border:0}.row small{display:block;margin-top:4px}
.chips{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0}
.chip{padding:8px 14px;border-radius:10px;border:1px solid #E6E8F2;background:#fff;font-weight:600;font-size:13px;cursor:pointer}
.chip.on{background:var(--al);color:var(--a)}
.g2{display:grid;grid-template-columns:1fr 290px;gap:20px;align-items:start}
.g3{display:grid;grid-template-columns:300px 1fr;gap:20px;align-items:start}
.opt{display:flex;gap:12px;align-items:center;padding:14px 16px;border:1px solid #D0D4E4;border-radius:12px;margin-top:12px;background:#fff;cursor:pointer}
.opt.sel{background:var(--al);border-color:var(--a)}.opt.ok{background:#EDFCF2;border-color:#16704A;cursor:default}
.opt.bad{background:#FFF1F0;border-color:#B42318;cursor:default}
.dot{width:20px;height:20px;border-radius:50%;border:2px solid #C5C9DA;flex:none}
.sel .dot{border-color:var(--a);background:radial-gradient(#fff 30%,var(--a) 34%)}
.ok .dot{border-color:#16704A;background:radial-gradient(#fff 30%,#16704A 34%)}
.bad .dot{border-color:#B42318;background:radial-gradient(#fff 30%,#B42318 34%)}
.opt .in{border:0;padding:0;background:transparent}
.bar{height:6px;background:#E3E8EE;border-radius:9px;margin:14px 0}.bar i{display:block;height:100%;background:var(--a);border-radius:9px}
.time{font-size:34px;font-weight:800;color:var(--a);margin:6px 0 14px}
.nums{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin-bottom:14px}
.num{text-align:center;padding:9px 0;border-radius:8px;background:#F2F3F8;font-weight:600;font-size:13px;cursor:pointer}
.num.done{background:var(--ab);color:var(--a)}.num.on{background:var(--a);color:#fff}
.btns{display:flex;gap:12px}.big{font-size:64px;font-weight:800;color:var(--a);margin:12px 0}.big small{font-size:16px;font-weight:600;color:var(--a)}
.code{font-size:44px;font-weight:800;color:#312E81;letter-spacing:.04em;margin:10px 0}
.dist{display:flex;gap:28px;align-items:flex-end;height:150px}.dist div{flex:1;text-align:center;font-weight:800}
.dist i{display:block;background:var(--a);border-radius:8px;margin:4px auto;width:40px}.dist small{font-weight:400;display:block}
.q{border:1px solid #E6E8F2;border-radius:16px;padding:18px;margin-bottom:16px;background:#fff}
@media(max-width:800px){.auth{grid-template-columns:1fr}.hero{display:none}.shell{flex-direction:column}
.side{width:100%;height:auto;position:static;flex-direction:row;flex-wrap:wrap;align-items:center;padding:12px}.side .cap,.me small{display:none}.me{margin:0 0 0 auto}
.main{padding:18px}.g2,.g3{grid-template-columns:1fr}.stats{grid-template-columns:repeat(3,1fr);gap:8px}.stat{padding:12px}.stat b{font-size:24px}h1{font-size:26px}.code{font-size:34px}}
</style></head>
<body><div id="app"></div>
<script>
const LOGO='<span class="lg"><svg width="20" height="20" viewBox="0 0 24 24"><path d="M3 5h8a2 2 0 0 1 1 .3A2 2 0 0 1 13 5h8v14h-8a1 1 0 0 0-1 1 1 1 0 0 0-1-1H3z"/></svg></span>';
const $=s=>document.querySelector(s);
const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let S=Object.assign({sessions:[],done:[]},JSON.parse(localStorage.th||'{}'));
const save=()=>localStorage.th=JSON.stringify(S);
let timer,poll,TF={f:'',q:''},T,Q,ans,cur,left,LAST,MAX;
const clear=()=>{clearInterval(timer);clearInterval(poll)};
window.addEventListener('unhandledrejection',e=>alert(e.reason&&e.reason.message||'Ошибка'));
async function api(p,m,b){
  const r=await fetch(p,{method:m||'GET',headers:Object.assign({'Content-Type':'application/json'},S.token?{Authorization:'Bearer '+S.token}:{}),body:b?JSON.stringify(b):undefined});
  let d={};try{d=await r.json()}catch(e){}
  if(!r.ok){if(r.status==401&&S.token){logout();}
    throw new Error(typeof d.detail=='string'?d.detail:'Ошибка '+r.status)}
  return d}
function logout(){const r=S.role||'teacher';S={sessions:S.sessions,done:S.done};save();login(r)}
const fmt=s=>{s=Math.max(0,s);return String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0')};
const badge=s=>{const m={active:['Идёт','on'],draft:['Черновик',''],finished:['Завершён','']}[s]||[s,''];return `<span class="badge ${m[1]}">${m[0]}</span>`};

/* ---------- ВХОД ---------- */
function login(role){
  clear();document.body.className=role;const t=role=='teacher';
  $('#app').innerHTML=`<div class="auth"><div class="hero"><div class="logo">${LOGO}TestHub</div>
  <div><h1>${t?'Знания становятся<br>видимыми.':'Каждый тест —<br>шаг вперёд.'}</h1>
  <p>${t?'Создавайте тесты, следите за прогрессом и помогайте каждому ученику расти.':'Проверяйте знания, замечайте свой прогресс и учитесь на понятных результатах.'}</p>
  <ul><li>${t?'Все тесты в одном месте':'Все задания под рукой'}</li><li>${t?'Результаты без ручной проверки':'Понятный темп прохождения'}</li><li>${t?'Удобно для всего класса':'Подробный разбор ответов'}</li></ul></div>
  <small>TestHub · Пространство для знаний</small></div>
  <div class="box"><div class="tabs"><div class="${t?'on':''}" onclick="login('teacher')">Я учитель</div><div class="${t?'':'on'}" onclick="login('student')">Я ученик</div></div>
  <h1>Вход для ${t?'учителя':'ученика'}</h1><p class="mut">${t?'Рады видеть вас снова. Продолжим обучение?':'Войдите, чтобы открыть задания своего класса.'}</p>
  <label>${t?'Электронная почта':'Логин или электронная почта'}</label><input class="in" id="lg" value="${t?'anna@school.ru':'ivan.petrov'}">
  <label>Пароль</label><input class="in" id="pw" type="password" onkeydown="if(event.key=='Enter')doLogin('${role}')">
  <p class="err" id="er"></p><button class="btn" style="width:100%" onclick="doLogin('${role}')">Войти</button>
  <p class="ac"><b>${t?'Нет аккаунта? Зарегистрироваться':'Нет аккаунта? Обратитесь к учителю'}</b></p></div></div>`}
async function doLogin(role){
  try{const r=await api('/api/auth/login','POST',{login:$('#lg').value.trim(),password:$('#pw').value,role});
    S.token=r.token;S.role=r.role;S.name=r.name;save();start()}
  catch(e){$('#er').textContent=e.message}}
function start(){document.body.className=S.role;S.role=='teacher'?tOverview():sHome()}

function shell(items,active,html){
  const t=S.role=='teacher';
  $('#app').innerHTML=`<div class="shell"><aside class="side"><div class="logo">${LOGO}TestHub</div><small class="cap">ПРОСТРАНСТВО ${t?'УЧИТЕЛЯ':'УЧЕНИКА'}</small>
  ${items.map(i=>`<div class="nav ${i[0]==active?'on':''}" onclick="${i[2]}">${i[1]}</div>`).join('')}
  <div class="me"><b>${esc(S.name)}</b><br><small>${t?'Учитель':'Ученик'} · <a href="#" onclick="logout();return false">Выйти</a></small></div></aside>
  <main class="main">${html}</main></div>`}

/* ---------- УЧИТЕЛЬ ---------- */
const TN=[['o','Обзор','tOverview()'],['t','Мои тесты','tTests()'],['r','Результаты','tResults()']];
const stat=(n,t)=>`<div class="stat"><b>${n}</b><small>${t}</small></div>`;
const testRow=t=>`<div class="row" onclick="tEdit(${t.id})"><div><b>${esc(t.title)}</b><small>${esc(t.subject||'')} · ${esc(t.grade||'')} · ${t.questions_count} вопросов</small></div>${badge(t.status)}</div>`;
async function tOverview(){
  clear();const ts=await api('/api/tests');
  shell(TN,'o',`<div class="top"><div><h1>Здравствуйте, ${esc((S.name||'').split(' ')[0])}!</h1><p class="mut">${new Date().toLocaleDateString('ru',{weekday:'long',day:'numeric',month:'long'})} · Хороший день для новых знаний</p></div><button class="btn" onclick="tEdit()">+ Создать тест</button></div>
  <div class="stats">${stat(ts.length,'Мои тесты')}${stat(ts.filter(t=>t.status=='active').length,'Идут сейчас')}${stat(S.sessions.length,'Запусков')}</div>
  <div class="between"><h2>Сейчас проходят</h2></div>
  ${S.sessions.slice(0,2).map(s=>`<div class="card"><span class="badge on">Сессия</span><h2 style="margin:10px 0">${esc(s.title)}</h2><p class="mut">Код: <b>${s.code}</b></p><br><button class="btn" style="width:100%" onclick="tSession(${s.id})">Открыть сессию</button></div>`).join('')||'<p class="mut">Запущенных сессий пока нет</p>'}
  <h2>Недавние тесты</h2><div class="list">${ts.slice(0,5).map(testRow).join('')||'<p class="mut" style="padding:16px">Пока нет тестов</p>'}</div>`)}
async function tTests(){
  clear();const p=new URLSearchParams();if(TF.f)p.set('status',TF.f);if(TF.q)p.set('search',TF.q);
  const ts=await api('/api/tests?'+p);
  shell(TN,'t',`<div class="top"><div><h1>Мои тесты</h1><p class="mut">Все ваши задания и сессии в одном месте</p></div><button class="btn" onclick="tEdit()">+ Создать тест</button></div>
  <div class="chips">${[['','Все тесты'],['active','Идут'],['draft','Черновики']].map(c=>`<span class="chip ${TF.f==c[0]?'on':''}" onclick="TF.f='${c[0]}';tTests()">${c[1]}</span>`).join('')}</div>
  <label>Поиск по названию</label><input class="in" id="sq" placeholder="Найти тест… (Enter)" value="${esc(TF.q)}" onkeydown="if(event.key=='Enter'){TF.q=this.value;tTests()}"><br><br>
  <div class="list">${ts.map(testRow).join('')||'<p class="mut" style="padding:16px">Ничего не найдено</p>'}</div>
  <p class="mut" style="margin-top:12px">Показано ${ts.length} тестов</p>`)}
const newQ=()=>({text:'',points:1,explanation:'',options:[{text:'',is_correct:true},{text:'',is_correct:false}]});
async function tEdit(id){
  clear();
  if(id){const t=await api('/api/tests/'+id);T=t}
  else T={title:'',subject:'',grade:'',description:'',time_limit_min:20,max_attempts:1,status:'draft',questions:[newQ()]};
  tDraw()}
function tDraw(){
  shell(TN,'t',`<div class="top"><div><h1>Редактор теста</h1><p class="mut">${esc(T.title||'Новый тест')}</p></div><button class="btn" onclick="tSave()">Сохранить тест</button></div><p>${badge(T.status)}</p>
  <div class="g2"><div><div class="card"><label style="margin-top:0">Название теста</label><input class="in" value="${esc(T.title)}" oninput="T.title=this.value">
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px"><div><label>Предмет</label><input class="in" value="${esc(T.subject)}" oninput="T.subject=this.value"></div><div><label>Класс</label><input class="in" value="${esc(T.grade)}" oninput="T.grade=this.value"></div></div>
  <label>Описание</label><input class="in" value="${esc(T.description)}" oninput="T.description=this.value"></div>
  ${T.questions.map((q,i)=>`<div class="card"><div class="between"><b class="ac">Вопрос ${i+1} из ${T.questions.length}</b><a href="#" class="err" onclick="T.questions.splice(${i},1);tDraw();return false">Удалить вопрос</a></div>
  <label>Текст вопроса</label><input class="in" value="${esc(q.text)}" oninput="T.questions[${i}].text=this.value">
  ${q.options.map((o,j)=>`<div class="opt ${o.is_correct?'ok':''}"><span class="dot" onclick="pick(${i},${j})"></span><input class="in" placeholder="Вариант ответа" value="${esc(o.text)}" oninput="T.questions[${i}].options[${j}].text=this.value"><small>${o.is_correct?'Верный':''}</small><a href="#" onclick="T.questions[${i}].options.splice(${j},1);tDraw();return false">✕</a></div>`).join('')}
  <p><a href="#" class="ac" onclick="T.questions[${i}].options.push({text:'',is_correct:false});tDraw();return false"><b>+ Добавить вариант ответа</b></a></p>
  <label>Пояснение к ответу (необязательно)</label><input class="in" value="${esc(q.explanation)}" oninput="T.questions[${i}].explanation=this.value">
  <label>За правильный ответ, баллов</label><input class="in" type="number" min="1" value="${q.points}" style="width:100px" oninput="T.questions[${i}].points=+this.value"></div>`).join('')}
  <button class="btn w" onclick="T.questions.push(newQ());tDraw()">+ Добавить вопрос</button></div>
  <div class="card"><h2 style="margin-top:0">Настройки</h2>
  <label>Время на тест, минут</label><input class="in" type="number" min="1" value="${T.time_limit_min}" oninput="T.time_limit_min=+this.value">
  <label>Количество попыток</label><input class="in" type="number" min="1" value="${T.max_attempts}" oninput="T.max_attempts=+this.value">
  <label>Статус</label><select class="in" onchange="T.status=this.value"><option value="draft" ${T.status=='draft'?'selected':''}>Черновик</option><option value="active" ${T.status!='draft'?'selected':''}>Активный</option></select>
  <label>ID класса</label><input class="in" id="cid" type="number" value="1">
  <label>Длительность сессии, минут</label><input class="in" id="dur" type="number" value="60"><br><br>
  <button class="btn" style="width:100%" onclick="tAssign()">Назначить классу</button></div></div>`)}
function pick(i,j){T.questions[i].options.forEach((o,k)=>o.is_correct=k==j);tDraw()}
async function tSave(quiet){
  const b={title:T.title,subject:T.subject||null,grade:T.grade||null,description:T.description||null,time_limit_min:+T.time_limit_min||20,max_attempts:+T.max_attempts||1,status:T.status=='draft'?'draft':'active',
    questions:T.questions.map(q=>({text:q.text,points:+q.points||1,explanation:q.explanation||null,options:q.options.map(o=>({text:o.text,is_correct:!!o.is_correct}))}))};
  if(!b.title.trim())throw new Error('Введите название теста');
  if(T.id){await api('/api/tests/'+T.id,'PUT',b)}else{const r=await api('/api/tests','POST',b);T.id=r.id}
  if(!quiet)alert('Тест сохранён')}
async function tAssign(){
  const cid=+$('#cid').value,dur=+$('#dur').value;await tSave(true);
  const r=await api('/api/sessions','POST',{test_id:T.id,class_id:cid,duration_min:dur});
  S.sessions.unshift({id:r.id,test_id:T.id,title:T.title,code:r.join_code});save();tSession(r.id)}
function tResults(){
  clear();shell(TN,'r',`<h1>Результаты</h1><p class="mut">Запущенные вами сессии</p><br><div class="list">${S.sessions.map(s=>`<div class="row" onclick="tSession(${s.id})"><div><b>${esc(s.title)}</b><small>Код ${s.code}</small></div><span class="ac"><b>Открыть →</b></span></div>`).join('')||'<p class="mut" style="padding:16px">Пока нет запусков</p>'}</div>`)}
async function tSession(id){
  clear();const meta=S.sessions.find(s=>s.id==id)||{};
  const load=async()=>{const d=await api('/api/sessions/'+id);
    if(meta.test_id&&meta.max==null){const t=await api('/api/tests/'+meta.test_id);meta.max=t.questions.reduce((a,q)=>a+q.points,0);save()}
    sDraw(d,meta)};
  await load();poll=setInterval(()=>load().catch(()=>{}),5000)}
function sDraw(d,meta){
  LAST=d;MAX=meta.max;const st=d.students,fin=st.filter(s=>s.finished_at),run=st.filter(s=>s.started_at&&!s.finished_at);
  const avg=fin.length?(fin.reduce((a,s)=>a+(s.score||0),0)/fin.length):0;
  const bk=[0,0,0,0];if(MAX)fin.forEach(s=>{const p=s.score/MAX*100;bk[p<50?0:p<70?1:p<90?2:3]++});const mx=Math.max(1,...bk);
  const code=String(d.join_code);
  shell(TN,'r',`<div class="top"><div><h1>${esc(d.title)}</h1><p class="mut">Сессия тестирования</p></div><button class="btn w" onclick="csv()">Скачать отчёт</button></div><br>
  <div class="card tint"><div class="between"><b class="ac">Код для учеников</b>${d.status=='running'?'<span class="badge on">Идёт</span>':badge('finished')}</div>
  <div class="between"><div class="code">${code.slice(0,3)} ${code.slice(3)}</div><a href="#" class="ac" onclick="navigator.clipboard.writeText('${code}');this.textContent='Скопировано';return false"><b>Копировать</b></a></div></div>
  <div class="stats">${stat(st.length,'Участников')}${stat(fin.length,'Завершили')}${stat(run.length,'Проходят')}</div>
  ${fin.length&&MAX?`<div class="stats"><div class="stat"><b>${avg.toFixed(1).replace('.',',')} / ${MAX}</b><small>Средний балл</small></div>
  <div class="card" style="grid-column:span 2;margin:0"><b>Распределение баллов</b><div class="dist">${['0–49%','50–69%','70–89%','90–100%'].map((l,i)=>`<div>${bk[i]}<i style="height:${bk[i]/mx*90+6}px"></i><small>${l}</small></div>`).join('')}</div></div></div>`:''}
  <div class="card"><div class="between"><h2 style="margin:0">Ученики</h2><small>Обновляется автоматически</small></div><br>
  <div class="list">${st.map(s=>`<div class="row" style="cursor:default"><b>${esc(s.first_name)} ${esc(s.last_name)}</b><span>${s.finished_at?`Завершил(а) <b>${s.score} / ${MAX||'?'}</b>`:s.started_at?'<small>Проходит…</small>':'<small>Не начал(а)</small>'}</span></div>`).join('')||'<p class="mut" style="padding:16px">В классе нет учеников</p>'}</div></div>`)}
function csv(){
  const rows=[['Ученик','Балл','Максимум'],...LAST.students.map(s=>[s.last_name+' '+s.first_name,s.score==null?'':s.score,MAX||''])];
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+rows.map(r=>r.join(';')).join('\n')],{type:'text/csv'}));a.download='report.csv';a.click()}

/* ---------- УЧЕНИК ---------- */
const SN=[['h','Мои задания','sHome()'],['r','Мои результаты','sResults()']];
function sHome(){
  clear();shell(SN,'h',`<h1>Привет, ${esc((S.name||'').split(' ')[0])}!</h1><p class="mut">Новые знания начинаются с маленьких шагов.</p><br>
  <div class="card tint"><div class="between"><div><h2 style="margin:0">Есть код от учителя?</h2><small>Подключитесь к тесту за пару секунд</small></div>
  <div class="btns"><input class="in" id="code" placeholder="Код теста" style="width:180px" onkeydown="if(event.key=='Enter')sJoin()"><button class="btn" onclick="sJoin()">Присоединиться</button></div></div></div>
  <h2>Пройденные тесты · ${S.done.length}</h2><div class="list">${S.done.map(d=>`<div class="row" onclick="sOpen(${d.id})"><b>${esc(d.title)}</b><span class="ac"><b>Смотреть результат →</b></span></div>`).join('')||'<p class="mut" style="padding:16px">Пока пусто. Введите код от учителя.</p>'}</div>`)}
function sResults(){sHome()}
async function sOpen(id){showResult(await api('/api/attempts/'+id+'/result'))}
async function sJoin(){
  const d=await api('/api/student/join','POST',{code:$('#code').value.trim()});
  Q=d;ans={};d.questions.forEach(q=>{if(q.selected_option_id)ans[q.id]=q.selected_option_id});cur=0;left=d.seconds_left;sRender();
  timer=setInterval(()=>{left--;const e=$('#tm');if(e)e.textContent=fmt(left);if(left<=0){clearInterval(timer);sFinish(true)}},1000)}
function sRender(){
  const q=Q.questions[cur],n=Q.questions.length;
  shell(SN,'h',`<h1>${esc(Q.title)}</h1><p class="mut">Ответы сохраняются автоматически</p><br><div class="g2"><div>
  <div class="card"><div class="between"><b class="ac">Вопрос ${cur+1} из ${n}</b><small>${q.points} балл.</small></div><div class="bar"><i style="width:${(cur+1)/n*100}%"></i></div>
  <h2 style="margin-top:0">${esc(q.text)}</h2>${q.options.map(o=>`<div class="opt ${ans[q.id]==o.id?'sel':''}" onclick="pickA(${q.id},${o.id})"><span class="dot"></span>${esc(o.text)}</div>`).join('')}
  <p><small>Выберите один вариант ответа</small></p></div>
  <div class="btns"><button class="btn g" ${cur?'':'disabled'} onclick="cur--;sRender()">Назад</button><button class="btn" ${cur<n-1?'':'disabled'} onclick="cur++;sRender()">Следующий вопрос</button></div></div>
  <div class="card"><small>Осталось времени</small><div class="time" id="tm">${fmt(left)}</div>
  <div class="nums">${Q.questions.map((x,i)=>`<span class="num ${i==cur?'on':ans[x.id]?'done':''}" onclick="cur=${i};sRender()">${i+1}</span>`).join('')}</div>
  <p class="ac"><b>Отвечено: ${Object.keys(ans).length} из ${n}</b></p><button class="btn d" style="width:100%" onclick="sFinish()">Завершить тест</button></div></div>`)}
function pickA(qid,oid){ans[qid]=oid;sRender();api('/api/attempts/'+Q.attempt_id+'/answer','POST',{question_id:qid,option_id:oid}).catch(e=>alert(e.message))}
async function sFinish(auto){
  if(!auto&&!confirm('Завершить тест? Вернуться уже не получится.'))return;
  clear();const r=await api('/api/attempts/'+Q.attempt_id+'/finish','POST');
  if(!S.done.find(d=>d.id==r.attempt_id))S.done.unshift({id:r.attempt_id,title:r.title});save();showResult(r)}
function rev(x,i){
  return `<div class="card"><b class="${x.is_correct?'ac':'err'}" style="font-size:12px">Вопрос ${i+1} · ${x.is_correct?'Верно':x.answered?'Неверный ответ':'Нет ответа'}</b>
  <h2 style="margin:8px 0">${esc(x.question)}</h2>${x.options.map(o=>{
    const c=o.is_correct?'ok':o.chosen?'bad':'';const l=o.is_correct&&o.chosen?' · Ваш ответ, верно':o.is_correct?' · Верный ответ':o.chosen?' · Ваш ответ':'';
    return `<div class="opt ${c}" style="cursor:default"><span class="dot"></span>${esc(o.text)}${l}</div>`}).join('')}
  ${x.explanation?`<p class="mut">${esc(x.explanation)}</p>`:''}</div>`}
function showResult(r){
  clear();const pct=r.max_score?Math.round(r.score/r.max_score*100):0,bad=r.review.filter(x=>!x.is_correct).length;
  shell(SN,'r',`<h1>${pct>=80?'Отличная работа':'Тест завершён'}, ${esc((S.name||'').split(' ')[0])}!</h1><p class="mut">${esc(r.title)}</p><br>
  <div class="g3"><div class="card tint"><span class="badge on">Выполнен</span><div class="big">${r.score}<small> из ${r.max_score} баллов</small></div>
  <b class="ac">${pct>=80?'Хороший результат':'Есть что повторить'} — ${pct}%</b><div class="bar"><i style="width:${pct}%"></i></div>
  <p class="mut">Попробуйте разобрать ошибки, чтобы в следующий раз справиться ещё лучше.</p><button class="btn" style="width:100%" onclick="sHome()">К моим заданиям</button></div>
  <div><div class="between"><h2 style="margin-top:0">Разбор ответов</h2><b class="err">Ошибки · ${bad}</b></div>${r.review.map(rev).join('')}</div></div>`)}

/* ===== v2: регистрация, кабинет, диаграммы, материалы ===== */
let AV=null,ME=null;
const avatar=(src,n,sz)=>src?`<img src="${src}" style="width:${sz}px;height:${sz}px;border-radius:50%;object-fit:cover">`:`<span style="width:${sz}px;height:${sz}px;border-radius:50%;background:var(--ab);color:var(--a);display:inline-flex;align-items:center;justify-content:center;font-weight:800;font-size:${sz/2.2}px">${esc((n||'?')[0])}</span>`;
const _login=login;
login=function(role){_login(role);const p=document.querySelector('.box p.ac');if(p)p.innerHTML=`<a href="#" onclick="reg('${role}');return false"><b>Нет аккаунта? Зарегистрироваться</b></a>`};
function reg(role){
  clear();document.body.className=role;const t=role=='teacher';
  $('#app').innerHTML=`<div class="auth"><div class="hero"><div class="logo">${LOGO}TestHub</div><div><h1>${t?'Создайте<br>свой кабинет.':'Присоединяйтесь<br>к классу.'}</h1><p>${t?'Регистрация занимает минуту. После неё вы получите код класса для учеников.':'Попросите у учителя код класса и создайте свой аккаунт.'}</p></div><small>TestHub · Пространство для знаний</small></div>
  <div class="box"><div class="tabs"><div class="${t?'on':''}" onclick="reg('teacher')">Я учитель</div><div class="${t?'':'on'}" onclick="reg('student')">Я ученик</div></div>
  <h1>Регистрация</h1>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px"><div><label>Имя</label><input class="in" id="fn"></div><div><label>Фамилия</label><input class="in" id="ln"></div></div>
  <label>${t?'Электронная почта':'Логин или электронная почта'}</label><input class="in" id="lg">
  <label>Пароль (минимум 6 символов)</label><input class="in" id="pw" type="password">
  ${t?`<label>Школа</label><input class="in" id="sc" placeholder="Школа № 128"><label>Класс</label><input class="in" id="cn" placeholder="8 «А»">`:`<label>Код класса от учителя</label><input class="in" id="ic" placeholder="Например, A1B2C3">`}
  <p class="err" id="er"></p><button class="btn" style="width:100%" onclick="doReg('${role}')">Создать аккаунт</button>
  <p class="ac"><a href="#" onclick="login('${role}');return false"><b>Уже есть аккаунт? Войти</b></a></p></div></div>`}
async function doReg(role){
  try{const t=role=='teacher';
    const r=await api('/api/auth/register','POST',{role,login:$('#lg').value.trim(),password:$('#pw').value,first_name:$('#fn').value.trim(),last_name:$('#ln').value.trim(),school:t?$('#sc').value.trim():null,class_name:t?$('#cn').value.trim():null,invite_code:t?null:$('#ic').value.trim()});
    S.token=r.token;S.role=r.role;S.name=r.name;save();start()}
  catch(e){$('#er').textContent=e.message}}

const _shell=shell;
shell=function(items,active,html){
  const t=S.role=='teacher';
  items=items.concat([['m','Материалы',t?'tMaterials()':'sMaterials()'],['p','Личный кабинет','profile()'],['x','Выйти','logout()']]);
  _shell(items,active,html);
  const me=document.querySelector('.me');
  if(me)me.innerHTML=`<div style="display:flex;gap:10px;align-items:center;cursor:pointer" onclick="profile()">${avatar(AV,S.name,36)}<div><b>${esc(S.name)}</b><br><small>${t?'Учитель':'Ученик'}</small></div></div>`};
const _start=start;
start=async function(){
  try{ME=await api('/api/me');AV=ME.avatar||null;S.name=ME.first_name+' '+ME.last_name}catch(e){}
  _start()};
const _tDraw=tDraw;
tDraw=function(){
  _tDraw();const el=$('#cid');
  if(el&&ME&&ME.classes){const s=document.createElement('select');s.id='cid';s.className='in';
    s.innerHTML=ME.classes.map(c=>`<option value="${c.id}">${esc(c.name)} · код ${esc(c.invite_code||'—')}</option>`).join('');
    el.replaceWith(s);s.previousElementSibling.textContent='Класс'}};
const _sHome=sHome;
sHome=async function(){
  try{const rs=await api('/api/student/results');S.done=rs.map(r=>({id:r.attempt_id,title:r.title}));save()}catch(e){}
  _sHome()};

/* ---------- диаграммы ---------- */
function barChart(items,unit){
  if(!items.length)return '<p class="mut">Пока нет данных</p>';
  const w=Math.max(300,items.length*90),h=190;
  return `<div style="overflow-x:auto"><svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" style="max-width:100%;height:auto">${items.map((it,i)=>{const bh=Math.round(it.v/100*130),x=i*90+25;
    return `<rect x="${x}" y="${150-bh}" width="40" height="${bh}" rx="8" style="fill:var(--a)"/><text x="${x+20}" y="${144-bh}" text-anchor="middle" font-size="13" font-weight="800" fill="#14213D">${it.v}${unit}</text><text x="${x+20}" y="172" text-anchor="middle" font-size="11" fill="#6B7388">${esc(it.l.length>12?it.l.slice(0,11)+'…':it.l)}</text>`}).join('')}</svg></div>`}
function lineChart(vals){
  if(vals.length<2)return '<p class="mut">Нужно минимум два пройденных теста, чтобы построить динамику</p>';
  const w=Math.max(320,vals.length*70),h=170,st=(w-60)/(vals.length-1),pts=vals.map((v,i)=>[30+i*st,140-v/100*120]);
  return `<div style="overflow-x:auto"><svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" style="max-width:100%;height:auto"><line x1="30" y1="140" x2="${w-30}" y2="140" stroke="#E6E8F2"/><polyline fill="none" style="stroke:var(--a)" stroke-width="3" points="${pts.map(p=>p.join(',')).join(' ')}"/>${pts.map((p,i)=>`<circle cx="${p[0]}" cy="${p[1]}" r="5" style="fill:var(--a)"/><text x="${p[0]}" y="${p[1]-10}" text-anchor="middle" font-size="12" font-weight="800" fill="#14213D">${vals[i]}%</text>`).join('')}</svg></div>`}
const pctOf=r=>r.max_score?Math.round(r.score/r.max_score*100):0;
const avgOf=a=>a.length?Math.round(a.reduce((x,y)=>x+y,0)/a.length):0;
const fdate=d=>new Date(d).toLocaleDateString('ru');

async function tResults(){
  clear();const rs=await api('/api/teacher/results'),byT={},byS={};
  rs.forEach(r=>{(byT[r.title]=byT[r.title]||[]).push(pctOf(r));const n=r.last_name+' '+r.first_name[0]+'.';(byS[n]=byS[n]||[]).push(pctOf(r))});
  const tests=Object.entries(byT).map(e=>({l:e[0],v:avgOf(e[1])})),stu=Object.entries(byS).map(e=>({l:e[0],v:avgOf(e[1])}));
  shell(TN,'r',`<h1>Результаты</h1><p class="mut">Успеваемость учеников</p>
  <div class="stats">${stat(rs.length,'Пройдено тестов')}${stat(rs.length?avgOf(rs.map(pctOf))+'%':'—','Средний результат')}${stat(stu.length,'Учеников прошли')}</div>
  <div class="card"><b>Средний результат по тестам</b>${barChart(tests,'%')}</div>
  <div class="card"><b>Успеваемость по ученикам</b>${barChart(stu,'%')}</div>
  <div class="card"><b>Кто прошёл тест и на какой балл</b><br><br><div class="list">${rs.map(r=>`<div class="row" style="cursor:default"><div><b>${esc(r.last_name)} ${esc(r.first_name)}</b><small>${esc(r.title)} · ${fdate(r.finished_at)}</small></div><span><b>${r.score} / ${r.max_score}</b> · оценка <b>${r.grade}</b></span></div>`).join('')||'<p class="mut" style="padding:16px">Пока никто не прошёл тест</p>'}</div></div>
  <h2>Запущенные сессии</h2><div class="list">${S.sessions.map(s=>`<div class="row" onclick="tSession(${s.id})"><div><b>${esc(s.title)}</b><small>Код ${s.code}</small></div><span class="ac"><b>Открыть →</b></span></div>`).join('')||'<p class="mut" style="padding:16px">Пока нет запусков</p>'}</div>`)}
async function sResults(){
  clear();const rs=await api('/api/student/results');
  shell(SN,'r',`<h1>Мои результаты</h1><p class="mut">Пройденные тесты и оценки</p>
  <div class="stats">${stat(rs.length,'Пройдено тестов')}${stat(rs.length?avgOf(rs.map(pctOf))+'%':'—','Средний результат')}${stat(rs.length?(rs.reduce((a,r)=>a+r.grade,0)/rs.length).toFixed(1).replace('.',','):'—','Средняя оценка')}</div>
  <div class="card"><b>Динамика результатов</b>${lineChart(rs.slice().reverse().map(pctOf))}</div>
  <div class="card"><b>Результат по тестам</b>${barChart(rs.slice(0,8).map(r=>({l:r.title,v:pctOf(r)})),'%')}</div>
  <h2>Пройденные тесты</h2><div class="list">${rs.map(r=>`<div class="row" onclick="sOpen(${r.attempt_id})"><div><b>${esc(r.title)}</b><small>${fdate(r.finished_at)} · ${r.score} из ${r.max_score}</small></div><span class="badge on">Оценка ${r.grade}</span></div>`).join('')||'<p class="mut" style="padding:16px">Пока нет пройденных тестов</p>'}</div>`)}

/* ---------- личный кабинет ---------- */
async function profile(){
  clear();const m=await api('/api/me');ME=m;AV=m.avatar||null;const t=m.role=='teacher';
  shell(t?TN:SN,'p',`<h1>Личный кабинет</h1><p class="mut">Ваши данные и безопасность</p><br>
  <div class="g3"><div class="card tint" style="text-align:center"><div id="pv">${avatar(AV,m.first_name,120)}</div><br>
  <label class="btn w" style="display:inline-block;cursor:pointer;margin:0">Загрузить фото<input type="file" accept="image/*" hidden onchange="pickPhoto(this)"></label><br><br>
  <a href="#" class="err" onclick="AV=null;$('#pv').innerHTML=avatar(null,'${esc(m.first_name)}',120);return false">Удалить фото</a></div>
  <div><div class="card"><label style="margin-top:0">Имя</label><input class="in" id="pf" value="${esc(m.first_name)}"><label>Фамилия</label><input class="in" id="pl" value="${esc(m.last_name)}">
  <label>Почта / логин</label><input class="in" value="${esc(m.email)}" disabled>
  ${t?`<label>Ваши классы и коды для регистрации учеников</label>${m.classes.map(c=>`<div class="row" style="cursor:default;border:1px solid #E6E8F2;border-radius:10px;margin-bottom:6px"><span>${esc(c.name)} · ${esc(c.school||'')}</span><b class="ac">${esc(c.invite_code||'—')}</b></div>`).join('')}<div class="btns" style="margin-top:8px"><input class="in" id="ncl" placeholder="Новый класс, например 9 «Б»"><button class="btn w" onclick="addClass()">Добавить</button></div>`:`<label>Класс</label><input class="in" disabled value="${esc((m.class_name||'')+' · '+(m.school||''))}">`}</div>
  <div class="card"><b>Сменить пароль</b><label>Текущий пароль</label><input class="in" id="op" type="password"><label>Новый пароль</label><input class="in" id="np" type="password"></div>
  <button class="btn" onclick="saveProfile()">Сохранить</button></div></div>`)}
function pickPhoto(inp){
  const f=inp.files[0];if(!f)return;const im=new Image();
  im.onload=()=>{const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d'),s=Math.min(im.width,im.height);
    x.drawImage(im,(im.width-s)/2,(im.height-s)/2,s,s,0,0,256,256);AV=c.toDataURL('image/jpeg',0.8);$('#pv').innerHTML=avatar(AV,'?',120)};
  im.src=URL.createObjectURL(f)}
async function saveProfile(){
  const b={first_name:$('#pf').value.trim(),last_name:$('#pl').value.trim(),avatar:AV||''},np=$('#np').value;
  if(np){b.old_password=$('#op').value;b.new_password=np}
  await api('/api/me','PUT',b);S.name=b.first_name+' '+b.last_name;save();alert('Сохранено');profile()}
async function addClass(){
  const n=$('#ncl').value.trim();if(!n)return;
  await api('/api/classes','POST',{name:n,school:ME.classes[0]?ME.classes[0].school:null});profile()}

/* ---------- материалы ---------- */
const matRows=(ms,own)=>ms.map(m=>`<div class="row" style="cursor:default"><div><b>${esc(m.title)}</b><small>${{link:'Ссылка',text:'Текст',file:'Файл'}[m.kind]}${m.test_title?' · '+esc(m.test_title):''} · ${fdate(m.created_at)}</small></div><span><a href="#" class="ac" onclick="openMat(${m.id});return false"><b>Открыть</b></a>${own?` · <a href="#" class="err" onclick="delMat(${m.id});return false">Удалить</a>`:''}</span></div>`).join('')||'<p class="mut" style="padding:16px">Материалов пока нет</p>';
async function tMaterials(){
  clear();const r=await Promise.all([api('/api/materials'),api('/api/tests')]),ms=r[0],ts=r[1];
  shell(TN,'m',`<h1>Материалы для подготовки</h1><p class="mut">Ссылки, текст и файлы. Ученики ваших классов увидят их сразу.</p><br>
  <div class="card"><label style="margin-top:0">Название</label><input class="in" id="mt">
  <label>К какому тесту (необязательно)</label><select class="in" id="mtest"><option value="">Без привязки</option>${ts.map(t=>`<option value="${t.id}">${esc(t.title)}</option>`).join('')}</select>
  <label>Тип</label><select class="in" id="mk" onchange="mkType()"><option value="link">Ссылка</option><option value="text">Текст</option><option value="file">Файл (до 2 МБ)</option></select>
  <div id="mc"><label>Ссылка</label><input class="in" id="mv" placeholder="https://"></div><br><button class="btn" onclick="addMat()">Прикрепить</button></div>
  <div class="list">${matRows(ms,true)}</div>`)}
function mkType(){
  const k=$('#mk').value;
  $('#mc').innerHTML=k=='link'?'<label>Ссылка</label><input class="in" id="mv" placeholder="https://">':k=='text'?'<label>Текст</label><textarea class="in" id="mv" rows="6"></textarea>':'<label>Файл</label><input class="in" id="mv" type="file">'}
async function addMat(){
  const k=$('#mk').value,b={title:$('#mt').value.trim(),kind:k,test_id:$('#mtest').value?+$('#mtest').value:null};
  if(!b.title)throw new Error('Введите название');
  if(k=='file'){const f=$('#mv').files[0];if(!f)throw new Error('Выберите файл');if(f.size>2e6)throw new Error('Файл больше 2 МБ');
    b.filename=f.name;b.content=await new Promise(r=>{const x=new FileReader();x.onload=()=>r(x.result);x.readAsDataURL(f)})}
  else b.content=$('#mv').value.trim();
  if(!b.content)throw new Error('Добавьте содержимое');
  await api('/api/materials','POST',b);tMaterials()}
async function delMat(id){if(!confirm('Удалить материал?'))return;await api('/api/materials/'+id,'DELETE');tMaterials()}
async function openMat(id){
  const m=await api('/api/materials/'+id);
  if(m.kind=='link'){window.open(m.content,'_blank')}
  else if(m.kind=='file'){const a=document.createElement('a');a.href=m.content;a.download=m.filename||'file';a.click()}
  else document.body.insertAdjacentHTML('beforeend','<div onclick="this.remove()" style="position:fixed;inset:0;background:#0008;display:flex;align-items:center;justify-content:center;padding:20px"><div class="card" style="max-width:640px;max-height:80vh;overflow:auto;white-space:pre-wrap;margin:0" onclick="event.stopPropagation()"><h2 style="margin-top:0">'+esc(m.title)+'</h2>'+esc(m.content)+'</div></div>')}
async function sMaterials(){
  clear();const ms=await api('/api/materials');
  shell(SN,'m',`<h1>Материалы для подготовки</h1><p class="mut">Что прикрепил учитель</p><br><div class="list">${matRows(ms,false)}</div>`)}


/* ===== v3: журнал, корзина, срок сдачи, перенос текста ===== */
document.head.insertAdjacentHTML('beforeend','<style>body{overflow-wrap:anywhere}.ta{resize:none;overflow:hidden;font:inherit;line-height:1.4;min-height:44px;display:block}.opt .ta{min-height:0}.jt{border-collapse:collapse;width:100%;background:#fff;font-size:13px}.jt th,.jt td{border:1px solid #E6E8F2;padding:8px 10px;text-align:center;vertical-align:middle}.jt th{background:#F6F7FB;min-width:110px}.jt td:first-child,.jt th:first-child{text-align:left;min-width:170px;position:sticky;left:0;background:#fff}.jt select{padding:6px;border:1px solid #D0D4E4;border-radius:8px;font:inherit;font-weight:800;background:#fff}.trash{margin-left:10px;font-size:18px;text-decoration:none}</style>');
const dleft=s=>{const d=new Date(Date.now()+s*1000);return d.toLocaleString('ru',{day:'2-digit',month:'2-digit',year:'numeric',hour:'2-digit',minute:'2-digit'})};
async function syncSessions(){try{S.sessions=(await api('/api/teacher/sessions')).map(x=>({id:x.id,test_id:x.test_id,title:x.title,code:x.code,class_name:x.class_name,left:x.seconds_left,finished:x.finished}));save()}catch(e){}}
function grow(el){el.style.height='auto';el.style.height=el.scrollHeight+'px'}
function toTA(){document.querySelectorAll('.main input.in[oninput]').forEach(el=>{if(el.type=='number')return;
  const t=document.createElement('textarea');t.className=el.className+' ta';t.value=el.value;t.placeholder=el.placeholder;t.rows=1;
  t.setAttribute('oninput',el.getAttribute('oninput')+';grow(this)');el.replaceWith(t);grow(t)})}
function addTrash(){document.querySelectorAll('.list .row[onclick^="tEdit("]').forEach(r=>{
  const id=r.getAttribute('onclick').match(/\d+/)[0],b=r.querySelector('.badge'),w=document.createElement('span');
  w.style.cssText='display:flex;gap:6px;align-items:center';if(b){b.replaceWith(w);w.append(b)}else r.append(w);
  w.insertAdjacentHTML('beforeend',`<a href="#" class="trash" title="Удалить тест" onclick="event.stopPropagation();delTest(${id});return false">🗑</a>`)})}

/* ---------- оболочка: пункт «Журнал» ---------- */
const _shell3=shell;
shell=function(items,active,html){
  if(S.role=='teacher'&&items.length&&items[0][0]=='o'&&!items.some(i=>i[0]=='j'))items=items.concat([['j','Журнал','tJournal()']]);
  if(S.role=='student'&&items.length&&items[0][0]=='h'&&!items.some(i=>i[0]=='j'))items=items.concat([['j','Журнал','sJournal()']]);
  _shell3(items,active,html)};

/* ---------- обёртки: корзина, календарь, перенос текста ---------- */
const _tTests=tTests;tTests=async function(){await _tTests();addTrash()};
const _tOv=tOverview;tOverview=async function(){await syncSessions();await _tOv();addTrash()};
const _tDraw3=tDraw;
tDraw=function(){
  _tDraw3();toTA();
  const d=$('#dur');
  if(d){const i=document.createElement('input');i.type='datetime-local';i.id='dl';i.className='in';
    const x=new Date(Date.now()+864e5);x.setMinutes(x.getMinutes()-x.getTimezoneOffset());i.value=x.toISOString().slice(0,16);
    d.replaceWith(i);i.previousElementSibling.textContent='Срок сдачи (выберите в календаре)'}
  if(T.id)document.querySelector('.top').insertAdjacentHTML('beforeend',`<button class="btn w" onclick="delTest(${T.id})">🗑 Удалить тест</button>`)};
async function tAssign(){
  const cid=+$('#cid').value,dl=new Date($('#dl').value);
  if(!cid)throw new Error('Сначала добавьте класс в личном кабинете');
  if(isNaN(dl))throw new Error('Выберите срок сдачи в календаре');
  const mins=Math.floor((dl-Date.now())/60000);if(mins<1)throw new Error('Этот срок уже прошёл');
  await tSave(true);
  const r=await api('/api/sessions/schedule','POST',{test_id:T.id,class_id:cid,minutes:mins});
  S.sessions.unshift({id:r.id,test_id:T.id,title:T.title,code:r.join_code});save();tSession(r.id)}
const _sDraw3=sDraw;
sDraw=function(d,meta){_sDraw3(d,meta);
  const top=document.querySelector('.top');
  if(top&&!document.getElementById('dsb'))top.insertAdjacentHTML('beforeend',`<button class="btn w" id="dsb" onclick="delSession(${d.id})">🗑 Удалить сессию</button>`)};
const _profile3=profile;
profile=async function(){await _profile3();
  document.querySelectorAll('.main .row[style*="cursor:default"]').forEach((r,i)=>{const c=ME.classes&&ME.classes[i];
    if(c)r.insertAdjacentHTML('beforeend',`<a href="#" class="trash err" title="Удалить класс" onclick="delClass(${c.id});return false">🗑</a>`)})};

/* ---------- удаление ---------- */
async function delTest(id){if(!confirm('Удалить тест вместе с вопросами, запусками и результатами учеников? Это нельзя отменить.'))return;await api('/api/tests/'+id,'DELETE');tTests()}
async function delSession(id){if(!confirm('Удалить сессию и все результаты учеников по ней?'))return;await api('/api/sessions/'+id,'DELETE');S.sessions=S.sessions.filter(s=>s.id!=id);save();tResults()}
async function delClass(id){if(!confirm('Удалить класс? Ученики останутся без класса, сессии и результаты этого класса будут удалены.'))return;await api('/api/classes/'+id,'DELETE');if(JC==id)JC=null;profile()}
async function delStudent(id){if(!confirm('Удалить ученика и все его результаты?'))return;await api('/api/students/'+id,'DELETE');tJournal(JT)}

/* ---------- результаты учителя: сессии со сроком и корзиной ---------- */
const _tResults3=tResults;
tResults=async function(){await syncSessions();await _tResults3();
  const l=[...document.querySelectorAll('.main h2')].find(h=>h.textContent.includes('сессии'));
  if(l&&l.nextElementSibling)l.nextElementSibling.innerHTML=S.sessions.map(s=>`<div class="row" onclick="tSession(${s.id})"><div><b>${esc(s.title)}</b><small>${esc(s.class_name||'')} · код ${s.code} · срок ${s.left>0?'до '+dleft(s.left):'истёк'} · сдали ${s.finished||0}</small></div><span><span class="ac"><b>Открыть →</b></span><a href="#" class="trash" onclick="event.stopPropagation();delSession(${s.id});return false">🗑</a></span></div>`).join('')||'<p class="mut" style="padding:16px">Пока нет запусков</p>'};

/* ---------- журнал учителя (как школьный) ---------- */
document.head.insertAdjacentHTML('beforeend','<style>.jt2{border-collapse:collapse;background:#fff;font-size:13px;width:100%}.jt2 th,.jt2 td{border:1px solid #E6E8F2;text-align:center;padding:4px 6px;min-width:64px;vertical-align:middle}.jt2 th{background:#F6F7FB;color:#5B6478;font-size:12px}.jt2 .mh{font-weight:800;color:var(--a);font-size:13px}.jt2 .tt{font-weight:400;font-size:10px;max-width:90px}.jt2 .hl{background:var(--al)}.jt2 td.nm,.jt2 th.jh{text-align:left;min-width:210px;position:sticky;left:0;background:#fff;z-index:1}.jt2 th.jh{background:#F6F7FB}.gs{-webkit-appearance:none;appearance:none;border:0;background:transparent;font:800 17px Inter,sans-serif;text-align:center;width:40px;height:30px;cursor:pointer;color:#14213D;border-radius:8px}.gs:hover{background:var(--ab)}.nb{color:#B42318;font-weight:800;font-size:12px;display:block}.jt2 sub{display:block;color:#6B7388;font-size:10px}.rec{display:block;font-size:10px;color:#6B7388;text-decoration:none}.gbox{min-width:46px;height:46px;border-radius:12px;display:inline-flex;align-items:center;justify-content:center;font-size:22px;font-weight:800;background:var(--ab);color:var(--a)}.gbox.g5{background:#EDFCF2;color:#16704A}.gbox.g3{background:#FFF6E0;color:#9A6700}.gbox.g2{background:#FFF1F0;color:#B42318}.gbox.none{background:#EDEEF3;color:#9AA1B5}</style>');
let JC=null,JT=null;
const MN=['Январь','Февраль','Март','Апрель','Май','Июнь','Июль','Август','Сентябрь','Октябрь','Ноябрь','Декабрь'];
const gopt=g=>['',2,3,4,5].map(v=>`<option value="${v}" ${v==g?'selected':''}>${v}</option>`).join('');
const avgS=a=>a.length?(a.reduce((x,y)=>x+y,0)/a.length).toFixed(2).replace('.',','):'—';
async function tJournal(tid){
  clear();JT=arguments.length?tid:null;
  if(!ME||!ME.classes)ME=await api('/api/me');
  const cl=ME.classes||[];
  if(!cl.length){shell(TN,'j','<h1>Журнал</h1><p class="mut">Сначала добавьте класс в личном кабинете.</p>');return}
  if(!JC||!cl.find(c=>c.id==JC))JC=cl[0].id;
  const j=await api('/api/journal?class_id='+JC);
  if(JT!=null&&!j.tests.find(t=>t.id==JT))JT=null;
  const clsSel=`<select class="in" style="max-width:220px" onchange="JC=+this.value;tJournal()">${cl.map(c=>`<option value="${c.id}" ${c.id==JC?'selected':''}>${esc(c.name)}</option>`).join('')}</select>`;
  if(JT==null){
    shell(TN,'j',`<div class="top"><div><h1>Журнал</h1><p class="mut">Выберите тест, чтобы открыть журнал оценок</p></div>${clsSel}</div><br>
    <div class="list">${j.tests.map(t=>{const gs=j.students.map(s=>s.cells[t.id].grade).filter(Boolean),done=j.students.filter(s=>s.cells[t.id].score!=null).length;
      return `<div class="row" onclick="tJournal(${t.id})"><div><b>${esc(t.title)}</b><small>${esc(t.subject||'')} · ${t.first_date?fdate(t.first_date):''} · сдали ${done} из ${j.students.length} · оценок ${gs.length}</small></div><span class="ac"><b>${gs.length?'Средняя '+avgS(gs):'Открыть журнал →'}</b></span></div>`}).join('')||'<p class="mut" style="padding:16px">В этом классе пока нет запущенных тестов. Назначьте тест классу, и он появится здесь.</p>'}</div>`);return}
  const sel=j.tests.find(t=>t.id==JT),cols=j.tests.filter(t=>!sel.subject||t.subject==sel.subject),grp=[];
  cols.forEach(t=>{const d=new Date(t.first_date),m=MN[d.getMonth()]+' '+d.getFullYear(),l=grp[grp.length-1];l&&l.m==m?l.n++:grp.push({m,n:1})});
  const cell=(s,t)=>{const c=s.cells[t.id];
    return `<td class="${t.id==JT?'hl':''}"><select class="gs" onchange="setGrade(${s.id},${t.id},this.value)">${'<option value="">·</option>'+[2,3,4,5].map(v=>`<option value="${v}" ${v==c.grade?'selected':''}>${v}</option>`).join('')}</select>${c.absent?'<span class="nb">н</span>':''}${c.score!=null?`<sub>${c.score}/${c.max}</sub>`:''}${c.grade==null&&c.rec!=null?`<a href="#" class="rec" onclick="setGrade(${s.id},${t.id},${c.rec},1);return false">рек. ${c.rec}</a>`:''}</td>`};
  shell(TN,'j',`<div class="top"><div><a href="#" class="ac" onclick="tJournal();return false"><b>← Все тесты</b></a><h1 style="margin-top:8px">ЖУРНАЛ <span class="ac" style="border-bottom:1px dashed">${esc(sel.subject||sel.title)}</span></h1><p class="mut">Класс ${esc(j.class.name)} · выбран тест «${esc(sel.title)}». Нажмите на клетку, чтобы поставить оценку, или на «рек.», чтобы принять рекомендуемую.</p></div>${clsSel}</div><br>
  <div style="overflow-x:auto"><table class="jt2"><thead><tr><th class="jh" rowspan="3">КЛАССЫ И УЧЕНИКИ</th>${grp.map(g=>`<th class="mh" colspan="${g.n}">${g.m}</th>`).join('')}<th rowspan="3">Средняя</th></tr>
  <tr>${cols.map(t=>`<th class="${t.id==JT?'hl':''}"><b>${new Date(t.first_date).getDate()}</b></th>`).join('')}</tr>
  <tr>${cols.map(t=>`<th class="tt ${t.id==JT?'hl':''}" title="${esc(t.title)} (макс. ${t.max_score})">${esc(t.title.length>10?t.title.slice(0,9)+'…':t.title)}</th>`).join('')}</tr></thead><tbody>
  ${j.students.map((s,i)=>`<tr><td class="nm">${i+1}. <b>${esc(s.last_name)} ${esc(s.first_name)}</b> <a href="#" class="trash err" style="font-size:12px" title="Удалить ученика" onclick="delStudent(${s.id});return false">🗑</a></td>${cols.map(t=>cell(s,t)).join('')}<td><b>${avgS(cols.map(t=>s.cells[t.id].grade).filter(Boolean))}</b></td></tr>`).join('')||`<tr><td colspan="${cols.length+2}" class="mut">В классе пока нет учеников. Код для регистрации: <b>${esc(cl.find(c=>c.id==JC).invite_code||'')}</b></td></tr>`}
  </tbody></table></div><p class="mut" style="margin-top:12px"><b class="err">н</b> — не сдавал, когда срок вышел. Мелкие цифры под оценкой: баллы за тест.</p>`)}
async function setGrade(sid,tid,v,reload){
  await api('/api/journal/grade','PUT',{student_id:sid,test_id:tid,grade:v===''?null:+v});if(reload)tJournal(JT)}

/* ---------- ученик: назначенные тесты и журнал ---------- */
const _sHome3=sHome;
sHome=async function(){await _sHome3();
  try{const as=await api('/api/student/assigned'),h=document.querySelector('.main h2');
    if(h&&as.length)h.insertAdjacentHTML('beforebegin',`<h2>Назначено · ${as.length}</h2>${as.map(a=>`<div class="card"><span class="badge on">Идёт</span><h2 style="margin:10px 0 4px">${esc(a.title)}</h2><p class="mut">${esc(a.subject||'')} · ${a.questions_count} вопросов · ${a.time_limit_min} минут · сдать до <b>${dleft(a.seconds_left)}</b></p><br><button class="btn" style="width:100%" onclick="$('#code').value='${a.code}';sJoin()">Открыть тест</button></div>`).join('')}`)}catch(e){}};
async function sResults(){
  clear();const j=await api('/api/student/journal'),it=j.items,pc=r=>r.max_score?Math.round(r.score/r.max_score*100):0;
  shell(SN,'r',`<h1>Мой журнал</h1><p class="mut">Оценки учителя и итоговые баллы</p>
  <div class="stats">${stat(j.total_score+' из '+j.total_max,'Итоговые баллы')}${stat(j.avg_grade==null?'—':String(j.avg_grade).replace('.',','),'Средняя оценка учителя')}${stat(j.avg_rec==null?'—':String(j.avg_rec).replace('.',','),'Рекомендуемая средняя')}</div>
  <div class="card"><b>Динамика результатов</b>${lineChart(it.slice().reverse().map(pc))}</div>
  <div class="card"><b>Результат по тестам</b>${barChart(it.slice(0,8).map(r=>({l:r.title,v:pc(r)})),'%')}</div>
  <h2>Журнал оценок</h2><div style="overflow-x:auto"><table class="jt"><thead><tr><th>Тест</th><th>Дата</th><th>Баллы</th><th>Рекомендуемая</th><th>Оценка учителя</th><th></th></tr></thead><tbody>
  ${it.map(r=>`<tr><td><b>${esc(r.title)}</b></td><td>${fdate(r.finished_at)}</td><td>${r.score} / ${r.max_score}</td><td>${r.rec}</td><td><b>${r.grade||'ещё не выставлена'}</b></td><td><a href="#" class="ac" onclick="sOpen(${r.attempt_id});return false"><b>Разбор</b></a></td></tr>`).join('')||'<tr><td colspan="6" class="mut">Пока нет пройденных тестов</td></tr>'}</tbody></table></div>`)}

/* ---------- журнал ученика: тест и оценка рядом ---------- */
async function sJournal(){
  clear();const j=await api('/api/student/journal'),it=j.items;
  shell(SN,'j',`<h1>Журнал</h1><p class="mut">Тест и оценка, которую поставил учитель</p>
  <div class="stats">${stat(j.avg_grade==null?'—':String(j.avg_grade).replace('.',','),'Средняя оценка')}${stat(j.total_score+' из '+j.total_max,'Итоговые баллы')}${stat(it.length,'Пройдено тестов')}</div>
  <div class="list">${it.map(r=>`<div class="row" onclick="sOpen(${r.attempt_id})"><div><b>${esc(r.title)}</b><small>${fdate(r.finished_at)} · ${r.score} из ${r.max_score} баллов${r.grade?'':' · рекомендуемая оценка '+r.rec}</small></div><span class="gbox g${r.grade||''} ${r.grade?'':'none'}">${r.grade||'—'}</span></div>`).join('')||'<p class="mut" style="padding:16px">Пока нет пройденных тестов</p>'}</div>
  <p class="mut" style="margin-top:12px">Если вместо оценки стоит «—», учитель её ещё не выставил.</p>`)}


S.token?start():login('teacher');
</script></body></html>
"""


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home():
    return PAGE