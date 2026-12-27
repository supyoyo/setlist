import sys; sys.argv=['x']; from upgrade_test import *
import io; from PIL import Image
with sync_playwright() as pw:
    b=pw.chromium.launch(); p=P(b).go(OLD); fs=[]
    for i in range(4): q=io.BytesIO(); Image.new('RGB',(300,300),(40*i,90,200)).save(q,'JPEG'); fs.append({'name':f'{i}.jpg','mimeType':'image/jpeg','buffer':q.getvalue()})
    p.g.set_input_files('#pick',fs); p.g.wait_for_timeout(1500)
    x="({n:document.querySelectorAll('#list li').length,cap:document.getElementById('cap').textContent,s:localStorage['sleeves.settings'],err:0})"
    print('old',p.js(x)); p.go(OLD); print('old reload',p.js(x),p.err); p.go(NEW); print('new',p.js(x),p.err); p.go(OLD); print('back',p.js(x),p.err); p.click('t-albums'); p.g.wait_for_timeout(200); print(p.js(x),p.err)
