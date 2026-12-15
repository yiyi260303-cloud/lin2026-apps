#!/usr/bin/env python3
# Builds lin2026 20 simple PWA apps. Run: python3 build.py
import json, os, shutil, zipfile
ROOT = os.path.dirname(os.path.abspath(__file__))

CSS = """
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,"Noto Sans TC",sans-serif;background:#f4f7f5;color:#17352b}
header{position:sticky;top:0;background:#0f766e;color:#fff;padding:14px 16px;display:flex;align-items:center;gap:10px;z-index:5}
header a{color:#fff;text-decoration:none;font-weight:700}.logo{margin-left:auto;background:#fff;color:#0f766e;border-radius:999px;padding:4px 10px;font-weight:900;letter-spacing:.5px;font-size:13px}
main{max-width:640px;margin:0 auto;padding:18px 16px 110px}.card{background:#fff;border-radius:18px;padding:18px;box-shadow:0 4px 18px rgba(0,0,0,.07);margin:14px 0}
h1{font-size:26px;margin:6px 0}h2{font-size:18px}.muted{color:#5b6b64;font-size:14px;line-height:1.6}
label{display:block;font-weight:700;margin:12px 0 6px}input,select,textarea{width:100%;padding:13px;border:1.5px solid #cbd5d1;border-radius:12px;font-size:17px;background:#fff}
button,.btn{display:inline-block;border:0;background:#0f766e;color:#fff;padding:13px 18px;border-radius:12px;font-size:16px;font-weight:800;cursor:pointer;text-decoration:none;text-align:center}
button.secondary{background:#e6f2ef;color:#0f766e}button.danger{background:#fee2e2;color:#b91c1c}.row{display:flex;gap:10px}.row>*{flex:1}
.result{font-size:24px;font-weight:900;color:#0f766e;word-break:break-all;line-height:1.4}.list{list-style:none;padding:0}.list li{display:flex;gap:10px;align-items:center;background:#f8faf9;border-radius:12px;padding:12px;margin:8px 0}
.list li span{flex:1;word-break:break-all}.done{text-decoration:line-through;color:#94a3b8}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}.app{display:block;background:#fff;border-radius:18px;padding:18px;text-decoration:none;color:#17352b;box-shadow:0 4px 18px rgba(0,0,0,.07)}
.app .icon{font-size:36px}.app b{display:block;font-size:18px;margin:8px 0 4px}.app small{color:#5b6b64;line-height:1.5}
.keys{display:grid;grid-template-columns:repeat(4,1fr);gap:9px}.keys button{background:#eef4f2;color:#17352b;font-size:20px;padding:16px 0}.keys button.eq{background:#0f766e;color:#fff}
progress{width:100%;height:22px}.big{font-size:52px;font-weight:900;text-align:center;color:#0f766e}
.installbar{position:fixed;left:12px;right:12px;bottom:12px;max-width:616px;margin:auto;background:#17352b;color:#fff;border-radius:16px;padding:12px;display:flex;gap:10px;align-items:center;box-shadow:0 10px 30px rgba(0,0,0,.25);z-index:9}
.installbar p{flex:1;margin:0;font-size:14px;line-height:1.4}.installbar button{background:#f59e0b;color:#111827;white-space:nowrap}
footer{text-align:center;color:#7a8a82;font-size:13px;padding:20px}.check{display:flex;gap:8px;align-items:center;font-weight:600}.check input{width:auto}
@media(max-width:380px){.grid{grid-template-columns:1fr 1fr}.app{padding:14px}}
"""

COMMON_JS = """
let deferredPrompt=null;
window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();deferredPrompt=e;});
async function installApp(){
  if(deferredPrompt){deferredPrompt.prompt();await deferredPrompt.userChoice;deferredPrompt=null;return;}
  const ios=/iphone|ipad|ipod/i.test(navigator.userAgent);
  alert(ios?'iPhone / iPad 安裝方法：\\n1. 用 Safari 開啟本頁\\n2. 點下方「分享」按鈕\\n3. 選「加入主畫面」\\n4. 點「新增」，桌面就會出現捷徑':'Android 安裝方法：\\n1. 用 Chrome 開啟本頁\\n2. 點右上角 ⋮ 選單\\n3. 選「安裝應用程式」或「加入主畫面」\\n\\n若已安裝，桌面會直接開啟這個 App。');
}
async function shareApp(){
  const data={title:document.title,text:document.title+'｜lin2026 免費小工具，歡迎分享與二創',url:location.href};
  if(navigator.share){try{await navigator.share(data)}catch(e){}}
  else{await navigator.clipboard.writeText(data.text+' '+data.url);alert('連結已複製，可以貼給朋友了！');}
}
if('serviceWorker' in navigator){window.addEventListener('load',()=>navigator.serviceWorker.register(SW_PATH).catch(()=>{}));}
"""

