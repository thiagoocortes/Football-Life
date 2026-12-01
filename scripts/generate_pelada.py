"""Generate isolated Pelada content. Requires Pillow and CairoSVG."""
import argparse, json, sqlite3, shutil, random
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
import cairosvg
from pelada_identity import create_identity
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"data/databases/default"
CAT=ROOT/"data/pelada"
STATS="physical_balance physical_reaction physical_acceleration physical_velocity physical_stamina physical_agility physical_shotpower technical_standingtackle technical_slidingtackle technical_ballcontrol technical_dribble technical_shortpass technical_highpass technical_header technical_shot technical_volley mental_calmness mental_workrate mental_resilience mental_defensivepositioning mental_offensivepositioning mental_vision".split()
FIRST="Dudu Nando Beto Zeca Téo Léo Neco Juca Rafa Tico Cadu Breno Vini Dino Tato".split()
LAST=["Trivela","Chutão","Caneta","Bicudo","Pé de Vento","Meião","Travessão","Rebote","Canelada","Passe Curto","Finta","Bola Cheia","Chute Fofo","Cavadinha","Carrinho"]
NICKS=["Debate|Placar|Réplica","Réplica|Debate|Placar","Régua|Horizonte|Compasso","Marmita|Ponto|Boleto","Spread|Fundo|Liquidez","Meta|Foco|Método","Halter|Supino|Whey","Mandacaru|Gibão|Xaxado","Gelo|Balcão|Petisco","Pochete|Pavê|Trocadilho","Lustro|Reflexo|Brilho","Ping|Lag|Replay","Loop|Token|Cache","Broto|Couve|Grão","Like|Story|Filtro","Edital|Gabarito|Revisão"]
def rgb(s): return tuple(bytes.fromhex(s.lstrip("#")))
def generate(out):
    out=out.resolve()
    if out==SOURCE.resolve() or SOURCE.resolve() in out.parents or out in SOURCE.resolve().parents:
        raise ValueError("Choose an isolated output directory")
    out.mkdir(parents=True,exist_ok=True)
    teams=json.loads((CAT/"teams.json").read_text(encoding="utf-8"))
    assert len(teams)==len({t["short"] for t in teams})==16
    visuals=json.loads((CAT/"visual_profiles.json").read_text(encoding="utf-8"))
    assert set(visuals)=={t["short"].lower() for t in teams}
    dbpath=out/"database.sqlite"
    shutil.copyfile(SOURCE/"database.sqlite",dbpath)
    art=out/"images_teams/pelada"; art.mkdir(parents=True,exist_ok=True)
    comp=out/"images_competitions"; comp.mkdir(exist_ok=True)
    template=Image.open(SOURCE/"template_kit.png").convert("RGBA")
    shutil.copyfile(SOURCE/"template_kit.png",out/"template_kit.png")
    logo=Image.new("RGBA",(256,256),"#193C32")
    d=ImageDraw.Draw(logo); d.ellipse((25,25,231,231),outline="#F2D275",width=12); d.text((110,120),"PEL",fill="white")
    logo.save(comp/"pelada.png")
    identities=[]
    with sqlite3.connect(dbpath) as db:
        db.row_factory=sqlite3.Row
        sample=db.execute("SELECT * FROM teams ORDER BY id LIMIT 1").fetchone()
        starters=db.execute("SELECT role FROM players WHERE team_id=? ORDER BY formationorder LIMIT 11",(sample["id"],)).fetchall()
        assert len(starters)==11
        roles=[p["role"] for p in starters]+["GK","CB","LB","RB","CM","AM","CF"]
        for table in ("players","teams","leagues","countries","regions","tournamentdata","tournaments"):
            db.execute("DELETE FROM "+table)
        db.execute("INSERT INTO regions(id,name) VALUES(1,'América do Sul')")
        db.execute("INSERT INTO countries(id,region_id,name) VALUES(1,1,'Brasil')")
        db.execute("INSERT INTO leagues(id,country_id,name,logo_url) VALUES(1,1,'Copa da Zoeira','images_competitions/pelada.png')")
        profile="".join(f"<{k}>0.5</{k}>" for k in STATS)
        for i,t in enumerate(teams,1):
            slug=t["short"].lower(); prefix="images_teams/pelada/"+slug
            cairosvg.svg2png(url=str(CAT/"logos"/(("concurseiros" if slug=="con" else slug)+".svg")),write_to=str(art/(slug+"_logo.png")),output_width=256,output_height=256)
            for j,(a,b) in enumerate(((t["primary"],t["secondary"]),("#F3F0E8",t["primary"])),1):
                kit=ImageOps.colorize(ImageOps.grayscale(template),black=rgb(a),white=rgb(b)).convert("RGBA")
                kit.putalpha(template.getchannel("A")); kit.save(art/(slug+f"_kit_{j:02}.png"))
            db.execute("INSERT INTO teams(id,league_id,name,logo_url,kit_url,formation_xml,formation_factory_xml,tactics_xml,tactics_factory_xml,shortname,color1,color2) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",(i,1,t["name"],prefix+"_logo.png",prefix,sample["formation_xml"],sample["formation_factory_xml"],sample["tactics_xml"],sample["tactics_factory_xml"],t["short"],", ".join(map(str,rgb(t["primary"]))),", ".join(map(str,rgb(t["secondary"])))))
            rng=random.Random(2026+i)
            visual=visuals[slug]
            for j,role in enumerate(roles):
                first=("Enzo" if slug=="enz" else "Agente" if slug=="aia" else FIRST[j%15])
                last=NICKS[i-1].split("|")[j] if j<3 else LAST[(j-3+i)%15]
                age=visual["ageMin"]+j%(visual["ageMax"]-visual["ageMin"]+1)
                height=round(rng.uniform(visual["heightMin"],visual["heightMax"]),2)
                skin=1+rng.randrange(4)
                hair=visual["hair"][j%len(visual["hair"])]
                color=["black","brown","darkblonde","blonde","red"][j%5]
                pid=(i-1)*18+j+1
                identities.append(create_identity(out, ROOT/"data/media/objects/players/textures", pid, t, first+" "+last, skin, hair, color))
                db.execute("INSERT INTO players(id,team_id,nationalteam_id,firstname,lastname,role,age,base_stat,profile_xml,skincolor,hairstyle,haircolor,height,weight,formationorder,nationalteamformationorder) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",((i-1)*18+j+1,i,0,first,last,role,age,0.60+(j%5)*0.015,profile,skin,hair,color,height,72+j%12,j,0))
        assert db.execute("SELECT count(*) FROM teams").fetchone()[0]==16
        assert db.execute("SELECT count(*) FROM players").fetchone()[0]==288
        assert db.execute("SELECT count(*) FROM (SELECT team_id FROM players GROUP BY team_id HAVING count(*)=18)").fetchone()[0]==16
        assert db.execute("PRAGMA integrity_check").fetchone()[0]=="ok"
    assert len(list(art.glob("*_logo.png")))==16
    assert len(list(art.glob("*_kit_*.png")))==32
    assert len(identities)==288
    assert len({x["textureSha256"] for x in identities})==288
    (out/"player_identities.json").write_text(json.dumps(identities,ensure_ascii=False,indent=2),encoding="utf-8")
    shutil.copyfile(CAT/"teams.json",out/"teams.json")
    shutil.copyfile(CAT/"visual_profiles.json",out/"visual_profiles.json")
    print("Generated 16 teams, 288 players, 16 badges and 32 kits:",out)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--output",type=Path,default=ROOT/"dist/pelada/default"); generate(p.parse_args().output)
