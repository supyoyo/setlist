# Inlines covers.js into the page and writes the files to upload to dist/.
import pathlib, shutil
r=pathlib.Path(__file__).parent; d=r/'dist'; d.mkdir(exist_ok=True)
h=(r/'index.src.html').read_text(); tag='<script src="covers.js"></script>'
assert tag in h
(d/'index.html').write_text(h.replace(tag,'<script>\n'+(r/'covers.js').read_text().replace('</script','<\\/script')+'\n</script>'))
for f in('icon.png','manifest.json'): shutil.copy(r/f,d/f)
