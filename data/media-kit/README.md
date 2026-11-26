# Greyhawk character media kit

Approved looks for the party, gathered for making new images and video. Current as of **2026-11-16**.
`characters.json` holds the same information in machine-readable form: look text, heights, players, notes and file paths.

Rebuild after replacing any sheet or line-up:

```bash
python data/media-kit/tools/build_kit.py     # recopies everything, rewrites characters.json, re-zips data/greyhawk-media-kit.zip
```

## What's in here

| Folder | Contents | Use it for |
|---|---|---|
| `sheets/<name>.png` | Model sheets: front, 3/4, side and back views, face close-up, height ruler (Finn's has the owl, Eddwarn's the ferret) | Main identity reference: costume and gear from every angle |
| `crops/<name>.png` | Each character cut from the approved line-up | Face and build reference at the agreed proportions; best single reference for a character in a scene |
| `group/lineup.png` | Height chart, 1672×940, feet at y=833, **100 px per foot** | Relative heights in any multi-character shot |
| `group/lineup-suspects.png` | Usual Suspects police line-up | Fun asset; also proof that editing `lineup.png` keeps heights |
| `group/lineup-undergarments-OUTDATED.png` | Undergarments line-up, still with the **old** Finn and Eddwarn | Don't use for Finn or Eddwarn |
| `group/group_battle.jpg` | Original group painting | Mood only |
| `style/zombie_battle.jpg` | The house style: realistic painterly fantasy | Style reference only; never its composition |
| `portraits/finn/`, `portraits/eddwarn/` | The eight-portrait concept sets the players picked from | Poses, settings, personality |
| `portraits/original/` | The original site portraits | Historical; several no longer match (Finn, Eddwarn) |
| `extra/` | Serethe's zombie-battle crop, face reference and body-proportion crop; Duke's own Gemini picture of Finn | Fixing drift on those two |

## The party

| # | Character | Player | Height | One line |
|---|---|---|---|---|
| 1 | Serethe "Se" Skarsdotr | gruevyhat | 7'3" | Goliath paladin; blue-grey skin, loose silver hair, smoldering plate, greatsword |
| 2 | Talon Aldric | TalonAldric | 6'0" | Human paladin; black hair, silver-and-gold plate, billowing blue cloak |
| 3 | Burtha Smith | BruthaGunz | 5'11" | Orc fighter; cornrows, studded leather, two shortswords |
| 4 | Finn Barrellor | dukemockingbird | 5'11" | Young slim wizard; strawberry-blond, brown and orange cloak, staff, burrowing owl |
| 5 | Eddwarn Celas | James_Bonnell | 5'10" | Wiry half-elf druid; curly blond, leather armor, green cloak with tree clasp, bow, rapier, ferret |
| 6 | Halden Lorithan | DamonSalatore | 5'9" | Young cleric; dark hair, plate under a cream tabard, mace |
| 7 | Wimble Scheppen | Iamheck | 3'4" | Forest gnome warlock; white hair, red-brown cap, rune coat, fancy bow |
| – | Ulfraerr | gruevyhat | 6'2" | Barbarian-warlock in a wolf-pelt hood. **Not in the line-ups**, at the player's request; sheet only |

The full look text for each character is in `characters.json` under `characters.<name>.look`. Paste it into prompts word for word: it's the wording that got the approved results.

## Recipes that worked

### A new still with some of the party (Codex imagegen, no API spend)

```bash
codex exec -m gpt-6-astra -s workspace-write --skip-git-repo-check -C <outdir> --add-dir /Users/gvh/Development/greyhawk "<prompt>"
```

- **Reference images, at most 5:**
  1. `style/zombie_battle.jpg`, labelled "STYLE reference only."
  2. The `crops/<name>.png` for each character in the shot.
  3. `group/lineup.png` when there are two or more characters, labelled "party height chart: keep their relative heights exactly."
- **More than 5 characters:** pack the sheets into a 2×2 grid image first (see `codex_round.py lineup()` in the session folder).
- **Prompt:** say what each numbered image is, paste each character's `look` text, and end with: "Anatomically correct adult proportions (heads about one-eighth of standing height), natural 50mm lens, no extra characters, no text or watermarks."

### Changing one character without touching the others

Codex redraws the whole image every time. Composite the edit back so approved characters stay pixel-identical:

1. Edit with Codex.
2. Take the pixel difference against the original, limited to that character's bounding box.
3. Grow the difference with `MaxFilter(9)`, then `GaussianBlur(3)`.
4. Merge with `Image.composite(new, old, mask)`.

That's how the new Finn and Eddwarn went into the line-ups. To swap a face back in, paste the approved face from `lineup.png` with a soft mask, color-matched to the scene. That's how Serethe was fixed in the Suspects image.

### Scenes where heights must be right

Don't ask for a fresh composition and hope; models ignore height instructions. Start from `group/lineup.png` and **edit** it into the scene, saying "keep every character's position, size and head height and the height lines exactly." Then measure: feet at y=833, 100 px per foot.

### Video (Grok Imagine image-to-video)

Make a first frame with the still recipe above, then animate it. The scripts are in `data/sessions/2026-11-14/video/grok-rebuild/`:
- `frames.py` makes the first frames.
- `render.py` renders on fal.ai, at about $0.01 per second, when the fal balance allows.
- `render_openrouter.py` renders on OpenRouter as the fallback, at about $0.031 per second.

In the motion prompt, name which character does what by **appearance and position** ("the tall silver-haired woman at center-right"); Grok mixes people up when you use names alone. For a clip to post to Discord, keep it under 10 MB with a two-pass encode.

## Known pitfalls

- **Serethe:** models make her gaunt or masculine, and turn her plate armor into "metal skin." Ask explicitly for real articulated plates and her face from `crops/serethe.png`. Loose hair, no braids.
- **Burtha:** the face drifts narrow or bulbous, the body masculine. Her sheet face is the approved one.
- **Halden:** comes out goofy when asked to look embarrassed; ask for "dignified, quietly mortified." The table says his god is **Delleb** (symbol: phoenix-feather quill or open book). The sun-star on his tabard isn't accurate yet.
- **Eddwarn:** some takes read as stoned or dim-witted; ask for "bright, intelligent eyes." Ears only modestly pointed.
- **Finn:** keep him slim (Halden's frame, not Talon's). No sun emblem, which makes him read as a paladin. The owl should look painted in, not pasted on.
- **Wimble:** keep him an adult gnome, realistic rather than cartoonish, with no magic smoke.
- **Real people:** James modelled Eddwarn's body on an archery YouTuber. Describe the build in words; don't use photos of the real person as references.
