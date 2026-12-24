"""Optional maintenance script; Pillow required. Static outputs committed."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]/'public'
def make(file, kicker, heading, sub, footer):
    im=Image.new('RGB',(1200,630),'#101917')
    d=ImageDraw.Draw(im)
    mono=ImageFont.truetype('DejaVuSansMono.ttf',23)
    serif=ImageFont.truetype('DejaVuSerif.ttf',65)
    body=ImageFont.truetype('DejaVuSans.ttf',30)
    d.rectangle((72,72,1128,558),outline='#70867b',width=2)
    d.rectangle((72,72,1128,79),fill='#8ee1c0')
    d.text((112,122),kicker,font=mono,fill='#8ee1c0')
    d.text((112,218),heading,font=serif,fill='#edf2ed')
    d.text((112,310),sub,font=serif,fill='#8ee1c0')
    d.text((112,473),footer,font=body,fill='#b7c6bd')
    im.save(ROOT/file,optimize=True)
make('social.png','YASHAS K N / ENGINEERING FIELD NOTES','Backend & AI','Evidence first.','RepoLens  |  OpsBlaze')
make('social-repolens.png','YASHAS K N / PROJECT 01','RepoLens','Functional reasoning','Research overview · restricted source')
make('social-opsblaze.png','YASHAS K N / PROJECT 02','OpsBlaze','Operational intelligence','Public source · scoped measurements')