def page(title, desc, body, js, manifest="manifest.webmanifest", sw="./sw.js", home=None):
    home_link = f'<a href="{home}">← 全部 App</a>' if home else '<a href="./">lin2026 小工具</a>'
    return f"""<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}｜lin2026</title><meta name="description" content="{desc}">
<meta property="og:type" content="website"><meta property="og:title" content="{title}｜lin2026">
<meta property="og:description" content="{desc} 免費、免下載，按「安裝到桌面」存成捷徑，歡迎分享與二創。">
<meta property="og:image" content="https://yiyi260303-cloud.github.io/lin2026-apps/share.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0f766e"><link rel="manifest" href="{manifest}">
<link rel="icon" href="{'../../' if home else './'}icons/icon-192.png">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="{title}">
<link rel="apple-touch-icon" href="{'../../' if home else './'}icons/icon-192.png">
<style>{CSS}</style></head><body>
<header>{home_link}<span class="logo">lin2026</span></header>
<main><h1>{title}</h1><p class="muted">{desc}</p>{body}
<div class="card"><h2>喜歡這個小工具？</h2><p class="muted">按下方「安裝到桌面」，就能像 App 一樣從手機桌面開啟。免費使用，歡迎分享與二創，請保留 lin2026 小標誌。</p>
<div class="row"><button onclick="installApp()">📲 安裝到桌面</button><button class="secondary" onclick="shareApp()">分享給朋友</button></div></div>
</main><footer>lin2026 © 免費小工具 · 資料只存在你的手機（有註明者除外）</footer>
<div class="installbar"><p><b>{title}</b><br>存到桌面，下次一按就開</p><button onclick="installApp()">安裝</button></div>
<script>const SW_PATH="{sw}";{COMMON_JS}\n{js}</script></body></html>"""

APPS = []
def app(slug, icon, name, desc, body, js):
    APPS.append(dict(slug=slug, icon=icon, name=name, desc=desc, body=body, js=js))

app("calculator","🧮","計算機","買東西、算帳、AA 制都好用，大按鈕不怕按錯。","""
<div class="card"><input id="d" readonly value="0" style="font-size:34px;text-align:right;font-weight:900">
<div class="keys" id="keys" style="margin-top:12px"></div></div>""","""
let expr='';const d=document.getElementById('d');
['C','(',')','÷','7','8','9','×','4','5','6','−','1','2','3','+','0','.','⌫','='].forEach(k=>{
 const b=document.createElement('button');b.textContent=k;if(k==='=')b.className='eq';
 b.onclick=()=>{if(k==='C')expr='';else if(k==='⌫')expr=expr.slice(0,-1);
 else if(k==='='){try{const s=expr.replaceAll('×','*').replaceAll('÷','/').replaceAll('−','-');
 if(!/^[0-9+\\-*/.() ]+$/.test(s))throw 0;expr=String(Math.round(Function('return('+s+')')()*1e10)/1e10);}catch(e){expr='錯誤'}}
 else expr=(expr==='錯誤'?'':expr)+k;d.value=expr||'0';};
 document.getElementById('keys').appendChild(b);});
""")

app("expense","💰","記帳本","隨手記支出，自動加總，資料存在手機裡不外傳。","""
<div class="card"><label>金額（元）</label><input id="amt" type="number" inputmode="decimal" placeholder="例如 120">
<label>分類</label><select id="cat"><option>吃喝</option><option>交通</option><option>購物</option><option>生活</option><option>娛樂</option><option>醫療</option><option>其他</option></select>
<label>備註</label><input id="note" placeholder="例如 午餐"><br><button onclick="add()" style="width:100%">＋ 新增支出</button>
<p class="result" id="total"></p><ul class="list" id="list"></ul>
<button class="danger" onclick="if(confirm('確定清除全部紀錄？')){localStorage.removeItem('lin2026-exp');render()}">清除全部</button></div>""","""
const key='lin2026-exp';let items=JSON.parse(localStorage.getItem(key)||'[]');
function save(){localStorage.setItem(key,JSON.stringify(items))}
function add(){const a=+amt.value;if(!a)return alert('請輸入正確金額');
 items.unshift({a,c:cat.value,n:note.value,t:new Date().toLocaleDateString('zh-TW')});amt.value='';note.value='';save();render();}
function del(i){items.splice(i,1);save();render()}
function render(){total.textContent='總支出：'+items.reduce((s,x)=>s+x.a,0).toLocaleString()+' 元';
 list.innerHTML=items.map((x,i)=>`<li><span>${x.t}｜${x.c} ${x.n||''}<br><b>${x.a.toLocaleString()} 元</b></span><button class="danger" onclick="del(${i})">刪</button></li>`).join('')||'<li>還沒有紀錄</li>';}
render();
""")

app("todo","✅","待辦清單","買菜、繳費、重要事情先記下來，做完打勾。","""
<div class="card"><div class="row"><input id="t" placeholder="輸入要做的事"><button onclick="add()">新增</button></div>
<p class="muted" id="count"></p><ul class="list" id="list"></ul></div>""","""
const key='lin2026-todo';let items=JSON.parse(localStorage.getItem(key)||'[]');
function save(){localStorage.setItem(key,JSON.stringify(items))}
function add(){if(!t.value.trim())return;items.unshift({t:t.value.trim(),done:false});t.value='';save();render()}
t.addEventListener('keydown',e=>{if(e.key==='Enter')add()});
function toggle(i){items[i].done=!items[i].done;save();render()}
function del(i){items.splice(i,1);save();render()}
function render(){count.textContent=`還有 ${items.filter(x=>!x.done).length} 件未完成`;
 list.innerHTML=items.map((x,i)=>`<li><input type="checkbox" style="width:auto" ${x.done?'checked':''} onchange="toggle(${i})"><span class="${x.done?'done':''}">${x.t}</span><button class="danger" onclick="del(${i})">刪</button></li>`).join('')||'<li>目前沒有待辦事項 🎉</li>';}
render();
""")

