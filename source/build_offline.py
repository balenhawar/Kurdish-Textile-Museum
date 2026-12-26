"""Builds the offline, password-protected single-file version of the museum system
from ../index.html. Run: python3 build_offline.py"""
import re, sys, os
HERE=os.path.dirname(os.path.abspath(__file__))
SRC=os.path.join(HERE,'online-index.html')
FONTS=os.path.join(HERE,'fonts','embedded.css')
OUT=os.environ.get('OUT') or os.path.join(HERE,'Kurdish-Textile-Museum-Offline.html')
s=open(SRC,encoding='utf-8').read()
def rep(old,new,count=1):
    global s
    n=s.count(old)
    if n!=count: sys.exit(f'expected {count}, found {n}: {old[:90]}')
    s=s.replace(old,new)
def rsub(pat,new,flags=0):
    global s
    s,n=re.subn(pat,lambda m:new,s,count=1,flags=flags)
    if n!=1: sys.exit('no match: '+pat[:80])

# 1. fonts built in (no internet needed)
rsub(r'<link rel="preconnect" href="https://fonts.googleapis.com">\n<link href="https://fonts.googleapis.com/css2\?[^"]*" rel="stylesheet">','<style>\n'+open(FONTS).read()+'\n</style>')

# 2. start offline straight away, sign-in always required
rep("try{db=await claude.use('db')}catch(e){db=null}","db=null;")
rep("const loginOn=()=>!!SEC.on&&(SEC.users||[]).some(u=>!u.off);","const loginOn=()=>true;")

# 3. first-run screen: create the manager account
rep('''  <button class="btn" style="width:100%" data-i="sign_in"></button>
  </form>''','''  <button class="btn" style="width:100%" data-i="sign_in"></button>
  </form>
 <form id="gfirst" hidden autocomplete="off"><p class="sub" style="margin:0"><b data-i="first_title"></b></p><p class="sub" style="margin:0" data-i="first_note"></p>
  <input id="fName" data-ph="full_name" maxlength="60" aria-label="name">
  <input id="fUser" data-ph="username" autocapitalize="none" spellcheck="false" dir="ltr" maxlength="30" aria-label="username">
  <input id="fPw1" type="password" data-ph="password" dir="ltr" autocomplete="new-password" aria-label="password">
  <input id="fPw2" type="password" data-ph="password2" dir="ltr" autocomplete="new-password" aria-label="password">
  <p class="cerr" id="ferr"></p>
  <button class="btn" style="width:100%" data-i="first_btn"></button>
  <button type="button" class="btn ghost sm" id="fRestore" data-i="backup_rs"></button></form>''')
rep('#gpin{display:grid;gap:10px;width:100%}','#gpin,#gfirst{display:grid;gap:10px;width:100%}#gpin[hidden],#gfirst[hidden]{display:none}#gfirst input{text-align:start;font-size:17px}body:not(.is-mgr) #bkRs{display:none!important}')
rep("function gate(){const g=$('gate');","""function gate(){const g=$('gate');$('gfirst').hidden=true;
 if(secKnown&&!denied&&!(SEC.users||[]).some(u=>!u.off&&u.role==='manager')){g.hidden=false;$('gwait').hidden=true;$('gdeny').hidden=true;$('gpin').hidden=true;$('gfirst').hidden=false;setTimeout(()=>$('fName').focus(),30);return}""")
rep("$('showPw').onclick=","""$('gfirst').onsubmit=e=>{e.preventDefault();const name=$('fName').value.trim(),un=$('fUser').value.trim().toLowerCase(),p1=$('fPw1').value,p2=$('fPw2').value;
 if(!name||!/^[a-z0-9._-]{2,30}$/.test(un)||p1.length<6||p1!==p2){$('ferr').textContent=t('u_bad');return}
 const salt=uid()+uid(),u={id:uid(),created:Date.now(),name,username:un,role:'manager',salt,hash:pinHash(p1,salt)};
 saveSec({...SEC,on:true,idle:SEC.idle||5,users:[...(SEC.users||[]).filter(x=>x.username!==un),u]});
 ['fName','fUser','fPw1','fPw2'].forEach(i=>$(i).value='');$('ferr').textContent='';
 curUser=u;locked=false;lastAct=Date.now();lastUserName=un;try{localStorage.setItem('ktm-lastuser',un)}catch(er){}setRole(role);gate();route();render()};
$('showPw').onclick=""")

