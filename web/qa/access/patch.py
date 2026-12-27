"""python3 patch.py FILE  : applies the accessibility and wording fixes in place. Every replacement must match exactly once."""
import sys,pathlib
R=[
# 1 Home screen with every album hidden: five layouts threw, leaving no message
("  if (o.clock) return lockTiles(W,H,n,o);","  if (!n) return [];\n  if (o.clock) return lockTiles(W,H,n,o);"),
# 2 Controls hidden under the cover panel stayed focusable and readable
("\n.who{display:grid;","\n.dock:has(.edit:not([hidden])) :is(.tabs,.pane){visibility:hidden}\n.who{display:grid;"),
# 3 Words that are not true for your own photos
("'The more you play it, the bigger it gets.'","isOwn ? 'Your first cover leads. The rest get smaller.' : 'The more you play it, the bigger it gets.'"),
("(S.arrange==='colour' || edited() ? 'Your first album leads.","(!isOwn && (S.arrange==='colour' || edited()) ? 'Your first album leads."),
("'Your first album, with its record.'","`Your first ${isOwn ? 'cover' : 'album'}, with its record.`"),
("'Add more albums to choose how many show.'","`With more ${isOwn ? 'covers' : 'albums'}, you can choose how many show.`"),
("? 'My order' : 'Most played'","? 'My order' : isOwn ? 'As added' : 'Most played'"),
("Samples shown.' : isOwn ? use.length <","Samples shown.' : !use.length ? '' : isOwn ? use.length <"),
("covers fit this layout`","covers ${use.length===1?'fits':'fit'} this layout`"),
("if (name==='range' && isSample) $('cap').textContent = 'Samples shown. Connect Spotify to use your own listening.'","if (name==='range' && (isSample || isOwn)) $('cap').textContent = (isOwn ? 'These are your own covers.' : 'Samples shown.')+' Connect Spotify to use your own listening.'"),
# 4 Singles are not albums
("use.length+' albums'} from","use.length+(use.some(a=>a.type==='single') ? ' albums and singles' : ' albums')} from"),
# 5 Hints a new user can act on
("'Hold the phone to hide the icons'","'Touch and hold the preview to hide the icons'"),
("  <div class=\"deck\" id=\"deck\">","  <p id=\"rtip\" aria-hidden=\"true\">Tap the record to stop it</p>\n  <div class=\"deck\" id=\"deck\">"),
("\n.deck{position:relative;","\n#rtip{position:absolute;top:env(safe-area-inset-top);right:calc(62px + env(safe-area-inset-right));height:56px;max-width:calc(100vw - 92px - 7.6em);display:grid;align-items:center;text-align:right;font-size:14px;line-height:1.25;font-weight:600;pointer-events:none;transition:opacity .5s}#rec.idle #rtip{opacity:0}\n.deck{position:relative;"),
("$('disc').disabled = still.matches };","$('disc').disabled = still.matches; $('rtip').hidden = still.matches || !!store.get('stopped') };"),
("if (view.swiped) return; on = !on;","if (view.swiped) return; store.set('stopped',1); on = !on;"),
# 6 Names and announcements
("on ? 'Stop the record turning'","still.matches ? 'The record stays still because Reduce Motion is on' : on ? 'Stop the record turning'"),
("aria-label=\"Choose your own color\"","aria-label=\"Custom, choose your own color\""),
("`Make ${a.name} first`","`Make first: ${a.name}`"),
("onclick:done(()=>fn(b),label+' '+b.name)","onclick:done(()=>fn(b),(label==='Use' ? 'Now showing ' : 'Swapped with ')+b.name)"),
# 7 Reduced motion missed the dimming behind sheets
("*,*::before,*::after{animation:none!important","*,*::before,*::after,*::backdrop{animation:none!important"),
# 8 Larger text: color names cut in half, a hint cut short, the caption under the side buttons
("flex:none;width:50px;height:62px;padding-top:6px;","flex:none;min-width:50px;min-height:62px;padding:6px 3px 0;"),
(".who small{font-size:14px}",".who small{font-size:14px;white-space:normal;max-height:2.6em}"),
(".cap{font-size:14px;",".cap{position:relative;z-index:1;pointer-events:none;font-size:14px;"),
# 9 US English, and what disconnecting really clears
("<li>Tick Web API if you see it, agree","<li>Check the box for Web API if you see it, agree"),
("phone preview, coloured by","phone preview, colored by"),
("If you disconnect, you can come back without repeating the setup.","If you disconnect, your own order and hidden albums are cleared, but you won't need to repeat the setup."),
]
def apply(s):
    for a,b in R:
        n=s.count(a); assert n==1,(n,a); s=s.replace(a,b)
    return s
if __name__=='__main__':
    p=pathlib.Path(sys.argv[1]); p.write_text(apply(p.read_text())); print(len(R),'replacements applied to',p)
