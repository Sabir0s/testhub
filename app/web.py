from fastapi.responses import HTMLResponse

from app.main import app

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

S.token?start():login('teacher');
</script></body></html>
"""


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home():
    return PAGE