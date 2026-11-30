"""Deterministic individual skin textures and original SVG portrait concepts."""
import hashlib, json, random
from pathlib import Path
from PIL import Image, ImageEnhance, ImageChops
from xml.sax.saxutils import escape

def create_identity(out, source, pid, team, name, skin, hair, color):
    rng=random.Random(81000+pid)
    folder=out/"pelada_faces"; folder.mkdir(exist_ok=True)
    portraits=out/"portraits"; portraits.mkdir(exist_ok=True)
    base=Image.open(source/f"skin0{skin}.png").convert("RGBA")
    # Preserve UV layout and alpha; vary existing facial/body texture subtly.
    original=base.convert("RGB")
    channels=original.split()
    shifts=[rng.uniform(.94,1.06) for _ in range(3)]
    rgb=Image.merge("RGB",tuple(ch.point(lambda x,f=f: min(255,round(x*f))) for ch,f in zip(channels,shifts)))
    rgb=ImageEnhance.Contrast(rgb).enhance(rng.uniform(.94,1.08))
    # Tiny deterministic per-player color signature, spread over texture.
    rgb=ImageChops.add(rgb,Image.new("RGB",rgb.size,(pid%7,(pid//7)%7,(pid//49)%7)))
    result=rgb.convert("RGBA"); result.putalpha(base.getchannel("A"))
    target=folder/f"{pid}.png"; result.save(target)
    face=["oval","round","square","long"][pid%4]
    beard=["none","mustache","goatee","full"][rng.randrange(4)]
    if team["short"]=="ENZ": beard=["none","none","goatee"][pid%3]
    palette=["#eac09c","#c78d65","#9d6545","#68432f"]
    haircolors={"black":"#25242a","brown":"#68442e","darkblonde":"#987343","blonde":"#e2bd68","red":"#a4482c"}
    w={"oval":34,"round":40,"square":38,"long":30}[face]
    hc=haircolors[color]; sc=palette[skin-1]
    eyes=23+rng.randrange(8); nose=8+rng.randrange(7)
    hairpath="" if hair=="bald" else f'<path d="M{80-w} 66 Q{80-w-5} 18 80 22 Q{80+w+5} 18 {80+w} 66 L100 45 L75 55 L55 44Z" fill="{hc}"/>'
    facial="" if beard=="none" else (f'<path d="M64 91Q80 84 96 91" stroke="{hc}" stroke-width="6" fill="none"/>' if beard=="mustache" else f'<path d="M{65 if beard=="goatee" else 80-w} 91 Q80 132 {95 if beard=="goatee" else 80+w} 91 Q80 111 {65 if beard=="goatee" else 80-w} 91Z" fill="{hc}"/>')
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 180"><rect width="160" height="180" rx="12" fill="#202b39"/><path d="M12 180Q15 126 80 124Q145 126 148 180Z" fill="{team["primary"]}"/><path d="M62 122L80 145L98 122" fill="none" stroke="{team["secondary"]}" stroke-width="7"/><ellipse cx="80" cy="78" rx="{w}" ry="{52 if face=="long" else 45}" fill="{sc}"/>{hairpath}<g fill="#24232a"><ellipse cx="{80-eyes/2}" cy="72" rx="4" ry="5"/><ellipse cx="{80+eyes/2}" cy="72" rx="4" ry="5"/></g><path d="M80 75l-{nose/2} 12h{nose}" fill="none" stroke="#704c3b" stroke-width="2"/><path d="M67 96Q80 105 93 96" fill="none" stroke="#704c3b" stroke-width="2"/>{facial}<text x="80" y="167" fill="white" text-anchor="middle" font-size="12">{escape(name)}</text></svg>'
    (portraits/f"{pid}.svg").write_text(svg,encoding="utf-8")
    return {"id":pid,"team":team["short"],"name":name,"skin":skin,"hair":hair,"hairColor":color,"faceConcept":face,"beardConcept":beard,"textureSha256":hashlib.sha256(target.read_bytes()).hexdigest()}
