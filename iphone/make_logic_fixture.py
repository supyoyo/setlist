# Like make_fixtures.py, for the parts without pictures: the exact small pixels colors are read from, album ranking, and which albums go in a crate.
import sys,pathlib,json,random; sys.path.insert(0,'/home/claude/sleeves/ut')
from harness import phone
R=pathlib.Path(__file__).parent; A=R.parent/'web/dist/index.html'
h=A.read_text(); i=h.rindex('\n}\n</script>'); T='/tmp/fx2.html'
pathlib.Path(T).write_text(h[:i]+'\nObject.assign(window,{S_:S,art,usable,colourOf,rankAlbums,inCrate,plain});\n'+h[i:])
rnd=random.Random(5); names=['Slow Light','Slow Light (Deluxe Edition)','Harbor','Harbor - 2011 Remaster','Åland','夜の街','Étude No. 5 (Live)','One Night','Paper','Glass [Expanded]','Glass','Ten','Zero (Bonus Track Version)','North','South','East','West']
tracks=[]
for k in range(120):
    n=rnd.randrange(len(names)); who=[dict(id=f'a{n%6}',name=f'Artist {n%6}')]+([dict(id='g',name='Guest')] if k%7==0 else [])
    tracks.append(dict(name=f't{k}',album=dict(id=f'id{n}',name=names[n],artists=who,album_type='single' if (n+k)%5==0 else 'album',images=[dict(url=f'https://i.scdn.co/image/c{n}')],external_urls=dict(spotify=f'https://open.spotify.com/album/id{n}'))))
tracks[9]=None; tracks[17]={'name':'local','album':{'name':'Local','images':[]}}
with phone(linked=True,app=T,size=(393,852),scale=3) as g:
    g.wait_for_timeout(800)
    px=g.evaluate("""()=>usable().slice(0,12).map(a=>{const get=(im,n,q)=>{const c=document.createElement('canvas');c.width=c.height=n;const x=c.getContext('2d',{willReadFrequently:true});if(q)x.imageSmoothingQuality='high';x.drawImage(im,0,0,n,n);return btoa(String.fromCharCode(...x.getImageData(0,0,n,n).data))},i=art.get(a.id);return {cover:a.src.split('/').pop()+'.jpg',small_24:get(i.im,24),medium_40:get(i.mini,40,true)}})""")
    ranked=g.evaluate("t=>rankAlbums(t).map(a=>({id:a.id,name:a.name,artist:a.artist,type:a.type,cover:a.src,link:a.url,score:+a.score.toFixed(9)}))",tracks)
(R/'fixtures/logic.json').write_text(json.dumps(dict(pixels=px,tracks=tracks,ranked=ranked),ensure_ascii=False)); print(len(px),len(ranked),ranked[0])
