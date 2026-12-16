#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Synthetic checks for the cited witness records extension; no source lemma appears."""
import importlib.util
from pathlib import Path
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'tools/extend-latin-cited-witness-records.py'
spec = importlib.util.spec_from_file_location('m', SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
bare = m.measures().bare


def reading(lemma, stem, tense, mood, person=0, number=0, ending='', preverb=''):
    return {'lemma': lemma, 'preverb': preverb, 'stem': stem, 'tense': tense, 'mood': mood, 'person': person,
            'number': number, 'ending': ending}


def article(head=(), quotation=(), elsewhere=()):
    return {'words': {'article_head': set(head), 'latin_quotation': set(quotation), 'elsewhere_in_article': set(elsewhere)},
            'prefixes': set(), 'alternates': set()}


# What the baseline reads: present, perfect and supine stems of one lemma, a derivation, a whole word.
BASE = {
    'zadfert': [reading('zaffero', 'zadfer', 1, 4, 3, 1, 'it')],
    'zadtuli': [reading('zaffero', 'zadtul', 5, 4, 1, 1, 'i_')],
    'zadtulit': [reading('zaffero', 'zadtul', 5, 4, 3, 1, 'it')],
    'zadlatus': [reading('zaffero', 'zadlat', 5, 7, 0, 1, 'us')],
    'zadlati': [reading('zaffero', 'zadlat', 5, 7, 0, 1, 'i_')],
    'zadlaturus': [reading('zaffero', 'zadlat', 3, 7, 0, 1, 'urus')],
    'zadflictabat': [reading('zafflicto', 'zadflictab', 2, 4, 3, 1, 'at')],
    'zfaxit': [reading('zfacio', 'zfaxit', 5, 8, 3, 1, '')],
    'zcomposita': [reading('zcompono', 'zcomposit', 5, 7, 0, 1, 'a', preverb='zcom')],
    'znew': [reading('zlonely', 'znew', 1, 4, 1, 1, 'o_')],
}
WITNESS = {
    b'zaffero': [b':vs:zad-fe^r\tconj3', b':vs:zad-tu^l perfstem', b':vs:zad-la_t pp4', b':vs:zaf-fe^r\tconj3'],
    b'zafflicto': [b':de:zad-flict\tare_vb orth'],
    b'zfacio': [b':vb:zfaxit\tperfstem 3rd sg perf subj act archaic'],
    b'zcompono': [b':vs:zcom-po^si^t\tpp4'],
    b'zlonely': [b':de:zne^w\tare_vb'],
    b'znoarticle': [b':vs:zno\tconj3'],
}
CANDIDATE = (b'zhead \t<itype>x</itype>\n:le:zaffero\n:vs:zaf-fe^r\tconj3\n\t<pos>v. a.</pos>\n'
             b':le:zafflicto\n:de:zaf-flict\tare_vb\n:le:zfacio\n:vs:zfa^c\tconj3_io\n:le:zcompono\n:vs:zcom-po_n\tconj3\n'
             b':le:znoarticle\n:vs:zother\tconj3\ntail \t\n')
ARTICLES = {'zaffero': article(head={'zadtuli'}, quotation={'zadfert', 'zadlaturus'}), 'zafflicto': article(quotation={'zadflictabat'}),
            'zfacio': article(quotation={'zfaxit'}), 'zcompono': article(quotation={'zcomposita'}),
            'zlonely': article(head={'znew'}), 'znoarticle': None}


def run(articles=ARTICLES, base=BASE, candidate_reads=lambda word: [], witness=WITNESS, candidate=CANDIDATE):
    return m.transform(candidate, witness, articles, lambda word: base.get(word, []), candidate_reads)


class Kinds(unittest.TestCase):
    def test_record_kinds(self):
        self.assertEqual([m.kind(r) for r in (b':vs:zx\tconj3', b':vs:zx conj3_io archaic', b':vs:zx perfstem', b':vs:zx\tpp4 orth',
                                              b':de:zx\tare_vb dep', b':vb:zxit\tperfstem 3rd sg', b':vs:zx\tirreg_pp1', b':vs:zx')],
                         ['present', 'present', 'perfect', 'supine', 'derivation', 'word', None, None])

    def test_a_stem_yields_only_the_tenses_and_moods_of_its_kind(self):
        perfect, supine, future_participle = reading('l', 's', 5, 4), reading('l', 's', 5, 7), reading('l', 's', 3, 7)
        present, imperfect, supine_form, gerundive = reading('l', 's', 1, 4), reading('l', 's', 2, 8), reading('l', 's', 0, 9), reading('l', 's', 0, 2)
        self.assertEqual([m.fits('perfect', r) for r in (perfect, supine, future_participle, present, supine_form)],
                         [True, False, False, False, False])
        self.assertEqual([m.fits('supine', r) for r in (perfect, supine, future_participle, present, supine_form)],
                         [False, True, True, False, True])
        self.assertEqual([m.fits('present', r) for r in (perfect, supine, future_participle, present, imperfect, gerundive, supine_form)],
                         [False, False, False, True, True, True, False])
        self.assertTrue(all(m.fits(k, r) for k in ('derivation', 'word') for r in (perfect, supine, present)))
        self.assertFalse(m.fits(None, present))

    def test_principal_parts(self):
        self.assertEqual([m.principal(r) for r in (
            reading('l', 's', 1, 4, 1, 1), reading('l', 's', 5, 4, 1, 1), reading('l', 's', 1, 5), reading('l', 's', 0, 9),
            reading('l', 's', 5, 7, ending='us'), reading('l', 's', 5, 7, ending='um'),
            reading('l', 's', 1, 4, 3, 1), reading('l', 's', 5, 7, ending='i_'), reading('l', 's', 3, 7, ending='urus'))],
            [True, True, True, True, True, True, False, False, False])

    def test_through_the_record_stem(self):
        self.assertTrue(m.through(b':vs:zad-tu^l perfstem', reading('l', 'zadtul', 5, 4), bare))
        self.assertFalse(m.through(b':vs:zad-tu^l perfstem', reading('l', 'zadtula', 5, 4), bare))
        self.assertTrue(m.through(b':de:zad-flict\tare_vb', reading('l', 'zadflictab', 2, 4), bare))
        self.assertFalse(m.through(b':de:zad-flict\tare_vb', reading('l', 'zadfl', 2, 4), bare))


class Transform(unittest.TestCase):
    def test_proven_records_are_copied_after_their_block(self):
        data, counts = run()
        self.assertIn(b':le:zaffero\n:vs:zaf-fe^r\tconj3\n:vs:zad-fe^r\tconj3\n:vs:zad-tu^l perfstem\n:vs:zad-la_t pp4\n\t<pos>', data)
        self.assertIn(b':le:zafflicto\n:de:zaf-flict\tare_vb\n:de:zad-flict\tare_vb orth\n', data)
        self.assertIn(b':le:zfacio\n:vs:zfa^c\tconj3_io\n:vb:zfaxit\tperfstem 3rd sg perf subj act archaic\n', data)
        # a lemma with no block of its own gets one at the end
        self.assertTrue(data.endswith(b'tail \t\n:le:zlonely\n:de:zne^w\tare_vb\n'))
        # a composition reading is not the lemma's, a lemma without article gets nothing
        self.assertNotIn(b'zcom-po^si^t', data); self.assertNotIn(b'zno\t', data)
        self.assertEqual(counts, {'copied_records': 6, 'created_lemma_blocks': 1, 'lemmas_with_copied_records': 4,
                                  'proven_by_article_head': 2, 'proven_by_latin_quotation': 4,
                                  'withheld_no_article_of_its_own': 1, 'withheld_no_proving_word': 1,
                                  'witness_records_on_a_stem_the_candidate_lacks': 8})
        self.assertEqual(data.replace(b':vs:zad-fe^r\tconj3\n:vs:zad-tu^l perfstem\n:vs:zad-la_t pp4\n', b'')
                         .replace(b':de:zad-flict\tare_vb orth\n', b'').replace(b':vb:zfaxit\tperfstem 3rd sg perf subj act archaic\n', b'')
                         .replace(b':le:zlonely\n:de:zne^w\tare_vb\n', b''), CANDIDATE)

    def test_a_word_proves_only_the_record_whose_kind_yields_its_reading(self):
        # the perfect form proves the perfect stem only, the future participle the supine stem only
        articles = dict(ARTICLES, zaffero=article(quotation={'zadtulit', 'zadlaturus'}))
        data, counts = run(articles)
        self.assertIn(b':vs:zad-tu^l perfstem\n:vs:zad-la_t pp4\n', data); self.assertNotIn(b':vs:zad-fe^r\tconj3\n', data)
        articles = dict(ARTICLES, zaffero=article(quotation={'zadtulit'}))
        self.assertNotIn(b'zad-la_t', run(articles)[0])

    def test_the_head_proves_only_through_a_principal_part(self):
        # a participle in -i in the head is not a principal part; in a quotation it is usage
        self.assertNotIn(b'zad-la_t', run(dict(ARTICLES, zaffero=article(head={'zadlati'})))[0])
        self.assertIn(b'zad-la_t', run(dict(ARTICLES, zaffero=article(quotation={'zadlati'})))[0])
        self.assertIn(b'zad-la_t', run(dict(ARTICLES, zaffero=article(head={'zadlatus'})))[0])
        # a whole-word record is attested by its own form, in the head too
        self.assertIn(b':vb:zfaxit', run(dict(ARTICLES, zfacio=article(head={'zfaxit'})))[0])

    def test_words_elsewhere_in_the_article_prove_nothing(self):
        data, counts = run(dict(ARTICLES, zaffero=article(elsewhere={'zadfert', 'zadtuli', 'zadlaturus'})))
        self.assertNotIn(b'zad-fe^r', data); self.assertEqual(counts['proven_by_article_head'], 1)

    def test_a_word_the_candidate_reads_under_the_lemma_proves_nothing(self):
        reads = lambda word: [reading('zaffero', 'zx', 1, 4)] if word == 'zadfert' else []
        self.assertNotIn(b':vs:zad-fe^r', run(candidate_reads=reads)[0])
        # under another lemma it still proves, unless the lemma has no block
        reads = lambda word: [reading('zother', 'zx', 1, 4)] if word in ('zadfert', 'znew') else []
        data, counts = run(candidate_reads=reads)
        self.assertIn(b':vs:zad-fe^r', data); self.assertNotIn(b'zlonely', data)

    def test_bounds(self):
        # a candidate holding two blocks for the lemma, an ambiguous article, a lemma left out by decision
        data, counts = run(candidate=CANDIDATE + b':le:zaffero\n')
        self.assertNotIn(b'zad-tu^l', data); self.assertEqual(counts['withheld_candidate_block_not_unique'], 3)
        data, counts = run(dict(ARTICLES, zaffero=False))
        self.assertEqual(counts['withheld_article_not_unique'], 3)
        witness = dict(WITNESS); witness[b'desilio#1'] = [b':vs:zde^-su^l perfstem']
        self.assertEqual(run(dict(ARTICLES, **{'desilio#1': article(head={'zdesului'})}), witness=witness)[1]['withheld_left_out_by_decision'], 1)
        witness = {b'zaffero': [b':vs:zad-fe^r\tirreg_pp1']}
        self.assertEqual(run(witness=witness)[1]['withheld_record_kind_not_named'], 1)
        # a record whose stem the candidate block writes is not a candidate for copying
        self.assertEqual(run(witness={b'zaffero': [b':vs:zaf-fe^r\tconj3 orth']}), (CANDIDATE, {'copied_records': 0}))

    def test_engine_is_required(self):
        with self.assertRaisesRegex(ValueError, 'need the engine'):
            m.prepare(Path('c'), Path('h'), Path('l'), Path('f'), Path('o'))
        self.assertTrue(m.NEEDS_ENGINE); self.assertEqual(m.LEFT_OUT, ('translego', 'effero', 'desilio'))


if __name__ == '__main__':
    unittest.main()
