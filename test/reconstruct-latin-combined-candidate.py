#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Synthetic checks for the combined-candidate stage chain."""
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'tools/reconstruct-latin-combined-candidate.py'
spec = importlib.util.spec_from_file_location('m', SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


class FakeModule:
    """Each stage appends its name; the attribution stage writes under a directory."""
    def __init__(self, name): self.name = name
    def prepare(self, candidate, headers, lexica, *rest):
        output = rest[1] if self.name == 'recover-latin-editor-attributions' else rest[0]
        data = candidate.read_bytes() + self.name.encode() + (rest[-1].encode() if isinstance(rest[-1], str) else b'') + b'\n'
        if self.name == 'recover-latin-editor-attributions':
            output.mkdir(); output = output / 'after.stems'
        output.write_bytes(data)
        return {'counts': {'touched': 1}, 'output_sha256': hashlib.sha256(data).hexdigest()}


class Chain(unittest.TestCase):
    def test_stages_run_in_order_on_each_others_output(self):
        real = m.sibling
        def fake(name):
            if name in {'repair-latin-first-conjugation', 'recover-latin-initial-sense'}:
                return real(name)
            return FakeModule(name)
        with tempfile.TemporaryDirectory(dir=SCRIPT.parents[2]) as directory, patch.object(m, 'sibling', fake):
            p = Path(directory); candidate = p / 'candidate'; candidate.write_bytes(b':le:x\n')
            (p / 'lexica').mkdir(); (p / 'headers').write_bytes(b''); (p / 'filters').mkdir()
            report = m.prepare(candidate, p / 'headers', p / 'lexica', p / 'filters', p / 'out')
            self.assertEqual([s['stage'] for s in report['stages']], [name for name, _ in m.STAGES])
            final = (p / 'out/combined.stems').read_bytes()
            self.assertTrue(final.startswith(b':le:x\nrecover-latin-editor-attributions\n'))
            self.assertIn(b'recover-latin-backlinked-present-classesbacklink\n', final)
            self.assertIn(b'recover-latin-backlinked-present-classesquotation\n', final)
            self.assertEqual(report['output_sha256'], hashlib.sha256(final).hexdigest())
            self.assertEqual(report['stages'][0]['input_sha256'], hashlib.sha256(b':le:x\n').hexdigest())
            for earlier, later in zip(report['stages'], report['stages'][1:]):
                self.assertEqual(earlier['output_sha256'], later['input_sha256'])
            self.assertEqual((p / 'out/combined.stems').stat().st_mode & 0o777, 0o600)
            with self.assertRaises(FileExistsError):
                m.prepare(candidate, p / 'headers', p / 'lexica', p / 'filters', p / 'out')

    def test_extensions_follow_the_combination_without_touching_it(self):
        real = m.sibling
        class Extension:
            def __init__(self, name):
                self.name = name; self.NEEDS_ENGINE = name == 'extend-latin-cited-witness-records'
            def prepare(self, candidate, headers, lexica, filters, output, engine=None):
                if self.NEEDS_ENGINE != (engine is not None):
                    raise AssertionError('engine passed to the wrong extension')
                data = candidate.read_bytes() + b'extended by ' + self.name.encode() + b'\n'
                output.mkdir(); (output / 'after.stems').write_bytes(data)
                return {'counts': {'created_lemma_blocks': 1}, 'output_sha256': hashlib.sha256(data).hexdigest()}
        fake = lambda name: real(name) if name == 'repair-latin-first-conjugation' else Extension(name)
        self.assertEqual(m.EXTENSIONS, (('vowel-initial-parts', 'extend-latin-vowel-initial-parts'),
                                        ('residual-grammars', 'extend-latin-residual-grammars'),
                                        ('cited-witness-records', 'extend-latin-cited-witness-records')))
        self.assertFalse({name for name, _ in m.EXTENSIONS} & {name for name, _ in m.STAGES})
        with tempfile.TemporaryDirectory(dir=SCRIPT.parents[2]) as directory, patch.object(m, 'sibling', fake):
            p = Path(directory); combined = p / 'combined.stems'; combined.write_bytes(b':le:x\n')
            (p / 'lexica').mkdir(); (p / 'headers').write_bytes(b''); (p / 'filters').mkdir()
            # An extension whose proof reads the engine refuses to run without it.
            with self.assertRaisesRegex(ValueError, 'needs the engine'):
                m.extend(combined, p / 'headers', p / 'lexica', p / 'filters', p / 'refused')
            engine = {'library': p / 'library', 'baseline': p / 'baseline', 'tools': p / 'tools'}
            report = m.extend(combined, p / 'headers', p / 'lexica', p / 'filters', p / 'extension', engine)
            final = (p / 'extension/extended.stems').read_bytes()
            middle = b':le:x\nextended by extend-latin-vowel-initial-parts\n'
            second = middle + b'extended by extend-latin-residual-grammars\n'
            self.assertEqual(final, second + b'extended by extend-latin-cited-witness-records\n')
            self.assertEqual(combined.read_bytes(), b':le:x\n')
            self.assertEqual(report['input_sha256'], hashlib.sha256(b':le:x\n').hexdigest())
            self.assertEqual(report['output_sha256'], hashlib.sha256(final).hexdigest())
            # Each extension is applied to the output of the one before it.
            self.assertEqual([(s['stage'], s['input_sha256'], s['output_sha256']) for s in report['stages']],
                             [('vowel-initial-parts', report['input_sha256'], hashlib.sha256(middle).hexdigest()),
                              ('residual-grammars', hashlib.sha256(middle).hexdigest(), hashlib.sha256(second).hexdigest()),
                              ('cited-witness-records', hashlib.sha256(second).hexdigest(), report['output_sha256'])])
            self.assertEqual((p / 'extension/vowel-initial-parts/after.stems').read_bytes(), middle)
            self.assertEqual((p / 'extension/extended.stems').stat().st_mode & 0o777, 0o600)
            with self.assertRaises(FileExistsError):
                m.extend(combined, p / 'headers', p / 'lexica', p / 'filters', p / 'extension', engine)

    def test_private_output_boundary(self):
        with self.assertRaises(ValueError):
            m.prepare(Path('candidate'), Path('headers'), Path('lexica'), Path('filters'), SCRIPT.parents[1] / 'inside')


if __name__ == '__main__':
    unittest.main()
