#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Synthetic checks for the causes of the Latin coverage gaps; no corpus text appears."""
from collections import Counter
import importlib.util
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'tools/diagnose-latin-coverage-gaps.py'
spec = importlib.util.spec_from_file_location('m', SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
names_of = m.sibling('measure-latin-annotated-corpora').names

LS_NOM = '''zabo\t\t<gen>m.</gen>
:le:zabo
:no:zab\to_onis masc

znux\t\t<itype>znu^cis</itype>\t<gen>f.</gen>
zheld\t\t<gen>n.</gen>

zlast\t\t<gen>m.</gen>
'''
OTHER = ''':le:zheld
:no:zheld\tum_i neut
:le:zobses
:no:zobs es_idis masc fem
'''


class Sources(unittest.TestCase):
    def test_articles_without_stem_and_classes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'ls.nom').write_text(LS_NOM, encoding='latin-1')
            (root / 'nom.other').write_text(OTHER, encoding='latin-1')
            held, classes, without = m.stem_sources(root)
        self.assertEqual(without, {'znux', 'zlast'})
        self.assertEqual(classes['zobses'], {'es_idis'})
        self.assertIn('zheld', held)


class Variants(unittest.TestCase):
    def test_edition_spellings_and_consonants(self):
        self.assertIn('zminima', m.variants('zminuma'))
        self.assertIn('zcuiquam', m.variants('zquoiquam'))
        self.assertIn('zopportunus', m.variants('zoportunus'))
        self.assertIn('zclausum', m.variants('zclaussum'))
        self.assertNotIn('zminuma', m.variants('zminuma'))


class Lemma(unittest.TestCase):
    def test_a_form_joined_to_its_enclitic_takes_the_lemma_of_its_host(self):
        lemmas = {'zobsidibus': Counter({'zobses': 2}), 'Zcaesar': Counter({'Zcaesar': 1})}
        self.assertEqual(m.lemma_of('zobsidibusque', lemmas), 'zobses')
        self.assertEqual(m.lemma_of('zcaesar', lemmas), '')


class Cause(unittest.TestCase):
    def cause(self, word, lemma, readings=None):
        read = lambda form: (readings or {}).get(form, set())
        return m.cause(word, lemma, read, names_of, held={'zheld', 'zobses', 'zamo'},
                       classes={'zobses': {'es_idis'}, 'zheld': {'um_i'}}, endings={'um_i'}, without={'znux'})

    def test_order_of_the_causes(self):
        self.assertEqual(self.cause('Zroma', 'Zroma'), 'capitalized')
        self.assertEqual(self.cause('zfoo', ''), 'no_lemma')
        self.assertEqual(self.cause('zamaro', 'zamo', {'zammaro': {'zamo'}}), 'edition_spelling')
        self.assertEqual(self.cause('zamaro', 'zamo', {'zammaro': {'zother'}}), 'form_not_read')
        self.assertEqual(self.cause('zobsidum', 'zobses'), 'class_without_endings')
        self.assertEqual(self.cause('znucibus', 'znux1'), 'article_without_stem')
        self.assertEqual(self.cause('zhelda', 'zheld'), 'form_not_read')
        self.assertEqual(self.cause('zquux', 'zquux'), 'lemma_absent')


if __name__ == '__main__':
    unittest.main()