app("pomodoro","🍅","番茄鐘","專心 25 分鐘、休息 5 分鐘，讀書工作都適用。","""
<div class="card"><div class="big" id="time">25:00</div><p class="muted" style="text-align:center" id="mode">專心時間</p>
<progress id="bar" value="0" max="1500"></progress><br><br>
<div class="row"><button onclick="setMode(25,'專心時間')">專心 25 分</button><button class="secondary" onclick="setMode(5,'休息時間')">休息 5 分</button></div><br>
<div class="row"><button onclick="toggle()" id="btn">開始</button><button class="secondary" onclick="reset()">重設</button></div></div>""","""
let total=1500,left=1500,timer=null;
function show(){time.textContent=String(Math.floor(left/60)).padStart(2,'0')+':'+String(left%60).padStart(2,'0');bar.max=total;bar.value=total-left;}
function setMode(m,label){total=left=m*60;mode.textContent=label;stop();show()}
function stop(){clearInterval(timer);timer=null;btn.textContent='開始'}
function toggle(){if(timer)return stop();btn.textContent='暫停';
 timer=setInterval(()=>{left--;show();if(left<=0){stop();navigator.vibrate&&navigator.vibrate([300,150,300]);alert('時間到！休息一下吧 🍅');left=total;show();}},1000);}
function reset(){stop();left=total;show()}show();
""")

app("unit","📏","單位換算","公分、台斤、坪、華氏溫度，一次換算好。","""
<div class="card"><label>類別</label><select id="type" onchange="fill()"><option value="len">長度</option><option value="w">重量</option><option value="area">面積</option><option value="temp">溫度</option></select>
<label>數值</label><input id="v" type="number" value="1" oninput="calc()">
<div class="row"><div><label>從</label><select id="from" onchange="calc()"></select></div><div><label>換成</label><select id="to" onchange="calc()"></select></div></div>
<p class="result" id="out"></p></div>""","""
const U={len:{公分:.01,公尺:1,公里:1000,英吋:.0254,英尺:.3048,台尺:.30303},
w:{公克:.001,公斤:1,台斤:.6,台兩:.0375,磅:.453592},area:{平方公尺:1,坪:3.305785,公頃:10000,平方公里:1e6},
temp:{攝氏:'c',華氏:'f'}};
function fill(){const ks=Object.keys(U[type.value]);
 from.innerHTML=to.innerHTML=ks.map(k=>`<option>${k}</option>`).join('');to.selectedIndex=1;calc();}
function calc(){const x=+v.value;let y;
 if(type.value==='temp'){y=from.value===to.value?x:(from.value==='攝氏'?x*9/5+32:(x-32)*5/9);}
 else y=x*U[type.value][from.value]/U[type.value][to.value];
 out.textContent=`${x} ${from.value} = ${(+y.toFixed(6)).toLocaleString()} ${to.value}`;}
fill();
""")

app("currency","💱","匯率換算","出國、網購先換算。連網時抓最新匯率，離線用參考值。","""
<div class="card"><label>金額</label><input id="amt" type="number" value="1000" oninput="calc()">
<div class="row"><div><label>從</label><select id="from" onchange="calc()"></select></div><div><label>換成</label><select id="to" onchange="calc()"></select></div></div>
<p class="result" id="out">計算中…</p><p class="muted" id="note"></p><button onclick="load()" style="width:100%">更新最新匯率</button></div>""","""
const names={TWD:'台幣',USD:'美元',JPY:'日圓',EUR:'歐元',CNY:'人民幣',HKD:'港幣',KRW:'韓元',GBP:'英鎊',AUD:'澳幣'};
let rates={TWD:1,USD:32,JPY:.21,EUR:35,CNY:4.5,HKD:4.1,KRW:.023,GBP:41,AUD:21}; // 每單位約合台幣，僅供離線參考
from.innerHTML=Object.keys(names).map(k=>`<option value="${k}">${names[k]} ${k}</option>`).join('');
to.innerHTML=from.innerHTML;to.value='USD';
function calc(){const y=+amt.value*rates[from.value]/rates[to.value];
 out.textContent=`${(+amt.value).toLocaleString()} ${from.value} ≈ ${y.toLocaleString(undefined,{maximumFractionDigits:2})} ${to.value}`;}
async function load(){note.textContent='更新中…';
 try{const r=await fetch('https://api.frankfurter.app/latest?from=TWD&to='+Object.keys(names).filter(k=>k!=='TWD').join(','));
 const j=await r.json();for(const k in j.rates)rates[k]=1/j.rates[k];rates.TWD=1;
 note.textContent='匯率日期：'+j.date+'（僅供參考，實際以銀行為準）';}
 catch(e){note.textContent='目前離線，使用參考匯率，實際以銀行為準。';}calc();}
load();
""")

app("bmi","❤️","BMI 健康計算","輸入身高體重，快速看健康範圍。","""
<div class="card"><label>身高（公分）</label><input id="h" type="number" placeholder="例如 165">
<label>體重（公斤）</label><input id="w" type="number" placeholder="例如 60"><br>
<button onclick="calc()" style="width:100%">計算</button><p class="result" id="out"></p><p class="muted" id="tip"></p></div>""","""
function calc(){const H=+h.value/100,W=+w.value;if(!H||!W)return alert('請輸入身高與體重');
 const bmi=W/H/H;let s=bmi<18.5?'體重過輕':bmi<24?'健康範圍 ✅':bmi<27?'過重':'肥胖，建議諮詢醫師';
 out.textContent='BMI '+bmi.toFixed(1)+'｜'+s;
 tip.textContent=`你的健康體重約 ${(18.5*H*H).toFixed(1)} – ${(24*H*H).toFixed(1)} 公斤。本工具不能取代醫療建議。`;}
""")

