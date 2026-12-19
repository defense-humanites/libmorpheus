#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Checks of the comparison of two stem libraries, on made-up readings."""
from collections import Counter
import importlib.util
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'tools/compare-stemlib-revisions.py'
spec = importlib.util.spec_from_file_location('m', SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


def noun(lemma, number='singular', genders=('masculine',), cases=('nominative',)):
    return (lemma, 'noun', None, number, genders, cases, None, None, (), None)


def verb(lemma, person='third', number='singular', tense='present', mood='indicative'):
    return (lemma, 'verb', person, number, (), (), tense, mood, ('active',), None)


class Comparison(unittest.TestCase):
    def test_letters(self):
        self.assertEqual([m.letters(x) for x in ('ξένος1', 'Ἀπόλλων', 'ἐκ-δέρω', 'θνῄσκω')], ['ξενοσ', 'απολλων', 'εκδερω', 'θνησκω'])

    def test_morphology_of_a_postag(self):
        self.assertEqual(m.morphology('n-s---mn-'), {'number': 'singular', 'gender': 'masculine', 'case': 'nominative'})
        self.assertEqual(m.morphology('v3spia---'), {'person': 'third', 'number': 'singular', 'tense': 'present', 'mood': 'indicative'})
        self.assertIsNone(m.morphology('')); self.assertIsNone(m.morphology('u--------'))

    def test_agrees(self):
        self.assertTrue(m.agrees(noun('a'), m.morphology('n-s---mn-'))); self.assertFalse(m.agrees(noun('a'), m.morphology('n-p---mn-')))
        self.assertFalse(m.agrees(noun('a'), m.morphology('n-s---ma-'))); self.assertTrue(m.agrees(noun('a', number=None), m.morphology('n-p---mn-')))
        self.assertTrue(m.agrees(verb('a'), m.morphology('v3spia---'))); self.assertFalse(m.agrees(verb('a'), m.morphology('v3siia---')))
        self.assertFalse(m.agrees(verb('a'), m.morphology('v1spia---'))); self.assertFalse(m.agrees(verb('a'), m.morphology('n-s---mn-')))

    def test_changes(self):
        plain, aeolic = {()}, {('aeolic',)}
        before = {'x': {noun('a'): plain}, 'y': {}, 'z': {noun('a'): plain, noun('b'): plain}, 't': {noun('a'): plain}}
        after = {'x': {}, 'y': {noun('a'): plain}, 'z': {noun('a', 'plural'): plain, noun('c'): plain}, 't': {noun('a'): aeolic}}
        changes = m.compare(Counter(x=2, y=1, z=3, t=4), before, after)
        self.assertEqual({kind: dict(words) for kind, words in changes.items()},
                         {'lose_every_analysis': {'x': 2}, 'gain_a_first_analysis': {'y': 1}, 'lose_a_lemma': {'z': 3}, 'gain_a_lemma': {'z': 3},
                          'lose_a_reading': {'z': 3}, 'gain_a_reading': {'z': 3}, 'change_dialects': {'t': 4}})

    def test_agreement(self):
        gold = Counter({('x', 'α', 'n-s---mn-'): 2, ('y', 'β', 'n-s---mn-'): 1, ('z', 'α', ''): 1})
        counts, held = m.agreement(gold, {'x': {noun('α'): {('aeolic',)}}, 'y': {noun('α'): {()}}, 'z': {noun('α'): {(), ('epic',)}}}, m.letters)
        self.assertEqual((counts['annotated'], counts['lemma_held'], counts['lemma_held_attic']), (4, 3, 1))
        self.assertEqual((counts['annotated_morphology'], counts['morphology_held']), (3, 2))
        self.assertFalse(held['y', 'β', 'n-s---mn-'])

    def test_annotated_words(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory, 'x.xml')
            path.write_text('<treebank><sentence><word form="ὁ" lemma="ὁ" postag="l-s---mn-"/><word form="κ-" lemma="καί" postag="c--------"/>'
                            '<word form="," lemma="," postag="u--------"/><word form="[0]" lemma="x" artificial="elliptic"/>'
                            '<word form="γυναι" lemma="γυνή" relation="XSEG"/></sentence></treebank>', encoding='utf-8')
            self.assertEqual(list(m.annotated(path)), [('ὁ', 'ὁ', 'l-s---mn-')])


if __name__ == '__main__':
    unittest.main()
