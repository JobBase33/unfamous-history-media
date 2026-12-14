#!/usr/bin/env python3
"""Rebuild the dashboard's file list from the video folders in this repo.

Run after adding or changing a videoN/ folder or media.json:
    python3 dashboard/build_files.py
It rewrites the <script id="files"> block in dashboard/index.html. Then
republish dashboard/index.html to the Posting HQ artifact (see README.md).
"""
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'dashboard', 'index.html')
RAW = 'https://raw.githubusercontent.com/JobBase33/unfamous-history-media/main/'

# Short names for each video series (folder -> label). New folders fall back to the kit title.
NAMES = {'video1': 'Ordinary day in Rome', 'video2': 'Gladiator', 'video3': 'Ice Age hunter'}
# Titles for videos whose folder has no UPLOAD_KIT.md.
LONG_TITLES = {'video1': 'What an Ordinary Day in Ancient Rome Was Really Like'}
# Hand-written caption matchers (regex) and hooks, keyed by repo path. New files get
# their hook from the kit's Shorts table and are matched on the hook's words.
OVERRIDE = {
 'video1/main.mp4': (None, r'ordinary day in ancient rome'),
 'video1/shorts/01_most_romans.mp4': ("Most Romans weren't emperors. Meet Marcus", r"marcus|weren'?t emperors|ordinary workers"),
 'video1/shorts/02_pee_laundry.mp4': ('Romans washed clothes with urine', r'urine|laundr|fullonica'),
 'video1/shorts/03_garum.mp4': ('Garum, the fish sauce', r'garum|fermented fish'),
 'video1/shorts/04_grain_dole.mp4': ('The free grain dole', r'grain dole|free grain|free food|\bdole\b'),
 'video1/shorts/05_no_soap.mp4': ('Romans had no soap', r'\bsoap\b|strigil'),
 'video1/shorts/06_rigged_dinner.mp4': ('The rigged dinner party', r'rigged|dinner'),
 'video1/shorts/07_vomitorium.mp4': ('The vomitorium myth', r'vomitor'),
 'video1/shorts/08_roman_night.mp4': ('A Roman night', r'roman night|rome at night|all night|deliveries'),
 'video2/A_Day_in_the_Life_of_a_Gladiator.mp4': (None, r'day as a roman gladiator|gladiator was really like'),
 'video2/shorts/01_thumbs_myth.mp4': (None, r'thumbs?'),
 'video2/shorts/02_referees.mp4': (None, r'referee'),
 'video2/shorts/03_barley_men.mp4': (None, r'barley|gladiator diet|hordearii'),
 'video2/shorts/04_mismatch.mp4': (None, r'mismatch'),
 'video2/shorts/05_the_oath.mp4': (None, r'volunteer|\boath\b'),
 'video2/shorts/06_did_they_die.mp4': (None, r'die in the arena|gladiators die|did they die'),
 'video2/shorts/07_gladiator_blood.mp4': (None, r'gladiator blood|drank.*blood'),
 'video2/shorts/08_morning_show.mp4': (None, r'morning'),
 'video3/A_Day_in_the_Life_of_an_Ice_Age_Hunter.mp4': (None, r'caveman.*really like|ice age hunter|18,?000 years ago'),
 'video3/shorts/01_mammoth_house.mp4': (None, r'mammoth.?bone|house.*mammoth'),
 'video3/shorts/02_not_caves.mp4': (None, r'live in caves|cavemen didn'),
 'video3/shorts/03_bone_fire.mp4': (None, r'burn(ed|t)? bones|bone fire|bones for fuel'),
 'video3/shorts/04_needles.mp4': (None, r'needle'),
 'video3/shorts/05_flour.mp4': (None, r'flour'),
 'video3/shorts/06_puppy.mp4': (None, r'puppy'),
 'video3/shorts/07_cave_art.mp4': (None, r'deep caves|cave art|cave paint'),
 'video3/shorts/08_die_at_30.mp4': (None, r'die at 30'),
}

def dur(p):
    try:
        out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                             capture_output=True, text=True, timeout=60).stdout.strip()
        return round(float(out))
    except Exception:
        return 0

def kit(folder):
    path = os.path.join(ROOT, folder, 'UPLOAD_KIT.md')
    if not os.path.exists(path):
        return None, {}
    text = open(path, encoding='utf-8').read()
    m = re.search(r'^### Title[^\n]*\n1\. \*\*(.+?)\*\*', text, re.M)
    title = m.group(1) if m else None
    hooks = {}
    for row in re.finditer(r'^\| *\d+ *\| *`([^`]+)` *\|[^|]*\| *([^|]+?) *\|', text, re.M):
        hooks[os.path.basename(row.group(1))] = row.group(2).strip()
    return title, hooks