# 4. sign-in is always on: hide the on/off switch
rep('<label class="switch"><input type="checkbox" id="pinOn"><span data-i="login_on"></span></label>','<label class="switch" style="display:none"><input type="checkbox" id="pinOn" checked><span data-i="login_on"></span></label>')
rep("function renderSec(){$('pinOn').checked=!!SEC.on;","function renderSec(){$('pinOn').checked=true;")

# 5. backup card in Settings
rep('''   <button class="btn" style="justify-self:start" data-i="save"></button></form></div>
 </div>
</section>
</main>''','''   <button class="btn" style="justify-self:start" data-i="save"></button></form></div>
  <div class="card orn" style="grid-column:1/-1"><h2 data-i="backup"></h2><p class="sub" data-i="backup_note"></p>
   <div style="display:flex;gap:10px;flex-wrap:wrap"><button type="button" class="btn" id="bkDl" data-i="backup_dl"></button><button type="button" class="btn ghost" id="bkRs" data-i="backup_rs"></button><input type="file" id="bkFile" accept=".json,application/json" hidden></div></div>
 </div>
</section>
</main>''')
rep("$('mon').onchange=","""const BK=['ktm-v1','ktm-sec','ktm-dev'];
$('bkDl').onclick=()=>{const o={app:'ktm',v:1,at:new Date().toISOString(),data:{}};for(const k of BK)o.data[k]=localStorage.getItem(k);
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(o)],{type:'application/json'}));a.download='museum-backup-'+today()+'.json';document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},800)};
const noMgr=()=>!(SEC.users||[]).some(u=>!u.off&&u.role==='manager');
$('bkRs').onclick=()=>{if(!isMgr())return flash(t('mgr_only'));$('bkFile').click()};
$('fRestore').onclick=()=>{if(noMgr())$('bkFile').click()};
$('bkFile').onchange=async e=>{const f=e.target.files[0];e.target.value='';if(!f||!(noMgr()||(curUser&&isMgr())))return;let o=null;try{o=JSON.parse(await f.text())}catch(er){}
 if(!o||o.app!=='ktm'||!o.data||!o.data['ktm-v1'])return flash(t('backup_bad'));if(!confirm(t('backup_ask')))return;
 for(const k of BK){if(o.data[k]!=null)localStorage.setItem(k,o.data[k]);else localStorage.removeItem(k)}location.reload()};
$('mon').onchange=""")

