# Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Single WAiNK spots (Save Garage feature module, the Completion tab's Experiments; GitHub #505, Chockfreak): mark one
sculpture, landmark or curiosity as scanned, by name, with its map marker. Experimental: two spots tried on an Xbox, not
tested on a PS5; only with choice {'experimental': True}.

WHAT THE GAME DOES FOR ONE SCAN (an Xbox story save, December 2026: each spot scanned in the game, autosaves compared)
  * its entry in the 146 scan family (collectibles2.SCAN146) becomes (save time, 5);
  * one bit is set in the 122-bit map discovery record a452f0bf (discovery.py);
  * the 100% checklist's WAiNK line (totalprogressmade wainklocations) goes up by 1, and stops at 100: 88 and 15 more
    scans gave 100.
  The 100% figure follows, as for every Completion part (savedit.COMPLETION_PARTS).

HOW SURE THE NUMBERS ARE
  * Scan numbers: read from the scan entries' own times. Landmarks 11, 24 and 25 (scans 001, 026 and 008) were scanned
    weeks before: that they are these three is sure, which is which comes from the order they were remembered in.
  * Map bits: 13 were seen on their own, one scan between two saves (ten sculptures, Sahara Arena, Promotional Sand
    Vehicles, Big Entrance). The rest were scanned in batches and paired by order: within a kind, the bits follow the scan
    numbers. Big Entrance (bit 58) is the one exception seen.
  * A PS5 save the game wrote (read only, December 2026) agrees: its 12 scanned spots of these kinds have exactly their 12
    bits, its other 3 bits are in 89-121 with the underwater line at 3, and with 2 No Flusher tags its WAiNK line is 14.
  * Bits: curiosities 0-33 and 58, landmarks the rest of 34-65, sculptures 66-88. 89-121 are left, as many as there are
    underwater discoveries; they aren't written here.

