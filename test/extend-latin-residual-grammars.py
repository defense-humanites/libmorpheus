#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Synthetic checks for the residual-grammar extension; no source lemma appears."""
import importlib.util
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'tools/extend-latin-residual-grammars.py'
spec = importlib.util.spec_from_file_location('m', SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
v = m.vowel_initial


def row(headword, grammars, *alternates, tail=(('pos', 'v. a.'),)):
    grammars = (grammars,) if isinstance(grammars, str) else grammars
    fields = [{'name': 'orth', 'projection': headword}] + [{'name': 'orth', 'projection': a} for a in alternates]
    fields += [{'name': 'itype', 'projection': g} for g in grammars] + [{'name': n, 'projection': t} for n, t in tail]
    return {'headword': headword, 'fields': fields, 'projection_error': None, 'id': 'n' + headword}


def records(head, grammar):
    """What the stand-in lexer emits for one grammar field it reads."""
    bare = re.sub(r'#[1-9]$', '', head)
    if grammar == 'a_ri':
        return [':de:%s\tare_vb dep' % bare[:-2]]
    if grammar in ('a_re', 'a_vi, a_tum, 1'):
        return [':de:%s\tare_vb' % bare[:-1]]
    if grammar == 'e^re':
        return [':vs:%s\tconj3' % re.sub(r'or$|o$', '', bare)]
    if grammar == 'cu_tus, 3':
        return [':vs:%s\tconj3' % bare[:-2], ':vs:%scu_t pp4' % bare[:-4]]
    if grammar == 'i^tus, 2':
        return [':vs:%s\tconj2' % bare[:-4], ':vs:%si^t pp4' % bare[:-4]]
    if grammar == 'spexi, spectum, 3':
        return [':vs:%s\tconj3_io' % bare[:-3], ':vs:%sspex perfstem' % bare[:-8], ':vs:%sspect pp4' % bare[:-8]]
    return None


def fake_filters(row, filters, target, name):
    """Stand-in for the four filters: echo the header, and emit the block only for a single grammar the lexer reads."""
    text = v.recovery.render(row); head, rest = text.rstrip('\n').split(' \t', 1)
    grammars = re.findall(r'<itype>([^<]*)</itype>', rest)
    emitted = records(head, grammars[0]) if len(grammars) == 1 else None
    if emitted is None:
        return text.encode()
    before, after = rest.split('<itype>%s</itype>' % grammars[0])
    return ('%s \t%s\n:le:%s\n%s\n%s\n' % (head, before, head.translate(m.NOTATION), '\n'.join(emitted), after)).encode()


def echo(row):
    return v.recovery.render(row).encode()


def run(candidate, rows, filters=fake_filters):
    with patch.object(v, 'filter_output', filters):
        return m.transform(candidate, rows, Path('.'), Path('.'))


CASES = [
    (row('zscru_tor', 'a_ri, a_tus', tail=(('pos', 'v. dep. a.'),)), b':le:zscrutor\n:de:zscru_t\tare_vb dep\n', 'first_deponent', 1),
    (row('zju_ror', 'a_tus sum', tail=(('pos', 'v. dep.'),)), b':le:zjuror\n:de:zju_r\tare_vb dep\n', 'first_deponent', 1),
    (row('zelle^bo^ro', 'are', 'zhell-'), b':le:zelleboro\n:de:zelle^bo^r\tare_vb\n', 'first_active', 1),
    (row('zsubter-la_bor', 'la_bi', tail=(('pos', 'v. dep. n.'),)), b':le:zsubterlabor\n:vs:zsubter-la_b\tconj3\n', 'third_present', 1),
    (row('zcon-se^quor', 'se^cu_tus'), b':le:zconsequor\n:vs:zcon-se^qu\tconj3\n:vs:zcon-se^cu_t pp4\n', 'third_supine', 2),
    (row('e_-lo^quor', 'e_lo^cu_tus'), b':le:eloquor\n:vs:e_-lo^qu\tconj3\n:vs:e_-lo^cu_t pp4\n', 'third_supine', 2),
    (row('zpolli^ce^or', 'i^tus', tail=(('pos', 'v. dep. a.'), ('gen', 'n.'))),
     b':le:zpolliceor\n:vs:zpolli^c\tconj2\n:vs:zpolli^ci^t pp4\n', 'second_supine', 2),
    (row('zmandu_co#1', ('a_vi, a_tum', 'ari', '1')), b':le:zmanduco#1\n:de:zmandu_c\tare_vb\n', 'first_active', 1),
    (row('za-spi^ci^o', ('others except Halm', 'spexi, spectum, 3'), 'zadsp-', 'zasp-'),
     b':le:zaspicio\n:vs:za-spi^c\tconj3_io\n:vs:za-spex perfstem\n:vs:za-spect pp4\n', 'third_io_parts', 3)]


class Named(unittest.TestCase):
    def test_nine_named_grammars_and_no_other(self):
        self.assertEqual(len(m.NAMED), 9)
        self.assertEqual({key for key in m.NAMED if isinstance(key, tuple)},
                         {('a_vi, a_tum', 'ari', '1'), ('others except Halm', 'spexi, spectum, 3')})
        self.assertEqual({shape for shape, _, _ in m.NAMED.values()}, set(m.RECORDS)); self.assertEqual(set(m.HANDLERS), set(m.RECORDS))
        # Every grammar names the headword ending it holds under; none belongs to the first extension.
        self.assertFalse(set(m.NAMED) & set(v.NAMED))
        # No named single grammar is a literal of the filters; each equivalent is one, or the regular parts with a digit.
        lexers = ''.join((SCRIPT.parents[1] / 'src/gkdict' / name).read_text(errors='replace') for name in ('conj1.l', 'latvb.l'))
        for grammar, (_, readable, _) in m.NAMED.items():
            if isinstance(grammar, str):
                self.assertNotIn('"<itype>%s</itype>"' % grammar, lexers)
            self.assertTrue('"<itype>%s</itype>"' % readable in lexers or re.search(r', [1-4]$', readable), readable)
        # The grammars left to a decision stay out.
        for excluded in ('a_vi', 'ecferre', ('i^lu^i', 'ultum, 4'), 'na_tus, nasci'):
            self.assertNotIn(excluded, m.NAMED)

    def test_written_participle_closes_the_supine_from_where_the_present_meets_it(self):
        self.assertTrue(m.closes_the_supine('zcon-se^qu', 'zcon-se^cu_t', 'se^cu_tus'))
        self.assertTrue(m.closes_the_supine('e_-lo^qu', 'e_-lo^cu_t', 'e_lo^cu_tus'))
        self.assertTrue(m.closes_the_supine('zpolli^c', 'zpolli^ci^t', 'i^tus'))
        # A reduplicated or misplaced participle is not the header's.
        self.assertFalse(m.closes_the_supine('zse^qu', 'zse^se^cu_t', 'se^cu_tus'))
        self.assertFalse(m.closes_the_supine('zcon-se^qu', 'zcom-se^cu_t', 'se^cu_tus'))
        self.assertFalse(m.closes_the_supine('zcon-se^qu', 'zcon-lo^cu_t', 'se^cu_tus'))
        self.assertFalse(m.closes_the_supine('zpolli^c', 'zpolli^ci^t', 'i^tum'))


class Transform(unittest.TestCase):
    def test_each_grammar_creates_its_block_in_place_of_the_echo(self):
        for header, expected, shape, added in CASES:
            candidate = b':le:other\n:vs:oth\tconj3\n' + echo(header) + b'tail \t\n'
            data, counts = run(candidate, [header])
            self.assertIn(expected, data, header['headword']); self.assertNotIn(b'<itype>', data)
            self.assertTrue(data.startswith(b':le:other\n:vs:oth\tconj3\n' + header['headword'].encode() + b' \t'))
            self.assertTrue(data.endswith(b'tail \t\n'))
            self.assertEqual(counts, {'added_records': added, 'created_' + shape: 1, 'created_lemma_blocks': 1, 'named_shape_headers': 1})
        rows = [header for header, _, _, _ in CASES]
        data, counts = run(b''.join(echo(r) for r in rows), rows)
        self.assertEqual((counts['created_lemma_blocks'], counts['added_records']), (9, 14)); self.assertEqual(data.count(b':le:'), 9)

    def test_rewritten_header_keeps_one_grammar_field_and_every_other_field(self):
        header = row('zmandu_co#1', ('a_vi, a_tum', 'ari', '1'), 'zmand-')
        fields = [(f['name'], f['projection']) for f in v.rewritten_header(header, 'a_vi, a_tum, 1')['fields']]
        self.assertEqual(fields, [('orth', 'zmandu_co#1'), ('orth', 'zmand-'), ('itype', 'a_vi, a_tum, 1'), ('pos', 'v. a.')])
        self.assertEqual(len([f for f in header['fields'] if f['name'] == 'itype']), 3)

    def test_headword_ending_is_required(self):
        for headword, grammar in (('zscru_to', 'a_ri, a_tus'), ('zju_ro', 'a_tus sum'), ('zelle^bo^ror', 'are'), ('zsubter-la_bo', 'la_bi'),
                                  ('zsubter-ca_bor', 'la_bi'), ('zcon-lo^quor', 'se^cu_tus'), ('ze_-se^quor', 'e_lo^cu_tus'),
                                  ('zpolli^ci^or', 'i^tus'), ('zpolli^ce^o', 'i^tus'), ('zmandu_cor', ('a_vi, a_tum', 'ari', '1')),
                                  ('za-spi^co', ('others except Halm', 'spexi, spectum, 3'))):
            header = row(headword, grammar)
            self.assertEqual(run(echo(header), [header]), (echo(header), {'named_shape_headers': 1, 'withheld_headword_ending': 1}), headword)

    def test_other_grammars_and_other_field_sequences_are_not_touched(self):
        rows = [row('ztrans-le_go', 'a_vi'), row('zef-fe^ro', 'ecferre'), row('zde_-si^li^o', ('i^lu^i', 'ultum, 4')),
                row('znascor', 'na_tus, nasci'), row('zmandu_co', ('a_vi, a_tum', '1')), row('zmandu_co', ('a_vi, a_tum', 'ari')),
                row('za-spi^ci^o', ('spexi, spectum, 3', 'others except Halm')), row('zscru_tor', ('a_ri, a_tus', '1')),
                row('zju_ror', 'a_ri'), dict(row('zju_ror', 'a_tus sum'), projection_error='unprojected'), row('zju_ror', ())]
        candidate = b''.join(echo(r) for r in rows)
        self.assertEqual(run(candidate, rows), (candidate, {}))

    def test_bounds(self):
        header = row('zcon-se^quor', 'se^cu_tus'); block = b':le:zconsequor\n:vs:zcon-se^qu\tconj3\n'
        # A candidate block for the lemma, a header echoed twice, or a header the candidate source does not hold, withholds the block.
        for reason, candidate in (('withheld_candidate_block_exists', echo(header) + block),
                                  ('withheld_header_echo_not_unique', echo(header) * 2), ('withheld_header_not_in_candidate', b'')):
            self.assertEqual(run(candidate, [header]), (candidate, {'named_shape_headers': 1, reason: 1}), reason)
        self.assertEqual(run(echo(header), [header], lambda r, f, t, n: block)[1],
                         {'named_shape_headers': 1, 'withheld_lexer_reads_the_header': 1})
        self.assertEqual(run(echo(header), [header], lambda r, f, t, n: echo(r))[1],
                         {'named_shape_headers': 1, 'withheld_replay_yields_no_block_for_the_lemma': 1})

    def test_replayed_records_must_be_those_the_grammar_names(self):
        cases = [(row('zcon-se^quor', 'se^cu_tus'), b':le:zconsequor\n:vs:zcon-se^qu\tconj3\n'),
                 (row('zcon-se^quor', 'se^cu_tus'), b':le:zconsequor\n:vs:zcon-se^qu\tconj3\n:vs:zcon-se^se^cu_t pp4\n'),
                 (row('zcon-se^quor', 'se^cu_tus'), b':le:zconsequor\n:vs:zcon-se^qu\tconj2\n:vs:zcon-se^cu_t pp4\n'),
                 (row('zcon-se^quor', 'se^cu_tus'), b':le:zconsequor\n:vs:zcon-se^qu\tconj3\n:vs:zcon-se^cu_t pp4\n:vs:zcon-se^c perfstem\n'),
                 (row('zju_ror', 'a_tus sum'), b':le:zjuror\n:de:zju_r\tare_vb\n'),
                 (row('zelle^bo^ro', 'are'), b':le:zelleboro\n:de:zelle^bo^r\tare_vb dep\n'),
                 (row('zelle^bo^ro', 'are'), b':le:zelleboro\n:vs:zelle^bo^r\tconj1\n'),
                 (row('zsubter-la_bor', 'la_bi'), b':le:zsubterlabor\n:vs:zsubter-la_b\tconj3_io\n'),
                 (row('zpolli^ce^or', 'i^tus'), b':le:zpolliceor\n:vs:zpolli^c\tconj2\n:vs:zpolli^ce^t pp4\n'),
                 (row('za-spi^ci^o', ('others except Halm', 'spexi, spectum, 3')), b':le:zaspicio\n:vs:za-spi^c\tconj3_io\n:vs:za-spex perfstem\n')]
        for header, unexpected in cases:
            odd = lambda r, f, t, n, unexpected=unexpected: echo(r) if r is header else unexpected
            self.assertEqual(run(echo(header), [header], odd),
                             (echo(header), {'named_shape_headers': 1, 'withheld_unexpected_replayed_block': 1}), unexpected)


class Preparation(unittest.TestCase):
    def test_private_output_expected_count_and_report(self):
        header = row('zcon-se^quor', 'se^cu_tus')
        with tempfile.TemporaryDirectory(dir=SCRIPT.parents[2]) as directory:
            p = Path(directory); candidate = p / 'candidate'; headers = p / 'headers'; source = p / 'source'
            lexica = p / 'lexica'; filters = p / 'filters'
            candidate.write_bytes(echo(header)); headers.write_bytes(b'headers'); source.write_bytes(b'source'); lexica.mkdir(); filters.mkdir()
            for stage in v.FILTERS:
                (filters / stage).write_bytes(b'')
            with patch.object(v.first, 'source_rows', return_value=([header], source, 'pinned')), patch.object(v, 'filter_output', fake_filters):
                with self.assertRaisesRegex(ValueError, 'unexpected created block count'):
                    m.prepare(candidate, headers, lexica, filters, p / 'wrong', 2)
                report = m.prepare(candidate, headers, lexica, filters, p / 'ok', 1)
                self.assertIn(b':vs:zcon-se^cu_t pp4\n', (p / 'ok/after.stems').read_bytes())
                self.assertEqual((p / 'ok/after.stems').stat().st_mode & 0o777, 0o600)
                self.assertEqual(report['counts'], {'added_records': 2, 'created_lemma_blocks': 1, 'created_third_supine': 1, 'named_shape_headers': 1})
                self.assertEqual(report['named_shapes'], 9); self.assertEqual(report['scope'], m.SCOPE)
                self.assertNotEqual(m.SCOPE, v.SCOPE)
                with self.assertRaises(FileExistsError):
                    m.prepare(candidate, headers, lexica, filters, p / 'ok', 1)
            with self.assertRaises(ValueError):
                m.prepare(candidate, headers, lexica, filters, SCRIPT.parents[1] / 'inside')


if __name__ == '__main__':
    unittest.main()
