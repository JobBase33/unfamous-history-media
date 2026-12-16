"""Video 4 (Medieval knight, Norfolk 1449): shots built from narration anchors.

Low-cost pipeline: 12 images reused from the Shorts + 17 new medium-quality images.
Extra shots are free crops / pans of the same pictures.
cam = (z, z, fx0, fy0, fx1, fy1); equal z > 1 gives a crop that pans from (fx0,fy0) to (fx1,fy1).
"""
import json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(ROOT, "words_f.json")))
AUDIO = {n: f"s{n:02d}_f.mp3" for n in range(13)}


def _norm(s):
    return re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))


def at(n, phrase):
    """Start time (s) of the first occurrence of phrase in scene n, a touch early for the cross-fade."""
    ws = [(_norm(w[0]), w[1]) for w in WORDS[f"s{n:02d}"]]
    ws = [w for w in ws if w[0]]
    toks = [_norm(x) for x in phrase.split() if _norm(x)]
    for i in range(len(ws) - len(toks) + 1):
        if all(ws[i + j][0] == toks[j] for j in range(len(toks))):
            return max(0.0, ws[i][1] - 0.2)
    raise KeyError(f"s{n:02d}: {phrase!r}")


W = (1.0, 1.0, .5, .5, .5, .5)
def pan(a, b, z=1.12, y=.5): return (z, z, a, y, b, y)
def tilt(a, b, z=1.12, x=.5): return (z, z, x, a, x, b)
def spot(x, y, z=1.6, dx=.03, dy=0.0): return (z, z, x - dx, y - dy, x + dx, y + dy)


def sh(img, n, phrase, cam=W, labels=()):
    return dict(ref=img, t=0.0 if phrase is None else at(n, phrase), cam=cam, labels=list(labels))