app("water","💧","喝水紀錄","每天喝水打卡，目標自己設定。","""
<div class="card"><div class="big" id="now">0 ml</div><progress id="bar" value="0" max="2000"></progress>
<label>每日目標（ml）</label><input id="goal" type="number" value="2000" onchange="saveGoal()">
<br><div class="row"><button onclick="add(250)">＋250 ml</button><button onclick="add(500)">＋500 ml</button><button class="secondary" onclick="add(-250)">−250</button></div>
<p class="muted" id="msg"></p><button class="danger" onclick="setWater(0)">今天重設</button></div>""","""
const today=new Date().toISOString().slice(0,10),key='lin2026-water-'+today;
let water=+localStorage.getItem(key)||0;goal.value=localStorage.getItem('lin2026-water-goal')||2000;
function saveGoal(){localStorage.setItem('lin2026-water-goal',goal.value);render()}
function setWater(v){water=Math.max(0,v);localStorage.setItem(key,water);render()}
function add(v){setWater(water+v)}
function render(){now.textContent=water+' ml';bar.max=+goal.value||2000;bar.value=water;
 msg.textContent=water>=bar.max?'🎉 今天達標了！':'還差 '+(bar.max-water)+' ml，加油！';}
render();
""")

app("password","🔐","密碼產生器","產生好記又安全的密碼，在手機上產生不外傳。","""
<div class="card"><label>長度：<span id="lenv">14</span></label><input id="len" type="range" min="8" max="32" value="14" oninput="lenv.textContent=len.value">
<label class="check"><input type="checkbox" id="sym" checked> 包含符號</label>
<label class="check"><input type="checkbox" id="num" checked> 包含數字</label><br>
<button onclick="gen()" style="width:100%">產生密碼</button><p class="result" id="out" style="font-size:20px"></p>
<button class="secondary" onclick="copy()" style="width:100%">複製密碼</button>
<p class="muted">請把密碼存在密碼管理器，不要用同一組密碼到處登入。</p></div>""","""
function gen(){let chars='abcdefghjkmnpqrstuvwxyzABCDEFGHJKMNPQRSTUVWXYZ';
 if(num.checked)chars+='23456789';if(sym.checked)chars+='!@#$%&*?';
 const a=new Uint32Array(+len.value);crypto.getRandomValues(a);
 out.textContent=[...a].map(x=>chars[x%chars.length]).join('');}
async function copy(){if(!out.textContent)gen();await navigator.clipboard.writeText(out.textContent);alert('已複製');}
gen();
""")

app("qrcode","🔳","QR Code 產生器","把網址、文字、電話變成 QR Code，方便分享。","""
<div class="card"><label>輸入網址或文字</label><textarea id="t" rows="3" placeholder="https://…"></textarea><br>
<button onclick="make()" style="width:100%">產生 QR Code</button>
<div style="text-align:center;margin-top:16px"><img id="img" alt="QR Code" style="max-width:260px;width:100%;display:none"></div>
<p class="muted">產生 QR 圖需要連網；長按圖片可儲存。</p></div>""","""
function make(){if(!t.value.trim())return alert('請先輸入內容');
 img.src='https://api.qrserver.com/v1/create-qr-code/?size=520x520&margin=16&data='+encodeURIComponent(t.value.trim());
 img.style.display='block';}
t.value=location.href;make();
""")

app("lottery","🎲","抽籤選號","聚餐抽籤、大樂透與威力彩隨機選號。","""
<div class="card"><div class="row"><button onclick="pick(49,6,'大樂透')">大樂透選號</button><button onclick="power()">威力彩選號</button></div>
<p class="result" id="out" style="text-align:center"></p><p class="muted">隨機選號不保證中獎，請理性購買。</p></div>
<div class="card"><h2>自訂抽籤</h2><label>名單（一行一個）</label><textarea id="names" rows="5" placeholder="小明&#10;小華&#10;阿珍"></textarea><br>
<button onclick="draw()" style="width:100%">抽一位</button><p class="result" id="winner" style="text-align:center"></p></div>""","""
function nums(max,n){const s=new Set();while(s.size<n)s.add(1+Math.floor(Math.random()*max));
return [...s].sort((a,b)=>a-b).map(x=>String(x).padStart(2,'0')).join('　');}
function pick(max,n,label){out.textContent=label+'：'+nums(max,n);}
function power(){out.textContent='威力彩：'+nums(38,6)+'　＋　第二區 '+String(1+Math.floor(Math.random()*8)).padStart(2,'0');}
function draw(){const a=names.value.split('\\n').map(x=>x.trim()).filter(Boolean);
if(!a.length)return alert('請先輸入名單');winner.textContent='🎉 '+a[Math.floor(Math.random()*a.length)];}
""")

