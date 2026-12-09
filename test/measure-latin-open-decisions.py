#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Synthetic checks for the measures of the open policy decisions; no source lemma appears."""
from collections import Counter
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

from lxml import etree

SCRIPT = Path(__file__).resolve().parents[1] / 'tools/measure-latin-open-decisions.py'
spec = importlib.util.spec_from_file_location('m', SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

ARTICLE = etree.fromstring(
    '<entryFree id="n1"><orth extent="full" lang="la">zac-clīno</orth> (<orth extent="full" lang="la">zadc-</orth>; '
    '<orth extent="full" lang="la">zacclēno</orth>, <orth extent="full" lang="la">zacc-</orth>, '
    '<orth extent="full" lang="la">zacclino</orth>), <itype>āre</itype>, <pos>v. a.</pos> (perf. zacclinavit, '
    '<bibl><author>Zplaut.</author> Zas. 1</bibl>), <sense id="n1.0">to lean: <cit><quote lang="la">zadclinat ad me,</quote> '
    '<bibl>Zverg. zadclinant</bibl></cit>; so zacclinare <quote lang="greek">zxyz</quote> often.</sense> zpost</entryFree>')


def projection(word, language):
    """Stand-in for the header projection: macrons become quantity marks."""
    return word.replace('ī', 'i_').replace('ē', 'e_').replace('ā', 'a_') if word.isascii() or set(word) & set('īēā') else None


CATEGORIES = {'zservo': m.DOSSIER, 'zsequor': m.DOSSIER, 'sekuor': m.DOSSIER, 'zincarno': m.DOSSIER, 'zmapped': m.DOSSIER,
              'horko': 'curated_lemma_without_definition:unjoined:deponent_article_for_active_lemma',
              'zcon-sekuor': 'native_preverb_identifier:hyphenated', 'zad-horko': 'native_preverb_identifier:hyphenated',
              'zob-serbo#2': 'native_preverb_identifier:hyphenated', 'zdefakiscor': 'native_preverb_identifier:mapped_composition',
              'zin-feko': 'native_preverb_identifier:hyphenated'}
category_of = lambda lemma: CATEGORIES.get(lemma, 'lemma_outside_curated_witness_and_candidate')
WITNESS = {b'zservo': [b':de:zserv\tare_vb', b':de:zseru\tare_vb'], b'zsequor': [b':vs:zse^qu\tconj3', b':vs:zse^cu_t pp4', b':vs:zsec pp4'],
           b'zincarno': [b':de:zincarn\tare_vb', b':de:zincarn\tare_vb dep'], b'zmapped': [b':vs:zmapp\tconj3'],
           b'serbo#2': [b':vs:zserv\tconj4']}
CANDIDATE = {b'zservo': [b':de:zserv\tare_vb'], b'zsequor': [b':vs:zse^qu\tconj3', b':vs:zse^se^cu_t pp4'],
             b'zincarno': [b':de:zincarn\tare_vb'], b'zmapped': [b':vs:zmapp\tconj3'], b'serbo#2': [b':vs:zserv\tconj3'], b'sekuor': [b':vs:se^qu\tconj3'],
             b'zconsekuor': [b':vs:zcon-se^qu\tconj3'], b'zempty': []}


class Stems(unittest.TestCase):
    def test_bare_and_unnumbered(self):
        self.assertEqual(m.bare('Zcon-se^cu_t+'), 'zconsecut'); self.assertEqual(m.unnumbered('zservo#2'), 'zservo')
        self.assertEqual(m.unnumbered('zservo'), 'zservo')

    def test_block_writes_a_stem_or_a_derivation_that_begins_it(self):
        records = [b':vs:zse^qu\tconj3', b':de:zserv\tare_vb', b':le:', b':vs:']
        self.assertTrue(m.block_writes(records, 'zsequ')); self.assertFalse(m.block_writes(records, 'zsequut'))
        # a derived stem is the derivation's stem followed by a suffix; a written stem is matched whole
        self.assertTrue(m.block_writes(records, 'zservat')); self.assertFalse(m.block_writes(records, 'zser'))
        self.assertFalse(m.block_writes(records, 'zseruat')); self.assertTrue(m.block_writes(records, 'zseruat', respelled=True))
        self.assertFalse(m.block_writes([], 'zsequ'))

    def test_stem_state_names_where_the_stem_stands(self):
        state = lambda stem, lemma: m.stem_state(stem, CANDIDATE[lemma], WITNESS[lemma])
        self.assertEqual(state('zsecut', b'zsequor'), 'witness_stem_absent_from_candidate_block')
        self.assertEqual(state('zsequ', b'zsequor'), 'witness_stem_in_candidate_block')
        self.assertEqual(state('zseruat', b'zservo'), 'witness_stem_respells_a_candidate_stem_with_u_or_v')
        self.assertEqual(state('zservat', b'zservo'), 'witness_stem_in_candidate_block')
        self.assertEqual(state('zother', b'zservo'), 'stem_outside_the_witness_block')

    def test_voice_doublet_is_one_stem_and_class_with_and_without_the_mark(self):
        self.assertTrue(m.voice_doublet(WITNESS[b'zincarno'])); self.assertFalse(m.voice_doublet(WITNESS[b'zservo']))
        self.assertFalse(m.voice_doublet([b':de:zincarn\tare_vb dep', b':de:zincarn\tire_vb']))
        self.assertFalse(m.voice_doublet([b':de:zincarn\tare_vb dep', b':de:zincarn\tare_vb dep orth']))


class Article(unittest.TestCase):
    def test_words_are_filed_by_where_the_article_writes_them(self):
        words = m.article_words(ARTICLE, m.latin_word(projection))
        self.assertEqual(words['article_head'], {'zacclino', 'zadc', 'zaccleno', 'zacc', 'are', 'v', 'a', 'perf', 'zacclinavit'})
        self.assertEqual(words['latin_quotation'], {'zadclinat', 'ad', 'me'})
        # references are left out, a Greek quotation is not a Latin one, and text after the first sense is not the head
        self.assertEqual(words['elsewhere_in_article'], {'to', 'lean', 'so', 'zacclinare', 'zxyz', 'often', 'zpost'})
        self.assertFalse({'zplaut', 'zas', 'zverg', 'zadclinant'} & set().union(*words.values()))

    def test_header_spellings_are_the_orths_after_the_headword(self):
        # the headword's own beginning, or the headword written again, is no alternate
        self.assertEqual(m.header_spellings(ARTICLE, projection, 'zac-cli_no#2'), ({'zadc'}, {'zaccleno'}))
        self.assertEqual(m.header_spellings(ARTICLE, projection, 'zother'), ({'zadc', 'zacc'}, {'zaccleno', 'zacclino'}))
        # the headword comes from the projected header: its own orth may be written with a space
        lone = etree.fromstring('<entryFree id="n2"><orth>z -solo</orth> <orth>zso lo</orth> <orth>z1-</orth> <orth>zs-</orth></entryFree>')
        self.assertEqual(m.header_spellings(lone, projection, 'z-solo'), (set(), set()))

    def test_a_stem_is_spelled_by_the_header_through_a_prefix_or_the_root_of_an_alternate(self):
        spelled = lambda stem: m.spelled_by_header(stem, {'zadc'}, {'zaccleno', 'zsequor'})
        self.assertTrue(spelled('zadclin')); self.assertTrue(spelled('zadclinat')); self.assertFalse(spelled('zacclin'))
        self.assertTrue(spelled('zacclen')); self.assertTrue(spelled('zacclenat')); self.assertTrue(spelled('zsequ'))
        # a stem one letter short of the root still names it; a shorter one does not
        self.assertTrue(spelled('zaccle')); self.assertFalse(spelled('zaccl'))
        self.assertFalse(m.spelled_by_header('zadclin', {'z'}, set()))

    def test_stem_evidence_takes_the_first_tier_then_the_header_spelling(self):
        article = {'words': {'article_head': {'zwa'}, 'latin_quotation': {'zwb', 'zwa'}, 'elsewhere_in_article': {'zwc', 'zwd'}},
                   'prefixes': {'zadc'}, 'alternates': set()}
        readings = {'zwa': [('zl', '', 's1')], 'zwb': [('zl', '', 's1'), ('zl', '', 's2'), ('zother', '', 's4')],
                    'zwc': [('zl', 'zpre', 's3')], 'zwd': [('zl', '', 'zadclin')]}
        found = m.stem_evidence(article, lambda word: readings.get(word, []), 'zl', {'s1', 's2', 's3', 's4', 'zadcl', 'zadclin'})
        self.assertEqual(found, {'s1': 'article_head', 's2': 'latin_quotation', 'zadclin': 'elsewhere_in_article',
                                 'zadcl': 'alternate_spelling_of_the_header'})


LOST = {'zseruatus': [('zservo', '', 'zseruat')],
        'zsecutus': [('zsequor', '', 'zsecut'), ('zcon-sekuor', 'zcon', 'zsecut')],
        'zsectus': [('zsequor', '', 'zsec')],
        'zsequit': [('zsequor', '', 'zsequ')],
        'zmappit': [('zmapped', 'zpre', 'zmapp')],
        'zadhortat': [('zad-horko', 'zad', 'zhort')],
        'zobservit': [('zob-serbo#2', 'zob', 'zserv')],
        'zdefessus': [('zdefakiscor', 'zde', 'zfess')],
        'zinfert': [('zin-feko', 'zother', 'zfer')],
        'zrosa': [('zrosa', '', 'zros')]}
ARTICLES = {'zservo': {'words': {'article_head': set(), 'latin_quotation': set(), 'elsewhere_in_article': set()},
                       'prefixes': set(), 'alternates': set()},
            'zsequor': {'words': {'article_head': {'zsecutum'}, 'latin_quotation': {'zsequit'}, 'elsewhere_in_article': set()},
                        'prefixes': set(), 'alternates': set()}}
READINGS = {'zsecutum': [('zsequor', '', 'zsecut')], 'zsequit': [('zsequor', '', 'zsequ')]}


class Dossiers(unittest.TestCase):
    def test_lost_forms_are_counted_by_stem_state_and_by_what_the_article_writes(self):
        voice = Counter({('zincarno', '5>2'): 3, ('zsequor', '2>5'): 2, ('horko', '5>2'): 9})
        report = m.dossiers(LOST, category_of, CANDIDATE, WITNESS, ARTICLES, lambda word: READINGS.get(word, []), voice)
        self.assertEqual((report['lost_forms'], report['lemmas'], report['witness_stems']), (4, 2, 4))
        # a composition vbs.cmp.ml reports under a dossier's name is not read through a stem of the dossier
        self.assertEqual(report['lost_forms_read_only_through_a_composition_mapped_to_the_lemma'], 1)
        self.assertEqual(report['lemmas_by_article_join'], {'unique_article': 2})
        self.assertEqual(report['lemmas_by_article_evidence'], {'no_stem_written': 1, 'some_stems_written': 1})
        self.assertEqual(report['witness_stems_by_state'], {'witness_stem_absent_from_candidate_block': 2, 'witness_stem_in_candidate_block': 1,
                                                            'witness_stem_respells_a_candidate_stem_with_u_or_v': 1})
        self.assertEqual(report['witness_stems_by_article_evidence'], {'article_head': 1, 'latin_quotation': 1, 'nothing_in_article': 2})
        self.assertEqual(report['lost_forms_by_best_article_evidence'], {'article_head': 1, 'latin_quotation': 1, 'nothing_in_article': 2})
        self.assertEqual(report['lost_forms_by_stem_state'], {'witness_stem_absent_from_candidate_block': 2, 'witness_stem_in_candidate_block': 1,
                                                              'witness_stem_respells_a_candidate_stem_with_u_or_v': 1})
        self.assertIn({'stem_state': 'witness_stem_absent_from_candidate_block', 'article_evidence': 'article_head', 'forms': 1},
                      report['lost_forms_by_stem_state_and_article_evidence'])
        self.assertEqual(report['lost_forms_written_in_their_article'], 1)
        # only the lemmas of the heading count, and the doublet lemma is told from the other dossiers
        self.assertEqual(report['witness_voice_doublets'], {
            'dossier_lemmas': 1, 'dossier_lemmas_with_lost_forms': 0, 'lost_forms': 0,
            'voice_only_readings': [{'lemmas': 'under_other_dossiers', 'voice_pair': '2>5', 'readings': 2},
                                    {'lemmas': 'under_witness_voice_doublets', 'voice_pair': '5>2', 'readings': 3}]})

    def test_a_form_takes_its_best_evidence_and_a_missing_or_ambiguous_article_is_counted(self):
        lost = {'zf': [('zsequor', '', 'zsecut'), ('zsequor', '', 'zsec')], 'zg': [('zservo', '', 'zseruat')],
                'zh': [('zincarno', '', 'zincarn')]}
        articles = dict(ARTICLES, zservo=None, zincarno=False)
        report = m.dossiers(lost, category_of, CANDIDATE, WITNESS, articles, lambda word: READINGS.get(word, []))
        self.assertEqual(report['lost_forms_by_best_article_evidence'], {'article_head': 1, 'no_article_join': 2})
        self.assertEqual(report['lemmas_by_article_join'], {'ambiguous_article_join': 1, 'no_article_join': 1, 'unique_article': 1})
        self.assertEqual(report['lemmas_by_article_evidence'], {'no_article_join': 2, 'some_stems_written': 1})
        self.assertEqual(report['witness_voice_doublets']['lost_forms'], 1)
        self.assertEqual(report['witness_voice_doublets']['voice_only_readings'], [])


class Compositions(unittest.TestCase):
    def test_base_is_what_follows_the_preverb_in_the_literal_or_mapped_name(self):
        compounds = {'zdefakiscor': {'zde-fakiscor', 'zdi-fakiscor'}, 'zambiguous': {'zde-zone', 'zde-ztwo'}}
        self.assertEqual(m.composition_base('zcon-sekuor', 'zcon', compounds), 'sekuor')
        self.assertEqual(m.composition_base('zob-serbo#2', 'zob', compounds), 'serbo#2')
        self.assertEqual(m.composition_base('zdefakiscor', 'zde', compounds), 'fakiscor')
        for lemma, preverb in (('zcon-sekuor', ''), ('zcon-sekuor', 'zob'), ('zcon-', 'zcon'), ('zambiguous', 'zde'), ('zunknown', 'zde')):
            self.assertIsNone(m.composition_base(lemma, preverb, compounds), lemma)

    def test_compound_names_map_the_reported_name_to_its_literal_compositions(self):
        names = m.compound_names(b'zde-fakiscor zdefakiscor\nzdi-fakiscor zdefakiscor\nzlone\n\nza zb zc\n')
        self.assertEqual(dict(names), {'zdefakiscor': {'zde-fakiscor', 'zdi-fakiscor'}})

    def test_lost_compositions_follow_their_base(self):
        compounds = {'zdefakiscor': {'zde-fakiscor'}}
        report = m.compositions(LOST, category_of, CANDIDATE, compounds, {'zadhorkor', 'zdefakiscor'})
        self.assertEqual((report['lost_forms'], report['names'], report['readings']), (5, 5, 5))
        self.assertEqual(report['lost_forms_by_base_category'], {
            'base_not_identified': 1, m.DOSSIER: 1, 'curated_lemma_without_definition:unjoined:deponent_article_for_active_lemma': 1,
            'lemma_outside_curated_witness_and_candidate': 2})
        self.assertEqual(report['lost_forms_by_base_stem'], {'base_not_identified': 1, 'base_stem_absent_from_candidate_block': 1,
                                                             'base_stem_in_candidate_block': 1, 'base_without_candidate_block': 2})
        self.assertEqual(report['lost_forms_by_compound_name'], {
            'base_not_identified': 1, 'compound_name_has_candidate_block': 1, 'compound_name_has_projected_header': 1,
            'no_article_under_the_compound_name': 1, 'other_voice_of_compound_name_has_article': 1})
        self.assertIn({'identifier': 'hyphenated', 'base_category': m.DOSSIER, 'base_stem': 'base_stem_absent_from_candidate_block',
                       'compound_name': 'compound_name_has_candidate_block', 'readings': 1, 'forms': 1, 'names': 1}, report['groups'])
        self.assertIn({'identifier': 'mapped_composition', 'base_category': 'lemma_outside_curated_witness_and_candidate',
                       'base_stem': 'base_without_candidate_block', 'compound_name': 'compound_name_has_projected_header',
                       'readings': 1, 'forms': 1, 'names': 1}, report['groups'])
        # an empty candidate block is no block, for the base as for the compound name
        empty = m.compositions({'zf': [('zx-zempty', 'zx', 'zs')]}, lambda lemma: 'native_preverb_identifier:hyphenated', CANDIDATE, {}, set())
        self.assertEqual(empty['groups'][0]['base_stem'], 'base_without_candidate_block')
        respelled = m.compositions({'zf': [('zx-zservo', 'zx', 'zseruat')]}, lambda lemma: 'native_preverb_identifier:hyphenated',
                                   CANDIDATE, {}, set())
        self.assertEqual(respelled['groups'][0]['base_stem'], 'base_stem_respells_a_candidate_stem_with_u_or_v')


class Measure(unittest.TestCase):
    def test_only_completely_lost_forms_are_read_and_articles_are_joined_by_headword(self):
        rows = [{'headword': 'zac-cli_no', 'id': 'n1', 'fields': []},
                {'headword': 'ztwice', 'id': 'n1', 'fields': []}, {'headword': 'ztwi-ce', 'id': 'n1', 'fields': []},
                {'headword': 'zbroken', 'id': 'n9', 'fields': [], 'projection_error': 'unprojected'}]
        delta = [{'form': 'zadclinat', 'removed': [{'signature': [], 'multiplicity': 1}], 'rebuilt_count': 0},
                 {'form': 'zkept', 'removed': [{'signature': [], 'multiplicity': 1}], 'rebuilt_count': 2},
                 {'form': 'znew', 'removed': [], 'rebuilt_count': 0}]
        readings = {'zadclinat': [('zacclino', '', 'zadclinat'), ('zacclino', '', 'zadclinat')], 'zkept': [('zacclino', '', 'zacclin')]}
        seen = []
        def readings_of(form):
            seen.append(form); return readings.get(form, [])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'delta.jsonl'
            path.write_text(''.join(json.dumps(row) + '\n' for row in delta))
            self.assertEqual(m.lost_readings(path, readings_of), {'zadclinat': [('zacclino', '', 'zadclinat')]})
            self.assertEqual(seen, ['zadclinat']); seen.clear()
            report = m.measure(path, readings_of, lambda lemma: m.DOSSIER, {b'zacclino': [b':de:zac-cli_n\tare_vb']},
                               {b'zacclino': [b':de:zac-cli_n\tare_vb', b':de:zad-cli_n\tare_vb']}, {}, rows, {'n1': ARTICLE}, projection)
        self.assertEqual(report['scope'], m.SCOPE); self.assertEqual(report['completely_lost_forms'], 1)
        first = report['decision_1_changed_definition_dossiers']
        self.assertEqual(first['witness_stems_by_state'], {'witness_stem_absent_from_candidate_block': 1})
        # the quotation writes the lost form itself, which the baseline reads through the witness stem
        self.assertEqual(first['lost_forms_by_best_article_evidence'], {'latin_quotation': 1})
        self.assertEqual(first['lost_forms_written_in_their_article'], 1)
        self.assertEqual(report['decision_2_native_preverb_compositions']['lost_forms'], 0)
        articles = m.joined_articles({'zacclino', 'ztwice', 'zbroken', 'znone'}, rows, {'n1': ARTICLE}, projection)
        self.assertEqual((articles['ztwice'], articles['zbroken'], articles['znone']), (False, None, None))
        self.assertEqual(articles['zacclino']['prefixes'], {'zadc'})

    def test_reader_readings_are_cached_and_bare(self):
        class Row:
            lemma = b'zsequor'; preverb = b'zcon'; stem = b'zse^cu_t'
        class Reader:
            calls = 0
            def analyses(self, form, require_untruncated):
                self.calls += 1; return [Row()]
        reader = Reader(); readings = m.reader_readings(reader)
        self.assertEqual(readings('zf'), [('zsequor', 'zcon', 'zsecut')]); readings('zf')
        self.assertEqual(reader.calls, 1)


if __name__ == '__main__':
    unittest.main()