# 6. wording for the offline version
T={
'en':dict(
 sr_mgr="Managers (users with the Manager role): change ticket prices, add and edit products, edit or delete any day, and manage users.",
 sr_staff="Staff (users with the Staff role): enter today’s and yesterday’s tickets, products sold and expenses.",
 sr_view="Nobody can open the system without a username and password.",
 sr_lock="Days older than yesterday can only be changed by a manager.",
 sr_share="This is the offline version: it works without internet and keeps everything on this computer, inside this browser. Download a backup from Settings regularly.",
 local_note="Offline: saved on this computer only.",
 local="Offline – saved on this computer",
 login_note="Everyone has to sign in with a username and password, including the owner. Passwords are saved only as scrambled codes. If every manager forgets their password, the system can only be opened again from a backup, so keep at least two manager accounts.",
 ),
'ku':dict(
 sr_mgr="بەڕێوەبەر (بەکارهێنەرانی ڕۆڵی بەڕێوەبەر): گۆڕینی نرخی بلیت، زیادکردن و دەستکاریکردنی کاڵا، دەستکاری یان سڕینەوەی هەر ڕۆژێک، و بەڕێوەبردنی بەکارهێنەران.",
 sr_staff="کارمەند (بەکارهێنەرانی ڕۆڵی کارمەند): نووسینی بلیت و کاڵای فرۆشراو و خەرجی ئەمڕۆ و دوێنێ.",
 sr_view="هیچ کەسێک بەبێ ناوی بەکارهێنەر و وشەی نهێنی ناتوانێت سیستەمەکە بکاتەوە.",
 sr_lock="ڕۆژەکانی پێش دوێنێ تەنها بەڕێوەبەر دەتوانێت بیانگۆڕێت.",
 sr_share="ئەمە وەشانی ئۆفلاینە: بەبێ ئینتەرنێت کار دەکات و هەموو شتێک لەسەر ئەم کۆمپیوتەرە و لەناو ئەم وێبگەڕەدا هەڵدەگرێت. بە بەردەوامی لە ڕێکخستن باکئەپ دابگرە.",
 local_note="ئۆفلاین: تەنها لەسەر ئەم کۆمپیوتەرە پاشەکەوت دەکرێت.",
 local="ئۆفلاین – لەسەر ئەم کۆمپیوتەرە",
 login_note="هەموو کەسێک دەبێت بە ناوی بەکارهێنەر و وشەی نهێنی بچێتە ژوورەوە، خاوەنەکەش. وشە نهێنییەکان تەنها وەک کۆدی تێکدراو پاشەکەوت دەکرێن. ئەگەر هەموو بەڕێوەبەران وشەی نهێنییان لەبیرچوو، سیستەمەکە تەنها لە باکئەپێکەوە دەکرێتەوە، بۆیە لانیکەم دوو هەژماری بەڕێوەبەر هەبێت.",
 )}
NEW={
'en':'first_title:"Create the manager account",first_note:"First time only. This manager account can then add the other users (managers and staff).",first_btn:"Create and sign in",backup:"Backup",backup_note:"Everything is saved inside this browser on this computer. Download a backup file regularly (for example every week) and keep a copy on a USB stick. If the computer breaks or the browser data is cleared, a manager can restore it here.",backup_dl:"Download backup",backup_rs:"Restore from backup file",backup_bad:"This file is not a backup of this system.",backup_ask:"Replace ALL the data on this computer with this backup? This cannot be undone.",',
'ku':'first_title:"دروستکردنی هەژماری بەڕێوەبەر",first_note:"تەنها جاری یەکەم. پاشان ئەم هەژمارە دەتوانێت بەکارهێنەرانی تر زیاد بکات (بەڕێوەبەر و کارمەند).",first_btn:"دروستکردن و چوونەژوورەوە",backup:"باکئەپ",backup_note:"هەموو شتێک لەناو ئەم وێبگەڕەدا لەسەر ئەم کۆمپیوتەرە پاشەکەوت دەکرێت. بە بەردەوامی (بۆ نموونە هەفتانە) فایلی باکئەپ دابگرە و کۆپییەک لەسەر فلاشێک هەڵبگرە. ئەگەر کۆمپیوتەرەکە تێکچوو یان داتای وێبگەڕ سڕایەوە، بەڕێوەبەر دەتوانێت لێرە بیگەڕێنێتەوە.",backup_dl:"داگرتنی باکئەپ",backup_rs:"گەڕاندنەوە لە فایلی باکئەپ",backup_bad:"ئەم فایلە باکئەپی ئەم سیستەمە نییە.",backup_ask:"هەموو داتای ئەم کۆمپیوتەرە بە ئەم باکئەپە بگۆڕدرێت؟ ئەمە ناگەڕێتەوە.",',
}
# the English table comes first in the file, the Kurdish one second
anchors={'en':'users:"Users",','ku':'users:"بەکارهێنەران",'}
for lang in ('en','ku'):
    rep(anchors[lang],anchors[lang]+NEW[lang])
en_start=s.index(anchors['en']);ku_start=s.index(anchors['ku'])
def set_key(lang,k,v):
    global s
    start=en_start if lang=='en' else ku_start
    # search from the start of that language's table
    seg_start=s.rfind('{',0,start)
    m=re.compile(r'([,{])'+k+r':"[^"]*"').search(s,seg_start)
    if not m: sys.exit('key not found '+lang+' '+k)
    s=s[:m.start()]+m.group(1)+k+':"'+v+'"'+s[m.end():]
