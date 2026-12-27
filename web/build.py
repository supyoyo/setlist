# Inlines covers.js into the page, stamps it with a version, and writes the files to upload to dist/.
import hashlib, pathlib, shutil
r=pathlib.Path(__file__).parent; d=r/'dist'; d.mkdir(exist_ok=True)
h=(r/'index.src.html').read_text(); tag='<script src="covers.js"></script>'
assert tag in h
page=h.replace(tag,'<script>\n'+(r/'covers.js').read_text().replace('</script','<\\/script')+'\n</script>')
mark='<meta name="version" content="">'; assert page.count(mark)==1
(d/'index.html').write_text(page.replace(mark,mark.replace('""','"'+hashlib.sha256(page.encode()).hexdigest()[:12]+'"')))
for f in('icon.png','manifest.json'): shutil.copy(r/f,d/f)