S = {}
S[0] = [
    sh("k_sheet", 0, None, spot(.5, .5, 1.3, 0, .02), [("the knight of legend", .5, None, "tl", "label")]),
    sh("k_crane", 0, "lowered onto", pan(.35, .55)),
    sh("k_film", 0, "The crane came", pan(.6, .4)),
    sh("k_sheet", 0, "And today", spot(.82, .5, 1.4, 0, .02)),
    sh("h_intro", 0, "This is Sir Hugh", pan(.62, .45), [("Norfolk, England, 1449", .5, None, "tr", "label")]),
    sh("h_intro", 0, "He is not looking", spot(.3, .38, 2.0, .02)),
]
S[1] = [
    sh("k_sheet", 1, None, pan(.45, .55, 1.05), [("a rank, not a job", .6, None, "tl", "label")]),
    sh("k_mount", 1, "It was expensive", pan(.6, .4)),
    sh("k_fine", 1, "So expensive", pan(.35, .5), [("land worth £40 a year: become a knight, or pay a fine", .8, None, "top", "label")]),
    sh("k_fine", 1, "A lot of men", spot(.55, .55, 1.9, .03)),
]
S[2] = [
    sh("h_wash", 2, None, pan(.4, .55)),
    sh("h_stews", 2, "No, medieval", pan(.45, .6), [("London's bathhouses: the \"stews\"", 1.0, None, "tl", "label")]),
    sh("h_mass", 2, "Then: Mass", pan(.65, .45)),
    sh("h_mass", 2, "In the fourteen", spot(.82, .35, 1.7, 0, .03)),
]
S[3] = [
    sh("k_sheet", 3, None, spot(.18, .5, 2.0, 0, .03), [("doublet + hose", 1.5, None, "tl", "label")]),
    sh("k_shoes", 3, "long pointed shoes", pan(.4, .6)),
    sh("k_shoes", 3, "Parliament passed", spot(.55, .8, 1.8, .03), [("Act of Apparel, 1463", .4, None, "tl", "label")]),
    sh("k_shoes", 3, "and men below", spot(.38, .55, 1.6, .03)),
    sh("k_shoes", 3, "Parliament had seen", spot(.72, .3, 2.0, 0, .02)),
    sh("h_pages", 3, "How did Hugh", pan(.16, .17, 3.0, .55), [("page", .4, None, "tl", "label")]),
    sh("h_pages", 3, "learning to ride", pan(.5, .83, 3.0, .55)),
    sh("h_squire", 3, "Then they became", pan(.45, .65), [("squire", .4, None, "tl", "label")]),
    sh("h_squire", 3, "before being knighted", spot(.45, .35, 1.7, .02)),
]
S[4] = [
    sh("h_dinner", 4, None, spot(.5, .3, 1.7, .03)),
    sh("h_dinner", 4, "And today", pan(.4, .6, 1.12, .6), [("fish day", .5, None, "tl", "label")]),
    sh("h_dinner", 4, "Add it up", spot(.2, .75, 1.8, .03), [("about 1/3 of the year", .3, None, "tr", "label")]),
    sh("k_goose", 4, "The writer Gerald", pan(.4, .6), [("Gerald of Wales, 1188", .5, None, "tl", "label")]),
    sh("k_goose", 4, "they grew on", spot(.55, .72, 1.8, .03)),
    sh("k_goose", 4, "So, he wrote", spot(.78, .35, 1.8, 0, .03)),
    sh("k_goose", 4, "Gerald was wrong", spot(.62, .52, 2.2, .02)),
]
S[5] = [
    sh("h_steward", 5, None, pan(.35, .55)),
    sh("h_steward", 5, "collecting rents", spot(.83, .5, 1.8, 0, .03)),
    sh("h_court", 5, "settling disputes", pan(.4, .6), [("manor court", .5, None, "tl", "label")]),
    sh("h_court", 5, "Knights also ran", spot(.5, .3, 1.8, .03), [("Justice of the Peace", .9, None, "tl", "label")]),
    sh("h_parl", 5, "And each county", pan(.35, .55), [("knights of the shire", 1.0, None, "tl", "label")]),
    sh("k_sheet", 5, "So most days", spot(.82, .5, 1.4, 0, .02)),
]
S[6] = [
    sh("h_attack", 6, None, spot(.3, .5, 1.5, .02), [("the Paston Letters", .5, None, "tr", "label")]),
    sh("h_letter", 6, "In fourteen forty-eight", pan(.4, .6), [("Gresham, 1448", .5, None, "tl", "label")]),
    sh("h_letter", 6, "John Paston was away", spot(.3, .55, 1.7, .02)),
    sh("h_letter", 6, "She wrote to him", spot(.35, .2, 2.0, .03)),
    sh("h_letter", 6, "In the same letter", spot(.62, .2, 2.0, .04)),
    sh("h_attack", 6, "In January", pan(.65, .4), [("January 1449", .4, None, "tl", "label")]),
    sh("h_attack", 6, "They broke into", spot(.27, .55, 1.8, .02)),
    sh("k_fine", 6, "It took the Pastons", spot(.8, .45, 1.8, .02)),
]
S[7] = [
    sh("k_sheet", 7, None, spot(.5, .5, 1.3, 0, .03), [("15–25 kg", 2.0, None, "tl", "label")]),
    sh("k_mount", 7, "And because", pan(.4, .6)),
    sh("k_lab", 7, "In twenty eleven", pan(.35, .55), [("Askew et al., 2011", .5, None, "tr", "label")]),
    sh("k_lab", 7, "Moving took", spot(.75, .55, 1.8, .03), [("about 2× the energy", .3, None, "tl", "label")]),
    sh("k_film", 7, "The crane", pan(.4, .6), [("Henry V, 1944", 1.3, None, "tl", "label")]),
]
S[8] = [
    sh("h_pages", 8, None, pan(.16, .17, 3.0, .55)),
    sh("h_joust", 8, "And there were tournaments", pan(.35, .55), [("the tilt", 3.5, None, "tl", "label")]),
    sh("h_joust", 8, "Lances were made", spot(.6, .48, 1.9, .03)),
    sh("h_joust", 8, "A few years later", pan(.55, .35)),
]
S[9] = [
    sh("k_foot", 9, None, pan(.35, .55)),
    sh("k_foot", 9, "At Agincourt", spot(.6, .45, 1.6, .04), [("Agincourt, 1415", .3, None, "tl", "label")]),
    sh("k_foot", 9, "and much of the", spot(.25, .55, 1.7, .03)),
    sh("k_ransom", 9, "And a captured", pan(.6, .4)),
    sh("k_ransom", 9, "The French duke", spot(.35, .5, 1.6, .02), [("Charles of Orléans", .5, None, "tr", "label")]),
    sh("k_ransom", 9, "He wrote poetry", spot(.45, .62, 2.0, .03)),
]
S[10] = [
    sh("h_hawking", 10, None, pan(.25, .55)),
    sh("k_hawks", 10, "A hunting book", W, [("Boke of St Albans, 1486", .5, None, "top", "label")]),
    sh("k_hawks", 10, "An eagle", spot(.17, .45, 2.0, .02), [("emperor: eagle", .2, None, "bl", "label")]),
    sh("k_hawks", 10, "A falcon", spot(.4, .45, 2.0, .02), [("earl: falcon", .2, None, "bl", "label")]),
    sh("k_hawks", 10, "A merlin", spot(.63, .45, 2.0, .02), [("lady: merlin", .2, None, "bl", "label")]),
    sh("k_hawks", 10, "And for a knave", spot(.87, .55, 2.0, .02), [("knave: kestrel", .8, None, "bl", "label")]),
    sh("k_hawks", 10, "It's probably", pan(.45, .55, 1.05)),
]
S[11] = [
    sh("h_supper", 11, None, pan(.35, .6)),
    sh("h_supper", 11, "and, for a lucky", spot(.42, .5, 1.8, .02)),
    sh("k_malory", 11, "The most famous", pan(.4, .55), [("Le Morte d'Arthur", .6, None, "tl", "label")]),
    sh("k_malory", 11, "He wrote much", spot(.4, .55, 1.6, .03)),
    sh("k_malory", 11, "He'd been accused", spot(.88, .35, 1.8, 0, .03)),
    sh("k_malory", 11, "So the great book", spot(.55, .2, 2.0, .03)),
]
S[12] = [
    sh("h_bed", 12, None, pan(.35, .6)),
    sh("h_bed", 12, "Tomorrow", spot(.85, .4, 1.8, 0, .04)),
    sh("h_viking", 12, "If you enjoyed", pan(.4, .6), [("Next time: Hedeby, c. 965", 3.0, None, "top", "label")]),
    sh("h_viking", 12, "They didn't have", spot(.3, .3, 2.0, .02)),
]


def _flatten(shots):
    """No zooms or pans: every shot shows the whole picture, still. Back-to-back shots of the
    same picture become one shot; their labels keep their original start and end times."""
    out = []
    for i, sh_ in enumerate(shots):
        end = shots[i + 1]["t"] if i + 1 < len(shots) else None
        labs = []
        for text, lt, until, pos, style in sh_["labels"]:
            a = sh_["t"] + lt
            b = sh_["t"] + until if until is not None else end
            labs.append((text, a, b, pos, style))
        if out and out[-1]["ref"] == sh_["ref"]:
            out[-1]["_labs"] += labs
        else:
            out.append(dict(ref=sh_["ref"], t=sh_["t"], cam=W, _labs=labs))
    for o in out:
        o["labels"] = [(tx, a - o["t"], None if b is None else b - o["t"], pos, st)
                       for tx, a, b, pos, st in o.pop("_labs")]
    return out


S = {n: _flatten(v) for n, v in S.items()}

if __name__ == "__main__":
    for n in S:
        print(n, [(s["ref"], round(s["t"], 1)) for s in S[n]])
