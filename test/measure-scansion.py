#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Synthetic checks for the measure of scansion; no reference text appears."""
import contextlib
import importlib.util
import io
from pathlib import Path
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'tools/measure-scansion.py'
spec = importlib.util.spec_from_file_location('m', SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

HTML = '''<div class="line hexameter" data-number="1" data-metre="hexameter"><span class="word"><span class="syll long lbn">Ζᾶ</span><span
 class="syll short">μο</span></span><span> </span><span class="word"><span class="syll   long bil">θ’ἅς,</span></span></div>
<div
  class="line checked" data-metre="ia6g"><span class="word"><span class="syll short added">ζα</span></span></div>
<div class="line ia6" data-metre="ia6"><span class="word"><span class="syll short">ᾠ</span></span></div>
<div class="line an4" data-metre="an4"><span class="word"><span class="syll short">ζα</span></span></div>'''
XML = b'''<document><body><division title="1">
<line name="1" metre="H" pattern="DDSS"><word sy="1A1b">Zama</word><word sy="1c2A" mf="SY">zoque,</word><word sy="" mf="PE">est</word></line>
<line name="2" metre="P" pattern="DS-|DD-"><word sy="1A1b1c">Zamaque</word><word sy="6X">za</word></line>
<line name="3" metre="H" pattern="not scanned"><word>Zama</word></line>
</division></body></document>'''


class FakeSyllable:
    def __init__(self, offset, weight, flags=0):
        self.offset, self.weight, self.flags = offset, weight, flags


class FakeEngine:
    """Answers by a table: (text, metre) -> scansions."""
    def __init__(self, answers):
        self.answers = answers

    def scan(self, text, meter='none', spelling_only=False, limit=2):
        return self.answers[text, meter]


class References(unittest.TestCase):
    def test_beta_code(self):
        self.assertEqual(m.beta('ᾠδῇ'), 'w)|dh=|')
        self.assertEqual(m.beta('Ἄϊδος,'), '*)/ai+dos')
        self.assertEqual(m.beta('ἀΐω'), 'a)i+/w')
        self.assertEqual(m.beta('ἀλλ᾽'), "a)ll'")
        self.assertEqual(m.beta('ἀλλ’'), "a)ll'")

    def test_hypotactic_keeps_whole_verses_of_known_metres(self):
        dropped = m.Counter()
        self.assertEqual(list(m.hypotactic_verses(HTML.encode(), dropped)),
                         [('hexameter', [('*za=mo', '-u', True), ("q'a(/s", '-', False)]), ('trimeter', [('w)|', 'u', True)])])
        self.assertEqual(sum(dropped.values()), 1)

    def test_joined_words_are_parted(self):
        self.assertEqual(m.unjoined('mh\\ou)'), 'mh\\ ou)')
        self.assertEqual(m.unjoined("dh\\au)=t'"), "dh\\ au)=t'")
        for word in 'ka)gw/', "q'a(/s", 'a)/ndra', 'mhde/':
            self.assertEqual(m.unjoined(word), word)

    def test_pedecerto_keeps_words_that_lost_their_vowel(self):
        dropped = m.Counter()
        self.assertEqual(list(m.pedecerto_verses(XML, dropped)),
                         [('hexameter', [('Zama', '-u', True), ('zoque', 'u-', False), ('est', '', False)]),
                          ('pentameter', [('Zamaque', '-uu', True), ('za', '-', True)])])
        self.assertEqual(dropped, {'no regular pattern': 1})

    def test_every_text_has_a_reference_and_a_role(self):
        for language, reference, role, files in m.TEXTS.values():
            self.assertIn(language, ('greek', 'latin'))
            self.assertIn(reference, m.REFERENCES)
            self.assertIn(role, ('work', 'test'))
            self.assertTrue(files)

    def test_test_texts_stay_closed(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            m.main(['--references', '.', 'library', '--texts', 'silius'])


class Measure(unittest.TestCase):
    def test_possible_verses(self):
        for metre, weights, possible in (('hexameter', '-uu-uu-----uu--', True), ('hexameter', '-uu-uu--uu-uu--', False),
                                         ('hexameter', '-uu-uu-----uu-', False), ('pentameter', '-uu----uu-uuu', True),
                                         ('trimeter', 'u-u---u---u-', True), ('trimeter', 'u-u---u---', False)):
            self.assertEqual(bool(m.POSSIBLE[metre].fullmatch(weights)), possible, weights)

    def test_counts(self):
        # "za zo": heavy, then the free end of the verse.
        right = [FakeSyllable(1, 2), FakeSyllable(4, 3)]
        wrong = [FakeSyllable(1, 1), FakeSyllable(4, 3)]
        lost = [FakeSyllable(1, 2), FakeSyllable(4, 0, m.ELIDED)]
        verse = ('hexameter', [('za', '-', True), ('zo', '-', True)])
        engine = FakeEngine({('za zo', 'none'): [(0, right)], ('za zo', 'hexameter'): [(10, right), (400, wrong)]})
        self.assertEqual(m.measure_library(engine, [verse]),
                         {'syllables': 1, 'syllables_right': 1, 'verses': 1, 'verses_right': 1, 'verses_sure': 1,
                          'verses_reference_impossible': 1, 'verses_sure_reference_impossible': 1,
                          'verses_sure_right': 1, 'words': 2})
        engine = FakeEngine({('za zo', 'none'): [(0, lost)], ('za zo', 'hexameter'): [(10, wrong), (300, right)]})
        counts = m.measure_library(engine, [verse])
        self.assertEqual(counts['words_syllable_count_wrong'], 1)
        self.assertEqual((counts['verses_wrong'], counts['verses_right_second']), (1, 1))
        self.assertNotIn('verses_sure', counts)
        engine = FakeEngine({('za zo', 'none'): [(0, wrong)], ('za zo', 'hexameter'): []})
        counts = m.measure_library(engine, [verse])
        self.assertEqual((counts['verses_refused'], counts['syllables_wrong']), (1, 1))


if __name__ == '__main__':
    unittest.main()
