#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Synthetic checks for the classes of the forms beyond the baseline; no source lemma appears."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'tools/measure-latin-beyond-baseline.py'
spec = importlib.util.spec_from_file_location('m', SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


def reading(lemma, stem, workword, preverb='', part_of_speech=2):
    return {'lemma': lemma, 'stem': stem, 'workword': workword, 'preverb': preverb, 'part_of_speech': part_of_speech}


def article(head=(), quotation=(), elsewhere=()):
    return {'words': {'article_head': set(head), 'latin_quotation': set(quotation), 'elsewhere_in_article': set(elsewhere)},
            'prefixes': set(), 'alternates': set()}


WITNESS = {b'zamo': [b':de:zam\tare_vb'], b'adfoo': [b':vs:adfo\tconj3'], b'zvoluo#2': [b':vs:zvolu\tconj3']}
READINGS = {
    'zamavit': [reading('zamo', 'zam', 'zama_vit')],
    'zamavitque': [reading('zamo', 'zam', 'zama_vit')],
    'zamanto': [reading('zamo', 'zamant', 'zamanto_')],
    'zaffert': [reading('alfoo', 'alf', 'zaffert')],
    'zuoluit': [reading('zvolvo', 'zvolv', 'zvolvit')],
    'zrefert': [reading('zre-fero', 'zfer', 'zrefert', preverb='zre')],
    'znovit': [reading('znovo', 'znov', 'znovit')],
    # a form with a witness reading and another one is filed under the witness
    'zmixed': [reading('znovo', 'znov', 'zmixed'), reading('zamo', 'zam', 'zmixed')],
}


class Spellings(unittest.TestCase):
    def test_numbering_u_v_and_assimilation_are_set_aside(self):
        self.assertEqual(m.spellings('zvolvo#2'), {'zuoluo'})
        self.assertIn('adfero', m.spellings('affero')); self.assertIn('affero', m.spellings('adfero'))
        self.assertIn('conloco', m.spellings('colloco')); self.assertIn('inmitto', m.spellings('immitto'))
        self.assertEqual(m.spellings('je^cto'), {'iecto'})

    def test_enclitic_retry(self):
        self.assertTrue(m.through_enclitic('zamavitque', reading('zamo', 'zam', 'zama_vit')))
        self.assertFalse(m.through_enclitic('zamavit', reading('zamo', 'zam', 'zama_vit')))
        self.assertFalse(m.through_enclitic('zamavitxx', reading('zamo', 'zam', 'zama_vit')))


class Classes(unittest.TestCase):
    def test_each_form_takes_the_first_class_of_its_readings(self):
        names = m.witness_names(WITNESS)
        cls = lambda form: [m.reading_class(r, WITNESS, names, m.measures().block_writes) for r in READINGS[form]]
        self.assertEqual(cls('zamavit'), ['witness_lemma_witness_stem'])
        self.assertEqual(cls('zamanto'), ['witness_lemma_witness_stem'])  # a derivation's stem begins the derived one
        self.assertEqual(cls('zaffert'), ['spelling_of_a_witness_lemma'])
        self.assertEqual(cls('zuoluit'), ['spelling_of_a_witness_lemma'])
        self.assertEqual(cls('zrefert'), ['composition'])
        self.assertEqual(cls('znovit'), ['lemma_outside_witness'])
        witness = {b'zamo': [b':vs:zamx\tconj3']}
        self.assertEqual(m.reading_class(READINGS['zamavit'][0], witness, m.witness_names(witness), m.measures().block_writes),
                         'witness_lemma_new_stem')

    def test_classify_counts_forms_lemmas_enclitics_and_attestation(self):
        articles = {'zamo': article(head={'zamavit'}, quotation={'zamanto'}), 'znovo': article(elsewhere={'zother'}),
                    'zre-fero': None}
        forms = ['zamavit', 'zamavitque', 'zamanto', 'zaffert', 'zuoluit', 'zrefert', 'znovit', 'zmixed', 'zunread']
        report = m.classify(forms, lambda form: READINGS.get(form, []), WITNESS, articles)
        self.assertEqual(list(report), ['witness_lemma_witness_stem', 'spelling_of_a_witness_lemma', 'composition',
                                        'lemma_outside_witness'])
        first = report['witness_lemma_witness_stem']
        self.assertEqual((first['forms'], first['readings'], first['lemmas'], first['only_through_an_enclitic']), (4, 4, 1, 1))
        self.assertEqual(first['attestation'], {'article_head': 1, 'latin_quotation': 1, 'not_written_in_article': 2})
        self.assertEqual(report['spelling_of_a_witness_lemma']['attestation'], {'no_article_of_the_lemma': 2})
        self.assertEqual(report['lemma_outside_witness']['attestation'], {'not_written_in_article': 1})
        self.assertEqual(report['composition']['readings_by_part_of_speech'], {'2': 1})


class Measure(unittest.TestCase):
    def test_only_forms_the_baseline_does_not_recognize_are_read(self):
        delta = [{'form': 'zamavit', 'curated_count': 0, 'rebuilt_count': 1}, {'form': 'zkept', 'curated_count': 2, 'rebuilt_count': 3},
                 {'form': 'zlost', 'curated_count': 1, 'rebuilt_count': 0}, {'form': 'znovit', 'curated_count': 0, 'rebuilt_count': 2}]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'delta.jsonl'
            path.write_text(''.join(json.dumps(row) + '\n' for row in delta))
            self.assertEqual(m.beyond_forms(path), ['zamavit', 'znovit'])
            report = m.measure(path, lambda form: READINGS.get(form, []), WITNESS, [], {}, lambda word, language: word)
        self.assertEqual(report['forms_recognized_beyond_the_baseline'], 2)
        self.assertEqual(report['forms_by_class'], {'witness_lemma_witness_stem': 1, 'lemma_outside_witness': 1})
        self.assertEqual(report['scope'], m.SCOPE)
        self.assertNotIn('zamavit', json.dumps(report))


if __name__ == '__main__':
    unittest.main()