for lang,d in T.items():
    for k,v in d.items():
        en_start=s.index(anchors['en']);ku_start=s.index(anchors['ku'])
        set_key(lang,k,v)


# --- 7. automatic backup to a file the manager picks once (Chrome/Edge File System Access) ---
rep('<input type="file" id="bkFile" accept=".json,application/json" hidden></div></div>',
 '<input type="file" id="bkFile" accept=".json,application/json" hidden></div>'
 '<div class="bkauto"><h3 data-i="bk_auto"></h3><p class="sub" data-i="bk_auto_note"></p><p id="bkSt" class="bkst"></p>'
 '<div style="display:flex;gap:10px;flex-wrap:wrap"><button type="button" class="btn" id="bkPick" data-i="bk_pick"></button><button type="button" class="btn ghost" id="bkStop" data-i="bk_stop" hidden></button></div></div></div>')
rep('body:not(.is-mgr) #bkRs{display:none!important}','body:not(.is-mgr) #bkRs,body:not(.is-mgr) #bkPick,body:not(.is-mgr) #bkStop{display:none!important}.bkauto{margin-top:18px;padding-top:16px;border-top:1px solid var(--line)}.bkauto h3{margin:0 0 4px}.bkst{margin:8px 0 12px;font-weight:600;color:var(--ink)}.bkst.on{color:var(--good)}.bkst.bad{color:var(--red2)}')
rep("function saveLocal(){try{const j={price:PR};for(const c of COLS){j[c]={};for(const r of S[c])j[c][r.id]=r}localStorage.setItem(LK,JSON.stringify(j))}catch(e){}}",
    "function saveLocal(){try{const j={price:PR};for(const c of COLS){j[c]={};for(const r of S[c])j[c][r.id]=r}localStorage.setItem(LK,JSON.stringify(j))}catch(e){}autoBk()}")
