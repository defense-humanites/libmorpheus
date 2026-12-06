#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Synthetic checks for the vowel-initial extension; no source lemma appears."""
import importlib.util
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'tools/extend-latin-vowel-initial-parts.py'
spec = importlib.util.spec_from_file_location('m', SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


def row(headword, grammar, *alternates, tail=(('pos', 'v. a.'),)):
    fields = [{'name': 'orth', 'projection': headword}] + [{'name': 'orth', 'projection': a} for a in alternates]
    fields += [{'name': 'itype', 'projection': grammar}] + [{'name': n, 'projection': v} for n, v in tail]
    return {'headword': headword, 'fields': fields, 'projection_error': None, 'id': 'n' + headword}


def fake_filters(row, filters, target, name):
    """Stand-in for the four filters: echo the header, and emit the block only for the grammars the lexer reads."""
    text = m.recovery.render(row); head, rest = text.rstrip('\n').split(' \t', 1)
    grammar = re.search(r'<itype>([^<]*)</itype>', rest)[1]
    lemma = head.translate(m.NOTATION)
    stem = re.sub(r'(?:i\^?)?o$|or$', '', head)
    if grammar == 'e^re':
        records = [':vs:%s\tconj3' % stem]
    elif grammar == 'a_vi, a_tum, 1':
        records = [':de:%s\tare_vb' % stem]
    elif grammar == 'je_ci, jectum, 3':
        records = [':vs:%s\tconj3_io' % stem, ':vs:%sje_c perfstem' % stem, ':vs:%sject pp4' % stem]
    elif grammar == 'i_vi, or i^i, i_tum, 4':
        records = [':vs:%s\tconj4' % stem, ':vs:%si_v perfstem' % stem, ':vs:%si^ perfstem' % stem, ':vs:%si_t pp4' % stem]
    else:
        return text.encode()
    before, after = rest.split('<itype>%s</itype>' % grammar)
    return ('%s \t%s\n:le:%s\n%s\n%s\n' % (head, before, lemma, '\n'.join(records), after)).encode()


def echo(row):
    return m.recovery.render(row).encode()


def run(candidate, rows):
    with patch.object(m, 'filter_output', fake_filters):
        return m.transform(candidate, rows, Path('.'), Path('.'))


class Parts(unittest.TestCase):
    def test_written_parts_follow_the_lexer_suffix_reading(self):
        self.assertEqual(m.written_parts('i^di, i^tum, 3'), ('i^d', 'i^t'))
        self.assertEqual(m.written_parts('ole_vi, e_tum, 3'), ('ole_v', 'e_t'))
        self.assertEqual(m.written_parts('eptus, 3'), ('', 'ept'))
        self.assertEqual(m.written_parts('i_tum, 3'), ('', 'i_t'))
        self.assertEqual(m.written_parts('e_vi, 3'), ('e_v', ''))
        self.assertEqual(m.written_parts('a_re'), ('', ''))

    def test_anchor_is_the_vowel_in_the_root_then_the_first_root_vowel_then_the_stem_end(self):
        # The vowel occurs in the root: the part replaces the root from its last occurrence.
        self.assertEqual(m.anchored('za-scisc', 'i_t'), 'za-sci_t')
        self.assertEqual(m.anchored('zex-o^lesc', 'e_t'), 'zex-o^le_t')
        self.assertEqual(m.anchored('zex-o^lesc', 'ole_v'), 'zex-ole_v')
        # It does not: the part replaces the root from its first vowel.
        self.assertEqual(m.anchored('za^d-i^pisc', 'ept'), 'za^d-ept')
        # The root has no vowel: the part is appended.
        self.assertEqual(m.anchored('zab-d', 'i^d'), 'zab-di^d')
        # The preverb is never touched, even when it carries the vowel.
        self.assertEqual(m.anchored('zi^n-d', 'i^t'), 'zi^n-di^t')

    def test_eight_named_grammars_and_no_other(self):
        self.assertEqual(len(m.NAMED), 8)
        self.assertEqual(sorted({shape for shape, _ in m.NAMED.values()}),
                         ['and_alternative', 'first_conjugation', 'icio_compound', 'vowel_anchor'])
        self.assertEqual(sorted({readable for _, readable in m.NAMED.values()}),
                         ['a_vi, a_tum, 1', 'e^re', 'i_vi, or i^i, i_tum, 4', 'je_ci, jectum, 3'])
        # No named grammar is a string the lexer reads already, and each begins with a vowel.
        lexer = (SCRIPT.parents[1] / 'src/gkdict/latvb.l').read_text(errors='replace')
        for grammar in m.NAMED:
            self.assertNotIn('<itype>%s</itype>' % grammar, lexer); self.assertIn(grammar[0], 'aeiou')
        # The equivalents latvb reads are literal strings of its table or consonant-initial.
        for readable in ('e^re', 'i_vi, or i^i, i_tum, 4'):
            self.assertIn('"<itype>%s</itype>"' % readable, lexer)


class Transform(unittest.TestCase):
    def test_each_shape_creates_its_block_in_place_of_the_echo(self):
        cases = [
            (row('zab-do', 'i^di, i^tum, 3'), b':le:zabdo\n:vs:zab-d\tconj3\n:vs:zab-di^d perfstem\n:vs:zab-di^t pp4\n', 'vowel_anchor', 3),
            (row('za^d-i^piscor', 'eptus, 3'), b':le:zadipiscor\n:vs:za^d-i^pisc\tconj3\n:vs:za^d-ept pp4\n', 'vowel_anchor', 2),
            (row('za-scisco', 'i_tum, 3', 'zadsc-', 'zasc-'), b':le:zascisco\n:vs:za-scisc\tconj3\n:vs:za-sci_t pp4\n', 'vowel_anchor', 2),
            (row('zex-o^lesco', 'ole_vi, e_tum, 3', tail=()), b':le:zexolesco\n:vs:zex-o^lesc\tconj3\n:vs:zex-ole_v perfstem\n:vs:zex-o^le_t pp4\n', 'vowel_anchor', 3),
            (row('zabello', 'a_vi, a_tum, a_re, 1'), b':le:zabello\n:de:zabell\tare_vb\n', 'first_conjugation', 1),
            (row('zade_-trecto', 'a^vi, a_tum, 1', 'zade_-tracto'), b':le:zadetrecto\n:de:zade_-trect\tare_vb\n', 'first_conjugation', 1),
            (row('za^bi^ci^o', 'e^re, je_ci, jectum, 3', 'zabji^c-'),
             b':le:zabicio\n:vs:za^bi^c\tconj3_io\n:vs:zabji^c\tconj3_io orth\n:vs:za^bje_c perfstem\n:vs:za^bject pp4\n', 'icio_compound', 4),
            (row('zamb-i^o', 'i_vi, and ii, i_tum, 4', tail=()),
             b':le:zambio\n:vs:zamb-\tconj4\n:vs:zamb-i_v perfstem\n:vs:zamb-i^ perfstem\n:vs:zamb-i_t pp4\n', 'and_alternative', 4)]
        for header, expected, shape, records in cases:
            candidate = b':le:other\n:vs:oth\tconj3\n' + echo(header) + b'tail \t\n'
            data, counts = run(candidate, [header])
            self.assertIn(expected, data, header['headword']); self.assertNotIn(b'<itype>', data)
            self.assertTrue(data.startswith(b':le:other\n:vs:oth\tconj3\n' + header['headword'].encode() + b' \t'))
            self.assertTrue(data.endswith(b'tail \t\n'))
            self.assertEqual(counts, {'added_records': records, 'created_' + shape: 1, 'created_lemma_blocks': 1, 'named_shape_headers': 1})

    def test_icio_spelling_needs_the_header_own_prefix_alternate(self):
        for alternates in ((), ('zabje^c-',), ('zabji^c-', 'zabic-')):
            header = row('za^bi^ci^o', 'e^re, je_ci, jectum, 3', *alternates)
            data, counts = run(echo(header), [header])
            self.assertIn(b':vs:za^bje_c perfstem\n:vs:za^bject pp4\n', data); self.assertNotIn(b' orth\n', data)
            self.assertEqual(counts['added_records'], 3)

    def test_other_grammars_are_not_touched(self):
        rows = [row('zex-e^do', 'e_di, e_sum, 3'), row('zambo', 'i_vi, or i^i, i_tum, 4'), row('zaro', 'a_vi, a_tum, 1'),
                dict(row('zab-do', 'i^di, i^tum, 3'), projection_error='unprojected')]
        two = row('zab-do', 'i^di, i^tum, 3'); two['fields'].append({'name': 'itype', 'projection': 'e^re'})
        candidate = b''.join(echo(r) for r in rows + [two])
        self.assertEqual(run(candidate, rows + [two]), (candidate, {}))

    def test_bounds(self):
        header = row('zab-do', 'i^di, i^tum, 3'); block = b':le:zabdo\n:vs:zab-d\tconj3\n'
        cases = {'withheld_candidate_block_exists': echo(header) + block,
                 'withheld_header_echo_not_unique': echo(header) * 2}
        for reason, candidate in cases.items():
            self.assertEqual(run(candidate, [header]), (candidate, {'named_shape_headers': 1, reason: 1}), reason)
        # A header the candidate source does not hold has no echo to replace.
        self.assertEqual(run(b'', [header]), (b'', {'named_shape_headers': 1, 'withheld_header_not_in_candidate': 1}))
        reads = lambda r, f, t, n: block
        with patch.object(m, 'filter_output', reads):
            self.assertEqual(m.transform(echo(header), [header], Path('.'), Path('.'))[1],
                             {'named_shape_headers': 1, 'withheld_lexer_reads_the_header': 1})
        silent = lambda r, f, t, n: echo(r)
        with patch.object(m, 'filter_output', silent):
            self.assertEqual(m.transform(echo(header), [header], Path('.'), Path('.'))[1],
                             {'named_shape_headers': 1, 'withheld_replay_yields_no_block_for_the_lemma': 1})
        other = lambda r, f, t, n: echo(r) if 'i^di' in str(r) else b':le:zother\n:vs:zab-d\tconj3\n'
        with patch.object(m, 'filter_output', other):
            self.assertEqual(m.transform(echo(header), [header], Path('.'), Path('.'))[1],
                             {'named_shape_headers': 1, 'withheld_replay_yields_no_block_for_the_lemma': 1})
        for unexpected in (b':le:zabdo\n:vs:zab-d\tconj3\n:vs:zab-x\tconj3 orth\n', b':le:zabdo\n:de:zab-d\tare_vb\n'):
            odd = lambda r, f, t, n, unexpected=unexpected: echo(r) if 'i^di' in str(r) else unexpected
            with patch.object(m, 'filter_output', odd):
                data, counts = m.transform(echo(header), [header], Path('.'), Path('.'))
            self.assertEqual((data, counts), (echo(header), {'named_shape_headers': 1, 'withheld_unexpected_replayed_block': 1}))
        icio = row('za^bi^ci^o', 'e^re, je_ci, jectum, 3')
        repaired = lambda r, f, t, n: echo(r) if 'e^re' in str(r) else b':le:zabicio\n:vs:za^bi^c\tconj3_io\n:vs:za^bje_c perfstem\n:vs:za^bject pp4\n'
        with patch.object(m, 'filter_output', repaired):
            self.assertEqual(m.transform(echo(icio), [icio], Path('.'), Path('.'))[1],
                             {'named_shape_headers': 1, 'withheld_unexpected_replayed_block': 1})

    def test_one_block_per_replay(self):
        self.assertEqual(m.block(b'zab-do \t<itype>x</itype>\n')[:2], (None, []))
        self.assertEqual(m.block(b'echo\n:le:zabdo\n:vs:zab-d\tconj3\ntail\n')[:2], (b'zabdo', [2]))
        for data in (b':le:a\n:vs:a\tconj3\n:le:b\n:vs:b\tconj3\n', b':le:a\n', b':le:a\necho\n:vs:a\tconj3\n', b':vs:a\tconj3\n'):
            with self.assertRaises(ValueError):
                m.block(data)


class Preparation(unittest.TestCase):
    def test_private_output_expected_count_and_no_overwrite(self):
        header = row('zab-do', 'i^di, i^tum, 3')
        with tempfile.TemporaryDirectory(dir=SCRIPT.parents[2]) as directory:
            p = Path(directory); candidate = p / 'candidate'; headers = p / 'headers'; source = p / 'source'
            lexica = p / 'lexica'; filters = p / 'filters'; target = p / 'out'
            candidate.write_bytes(echo(header)); headers.write_bytes(b'headers'); source.write_bytes(b'source'); lexica.mkdir(); filters.mkdir()
            with patch.object(m.first, 'source_rows', return_value=([header], source, 'pinned')), patch.object(m, 'filter_output', fake_filters):
                with self.assertRaisesRegex(ValueError, 'filter binaries missing'):
                    m.prepare(candidate, headers, lexica, filters, target / 'none')
                for stage in m.FILTERS:
                    (filters / stage).write_bytes(b'')
                with self.assertRaisesRegex(ValueError, 'unexpected created block count'):
                    m.prepare(candidate, headers, lexica, filters, target, 2)
                report = m.prepare(candidate, headers, lexica, filters, p / 'ok', 1)
                self.assertIn(b':vs:zab-di^d perfstem\n', (p / 'ok/after.stems').read_bytes())
                self.assertEqual((p / 'ok/after.stems').stat().st_mode & 0o777, 0o600)
                self.assertEqual(report['counts']['created_lemma_blocks'], 1); self.assertEqual(report['named_shapes'], 8)
                self.assertTrue(report['scope'].startswith('extension, not repair'))
                with self.assertRaises(FileExistsError):
                    m.prepare(candidate, headers, lexica, filters, p / 'ok', 1)
            with self.assertRaises(ValueError):
                m.prepare(candidate, headers, lexica, filters, SCRIPT.parents[1] / 'inside')


if __name__ == '__main__':
    unittest.main()