WHAT IT LEAVES ALONE
  * The billboards and the No Flusher tags: they set no bit in this record, and a swept one stays unscanned in the game
    (#242), so they keep a state somewhere else.
  * Spots already found, and entries in any other state.
  * The whole edit until the story is complete, as collectibles2 does for the family (scan_gate, mission_scans).
  * The record's last bit: how the game ends this category has not been seen, so an edit that would fill it is refused.

RISK: experimental. Chockfreak loaded a save with two spots picked (005 and 135) on an Xbox: WAiNK and the map showed both
as scanned, and the game's next save kept them (#505). Not tested on a PS5, nor with many spots at once.
"""
import collectibles2 as c2
import discovery
import featurelib as fl

FEATURE = 'waink'
MAP = 0xa452f0bf                                   # the map discovery record of the scans
MAP_BITS = 122
LINE, LINE_MAX = 'wainklocations', 100.0           # the 100% checklist's WAiNK line, where the game stops it

# (number in the game's own list, name, scan number in SCAN146, bit in MAP)
SCULPTURES = (
    (1, 'Leonida Snow', 24, 68), (2, 'Gimme All Your Oil', 137, 87), (3, 'Flam Gummies', 81, 80),
    (4, 'Grassrivers Visitor Center Statue', 39, 71), (5, 'Junkyard T-Rex', 43, 72),
    (6, 'Fatal Incursion Plaque', 55, 73), (7, 'TriAngler Sculpture', 58, 74), (8, 'Chariot to Valhalla', 60, 76),
    (9, 'Monument of Leonida', 59, 75), (10, 'Mother Rushwood', 61, 77), (11, 'Large Lure', 5, 66),
    (12, 'Catalan Blvd Garden', 76, 78), (13, 'Colossus', 77, 79), (14, 'Blanco Memorial', 97, 81),
    (15, 'Buckskin Swamp Totem', 107, 83), (16, 'Pixel Fountain', 37, 70), (17, 'Thrillbilly Mascot', 110, 84),
    (18, 'The Grand Turkey of Capri', 116, 85), (19, 'Neptune Rises', 20, 67),
    (20, 'Vice Museum of Art Sculpture', 32, 69), (21, 'The Wonder Whale', 139, 88),
    (22, 'Princess Robot Bubblegum Statue', 106, 82), (23, 'Monument of Leonidan Supremacy', 136, 86),
)
LANDMARKS = (
    (1, 'Old Goliath', 4, 36), (2, 'Vice City Sign', 135, 62), (3, 'Bonanza Giant', 34, 48),
    (4, 'Bobcat Key Experimental Home', 21, 44), (5, 'Lawton Co. Paper Mill', 75, 54),
    (6, "Farmer Scrumpy's Apple Orchard", 6, 37), (7, "IAA's Friends of Freedom", 45, 50),
    (8, 'Unidentified Building', 12, 41), (9, 'Thicc Herbie', 19, 43), (10, 'Riquezas Keys Radome', 82, 56),
    (11, 'Gellhorn Fun Fair', 1, 34), (12, 'Downtown Periscope', 78, 55), (13, 'St. Lucia Lighthouse', 54, 51),
    (14, 'Sky Ride', 38, 49), (15, 'Pelican Valley Observation Tower', 62, 52), (16, "Outlaw's Cabin", 74, 53),
    (17, 'Belpoint Lighthouse', 10, 40), (18, 'Kalaga Lookout', 83, 57), (19, 'Grayson Cairns', 105, 59),
    (20, 'Hoffman Observatory', 3, 35), (21, 'Dock Ring', 30, 47), (22, 'Grayson Assembly', 23, 45),
    (23, 'Wild Hog Point Radar Base', 138, 63), (24, "Howe Dairy Farm's Big Udder", 26, 46),
    (25, 'Badger R&D Tower', 8, 39), (26, 'Aqua Stadium', 7, 38), (27, "Tucker's Citrus Farms Water Tower", 111, 60),
    (28, 'Sahara Arena', 14, 42), (29, 'Fleeca Field', 117, 61), (30, 'Tallaloko Amphitheater', 146, 65),
    (31, 'Courtland Park Stadium', 140, 64),
)
CURIOSITIES = (
    (1, 'Hovercraft Crash', 2, 0), (2, 'Wreck of the Meerwunder', 9, 1), (3, 'Anti Sugar Residence', 11, 2),
    (4, 'Derelict Spy Vessel', 13, 3), (5, 'Camp Moonflower', 22, 4), (6, 'Dead Sharks', 27, 5),
    (7, 'Fossilized Prints', 28, 6), (8, 'Beach Party Site', 31, 8), (9, 'Fairy Lane', 33, 9),
    (10, 'Mermaid Display', 35, 10), (11, 'Imperial Spanish Ruins', 36, 11), (12, 'Intriguing Substance', 40, 12),
    (13, 'Halloween House', 41, 13), (14, 'Christmas House', 42, 14), (15, 'Dino Golf', 29, 7),
    (16, 'NoFlusher Homestead', 44, 15), (17, 'Deserted Home', 53, 16), (18, 'Lovers Lookout', 57, 17),
    (19, 'Pet Cemetery', 79, 18), (20, 'Desert Island Piano', 80, 19), (21, 'Promotional Sand Vehicles', 84, 20),
    (22, 'Belville Topiary', 85, 21), (23, 'Abismo Key Carcass', 86, 22), (24, 'Wetman Bay Carcass', 87, 23),
    (25, 'Goose Key Carcass', 90, 24), (26, 'C0-B8 Engine', 93, 25), (27, 'C0-B8 Debris', 94, 26),
    (28, 'C0-B8 Fairing', 95, 27), (29, 'Big Entrance', 96, 58), (30, 'Fingerpost', 98, 28),
    (31, 'Spaceship House', 104, 29), (32, 'Vibrant Pond', 108, 30), (33, 'Unidentified Animal Pen (UAP)', 112, 31),
    (34, 'Selkie Hole', 118, 33), (35, 'Plunge Masters Deep Sea Chalet', 114, 32),
)
KINDS = (('sculptures', 'Sculptures', SCULPTURES), ('landmarks', 'Landmarks', LANDMARKS), ('curiosities', 'Curiosities', CURIOSITIES))
SPOTS = {'%03d' % scan: (kind, n, name, scan, bit) for kind, _, rows in KINDS for n, name, scan, bit in rows}


def _record(s):
    """The map record of the scans, or None where the save has none yet (it comes with the first scan in the game)."""
    if not any(e[0] == discovery.SEC for e in s.ents):
        return None
    _, recs = discovery._state(s.text(discovery.SEC))
    rec = recs.get(MAP)
    if rec and (rec['bits'] != MAP_BITS or len(rec['words']) != (MAP_BITS + 31) // 32):
        raise fl.FeatureError('layout_changed')
    return rec


def _entry(tabs, scan):
    ps = tabs['U']['pos'].get(c2.SCAN146[scan - 1] & fl.M32)
    if not ps:
        raise fl.FeatureError('layout_changed')
    return c2._entry(tabs, 'U', ps[0])


def read(b):
    """The single WAiNK spots of this save (GET /api/completion's 'waink'): each kind with its spots and their state
    (found, todo, other), and what the edit waits for: 'story', 'first_scan' or None."""
    s = fl.Save(b)
    tabs = c2._tables(s.text(c2.SEC))
    gate = c2.scan_gate(tabs, fl.Stats(s.text(fl.STATS)))
    kinds = []
    for key, label, rows in KINDS:
        spots = []
        for n, name, scan, _ in rows:
            e = _entry(tabs, scan)
            spots.append({'id': '%03d' % scan, 'n': n, 'name': name,
                          'state': 'found' if e[1] in (c2.DONE, c2.RETURNED) else 'other' if any(e) else 'todo'})
        kinds.append({'key': key, 'label': label, 'found': sum(x['state'] == 'found' for x in spots), 'spots': spots})
    waits = 'story' if not gate['open'] else 'first_scan' if _record(s) is None else None
    return {'feature': FEATURE, 'kinds': kinds, 'waitingFor': waits, 'risk': 'experimental'}


def apply(b, choice):
    """choice: {'experimental': True, 'spots': ['005', ...]} (ids from read). -> (new bytes, log). Refusals: bad_request,
    experimental_off, mission_scans, waink_first_scan, waink_last_spot, layout_changed."""
    if not isinstance(choice, dict) or set(choice) - {'experimental', 'spots'} or not isinstance(choice.get('spots') or [], list) \
            or any(not isinstance(x, str) or x not in SPOTS for x in choice.get('spots') or []):
        raise fl.FeatureError('bad_request')
    picks = [SPOTS[x] for x in dict.fromkeys(choice.get('spots') or [])]
    if not picks:
        return b, []
    if choice.get('experimental') is not True:
        raise fl.FeatureError('experimental_off', 'single WAiNK spots are experimental')
    s = fl.Save(b)
    t = s.text(c2.SEC)
    tabs = c2._tables(t)
    st = fl.Stats(s.text(fl.STATS))
    if not c2.scan_gate(tabs, st)['open']:
        raise fl.FeatureError('mission_scans')
    new = [p for p in picks if not any(_entry(tabs, p[3]))]
    if not new:
        return b, []
    rec = _record(s)
    if rec is None:
        raise fl.FeatureError('waink_first_scan')
    words = list(rec['words'])
    for _, _, _, _, bit in new:
        words[bit // 32] |= 1 << (bit % 32)
    if sum(bin(w).count('1') for w in words) >= MAP_BITS:
        raise fl.FeatureError('waink_last_spot')
    edits, log = {}, []
    c2._mark(tabs, 'U', [('%03d' % p[3], c2.SCAN146[p[3] - 1]) for p in new],
             {c2.K_TIME: c2._save_time(s), c2.K_FLAGS: c2.DONE}, edits, log, FEATURE)
    s.set_text(c2.SEC, c2._write(t, tabs, edits))
    d = s.text(discovery.SEC)
    (a, z), _ = fl.typed_values(d, rec['bits_obj'])
    s.set_text(discovery.SEC, d[:a] + b','.join(b'"0x%08X"' % w for w in words) + d[z:])
    line = st.value(c2.TP, LINE)
    if line is None:
        raise fl.FeatureError('layout_changed')
    st.set(c2.TP, LINE, max(float(line), min(LINE_MAX, float(line) + len(new))), 'WAiNK locations scanned')
    text, stat_log = st.apply()
    s.set_text(fl.STATS, text)
    log += [{'what': 'waink_spot', 'label': 'WAiNK: ' + name, 'kind': kind, 'id': '%03d' % scan, 'from': 'not scanned',
             'to': 'scanned', 'experimental': True} for kind, _, name, scan, _ in new]
    return s.build(), log + stat_log
