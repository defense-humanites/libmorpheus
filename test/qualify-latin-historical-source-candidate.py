#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

spec=importlib.util.spec_from_file_location('candidate',Path(__file__).resolve().parents[1]/'tools/qualify-latin-historical-source-candidate.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


class CandidateTrial(unittest.TestCase):
    def fixture(self):
        row={'headword':'zz-zaro','fields':[{'name':'itype','projection':'zavi or z^i, zatum or z_tum, 3'}]}
        before=[b':vs:zz-zar conj3',b':vs:zz-zav perfstem',b':vs:zz-obsolete perfstem']
        dossier={'source_header':row,'lemma':'zzzaro','before':[{'directive':r.decode(),'multiplicity':1} for r in before]}
        data=b'synthetic echo\r\n:le:zzzaro\n'+b'\n'.join(before)+b'\nprivate echo\n:le:zzother\n:vs:zzother conj1\r\n'
        return dossier,data

    def test_only_selected_block_changes_and_other_bytes_are_retained(self):
        dossier,data=self.fixture();lemma,expected,result,classes=m.replace_selected(data,dossier)
        self.assertEqual(lemma,b'zzzaro');self.assertEqual(sum(expected.values()),5)
        self.assertTrue(result.startswith(b'synthetic echo\r\n:le:zzzaro\n'))
        self.assertTrue(result.endswith(b'private echo\n:le:zzother\n:vs:zzother conj1\r\n'))
        self.assertEqual(classes,{'removed':{'perfect':1},'added':{'perfect':1,'supine':2}})

    def test_duplicate_block_and_changed_selected_records_are_rejected(self):
        dossier,data=self.fixture()
        for altered in (data+b':le:zzzaro\n',data.replace(b'zz-obsolete',b'zz-unreceived'),data.replace(b'conj3',b'conj2')):
            with self.assertRaises(ValueError):m.replace_selected(altered,dossier)

    def test_source_boundaries_and_identity_remain_literal(self):
        dossier,data=self.fixture();dossier['lemma']='zzother'
        with self.assertRaises(ValueError):m.replace_selected(data,dossier)
        dossier,data=self.fixture();dossier['source_header']['headword']='zzzaro'
        with self.assertRaises(ValueError):m.replace_selected(data,dossier)

    def test_candidate_receipt_rejection_precedes_native_or_output_access(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);f=root/'synthetic';f.write_bytes(b'synthetic')
            with self.assertRaisesRegex(ValueError,'receipt differs'):
                m.prepare(SimpleNamespace(candidate=f,review=f,forms=f,output=root/'out'))
            self.assertFalse((root/'out').exists())

    def test_original_rows_are_pinned_per_runtime_and_reported_for_an_unqualified_one(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);table=root/m.RUNTIME_TABLE;table.parent.mkdir(parents=True)
            table.write_bytes(b'synthetic ending table')
            digest=m.native.digest(table);probe='1'*64;name=digest+'+'+probe
            with patch.object(m,'runtime_probe',return_value=probe):
                self.assertEqual(m.runtime(root,root/'library'),name)
                # A runtime nobody qualified yet: measured, never refused.
                self.assertNotIn(name,m.ORIGINAL_ROWS)
                self.assertEqual(m.original_rows(root,7,root/'library'),{'runtime_ending_table_sha256':digest,
                    'runtime_probe_sha256':probe,'analysis_rows':7,'qualified_analysis_rows':None})
                self.assertFalse(m.original_rows_differ(root,7,root/'library'))
                # A qualified runtime: its count is exact.
                m.ORIGINAL_ROWS[name]=7
                try:
                    self.assertFalse(m.original_rows_differ(root,7,root/'library'));self.assertTrue(m.original_rows_differ(root,8,root/'library'))
                    self.assertEqual(m.original_rows(root,8,root/'library')['qualified_analysis_rows'],7)
                finally:del m.ORIGINAL_ROWS[name]
            # The same ending table under another engine is another runtime.
            with patch.object(m,'runtime_probe',return_value='2'*64):
                self.assertNotEqual(m.runtime(root,root/'library'),name)
        probe='4ad279cd83c204c1c866ac8fb09b84e26c9bb2da7d6ee45e6aeba6a6a314940b'
        self.assertEqual(m.ORIGINAL_ROWS,{'62b662c86b1844f3c2b7cc02b4f7cf12535536c92c049aeb2f16766da30e751c+'+probe:2100530,
            '3955d877e17378d1365c6462d8d6ab1b42fba4dcff435c21e260b47457e45ec9+'+probe:2102153,
            '3955d877e17378d1365c6462d8d6ab1b42fba4dcff435c21e260b47457e45ec9+dd27eb97323f2cc1295aa04a5de2a10bfb7e013b2b494c2ecdb70db929bbd492':2102630})
        self.assertEqual(len(m.RUNTIME_PROBE),len(set(m.RUNTIME_PROBE)))
        self.assertTrue(all(word.isascii() and word.isalpha() for word in m.RUNTIME_PROBE))


if __name__=='__main__':unittest.main()
