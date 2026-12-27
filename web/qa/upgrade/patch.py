"""Fixes from the upgrade and Spotify check. usage: patch.py file.html  (index.src.html or the built index.html)"""
import sys,pathlib
f=pathlib.Path(sys.argv[1]); s=f.read_text()
def fix(old,new):
    global s
    assert s.count(old)==1,(s.count(old),old[:80]); s=s.replace(old,new)
# 1. Saved settings of the wrong type or with an unknown choice no longer stop the app
fix("""const S = Object.assign({layout:'ranked',size:'m',range:'medium_term',singles:false,bg:'deep',clock:true,arrange:'played',hidden:[],pins:[],order:{},fade:true,tint:''}, store.get('settings'));
""","""const S = {layout:'ranked',size:'m',range:'medium_term',singles:false,bg:'deep',clock:true,arrange:'played',hidden:[],pins:[],order:{},fade:true,tint:''};
{ // Saved settings are used only where they are the right kind of value and a choice this version knows
  const was = Object(store.get('settings')), kind = v => Array.isArray(v) ? 'list' : v===null ? 'none' : typeof v, ids = v => Array.isArray(v) ? v.filter(x=>typeof x==='string') : [];
  for (const k in was) if (!(k in S) || kind(was[k])===kind(S[k])) S[k] = was[k];
  S.hidden = ids(S.hidden); S.pins = ids(S.pins); S.order = Object.fromEntries(Object.entries(S.order).map(([k,v])=>[k,ids(v)]));
  const known = {range:['medium_term','short_term','long_term'],size:['m','s','l','x'],bg:['deep','rich','light','paper','black','white','own'],arrange:['played','colour']};
  for (const k in known) if (!known[k].includes(S[k])) S[k] = known[k][0];
}
""")
# 2. If the photo database never answers (it happens in Safari), the app starts without it instead of staying empty
fix("const idb = (mode, act) => new Promise((ok,no)=>{","const idb = (mode, act) => new Promise((ok,no)=>{\n  setTimeout(no,4000);       // Safari sometimes never answers")
# 3. The sign-in key only ever goes to Spotify, whatever the reply says the next page is
fix("tracks.push(...j.items); url = j.next }","tracks.push(...j.items); url = /^https:\\/\\/api\\.spotify\\.com\\//.test(j.next||'') ? j.next : '' }")
# 4. A slow font server no longer holds up the whole app: the fonts load beside it, and the picture is redrawn when they arrive
fix('<link rel="stylesheet" href="https://fonts.googleapis.com/','<link rel="stylesheet" id="fonts" media="print" onload="this.media=\'all\'" href="https://fonts.googleapis.com/')
fix("document.fonts?.ready.then(()=>Promise.all(","new Promise(ok=>{ const l = $('fonts'); if (l.media==='all') ok(); else l.addEventListener('load',()=>setTimeout(ok,50)) }).then(()=>Promise.all(")
f.write_text(s)
