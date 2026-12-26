#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Checks of how the coverage measure puts the words of the treebanks back, and of which it leaves out."""
from collections import Counter
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'tools/measure-corpus-coverage.py'
spec = importlib.util.spec_from_file_location('m', SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

SMOOTH = '\u0313'


def joined(tokens, name='x.xml'):
    return [word for word, _, _ in m.words([(*token, False) if isinstance(token, tuple) else (token, '', False)
                                            for token in tokens], name)]


class Words(unittest.TestCase):
    def test_agdt_parts_go_back_to_their_word(self):
        self.assertEqual(joined(['οὔ', '-τε', ',', 'κ-', 'ἂν', 'καὶ ὁ']), ['οὔτε', 'κἂν', 'καὶ', 'ὁ'])
        self.assertEqual(joined(['μη', 'δὲ', 'οὐ', 'δ' + SMOOTH, 'οὔ', 'τε', 'οὐ', 'δεῖ', 'οὔ', 'τις', 'ὁ', 'δέ'], 'tlg0012.xml'),
                         ['μηδὲ', 'οὐδ' + SMOOTH, 'οὔτε', 'οὐ', 'δεῖ', 'οὔ', 'τις', 'ὁ', 'δέ'])
        self.assertEqual(joined(['οὔ-', '-τε', 'ἂν']), ['οὔτε', 'ἂν'])

    def test_words_cut_at_the_end_of_a_verse(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory, 'x.xml')
            path.write_text('<treebank><sentence><word form="γυναι" lemma="γυνή" relation="XSEG"/><word form="-" lemma="-" postag="u"/>'
                            '<word form="κῶν" lemma="γυνή"/><word form="ἢ" lemma="ἤ"/><word form="\u0313" lemma="\u0313" postag="u"/>'
                            '<word form="πὶ" lemma="ἐπί"/><word form="-" lemma="-" postag="u"/><word form="οὐ" lemma="οὐ"/>'
                            '</sentence></treebank>', encoding='utf-8')
            tokens, = m.sentences(path)
        self.assertEqual([word for word, _, _ in m.words(tokens, 'tlg0085.xml')], ['γυναικῶν', 'ἢ', '’πὶ', 'οὐ'])
        self.assertEqual(joined(['ἀπρός-', 'δεικτος', '"', (SMOOTH, 'u'), 'ὦ']), ['ἀπρόσδεικτος', 'ὦ'])

    def test_latin_conjunctions_go_back_to_the_side_that_the_file_puts_them(self):
        self.assertEqual(joined(['arma', 'virum', '-que'], 'phi0690.xml'), ['arma', 'virumque'])
        self.assertEqual(joined(['sono', 'que', 'c', 'ne'], 'phi0975.xml'), ['sonoquec', 'ne'])
        self.assertEqual(joined(['rudis', 'que', 'indigesta', 'c', 'Ne'], 'phi0959.xml'), ['rudis', 'indigestaque', 'Nec'])
        self.assertEqual(joined(['consulto', 'C', 'voltus-', '-', 'que'], 'phi0474.xml'), ['consulto', 'C', 'voltusque'])

    def test_proiel_enclitics_follow_the_spaces(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory, 'x.xml')
            path.write_text('<proiel><sentence><token form="ne" part-of-speech="C-"/><token form="que" presentation-after=" "/>'
                            '<token form="vobis"/><token form="cum" presentation-after=", "/>'
                            '<token form="eius"/><token form="modi" presentation-after=" "/><token form="venit"/><token form="cum" presentation-after=" "/><token empty-token-sort="V"/>'
                            '<token form="Kal." lemma="calendar expression"/></sentence></proiel>', encoding='utf-8')
            tokens, = m.sentences(path)
        self.assertEqual([word for word, _, _ in m.words(tokens, 'x.xml')], ['neque', 'vobiscum', 'eiusmodi', 'venit', 'cum', 'Kal.'])
        self.assertEqual(tokens[-1][1], 'number')

    def test_words_supplied_by_the_annotators_are_not_read(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory, 'x.xml')
            path.write_text('<treebank><sentence><word form="ὁ"/><word form="[0]" artificial="elliptic"/>'
                            '<word form="ἐστί" insertion_id="0003e"/></sentence></treebank>', encoding='utf-8')
            self.assertEqual([[form for form, _, _ in tokens] for tokens in m.sentences(path)], [['ὁ']])


class Greek(unittest.TestCase):
    def test_elision_written_as_a_breathing(self):
        for written, read in (('ἀλλ' + SMOOTH, 'ἀλλ’'), ('οἷ' + SMOOTH, 'οἷ’'), ('δύ' + SMOOTH, 'δύ’'), ('παρ' + SMOOTH, 'παρ’'),
                              ('ῥ' + SMOOTH, 'ῥ’'), (SMOOTH + 'στι', '’στι'), ('ἀλλ᾽', 'ἀλλ’'), ("δ'", 'δ’')):
            self.assertEqual(m.with_apostrophes(written), read)

    def test_breathings_stay(self):
        for word in ('οὐ', 'εἰ', 'ἄνθρωπος', 'Ὀδυσσεύς', 'ἀΐω', 'κοὐ', 'χὠ', 'κἀγώ', 'καλοκἀγαθία', 'Πύῤῥος', 'ῤα'):
            self.assertEqual(m.with_apostrophes(word), m.unicodedata.normalize('NFC', word))

    def test_left_out(self):
        for word, reason in (('λό[γος', 'damaged or marked'), ('Α', 'letter or number'), ('ΑΒΓ', 'letter or number'),
                             ('ιʹ', 'letter or number'), ('logos', 'another script or sign')):
            self.assertEqual(m.greek_word(word, '', False), (None, reason))
        self.assertEqual(m.greek_word('κἐγώ', '', True), (None, 'crasis undone by the annotators'))
        self.assertEqual(m.greek_word('ὦ', '', False), ('ὦ', None)); self.assertEqual(m.greek_word('δ’', '', False), ('δ’', None))


class Latin(unittest.TestCase):
    def test_left_out(self):
        for word, tag, reason in (('a.', '', 'abbreviation'), ('C', '', 'abbreviation'), ('Kal', '', 'abbreviation'),
                                  ('XV', '', 'letter or number'), ('vi', 'Ma', 'letter or number'), ('Nonas', 'number', 'letter or number'),
                                  ('λόγος', '', 'another script or sign')):
            self.assertEqual(m.latin_word(word, tag, False), (None, reason))

    def test_kept(self):
        for word, read in (('vi', 'vi'), ('Non', 'Non'), ('non', 'non'), ('cœpit', 'coepit'), ('poëta', 'poeta'), ('e', 'e')):
            self.assertEqual(m.latin_word(word, 'Nb', False), (read, None))


class Measure(unittest.TestCase):
    def test_counts(self):
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, 'a.xml').write_text('<treebank><sentence><word form="ὁ"/><word form="Ζῆθος"/><word form="ζῶθος"/>'
                                                '<word form="Β"/></sentence></treebank>', encoding='utf-8')
            works, m.WORKS = m.WORKS, [('greek', 'Prose', [('Z', 'a.*')])]
            try:
                unanalyzed = Counter()
                row, = m.measure(Path(directory), lambda _, word: {'ὁ': 'analyzed', 'Ζῆθος': 'accents'}.get(word, 'none'), unanalyzed)
            finally:
                m.WORKS = works
        self.assertEqual(row, {'language': 'greek', 'group': 'Prose', 'work': 'Z', 'files': 1, 'words': 3, 'unanalyzed': 2,
                               'unanalyzed_capitalized': 1, 'unanalyzed_whatever_the_accents': 1, 'left_out': {'letter or number': 1}})
        self.assertEqual(sum(unanalyzed.values()), 2)

    def test_no_work_is_listed_twice(self):
        names = [(language, work) for language, _, works in m.WORKS for work, *_ in works]
        patterns = [pattern for _, _, works in m.WORKS for _, *patterns in works for pattern in patterns]
        self.assertEqual(len(names), len(set(names))); self.assertEqual(len(patterns), len(set(patterns)))


    def test_the_page_of_the_site_gives_the_figures_of_the_report(self):
        root = SCRIPT.parents[1]
        works = json.loads((root / 'docs/qualification/corpus-coverage-0.11.0.json').read_text(encoding='utf-8'))['works']
        self.assertEqual([(row['language'], row['group'], row['work']) for row in works],
                         [(language, group, work) for language, group, rows in m.WORKS for work, *_ in rows])
        page = (root / 'web/docs/content/guide/coverage.md').read_text(encoding='utf-8')
        groups = {}
        for row in works:
            self.assertIn(f"| {row['work']} | {row['words']:,} | {100 * row['unanalyzed'] / row['words']:.2f} % |\n", page)
            for group in (row['group'], 'All'):
                groups.setdefault((row['language'], group), Counter()).update(
                    {key: row[key] for key in ('words', 'unanalyzed', 'unanalyzed_capitalized')})
        for (_, group), counts in groups.items():
            self.assertIn(f"| {group} | {counts['words']:,} | {100 * counts['unanalyzed'] / counts['words']:.2f} % | "
                          f"{100 * counts['unanalyzed_capitalized'] / counts['unanalyzed']:.0f} % |\n", page)

    def test_the_page_of_the_site_gives_the_lemma_report(self):
        root = Path(__file__).resolve().parents[1]
        rows = json.loads((root / 'docs/qualification/lemma-recall-0.11.0.json').read_text(encoding='utf-8'))['rows']
        page = (root / 'web/docs/content/guide/coverage.md').read_text(encoding='utf-8')
        groups = {}
        for row in rows:
            self.assertEqual(row['words'], row['found'] + row['other_marks'] + row['other_lemma'] + row['unanalyzed'])
            for group in (row['group'], 'All'):
                groups.setdefault((row['language'], group), Counter()).update(
                    {key: row[key] for key in ('words', 'found', 'lemmas_proposed', 'one_lemma')})
        for (_, group), counts in groups.items():
            self.assertIn(f"| {group} | {100 * counts['found'] / counts['words']:.1f} % | "
                          f"{100 * counts['one_lemma'] / counts['words']:.0f} % | "
                          f"{counts['lemmas_proposed'] / counts['words']:.2f} |\n", page)


class Lemmas(unittest.TestCase):
    def test_lemmas_are_compared_without_numbers_and_quantities(self):
        script = Path(__file__).resolve().parents[1] / 'tools/measure-lemma-recall.py'
        spec = importlib.util.spec_from_file_location('r', script)
        r = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(r)
        self.assertEqual([r.key(lemma, 'greek') for lemma in ('le/gw2', 'lu_/w', 'kai\\')], ['le/gw', 'lu/w', 'kai/'])
        self.assertEqual([r.key(lemma, 'latin') for lemma in ('sum#1', 'virtus', 'jam', 'quod1')], ['sum', 'uirtus', 'iam', 'quod'])
        self.assertEqual(r.letters('*(ellhniko/s'), r.letters('e(llhniko/s'))


if __name__ == '__main__':
    unittest.main()
