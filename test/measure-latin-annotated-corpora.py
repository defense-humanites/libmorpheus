#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Synthetic checks for the measure on annotated corpora; no corpus text appears."""
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'tools/measure-latin-annotated-corpora.py'
spec = importlib.util.spec_from_file_location('m', SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

PROIEL = b'''<proiel><source><div><sentence>
<token id="1" form="Zamat" lemma="zamo" part-of-speech="V-"/>
<token id="2" empty-token-sort="V"/>
<token id="3" form="zrogo" lemma="zrogus" part-of-speech="Nb"/>
</sentence></div></source></proiel>'''
AGLDT = b'''<treebank><sentence>
<word id="1" form="zamavit" lemma="zamo1" postag="v3sria---"/>
<word id="2" form="zegeris" lemma="zago" postag="v2srsa---" artificial="elliptic"/>
<word id="3" form="," lemma="comma1" postag="u--------"/>
<word id="4" form="zcolligit" lemma="zconlego" postag="v3spia---"/>
</sentence></treebank>'''
CONLLU = '\n'.join([
    '# sent_id = 1',
    '1-2\tzamatque\t_\t_\t_\t_\t_\t_\t_\t_',
    '1\tzamat\tzamo\tVERB\t_\t_\t0\troot\t_\t_',
    '2\tque\tque\tCCONJ\t_\t_\t1\tcc\t_\t_',
    '3\tzarbor\u00e9\tzarbor\tNOUN\t_\t_\t1\tobj\t_\t_',
    '4\t.\t.\tPUNCT\t_\t_\t1\tpunct\t_\t_', '']).encode('utf-8')
BASELINE = {'Zamat': {'zamo'}, 'zamat': {'zamo'}, 'que': {'que'}, 'zrogo': {'zrogo'}, 'zcolligit': {'zcolligo'}}
CANDIDATE = {'Zamat': {'zamo'}, 'zamat': {'zamo'}, 'que': {'que'}, 'zamavit': {'zamo#1'}, 'zcolligit': {'zcon-lego'}}


def corpus(fmt, name, data):
    return {'title': fmt, 'repository': 'r', 'commit': 'c', 'license': 'l', 'format': fmt,
            'files': {name: hashlib.sha256(data).hexdigest()}}


class Words(unittest.TestCase):
    def test_each_format_keeps_written_words_only(self):
        self.assertEqual(list(m.proiel_words(PROIEL)), [('Zamat', 'zamo', True), ('zrogo', 'zrogus', False)])
        self.assertEqual(list(m.agldt_words(AGLDT)), [('zamavit', 'zamo1', True), ('zcolligit', 'zconlego', True)])
        self.assertEqual(list(m.conllu_words(CONLLU)),
                         [('zamat', 'zamo', True), ('que', 'que', False), ('zarbor\u00e9', 'zarbor', False)])

    def test_lemma_names_set_aside_numbering_hyphen_case_and_assimilation(self):
        self.assertEqual(m.names('zamo#1'), m.names('Zamo1'))
        self.assertTrue(m.names('zcon-lego') & m.names('zconlego'))
        self.assertTrue(m.names('adfero') & m.names('affero'))
        self.assertEqual(m.names(''), set())


class Measure(unittest.TestCase):
    def run_measure(self):
        corpora = {'a': corpus('proiel', 'a.xml', PROIEL), 'b': corpus('agldt', 'b.xml', AGLDT),
                   'c': corpus('conllu', 'c.conllu', CONLLU)}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, data in (('a', PROIEL), ('b', AGLDT), ('c', CONLLU)):
                (root / name).mkdir()
                (root / name / next(iter(corpora[name]['files']))).write_bytes(data)
            return m.measure(root, lambda f: BASELINE.get(f, ()), lambda f: CANDIDATE.get(f, ()), corpora)['corpora']

    def test_counts(self):
        r = self.run_measure()
        a, b, c = r['a']['all'], r['b']['all'], r['c']['all']
        # a: one word kept by both, one noun lost whose baseline lemma differs from the gold one
        self.assertEqual((a['words'], a['lost'], a.get('lost_lemma_found_by_baseline', 0), a['lemma_found_baseline']), (2, 1, 0, 1))
        # b: one word beyond the baseline with its lemma; one recognized by both whose lemma the candidate gains
        self.assertEqual((b['beyond_baseline'], b['beyond_baseline_lemma_found'], b['lemma_gained_on_recognized_words']), (1, 1, 1))
        self.assertEqual((b['lemma_found_baseline'], b['lemma_found_candidate'], b['lemma_found_either']), (0, 2, 2))
        self.assertEqual(r['b']['verbs']['words'], 2)
        # c: the multiword line is not a word, the accented one is left out, punctuation is not counted
        self.assertEqual((c['words'], c['words_left_out_not_ascii_letters'], c['lemma_found_baseline']), (2, 1, 2))

    def test_a_file_that_differs_from_its_pin_is_refused(self):
        corpora = {'a': corpus('proiel', 'a.xml', PROIEL)}
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / 'a').mkdir()
            (Path(tmp) / 'a/a.xml').write_bytes(PROIEL.replace(b'zrogo', b'zrogi'))
            with self.assertRaises(ValueError):
                m.measure(Path(tmp), lambda f: (), lambda f: (), corpora)

    def test_pins_are_complete(self):
        for corpus_pin in m.CORPORA.values():
            self.assertRegex(corpus_pin['commit'], r'^[0-9a-f]{40}$')
            self.assertIn(corpus_pin['format'], m.READERS)
            self.assertTrue(all(len(d) == 64 for d in corpus_pin['files'].values()))


if __name__ == '__main__':
    unittest.main()