app("timer","⏱️","碼表倒數","運動、煮東西、讀書計時都方便。","""
<div class="card"><div class="big" id="time">00:00.0</div>
<div class="row"><button onclick="toggle()" id="btn">開始碼表</button><button class="secondary" onclick="reset()">歸零</button></div></div>
<div class="card"><h2>倒數計時</h2><label>分鐘</label><input id="mins" type="number" value="10">
<br><button onclick="countdown()" style="width:100%">開始倒數</button><p class="result" id="cd" style="text-align:center"></p></div>""","""
let start=0,elapsed=0,timer=null;
function fmt(ms){const s=ms/1000;return String(Math.floor(s/60)).padStart(2,'0')+':'+String(Math.floor(s%60)).padStart(2,'0')+'.'+Math.floor(s%1*10);}
function toggle(){if(timer){clearInterval(timer);timer=null;elapsed=Date.now()-start;btn.textContent='繼續';}
else{start=Date.now()-elapsed;timer=setInterval(()=>time.textContent=fmt(Date.now()-start),100);btn.textContent='暫停';}}
function reset(){clearInterval(timer);timer=null;elapsed=0;time.textContent='00:00.0';btn.textContent='開始碼表';}
let cdTimer=null;
function countdown(){clearInterval(cdTimer);let left=+mins.value*60;if(!left)return;
const show=()=>cd.textContent='剩下 '+Math.floor(left/60)+' 分 '+String(left%60).padStart(2,'0')+' 秒';show();
cdTimer=setInterval(()=>{left--;show();if(left<=0){clearInterval(cdTimer);navigator.vibrate&&navigator.vibrate([300,150,300]);alert('倒數結束！');}},1000);}
""")

app("parking","🅿️","停車位置","記樓層、車位與位置，逛完賣場不迷路。","""
<div class="card"><label>樓層 / 區域</label><input id="floor" placeholder="例如 B2 藍區">
<label>車位號碼</label><input id="spot" placeholder="例如 128">
<label>備註</label><input id="note" placeholder="例如 靠電梯">
<br><div class="row"><button onclick="save()">儲存位置</button><button class="secondary" onclick="geo()">記錄 GPS</button></div>
<p class="result" id="out" style="font-size:19px"></p><p id="map"></p>
<button class="danger" onclick="localStorage.removeItem('lin2026-parking');render()">已取車，清除</button></div>""","""
let data=JSON.parse(localStorage.getItem('lin2026-parking')||'{}');
floor.value=data.floor||'';spot.value=data.spot||'';note.value=data.note||'';
function persist(){localStorage.setItem('lin2026-parking',JSON.stringify(data));render();}
function save(){data={...data,floor:floor.value,spot:spot.value,note:note.value,t:new Date().toLocaleString('zh-TW')};persist();alert('已儲存');}
function geo(){if(!navigator.geolocation)return alert('此手機不支援定位');
navigator.geolocation.getCurrentPosition(p=>{data.lat=p.coords.latitude;data.lng=p.coords.longitude;save();},
()=>alert('定位失敗，請允許定位權限'));}
function render(){out.textContent=data.t?`${data.floor||''} ${data.spot||''} ${data.note||''}（${data.t}）`:'尚未儲存';
map.innerHTML=data.lat?`<a class="btn" target="_blank" href="https://www.google.com/maps?q=${data.lat},${data.lng}">開啟地圖導航</a>`:'';}
render();
""")

app("loan","🏠","貸款試算","房貸、車貸每月要繳多少，先算清楚。","""
<div class="card"><label>貸款金額（萬元）</label><input id="p" type="number" value="800">
<label>年利率（%）</label><input id="r" type="number" step="0.01" value="2.2">
<label>年限</label><input id="y" type="number" value="30"><br>
<button onclick="calc()" style="width:100%">試算</button><p class="result" id="out"></p><p class="muted" id="tip"></p></div>""","""
function calc(){const P=+p.value*10000,R=+r.value/100/12,N=+y.value*12;
if(!P||!N)return alert('請輸入完整資料');
const m=R?P*R*Math.pow(1+R,N)/(Math.pow(1+R,N)-1):P/N;
out.textContent='每月約 '+Math.round(m).toLocaleString()+' 元';
tip.textContent=`總繳約 ${Math.round(m*N).toLocaleString()} 元，其中利息約 ${Math.round(m*N-P).toLocaleString()} 元。實際以銀行核貸為準。`;}
calc();
""")

app("fuel","⛽","油耗計算","加油後算油耗與每公里成本。","""
<div class="card"><label>行駛距離（公里）</label><input id="km" type="number" placeholder="例如 420">
<label>加油量（公升）</label><input id="liters" type="number" step="0.01" placeholder="例如 32">
<label>每公升價格（元）</label><input id="price" type="number" step="0.1" placeholder="例如 31.5"><br>
<button onclick="calc()" style="width:100%">計算</button><p class="result" id="out" style="font-size:20px"></p></div>""","""
function calc(){const K=+km.value,L=+liters.value,P=+price.value;
if(!K||!L)return alert('請輸入距離與加油量');
out.innerHTML=`油耗：${(K/L).toFixed(2)} km/L<br>每公里油錢：${P?(L*P/K).toFixed(2):'—'} 元<br>本次油錢：${P?Math.round(L*P).toLocaleString():'—'} 元`;}
""")

