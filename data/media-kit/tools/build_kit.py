"""Rebuild the Greyhawk character media kit from the working files.

    python data/media-kit/tools/build_kit.py
Copies the approved sheets, lineups, crops and portraits into data/media-kit/, writes characters.json, and zips it.
Re-run after any sheet or lineup is replaced.
"""
import json
import shutil
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]  # repo root; not hardcoded, so it works from any checkout
KIT = ROOT / "data/media-kit"
VID = ROOT / "data/sessions/2026-11-14/video"
SHEETS = VID / "model-sheets"
PORTRAITS = ROOT / "site/portraits"

# canonical look text (same wording the film's shot list uses), heights, players
CHARS = {
    "serethe": dict(name="Serethe \"Se\" Skarsdotr", player="gruevyhat", height="7'3\"", in_lineup=True,
        look="7'3\" female Goliath paladin-sorcerer of cloud-giant ancestry, the tallest of the party: blue-grey skin "
             "with faint pale markings, pale icy eyes, long LOOSE silver-white hair (no braids), broad muscular "
             "shoulders, powerful arms and thighs, belted waist, ample bust, normal-sized head. Dark bronze-edged REAL "
             "plate armor over chainmail (articulated plates, not 'metal skin') with faint ember-glowing seams and thin "
             "smoke wisps, deep-blue cloak, a huge two-handed greatsword. Stern, stone-faced.",
        notes=["Most-revised character. The approved face is the one in lineup.png; use crops/serethe.png as the face reference.",
               "Models drift toward a gaunt or masculine face and toward 'metal skin' armor — call both out explicitly.",
               "extra/serethe-zombie-crop.png is the original zombie-battle look; extra/serethe-undies-crop.png shows body proportions."]),
    "talon": dict(name="Talon Aldric", player="TalonAldric", height="6'0\"", in_lineup=True,
        look="6'0\" human paladin, athletic: straight black hair over the brow, serious dark eyes, clean-shaven. "
             "Polished silver-and-gold plate with a gold star on the chest, very fine deep-blue cloak with gold "
             "embroidery and crimson lining that billows slightly, straight longsword.",
        notes=["Plays it heroic and a little smug."]),
    "burtha": dict(name="Burtha Smith", player="BruthaGunz", height="5'11\"", in_lineup=True,
        look="5'11\" sturdy orc woman fighter: grey-green skin, pointed ears, small lower tusks, strong rounded face, "
             "dark cornrow braids gathered back, feminine athletic build. Dark studded leather armor (no metal plates), "
             "TWO shortswords, one at each hip.",
        notes=["Keep her face from the model sheet: not narrow, not bulbous; body feminine, not masculine.",
               "Running gag: heart-eyes for Serethe."]),
    "finn": dict(name="Finn Barrellor", player="Duke_Mockingbird (dukemockingbird)", height="5'11\"", in_lineup=True,
        look="5'11\" young human wizard (early twenties), slim scholar's frame — not broad — youthful clean-shaven face, "
             "shoulder-length wavy strawberry-blond hair. Brown hooded cloak with orange embroidered trim and a round "
             "bronze open-book clasp, fine dark tunic and trousers, polished black knee boots, gnarled wooden "
             "quarterstaff, spellbook on a shoulder strap. Familiar: a small burrowing owl (sandy-brown, white spots, "
             "no ear tufts, yellow eyes) on his left shoulder.",
        notes=["Redesigned 2026-11-16 from Duke's notes and portrait #8 (Duke's final pick was #4).",
               "A bit vain about his clothes; a lightweight drinker (portraits/finn-7).",
               "Faith: Boccob. No sun emblem — that read as paladin."]),
    "eddwarn": dict(name="Eddwarn Celas", player="James_Bonnell", height="5'10\"", in_lineup=True,
        look="5'10\" 20-year-old half-elf druid-rogue: lean, wiry archer's build (STR 10), youthful clean-shaven, "
             "mostly human face, ears only modestly pointed, tousled curly golden-blond hair. Dark brown leather armor "
             "over a moss-green tunic, dark green hooded cloak with a bronze tree-of-life clasp, knee boots, wooden "
             "quarterstaff, long dark recurve bow and quiver on his back, rapier at his left hip, leather-bound book. "
             "Pet: a sleek brown-and-cream ferret (non-combat).",
        notes=["Redesigned 2026-11-16 from James's notes; his pick is portrait #6 (also liked #4; liked the tree clasp in #3/#7).",
               "He grew up in the same village as Burtha. Body type modelled on an archery YouTuber — describe it in words, no photo refs.",
               "Portrait #8 reads 'stoned' — avoid that expression."]),
    "halden": dict(name="Halden Lorithan", player="DamonSalatore", height="5'9\"", in_lineup=True,
        look="5'9\" young human cleric, average build: short dark-brown hair, gentle handsome face, clean-shaven. "
             "Polished steel plate with gold trim under a cream tabard with a gold sun-star, flanged mace.",
        notes=["Per the table: his god is Delleb (knowledge; symbol a phoenix-feather quill or open book) — the sun-star "
               "on the current sheet is not accurate yet.",
               "Keep him dignified; models make him goofy when asked for embarrassment."]),
    "wimble": dict(name="Wimble Scheppen", player="Iamheck", height="3'4\"", in_lineup=True,
        look="3'4\" adult forest gnome warlock, realistic gnome proportions: fluffy white hair and short beard, big "
             "bright blue eyes, long pointed ears, cheerful grin, red-brown cap, brown leather coat with glowing orange "
             "rune patches, very fancy gnome-sized recurve bow of carved dark wood with brass filigree.",
        notes=["No magic smoke or glow trails other than the coat runes."]),
    "ulfaerr": dict(name="Ulfraerr", player="gruevyhat", height="6'2\"", in_lineup=False,
        look="6'2\" human barbarian-warlock, tall and broad: dark beard, wolf-pelt hood with the wolf's head over his "
             "own, heavy fur cloak, leather and hide armor, pentacle medallion, dragon-headed polearm crackling with "
             "faint purple lightning.",
        notes=["Removed from the party lineups at the player's request; model sheet only."]),
}
ORDER = ["serethe", "talon", "burtha", "finn", "eddwarn", "halden", "wimble", "ulfaerr"]
# x-ranges of each figure in lineup.png (1672x940, feet at y=833, 100 px/ft)
LINEUP_X = {"serethe": (95, 380), "talon": (345, 610), "burtha": (570, 790), "finn": (755, 1005),
            "eddwarn": (985, 1215), "halden": (1200, 1425), "wimble": (1420, 1640)}