rep("else{try{localStorage.setItem('ktm-sec',JSON.stringify(nx))}catch(er){}}","else{try{localStorage.setItem('ktm-sec',JSON.stringify(nx))}catch(er){}autoBk()}")
rep("$('bkDl').onclick=()=>{const o={app:'ktm',v:1,at:new Date().toISOString(),data:{}};for(const k of BK)o.data[k]=localStorage.getItem(k);\n const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(o)],{type:'application/json'}))",
"""const bkData=()=>{const o={app:'ktm',v:1,at:new Date().toISOString(),data:{}};for(const k of BK)o.data[k]=localStorage.getItem(k);return JSON.stringify(o)};
let bkH=null,bkBusy=false,bkAgain=false,bkErr='';
const bkDb=(op,v)=>new Promise(res=>{try{const r=indexedDB.open('ktm-fs',1);r.onupgradeneeded=()=>r.result.createObjectStore('h');r.onerror=()=>res(null);
 r.onsuccess=()=>{try{const st=r.result.transaction('h',op==='get'?'readonly':'readwrite').objectStore('h');const q=op==='put'?st.put(v,'bk'):op==='del'?st.delete('bk'):st.get('bk');q.onsuccess=()=>res(q.result);q.onerror=()=>res(null)}catch(e){res(null)}}}catch(e){res(null)}});
function bkState(){const el=$('bkSt');if(!el)return;const last=+localStorage.getItem('ktm-bklast')||0;
 if(!bkH){el.className='bkst';el.textContent=t(window.showSaveFilePicker?'bk_auto_off':'bk_auto_no');$('bkStop').hidden=true;return}
 $('bkStop').hidden=false;el.className='bkst '+(bkErr?'bad':'on');
 el.textContent=bkErr?t(bkErr):t('bk_auto_is').replace('{f}',bkH.name)+(last?' · '+t('bk_last')+': '+(d=>[d.getDate(),d.getMonth()+1].map(x=>String(x).padStart(2,'0')).join('/')+'/'+d.getFullYear()+' '+[d.getHours(),d.getMinutes()].map(x=>String(x).padStart(2,'0')).join(':'))(new Date(last)):'')}
async function autoBk(){if(!bkH)return;if(bkBusy){bkAgain=true;return}bkBusy=true;
 try{let p=await bkH.queryPermission({mode:'readwrite'});if(p!=='granted')p=await bkH.requestPermission({mode:'readwrite'});
  if(p!=='granted'){bkErr='bk_denied'}else{const w=await bkH.createWritable();await w.write(bkData());await w.close();bkErr='';localStorage.setItem('ktm-bklast',Date.now())}}
 catch(e){bkErr='bk_err'}finally{bkBusy=false;bkState();if(bkAgain){bkAgain=false;autoBk()}}}
$('bkPick').onclick=async()=>{if(!isMgr())return flash(t('mgr_only'));if(!window.showSaveFilePicker)return flash(t('bk_auto_no'));let h;
 try{h=await showSaveFilePicker({suggestedName:'museum-backup.json',types:[{description:'Backup',accept:{'application/json':['.json']}}]})}catch(e){return}
 bkH=h;bkErr='';await bkDb('put',h);await autoBk();if(!bkErr)flash(t('bk_auto_on'))};
$('bkStop').onclick=async()=>{if(!isMgr())return;bkH=null;bkErr='';await bkDb('del');bkState()};
bkDb('get').then(h=>{bkH=h||null;bkState()});
new MutationObserver(bkState).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
$('bkDl').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([bkData()],{type:'application/json'}))""")
rep('first_title:"Create the manager account",','bk_auto:"Automatic backup",bk_auto_note:"Choose a backup file once, for example on a USB stick. After that, every time a day (or anything else) is saved, that file is updated automatically. When the browser is opened again, it may ask once: allow it to save the file. Works in Chrome and Edge.",bk_pick:"Choose backup file",bk_stop:"Stop automatic backup",bk_auto_off:"Automatic backup is off.",bk_auto_no:"This browser can’t save a backup automatically. Open the system in Chrome or Edge, or download backups by hand.",bk_auto_is:"✓ Automatic backup is on: {f}",bk_last:"last saved",bk_err:"The last automatic backup failed. Check that the USB stick is plugged in, or choose the backup file again.",bk_denied:"The browser asked for permission to save the backup and it was not allowed. Press Save again and choose Allow / Edit.",bk_auto_on:"Automatic backup is on",first_title:"Create the manager account",')
rep('first_title:"دروستکردنی هەژماری بەڕێوەبەر",','bk_auto:"باکئەپی خۆکار",bk_auto_note:"تەنها یەک جار فایلێکی باکئەپ هەڵبژێرە، بۆ نموونە لەسەر فلاشێک. لەوە بەدواوە هەر جارێک ڕۆژێک (یان هەر شتێکی تر) پاشەکەوت بکرێت، ئەو فایلە خۆکارانە نوێ دەکرێتەوە. کاتێک وێبگەڕەکە دووبارە دەکرێتەوە، لەوانەیە یەک جار مۆڵەت بپرسێت: ڕێگە بدە فایلەکە پاشەکەوت بکات. لە Chrome و Edge کار دەکات.",bk_pick:"هەڵبژاردنی فایلی باکئەپ",bk_stop:"ڕاگرتنی باکئەپی خۆکار",bk_auto_off:"باکئەپی خۆکار کوژاوەتەوە.",bk_auto_no:"ئەم وێبگەڕە ناتوانێت باکئەپ بە خۆکاری پاشەکەوت بکات. سیستەمەکە لە Chrome یان Edge بکەرەوە، یان باکئەپ بە دەست دابەزێنە.",bk_auto_is:"✓ باکئەپی خۆکار کارایە: {f}",bk_last:"دوایین پاشەکەوت",bk_err:"دوایین باکئەپی خۆکار سەرنەکەوت. دڵنیابە فلاشەکە لکاوە، یان فایلی باکئەپ دووبارە هەڵبژێرە.",bk_denied:"وێبگەڕەکە مۆڵەتی پاشەکەوتکردنی باکئەپی پرسی و ڕێگە نەدرا. دووبارە پاشەکەوت دابگرە و Allow / Edit هەڵبژێرە.",bk_auto_on:"باکئەپی خۆکار کارایە",first_title:"دروستکردنی هەژماری بەڕێوەبەر",')

