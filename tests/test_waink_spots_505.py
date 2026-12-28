"""Single WAiNK spots (engine/waink.py, GitHub #505): a sculpture, landmark or curiosity marked scanned by name, the way
the game records one scan: its entry in the 146 scan family, its bit in the map record a452f0bf and the WAiNK line."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # synth.py, when run on its own

import unittest

import synth
import checklist
import collectibles2 as K
import discovery as D
import featurelib as fl
import savedit
import test_collectibles2_kenton as base
import test_scan_map_242 as T242
import waink as W

ROOT = pathlib.Path(__file__).resolve().parents[1]


def save(line=3.0, story=100.0, bits=(90, 91, 92), scanned=(46,), discovery=True):
    """A save with the underwater bits and one scan the game made, and the WAiNK line at line."""
    unique = {K.SCAN146[n - 1]: (1795833664, K.DONE) for n in scanned}
    b = base.save(unique=unique, story_pct=story)
    s = fl.Save(b)
    st = fl.Stats(s.text(fl.STATS))
    st.set(K.TP, W.LINE, line, 'test')
    s.set_text(fl.STATS, st.apply()[0])
    b = s.build()
    if not discovery:
        return b
    rec = T242.record(W.MAP, W.MAP_BITS, 0)
    words = [0] * 4
    for i in bits:
        words[i // 32] |= 1 << (i % 32)
    rec[D.K_BITS]['$data'] = ['0x%08X' % w for w in words]
    disc = synth.code_section(D.SEC, {D.K_DISCOVERED: [], D.K_RECORDS: [T242.record(0x11111111, 5, 2), rec]})
    return synth.container(list(synth.sections(b).items()) + [(D.SEC, disc)])


def bits(b):
    w = D._state(fl.Save(b).text(D.SEC))[1][W.MAP]['words']
    return {i for i in range(W.MAP_BITS) if w[i // 32] >> (i % 32) & 1}


def scans(b):
    tabs = K._tables(fl.Save(b).text(K.SEC))
    return {n: K._entry(tabs, 'U', tabs['U']['pos'][k & fl.M32][0]) for n, k in enumerate(K.SCAN146, 1)}


def stat(b, q):
    return fl.Stats(fl.Save(b).text(fl.STATS)).value(K.TP, q)


def pick(*ids):
    return {'experimental': True, 'spots': list(ids)}


class Table(unittest.TestCase):
    def test_every_spot_has_its_own_number_scan_and_bit(self):
        self.assertEqual([len(rows) for _, _, rows in W.KINDS], [23, 31, 35])
        for _, _, rows in W.KINDS:
            self.assertEqual([r[0] for r in rows], list(range(1, len(rows) + 1)))
        rows = [r for _, _, x in W.KINDS for r in x]
        for col in (1, 2, 3):
            self.assertEqual(len({r[col] for r in rows}), 89)

    def test_the_bits_of_each_kind(self):
        got = {k: {r[3] for r in rows} for k, _, rows in W.KINDS}
        self.assertEqual(got['sculptures'], set(range(66, 89)))
        self.assertEqual(got['landmarks'], set(range(34, 66)) - {58})
        self.assertEqual(got['curiosities'], set(range(34)) | {58})

    def test_the_bits_follow_the_scan_numbers_but_for_big_entrance(self):
        for _, _, rows in W.KINDS:
            r = sorted((x for x in rows if x[1] != 'Big Entrance'), key=lambda x: x[2])
            self.assertEqual([x[3] for x in r], sorted(x[3] for x in r))


class Apply(unittest.TestCase):
    def test_marks_only_the_spots_picked(self):
        b = save()
        out, log = W.apply(b, pick('005', '135', '096'))                # Large Lure, Vice City Sign, Big Entrance
        was, now = scans(b), scans(out)
        self.assertEqual({n for n in now if now[n] != was[n]}, {5, 96, 135})
        for n in (5, 96, 135):
            self.assertEqual(tuple(now[n]), (base.SAVE_TIME, K.DONE))
        self.assertEqual(bits(out) - bits(b), {66, 62, 58})
        self.assertLessEqual(bits(b), bits(out))
        self.assertEqual(stat(out, W.LINE), 6.0)
        self.assertEqual(sorted(x['label'] for x in log if x['what'] == 'waink_spot'),
                         ['WAiNK: Big Entrance', 'WAiNK: Large Lure', 'WAiNK: Vice City Sign'])

    def test_nothing_else_in_the_save_changes(self):
        b = save()
        out, _ = W.apply(b, pick('005'))
        a, z = synth.sections(b), synth.sections(out)
        self.assertEqual(list(a), list(z))
        self.assertEqual({k for k in a if a[k] != z[k]}, {K.SEC, D.SEC, fl.STATS})
        self.assertEqual(D._state(fl.Save(b).text(D.SEC))[1][0x11111111]['words'], D._state(fl.Save(out).text(D.SEC))[1][0x11111111]['words'])

    def test_every_spot_at_once(self):
        b = save(line=2.0)                                              # Pick all: all 89, and nothing outside them
        out, _ = W.apply(b, pick(*W.SPOTS))
        was, now = scans(b), scans(out)
        self.assertEqual({n for n in now if now[n] != was[n]}, {int(i) for i in W.SPOTS})
        self.assertEqual(bits(out), set(range(89)) | bits(b))
        self.assertEqual(stat(out, W.LINE), 91.0)

    def test_a_second_run_changes_nothing(self):
        out, _ = W.apply(save(), pick('005'))
        self.assertEqual(W.apply(out, pick('005')), (out, []))

    def test_the_line_stops_at_100_as_in_the_game(self):
        self.assertEqual(stat(W.apply(save(line=99.0), pick('005', '135'))[0], W.LINE), 100.0)
        self.assertEqual(stat(W.apply(save(line=108.0), pick('005'))[0], W.LINE), 108.0)      # an older edit's value is never lowered

    def test_refusals(self):
        def code(b, c):
            with self.assertRaises(fl.FeatureError) as e:
                W.apply(b, c)
            return str(e.exception)
        b = save()
        self.assertEqual(code(b, {'spots': ['005']}), 'experimental_off')
        self.assertEqual(code(save(story=99.0), pick('005')), 'mission_scans')
        self.assertEqual(code(save(discovery=False), pick('005')), 'waink_first_scan')
        self.assertEqual(code(save(bits=set(range(122)) - {66}), pick('005')), 'waink_last_spot')
        for bad in (pick('120'), pick('015'), pick('046'), pick(5), {'experimental': True, 'spots': 'all'}, {'all': True}, []):
            self.assertEqual(code(b, bad), 'bad_request')                # a tag, a billboard, an underwater spot, ...

    def test_through_savedit_works_the_overall_figure_out_again(self):
        b = save()
        out, log = savedit.apply(b, {'completion': {'waink': pick('005')}})
        self.assertIn('waink', savedit.COMPLETION_PARTS)
        self.assertTrue(any(x.get('step') == 'waink_spot' for x in log))
        want = checklist.apply(W.apply(b, pick('005'))[0], {'overall': 'recompute'})[0]
        self.assertEqual(stat(out, 0), stat(want, 0))
        self.assertGreater(stat(out, 0), stat(b, 0))

    def test_with_the_whole_scan_family_picked_too_the_spots_keep_their_map_markers(self):
        # the family's pick marks every scan entry and no map bit: run first, it left the single spots nothing to do
        family = {'categories': ['scantargets'], 'experimental': ['scantargets']}
        b = save()
        out, log = savedit.apply(b, {'completion': {'collectibles': family, 'waink': pick('005', '135')}})
        self.assertEqual(bits(out) - bits(b), {66, 62})
        self.assertTrue(all(e[1] == K.DONE for e in scans(out).values()))
        self.assertEqual((stat(out, W.LINE), stat(out, checklist.BY_KEY['underwater']['qual'])), (100.0, 100.0))
        self.assertEqual(sum(x.get('step') == 'waink_spot' for x in log), 2)


class Read(unittest.TestCase):
    def test_states(self):
        r = W.read(W.apply(save(), pick('005'))[0])
        self.assertIsNone(r['waitingFor'])
        self.assertEqual([(k['key'], k['found'], len(k['spots'])) for k in r['kinds']], [('sculptures', 1, 23), ('landmarks', 0, 31), ('curiosities', 0, 35)])
        self.assertEqual(next(x for x in r['kinds'][0]['spots'] if x['id'] == '005'), {'id': '005', 'n': 11, 'name': 'Large Lure', 'state': 'found'})

    def test_what_it_waits_for(self):
        self.assertEqual(W.read(save(story=50.0))['waitingFor'], 'story')
        self.assertEqual(W.read(save(discovery=False))['waitingFor'], 'first_scan')


class Page(unittest.TestCase):
    def test_wired_in(self):
        js = (ROOT / 'ui' / 'app.js').read_text(encoding='utf-8')
        for s in ("cp3Fold('compWaink'", 'data-act="waink-pick"', "if (a === 'waink-pick' || a === 'waink-all')", 'data-act="waink-all"', "'completion.waink': 'Single WAiNK spots'",
                  'd.waink = {experimental: true, spots}', 'if (!b.checked && draftOf(S.slot).completion.waink)',
                  'c.sidemissions || c.waink?.spots?.length ||',               # the summary doesn't say "Nothing picked yet"
                  'save_waink_first_scan:', 'save_waink_last_spot:'):
            self.assertIn(s, js)
        app = (ROOT / 'engine' / 'app.py').read_text(encoding='utf-8')
        self.assertIn("('waink', lambda: waink.read(b))", app)


if __name__ == '__main__':
    unittest.main()