app("invoice","🧾","發票小幫手","記錄發票號碼，開獎時快速找末三碼。","""
<div class="card"><label>發票號碼（8 碼數字）</label><input id="num" inputmode="numeric" maxlength="8" placeholder="例如 12345678">
<label>金額（元）</label><input id="amt" type="number"><br><button onclick="add()" style="width:100%">記錄發票</button>
<label>查詢末三碼</label><input id="q" inputmode="numeric" maxlength="3" placeholder="輸入開獎末三碼" oninput="render()">
<ul class="list" id="list"></ul>
<p class="muted">正式中獎號碼與領獎規則請以財政部公告為準。</p>
<a class="btn secondary" target="_blank" href="https://invoice.etax.nat.gov.tw/">財政部電子發票平台</a></div>""","""
const key='lin2026-invoice';let items=JSON.parse(localStorage.getItem(key)||'[]');
function add(){if(!/^\\d{8}$/.test(num.value))return alert('請輸入 8 碼數字');
items.unshift({n:num.value,a:+amt.value||0,t:new Date().toLocaleDateString('zh-TW')});
localStorage.setItem(key,JSON.stringify(items));num.value='';amt.value='';render();}
function del(i){items.splice(i,1);localStorage.setItem(key,JSON.stringify(items));render();}
function render(){const s=q.value.trim();
const shown=items.map((x,i)=>({...x,i})).filter(x=>!s||x.n.endsWith(s));
list.innerHTML=shown.map(x=>`<li><span>${x.n}｜${x.a} 元<br><small>${x.t}</small></span><button class="danger" onclick="del(${x.i})">刪</button></li>`).join('')
||'<li>'+(s?'沒有符合末三碼的發票':'尚無紀錄')+'</li>';}
render();
""")

app("lunar","🌙","農曆日期","國曆轉農曆，也能算生日、紀念日倒數。","""
<div class="card"><label>選擇日期</label><input id="date" type="date"><p class="result" id="out" style="font-size:21px"></p>
<p class="muted" id="count"></p></div>""","""
date.value=new Date().toISOString().slice(0,10);
function show(){const d=new Date(date.value+'T12:00:00');if(isNaN(d))return;
const lunar=new Intl.DateTimeFormat('zh-TW-u-ca-chinese',{dateStyle:'full'}).format(d);
const solar=new Intl.DateTimeFormat('zh-TW',{dateStyle:'full'}).format(d);
out.innerHTML=solar+'<br>農曆：'+lunar;
const days=Math.ceil((d-new Date(new Date().toDateString()))/86400000);
count.textContent=days===0?'就是今天！':days>0?'距離這天還有 '+days+' 天':'這天已過 '+(-days)+' 天';}
date.onchange=show;show();
""")

app("english","🗣️","常用英文短句","出國、點餐、問路，點一下就唸給你聽。","""
<div class="card"><input id="q" placeholder="搜尋中文或英文…" oninput="render()"><ul class="list" id="list"></ul></div>""","""
const phrases=[['你好','Hello'],['謝謝','Thank you'],['不好意思，請問一下','Excuse me'],['多少錢？','How much is it?'],
['我要這個','I would like this one, please.'],['不要辣','Not spicy, please.'],['洗手間在哪裡？','Where is the restroom?'],
['可以刷卡嗎？','Can I pay by card?'],['請給我收據','Can I have a receipt, please?'],['我要去機場','I need to go to the airport.'],
['請幫我叫計程車','Please call a taxi for me.'],['我迷路了','I am lost.'],['我需要幫助','I need help.'],
['可以慢一點說嗎？','Could you speak more slowly, please?'],['我聽不懂英文','I do not understand English well.'],
['這附近有便利商店嗎？','Is there a convenience store nearby?'],['我要退房','I would like to check out.'],
['可以寄放行李嗎？','Can I leave my luggage here?'],['有 Wi-Fi 嗎？','Do you have Wi-Fi?'],['再見，祝你有美好的一天','Goodbye, have a nice day!']];
function speak(i){const u=new SpeechSynthesisUtterance(phrases[i][1]);u.lang='en-US';speechSynthesis.speak(u);}
async function copy(i){await navigator.clipboard.writeText(phrases[i][1]);alert('英文已複製');}
function render(){const s=q.value.toLowerCase();
list.innerHTML=phrases.map((p,i)=>({...p,i})).filter(p=>!s||p[0].includes(s)||p[1].toLowerCase().includes(s))
.map(p=>`<li><span><b>${p[0]}</b><br>${p[1]}</span><button onclick="speak(${p.i})">🔊</button><button class="secondary" onclick="copy(${p.i})">複製</button></li>`).join('');}
render();
""")

app("emergency","🆘","緊急聯絡卡","把重要資訊存在手機，緊急時一按撥號。","""
<div class="card"><label>我的名字</label><input id="name"><label>我的電話</label><input id="phone" type="tel">
<label>緊急聯絡人</label><input id="contact"><label>緊急聯絡電話</label><input id="cphone" type="tel">
<label>血型</label><select id="blood"><option value="">未填</option><option>A</option><option>B</option><option>O</option><option>AB</option></select>
<label>過敏 / 重要病史</label><textarea id="note" rows="2"></textarea><br>
<button onclick="save()" style="width:100%">儲存到手機</button><div id="card"></div>
<p class="muted">資料只存在這支手機的瀏覽器，不會上傳。換手機或清除瀏覽資料後需重新填寫。</p></div>""","""
const fields=['name','phone','contact','cphone','blood','note'];
let data=JSON.parse(localStorage.getItem('lin2026-emergency')||'{}');
fields.forEach(f=>document.getElementById(f).value=data[f]||'');
function save(){fields.forEach(f=>data[f]=document.getElementById(f).value);
localStorage.setItem('lin2026-emergency',JSON.stringify(data));render();alert('已儲存');}
function render(){card.innerHTML=data.name?`<div class="card" style="background:#fff7ed"><div class="result">${data.name} ${data.blood?data.blood+' 型':''}</div>
<p>緊急聯絡：${data.contact||''} ${data.cphone||''}<br>${data.note||''}</p>
${data.cphone?`<a class="btn" style="background:#dc2626;width:100%" href="tel:${data.cphone}">📞 撥打緊急聯絡人</a>`:''}</div>`:'';}
render();
""")