def apply_media(items):
    """Use media.json (kept by the video-making session) for titles, descriptions,
    lengths, YouTube links and known posts. Files it doesn't list keep the scanned values."""
    path = os.path.join(ROOT, 'media.json')
    if not os.path.exists(path):
        return items
    media = json.load(open(path, encoding='utf-8'))
    by = {}
    for v in media.get('videos', []):
        lg = v.get('long') or {}
        if lg.get('path'):
            by[lg['path']] = dict(t=lg.get('title'), sec=lg.get('seconds'), posted=lg.get('posted'), yt=lg.get('youtube'), desc=None, name=v.get('name'))
        for sh in v.get('shorts', []):
            by[sh.get('file')] = dict(t=sh.get('title'), sec=sh.get('seconds'), posted=sh.get('posted'), desc=sh.get('description'), name=v.get('name'))
    for it in items:
        m = by.get(it['path'])
        if not m:
            continue
        if m['t']: it['t'] = m['t']
        if m['name']: it['v'] = m['name']
        if m['sec']: it['dur'] = round(m['sec'])
        if m['desc']: it['desc'] = m['desc']
        if m.get('yt'): it['yt'] = m['yt']
        if m['posted']: it['posted'] = m['posted']
    return items

# Standalone Shorts (shorts_v3/, listed in media.json as standalone_shorts) replace the
# older cut-downs on the same topic (REPLACES); once the old one
# isn't posted anywhere it drops off the list. Match keys: the new title, plus a phrase from
# the voiceover so a renamed upload is still found.
GROUP = {'r': ('video1', 'Rome'), 'g': ('video2', 'Gladiators'), 'i': ('video3', 'Ice Age')}
# Which older Short each new one replaces (same topic). New Shorts not listed replace nothing.
REPLACES = {
 "n_r1_laundry": "v1s2",
 "n_r2_garum": "v1s3",
 "n_r3_grain": "v1s4",
 "n_r4_soap": "v1s5",
 "n_r5_dinner": "v1s6",
 "n_r6_vomitorium": "v1s7",
 "n_r7_night": "v1s8",
 "n_g1_thumbs": "v2s1",
 "n_g2_referees": "v2s2",
 "n_g3_barley": "v2s3",
 "n_g4_mismatch": "v2s4",
 "n_g5_volunteers": "v2s5",
 "n_g6_survival": "v2s6",
 "n_g7_blood": "v2s7",
 "n_g8_morning": "v2s8",
 "n_i1_house": "v3s1",
 "n_i2_caves": "v3s2",
 "n_i3_bonefire": "v3s3",
 "n_i4_needles": "v3s4",
 "n_i5_flour": "v3s5",
 "n_i6_puppy": "v3s6",
 "n_i7_caveart": "v3s7",
 "n_i8_age30": "v3s8"
}
STANDALONE_K = {
 "n_r1_laundry": "romans washed their clothes in pee|ammonia did the work",
 "n_r2_garum": "rome's favourite sauce was rotten fish|smelly grandpa",
 "n_r3_grain": "rome's free bread wasn't bread|30 kg of grain",
 "n_r4_soap": "romans bathed every day without soap|dirt and all, with a strigil",
 "n_r5_dinner": "the catch at a roman dinner party|lesser guests",
 "n_r6_vomitorium": "what a vomitorium really was|spewed' crowds",
 "n_r7_night": "ancient rome was loudest at night|dying from lack of sleep",
 "n_r8_kitchen": "most romans never had a kitchen|ran on street food",
 "n_g1_thumbs": "thumbs down meant death\\? there's no proof|which way the thumb turned",
 "n_g2_referees": "gladiator fights to the death had referees|summa rudis",
 "n_g3_barley": "gladiators were nicknamed after porridge|grain\\-and\\-bean diet",
 "n_g4_mismatch": "gladiator fights were mismatches on purpose|opposite styles on purpose",
 "n_g5_volunteers": "why free men chose to be gladiators|signing fee",
 "n_g6_survival": "most gladiator fights didn't end in death|dead one could cost",
 "n_g7_blood": "romans drank gladiator blood as medicine|it didn't work",
 "n_g8_morning": "gladiators weren't the morning show|afternoon headline act",
 "n_i1_house": "an ice age house made of mammoths|long\\-dead mammoths",
 "n_i2_caves": "cavemen didn't live in caves|where their stuff survived",
 "n_i3_bonefire": "ice age fires without firewood|packed with burnt bone",
 "n_i4_needles": "the tool that beat the ice age|fitted, warm clothes",
 "n_i5_flour": "people made flour before farming existed|ground wild grain into flour",
 "n_i6_puppy": "14,000 years ago, someone saved a puppy|somebody loved that dog",
 "n_i7_caveart": "why ice age people went deep into caves|carried fat lamps",
 "n_i8_age30": "the ice age 'died at 30' myth|high child mortality"
}

