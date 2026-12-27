from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(); g=b.new_context(viewport={'width':375,'height':560},is_mobile=True,has_touch=True,device_scale_factor=2).new_page()
  g.on('pageerror',lambda e:print('ERR',e))
  g.add_init_script("window.claude={use:async n=>n=='downloads'?{save:async r=>{window.S=[r.filename,r.data.size];return{status:'saved'}}}:null}")
  g.route('**/*',lambda r:r.fulfill(path='dist/index.html',content_type='text/html') if r.request.url=='https://x.test/' else r.abort())
  g.goto('https://x.test/'); g.wait_for_timeout(1500); print(g.inner_text('#save'),'|',g.inner_text('#connect'))
  g.click('#connect'); print(g.locator('#preview').is_visible()); g.wait_for_timeout(700); g.click('#preview .text[data-close]')
  g.click('#save'); g.wait_for_timeout(1500); print(g.evaluate('S'),g.locator('#saved').is_visible()); g.screenshot(path='shots/saved.png')
  g.click('#saved .save'); g.wait_for_timeout(200); g.screenshot(path='shots/small.png')