# --- 8. a new device can create the manager account only with the museum setup code (or restore a backup) ---
rep("const FK='ktm-fail';","const FK='ktm-fail';\nconst SETUP_H='66a35a7da9906ded0d6a29d5709c9c276cda307a4863f1b12ae39166d2a20c42';const setupOk=c=>{let x='ktm-setup-v1:'+nd(String(c).trim());for(let i=0;i<20000;i++)x=sha256(x+'ktm-setup-v1');return x===SETUP_H};")
rep("$('gfirst').onsubmit=e=>{e.preventDefault();","$('gfirst').onsubmit=e=>{e.preventDefault();if(!setupOk($('fCode').value)){$('ferr').textContent=t('code_bad');$('fCode').focus();return}")
rep("setTimeout(()=>$('fName').focus(),30);return}","setTimeout(()=>$('fCode').focus(),30);return}")
rep('<input id="fName" data-ph="full_name"','<input id="fCode" data-ph="setup_code" inputmode="numeric" dir="ltr" autocomplete="off" maxlength="20" aria-label="setup code">\n  <input id="fName" data-ph="full_name"')
rep("['fName','fUser','fPw1','fPw2'].forEach(i=>$(i).value='')","['fCode','fName','fUser','fPw1','fPw2'].forEach(i=>$(i).value='')")
for a,b in [(r'first_title:"Create the manager account",first_note:"[^"]*"','first_title:"Set up this device",first_note:"Enter the museum setup code, then create your manager account. Or restore from a backup file.",setup_code:"Museum setup code",code_bad:"Wrong setup code."'),
            (r'first_title:"دروستکردنی هەژماری بەڕێوەبەر",first_note:"[^"]*"','first_title:"ئامادەکردنی ئەم ئامێرە",first_note:"کۆدی ئامادەکردنی مۆزەخانە بنووسە، پاشان هەژماری بەڕێوەبەر دروست بکە. یان لە فایلی باکئەپ بیگەڕێنەوە.",setup_code:"کۆدی ئامادەکردنی مۆزەخانە",code_bad:"کۆدی ئامادەکردن هەڵەیە."')]:
    s,n=re.subn(a,lambda m:b,s); assert n==1,(a,n)

rep('<title>Kurdish Textile Museum — Front desk</title>','<title>Kurdish Textile Museum — Offline</title>')

# --- seed: data carried over from the online version (applied once, only on a computer with no data) ---
import os as _os
if _os.path.exists(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'seed.json')) and not _os.environ.get('SITE'):
    _seed=open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'seed.json'),encoding='utf-8').read().replace('</','<\\/')
    _js='<script>(function(){try{if(localStorage.getItem("ktm-v1")||localStorage.getItem("ktm-sec")||localStorage.getItem("ktm-seeded"))return;var S='+_seed+';localStorage.setItem("ktm-v1",JSON.stringify(S["ktm-v1"]));localStorage.setItem("ktm-sec",JSON.stringify(S["ktm-sec"]));localStorage.setItem("ktm-seeded","1")}catch(e){}})()</script>\n</head>'
    assert s.count('</head>')==1
    s=s.replace('</head>',_js)
if _os.environ.get('SITE'):
    s=s.replace('<title>Kurdish Textile Museum — Offline</title>','<title>Kurdish Textile Museum</title>\n<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="icon-192.png"><meta name="theme-color" content="#160f14"><meta name="apple-mobile-web-app-capable" content="yes">',1)
    s=s.replace('</body>','<script>if("serviceWorker" in navigator&&location.protocol.startsWith("http"))navigator.serviceWorker.register("sw.js")</script>\n</body>',1)
open(OUT,'w',encoding='utf-8').write(s)
print('wrote',OUT,os.path.getsize(OUT)//1024,'KB')