def add_standalone(items):
    path = os.path.join(ROOT, 'media.json')
    if not os.path.exists(path):
        return items
    media = json.load(open(path, encoding='utf-8'))
    by_id = {it['id']: it for it in items}
    new = []
    for sh in media.get('standalone_shorts', []):
        rel = sh.get('file') or ''
        base = os.path.basename(rel)[:-4]
        m = re.match(r'([a-z])(\d+)_', base)
        if not m or not os.path.exists(os.path.join(ROOT, rel)):
            continue
        folder, group = GROUP.get(m.group(1), (None, m.group(1)))
        nid = 'n_' + base
        old = by_id.get(REPLACES.get('n_' + base, ''))
        if old is not None:
            old['replacedBy'] = nid
        title = sh.get('title') or base
        it = {'id': nid, 'v': f'{group}: new standalone Shorts', 'parent': sh.get('based_on') or NAMES.get(folder),
              't': title, 'path': rel, 'size': os.path.getsize(os.path.join(ROOT, rel)),
              'dur': round(sh['seconds']) if sh.get('seconds') else dur(os.path.join(ROOT, rel)),
              'k': STANDALONE_K.get(nid) or re.escape(title.lower())}
        if sh.get('description'): it['desc'] = sh['description']
        if sh.get('posted'): it['posted'] = sh['posted']
        new.append(it)
    return new + items

def main():
    folders = sorted([d for d in os.listdir(ROOT) if re.fullmatch(r'video\d+', d)], key=lambda d: int(d[5:]))
    items = []
    for f in folders:
        n = int(f[5:])
        ktitle, hooks = kit(f)
        files = sorted(os.listdir(os.path.join(ROOT, f)))
        mains = [x for x in files if x.endswith('.mp4')]
        extras = [x for x in files if re.search(r'\.(jpg|jpeg|png|srt|md)$', x, re.I)]
        title = ktitle or LONG_TITLES.get(f) or f
        label = NAMES.get(f) or re.sub(r'^What an? (Day as an? |Ordinary Day in )?', '', title).split(' Was ')[0].strip('"')
        for x in mains:
            rel = f'{f}/{x}'
            ov = OVERRIDE.get(rel, (None, None))
            items.append({'id': f'v{n}', 'v': label, 't': title, 'long': 1, 'path': rel,
                          'size': os.path.getsize(os.path.join(ROOT, rel)), 'dur': dur(os.path.join(ROOT, rel)),
                          'k': ov[1], 'extras': [f'{f}/{e}' for e in extras]})
        sdir = os.path.join(ROOT, f, 'shorts')
        if os.path.isdir(sdir):
            for i, x in enumerate(sorted(y for y in os.listdir(sdir) if y.endswith('.mp4')), 1):
                rel = f'{f}/shorts/{x}'
                ov = OVERRIDE.get(rel, (None, None))
                hook = ov[0] or hooks.get(x) or re.sub(r'^\d+_', '', x[:-4]).replace('_', ' ').capitalize()
                hook = hook.replace("'", "'")
                items.append({'id': f'v{n}s{i}', 'v': label, 't': hook, 'path': rel,
                              'size': os.path.getsize(os.path.join(ROOT, rel)), 'dur': dur(os.path.join(ROOT, rel)), 'k': ov[1]})
    items = add_standalone(apply_media(items))
    data = json.dumps({'raw': RAW, 'items': items}, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    page = open(PAGE, encoding='utf-8').read()
    new, count = re.subn(r'(<script id="files" type="application/json">)[\s\S]*?(</script>)',
                         lambda m: m.group(1) + '\n' + data + '\n' + m.group(2), page)
    if count != 1:
        sys.exit('Could not find the <script id="files"> block in dashboard/index.html')
    open(PAGE, 'w', encoding='utf-8').write(new)
    print(f'{len(items)} files from {len(folders)} folders written to dashboard/index.html')

if __name__ == '__main__':
    main()