app("garbage","🚛","垃圾清運提醒","設定你家的清運星期與時間，不再錯過垃圾車。","""
<div class="card"><label>清運星期（可複選）</label><div id="days"></div>
<label>清運時間</label><input id="time" type="time" value="19:00">
<label>地點備註</label><input id="place" placeholder="例如 家門口、巷口"><br>
<button onclick="save()" style="width:100%">儲存設定</button><p class="result" id="out" style="font-size:20px"></p>
<p class="muted">各縣市清運時間不同，請依當地環保局公告設定。本頁開啟時會顯示下一次清運。</p></div>""","""
const names=['日','一','二','三','四','五','六'];
let data=JSON.parse(localStorage.getItem('lin2026-garbage')||'{"days":[1,2,4,5,6],"time":"19:00","place":""}');
days.innerHTML=names.map((n,i)=>`<label class="check"><input type="checkbox" value="${i}" ${data.days.includes(i)?'checked':''}> 星期${n}</label>`).join('');
time.value=data.time;place.value=data.place||'';
function save(){data={days:[...days.querySelectorAll(':checked')].map(x=>+x.value),time:time.value,place:place.value};
localStorage.setItem('lin2026-garbage',JSON.stringify(data));render();alert('已儲存');}
function render(){if(!data.days.length){out.textContent='請至少選一天';return;}
const now=new Date();for(let add=0;add<8;add++){const d=new Date(now);d.setDate(now.getDate()+add);
const [h,m]=data.time.split(':');d.setHours(+h,+m,0,0);
if(data.days.includes(d.getDay())&&d>now){out.textContent='下一次：'+d.toLocaleString('zh-TW',{weekday:'long',month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit'})+(data.place?'｜'+data.place:'');return;}}}
render();
""")

def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

def make_icons():
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(os.path.join(ROOT, "icons"), exist_ok=True)
    for size in (192, 512):
        img = Image.new("RGB", (size, size), (15, 118, 110))
        d = ImageDraw.Draw(img)
        d.ellipse([size*.70, size*.04, size*.96, size*.30], fill=(245, 158, 11))
        d.ellipse([size*.04, size*.70, size*.30, size*.96], fill=(204, 251, 241))
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(size*.19))
            small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(size*.085))
        except Exception:
            font = small = ImageFont.load_default()
        d.text((size/2, size*.42), "L", font=font, fill="white", anchor="mm")
        d.text((size/2, size*.72), "lin2026", font=small, fill="white", anchor="mm")
        img.save(os.path.join(ROOT, "icons", f"icon-{size}.png"))

