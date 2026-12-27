"""engine.html (any room) + rooms/<name>/ (one room) -> rooms/<name>/index.html, the page to publish.

python3 build.py [room folder]      default: rooms/example
"""
import json,re,subprocess,sys
from html import escape
from pathlib import Path

here=Path(__file__).parent
room=Path(sys.argv[1]) if len(sys.argv)>1 else here/'rooms/example'
about=json.loads((room/'room.json').read_text())
pics=json.loads((room/'pics.json').read_text()) if (room/'pics.json').exists() else {}
views=''.join(f'<button data-room="{k}" aria-pressed="{str(k=="home").lower()}">{escape(n)}</button>' for k,n in about['views'].items())
# The room's code runs in its own function, so its names cannot clash with the engine's.
code='const ROOM=(()=>{\n'+(room/'room.js').read_text()+'\nreturn ROOM})()'
page=(here/'engine.html').read_text()
for slot,text in {'__TITLE__':escape(about['title']),'__NAME__':escape(about['name']),'__ABOUT__':escape(about['about']),'__VIEWS__':views,
                  '__HEIGHT__':str(about['height']),'__BASE__':str(about['baseboard']),'__PICS__':json.dumps(pics),'/*ROOM*/':code}.items():
    assert page.count(slot)==1,(slot,page.count(slot))
    page=page.replace(slot,text)
js=re.search(r'<script type="module">(.*?)</script>',page,re.S)[1]
check=subprocess.run(['node','--check','--input-type=module','-'],input=js,text=True,capture_output=True)
if check.returncode:sys.exit(check.stderr[:800])
(room/'index.html').write_text(page)
print(room/'index.html',len(page),'characters')
