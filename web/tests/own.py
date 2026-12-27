from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
import os
os.makedirs('shots/in',exist_ok=True); fs=[]
for i in range(9):
  im=Image.new('RGB',(900,900) if i else (1200,700),['#1d4e89','#f7b32b','#2d936c','#e63946','#6a4c93','#ff9f1c','#222','#ddd','#0aa'][i]);ImageDraw.Draw(im).ellipse((200,200,600,600),fill='white');im.save(f:=f'shots/in/{i}.jpg');fs.append(f)
open('shots/in/bad.jpg','w').write('nope')
with sync_playwright() as p:
  b=p.chromium.launch(); g=b.new_context(viewport={'width':393,'height':760},screen={'width':393,'height':852},is_mobile=True,has_touch=True,device_scale_factor=2).new_page()
  g.on('pageerror',lambda e:print('ERR',e)); g.add_init_script("window.claude={use:async()=>null}")
  g.route('**/*',lambda r:r.fulfill(path='dist/index.html',content_type='text/html') if r.request.url=='https://x.test/' else r.abort())
  g.goto('https://x.test/'); g.wait_for_timeout(1500); g.click('#connect'); g.wait_for_timeout(200); g.screenshot(path='shots/o0.png')
  with g.expect_file_chooser() as fc: g.click('#pickb')
  fc.value.set_files(fs+['shots/in/bad.jpg']); g.wait_for_timeout(1500); print(g.inner_text('#cap'),'|',g.inner_text('#msgt')); g.click('#msgb'); g.wait_for_timeout(300); g.screenshot(path='shots/o1.png')
  g.reload(); g.wait_for_timeout(1500); print('after reload:',g.inner_text('#cap')); g.click('#t-albums'); g.wait_for_timeout(500); g.screenshot(path='shots/o2.png')
  g.get_by_text('Remove my covers').click(); g.wait_for_timeout(1200); print('removed:',g.inner_text('#cap')); g.screenshot(path='shots/o3.png')
o=Image.new('RGB',(1602,760),'#888');[o.paste(Image.open(f'shots/o{i}.png').resize((393,760)),(i*403,0)) for i in range(4)];o.save('shots/own.png')