def manifest(name, desc):
    return {
        "name": f"{name}｜lin2026", "short_name": name, "description": desc,
        "lang": "zh-Hant", "start_url": "./", "scope": "./",
        "display": "standalone", "background_color": "#f4f7f5", "theme_color": "#0f766e",
        "icons": [
            {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
            {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
        ],
    }

def main():
    assert len(APPS) == 20, len(APPS)
    make_icons()
    cards = "\n".join(
        f'<a class="app" href="apps/{a["slug"]}/" data-name="{a["name"]} {a["desc"]}">'
        f'<span class="icon">{a["icon"]}</span><b>{a["name"]}</b><small>{a["desc"]}</small></a>'
        for a in APPS)
    hub_body = f"""
<div class="card"><h2>免費、免下載、不用註冊</h2>
<p class="muted">20 個台灣日常最常用的小工具。點進任一個 App，按「安裝到桌面」，就能存成手機桌面捷徑，像一般 App 一樣開啟。歡迎分享與二創，請保留 lin2026 小標誌。</p>
<input id="q" placeholder="搜尋 App，例如：記帳、發票、停車" oninput="filterApps()"></div>
<div class="grid">{cards}</div>"""
    hub_js = """
function filterApps(){const s=q.value.trim();
 document.querySelectorAll('.app').forEach(el=>el.style.display=el.dataset.name.includes(s)?'':'none');}
"""
    write(os.path.join(ROOT, "index.html"),
          page("lin2026 免費小工具", "20 個簡單好用的手機小 App，免費安裝到桌面，歡迎分享與二創。", hub_body, hub_js))
    write(os.path.join(ROOT, "manifest.webmanifest"),
          json.dumps(manifest("lin2026 小工具", "20 個免費手機小工具"), ensure_ascii=False, indent=2))
    cache = ["./", "./index.html", "./manifest.webmanifest", "./icons/icon-192.png", "./icons/icon-512.png"]
    for a in APPS:
        folder = os.path.join(ROOT, "apps", a["slug"])
        write(os.path.join(folder, "index.html"),
              page(f'{a["icon"]} {a["name"]}', a["desc"], a["body"], a["js"],
                   manifest="manifest.webmanifest", sw="../../sw.js", home="../../"))
        m = manifest(a["name"], a["desc"])
        for icon in m["icons"]:
            icon["src"] = "../../" + icon["src"]
        write(os.path.join(folder, "manifest.webmanifest"), json.dumps(m, ensure_ascii=False, indent=2))
        cache += [f'./apps/{a["slug"]}/', f'./apps/{a["slug"]}/index.html', f'./apps/{a["slug"]}/manifest.webmanifest']
    sw = (
        "const CACHE='lin2026-v1';const ASSETS=" + json.dumps(cache) + ";\n"
        "self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS)).then(()=>self.skipWaiting())));\n"
        "self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k))))));\n"
        "self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;\n"
        " e.respondWith(caches.match(e.request).then(hit=>hit||fetch(e.request).then(res=>{\n"
        "  const copy=res.clone();caches.open(CACHE).then(c=>c.put(e.request,copy));return res;\n"
        " }).catch(()=>caches.match('./index.html'))));});\n"
    )
    write(os.path.join(ROOT, "sw.js"), sw)
    write(os.path.join(ROOT, ".nojekyll"), "")
    write(os.path.join(ROOT, "LICENSE"),
          "MIT License\n\nCopyright (c) 2026 lin2026\n\nPermission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the \"Software\"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, subject to including this copyright notice and the lin2026 attribution/logo in derivative works.\n\nTHE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND.\n")
    links = "\n".join(f'{i}. {a["icon"]} [{a["name"]}](apps/{a["slug"]}/) — {a["desc"]}' for i, a in enumerate(APPS, 1))
    readme = f"""# lin2026 免費小工具（20 個 HTML / PWA App）

免費、免下載、不用註冊。開啟任一 App 後按「安裝到桌面」，即可存成手機桌面捷徑（PWA）。歡迎分享與二創，請保留 lin2026 小標誌與本說明。

## 20 個 App
{links}

## 發布到 GitHub Pages
1. 在 GitHub 建立公開 repository（建議名稱：`lin2026-apps`）。
2. 把本資料夾全部檔案上傳到 repository 根目錄（`index.html` 要在最上層）。
3. 到 repository 的 **Settings → Pages**，Source 選 **Deploy from a branch**，Branch 選 `main` / `(root)`，按 Save。
4. 等 1–3 分鐘，網址會是 `https://你的帳號.github.io/lin2026-apps/`。
5. 每個 App 的分享連結就是該網址加上 `apps/代號/`，例如 `.../lin2026-apps/apps/expense/`。

> 安裝到桌面（PWA）需要在 HTTPS 網站開啟，GitHub Pages 符合條件。iPhone 請用 Safari 的「分享 → 加入主畫面」；Android Chrome 通常會跳出安裝提示，或從選單選「安裝應用程式」。

## 隱私
記帳、待辦、停車、緊急聯絡卡等資料只存在使用者手機瀏覽器的 localStorage，不會上傳。匯率與 QR Code 功能需要連網查詢外部服務。

## 授權
MIT License，歡迎二創。請保留 lin2026 標誌與授權說明。
"""
    write(os.path.join(ROOT, "README.md"), readme)
    share = """# Facebook 分享文案（請換成你的 GitHub Pages 網址）

## 版本 A：個人版面 / 粉專（建議先發這裡）
我做了 20 個免費手機小工具，不用下載、不用註冊，開啟後按「安裝到桌面」就能像 App 一樣用 📱
有記帳本、待辦清單、發票小幫手、停車位置、匯率換算、番茄鐘、緊急聯絡卡等，都是日常用得到的。
👉 全部 App：https://你的帳號.github.io/lin2026-apps/
歡迎分享給家人朋友，也歡迎二創（請保留 lin2026 小標誌）。有想新增的功能，留言告訴我！

## 版本 B：社團版（只貼在允許自薦/分享的社團，先看版規）
【免費分享】做了 20 個免安裝的手機小工具（HTML/PWA），開啟後可存到桌面當捷徑：
記帳、待辦、發票記錄、停車位置、貸款試算、垃圾清運提醒等。
連結：https://你的帳號.github.io/lin2026-apps/
無廣告、不用註冊，資料存在自己手機。歡迎試用與回饋，謝謝版主與大家 🙏

## 版本 C：單一 App 分享（把代號換掉即可）
【免費】手機記帳本，免下載、不用註冊，按「安裝到桌面」就能用：
https://你的帳號.github.io/lin2026-apps/apps/expense/
歡迎分享與二創 — lin2026

## 發文提醒
- 先看每個社團版規；多數社團禁止廣告/自薦連結，違規會被刪文或封鎖。只貼在明確允許分享的社團，並先取得版主同意更保險。
- 不要短時間在很多社團貼同一篇文，Facebook 可能判定為垃圾訊息並限制帳號。
- 建議先發自己的版面/粉專，再請朋友分享；社團一次挑 1–2 個最相關的，內容依社團主題調整。
"""
    write(os.path.join(ROOT, "FACEBOOK_SHARE.md"), share)
    zip_path = os.path.normpath(os.path.join(ROOT, "..", "your_files", "lin2026-20-apps.zip"))
    os.makedirs(os.path.dirname(zip_path), exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for base, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d != ".git"]
            for fn in files:
                if fn == "build.py":
                    continue
                full = os.path.join(base, fn)
                z.write(full, os.path.relpath(full, ROOT))
    print(f"Built {len(APPS)} apps + hub. Zip: {zip_path}")

if __name__ == "__main__":
    main()