def cp(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return str(dst.relative_to(KIT))


def main():
    for d in ("sheets", "crops", "group", "portraits", "style", "extra"):
        shutil.rmtree(KIT / d, ignore_errors=True)
    out = {}
    lineup = Image.open(SHEETS / "lineup.png").convert("RGB")
    for c in ORDER:
        info = dict(CHARS[c])
        files = {"model_sheet": cp(SHEETS / f"sheet-{c}.png", KIT / "sheets" / f"{c}.png")}
        if c in LINEUP_X:
            x0, x1 = LINEUP_X[c]
            p = KIT / "crops" / f"{c}.png"
            p.parent.mkdir(parents=True, exist_ok=True)
            lineup.crop((x0, 60, x1, 850)).save(p)  # plain crop; neighbours may peek in at the edges
            files["lineup_crop"] = str(p.relative_to(KIT))
        if (PORTRAITS / f"{c}.jpg").exists():
            files["original_portrait"] = cp(PORTRAITS / f"{c}.jpg", KIT / "portraits" / "original" / f"{c}.jpg")
        sets = {"finn": SHEETS / "finn-portraits", "eddwarn": SHEETS / "eddwarn-portraits"}
        if c in sets:
            files["portrait_set"] = [cp(f, KIT / "portraits" / c / f.name)
                                     for f in sorted(sets[c].glob(f"{c}-[0-9].png"))]
            files["portrait_contact_sheet"] = cp(sets[c] / "contact.jpg", KIT / "portraits" / c / "contact.jpg")
        info["files"] = files
        out[c] = info
    out["serethe"]["files"]["extra"] = [cp(SHEETS / f, KIT / "extra" / f) for f in
                                        ("serethe-zombie-crop.png", "serethe-face-ref.jpg", "serethe-undies-crop.png")]
    out["finn"]["files"]["extra"] = [cp(SHEETS / "finn-portraits/duke-reference.png", KIT / "extra" / "finn-duke-reference.png")]
    group = {"lineup": cp(SHEETS / "lineup.png", KIT / "group" / "lineup.png"),
             "lineup_suspects": cp(SHEETS / "lineup-suspects.png", KIT / "group" / "lineup-suspects.png"),
             "lineup_undergarments_OUTDATED": cp(SHEETS / "lineup-undergarments.png", KIT / "group" / "lineup-undergarments-OUTDATED.png"),
             "group_battle": cp(PORTRAITS / "group_battle.jpg", KIT / "group" / "group_battle.jpg")}
    style = {"zombie_battle": cp(PORTRAITS / "zombie_battle.jpg", KIT / "style" / "zombie_battle.jpg")}
    (KIT / "characters.json").write_text(json.dumps(
        {"lineup_scale": "group/lineup.png: 1672x940, feet at y=833, 100 px per foot",
         "style_reference": style, "group": group, "characters": out}, indent=2, ensure_ascii=False))
    zp = shutil.make_archive(str(ROOT / "data/greyhawk-media-kit"), "zip", KIT.parent, KIT.name)
    print("kit:", KIT, "\nzip:", zp)


if __name__ == "__main__":
    main()
