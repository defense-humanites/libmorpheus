#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Break a small stem library in each way that check-stemlib-data.py knows."""

from contextlib import redirect_stderr, redirect_stdout
import importlib.util
from io import StringIO
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "tools/check-stemlib-data.py"
spec = importlib.util.spec_from_file_location("check_stemlib_data", SCRIPT)
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

FILES = {
    "rule_files/stemtypes.table": "os_ou 06 noun2\nhs_es 01 adj3\nw_stem 01 pp_pr\n"
                                  "irreg_decl3 077 noun3\nindecl_noun 073 indecl3\n",
    "rule_files/derivtypes.table": "ew_denom 01 reg_deriv\n",
    "rule_files/domainlist.table": "*hdt. 13 prose\n",
    "steminds/nomind": "2naus nau=s:nau=s:irreg_decl3:fem:nom:sg\n"
                       "lab| la_b|:la/bion:os_ou:neut:stem_acc\n"
                       "log :lo/gos:os_ou:masc:*hdt.\n",
    "steminds/vbind": "1fhmi fhmi/:fhmi/:w_stem:pres:ind:act:1st:sg:enclitic\n"
                      "3fil :file/w:ew_denom\n"
                      "lu :lu/w:w_stem:mid:pass\n",
    "derivs/indices/derivind": "a :w_stem:ew_denom\nh :w_stem\n",
    "stemsrc/vbs.cmp.ml": "a)na/-lu/w a)nalu/w\na)po/-lu/w a)polu/w\n",
}
RECORDS = [
    ("la/bion", 1, "la_b|", "os_ou neut stem_acc"),
    ("lo/gos", 1, "lo^g", "os_ou,masc *hdt."),
    ("lu/w", 3, "lu_", "w_stem"),
    ("nau=s", 4, "nau=s", "irreg_decl3 fem nom sg"),
]


def generation_index(records, language=1):
    """A version 1 index with one block for each record."""
    strings = b""

    def string(text):
        nonlocal strings
        offset = len(strings)
        strings += text.encode("latin-1") + b"\0"
        return offset

    lemmas = blocks = entries = b""
    for number, (lemma, kind, stem, labels) in enumerate(records):
        lemmas += struct.pack("<QQII", string(lemma), number, 1, 0)
        blocks += struct.pack("<QII", number, 1, 0)
        entries += struct.pack("<IIQQ", kind, 0, string(stem), string(labels))
    header = struct.pack("<8sII6Q", b"MORPHGEN", 1, language, len(records), len(records),
                         len(records), len(strings), 0, 0)
    return header + lemmas + blocks + entries + strings


class CheckTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        for name, content in FILES.items():
            path = self.root / "Greek" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, "utf-8")
        self.generate(RECORDS)

    def generate(self, records):
        (self.root / "gener.index").write_bytes(generation_index(records))

    def edit(self, name, old, new):
        path = self.root / "Greek" / name
        content = path.read_text("utf-8")
        self.assertEqual(content.count(old), 1, old)
        path.write_text(content.replace(old, new), "utf-8")

    def rules(self):
        return sorted({rule for rule, _, _ in check.Check(self.root, "greek").run()})

    def test_sound_library(self):
        self.assertEqual(self.rules(), [])

    def test_each_defect(self):
        nomind, vbind = "steminds/nomind", "steminds/vbind"
        stemtypes, derivind = "rule_files/stemtypes.table", "derivs/indices/derivind"
        for name, old, new, rules in (
            (nomind, "2naus ", "2nαus ", ["not-ascii", "wrong-key"]),
            (nomind, "2naus ", "naus ", ["order", "whole-form", "wrong-key"]),
            (nomind, "log :", "log :lo/gos:os_ou:masc\nlog :", ["key-twice"]),
            (nomind, "log :", "3log :", ["no-class", "order", "wrong-index"]),
            (nomind, "log :", "log ::", ["incomplete", "not-in-analysis"]),
            (nomind, "log :lo/gos:os_ou", "log :lo/gos:os_oy",
             ["no-class", "not-in-analysis", "unknown-label"]),
            (nomind, "masc", "mascc", ["different", "unknown-label"]),
            (nomind, ":neut", ":fem", ["different"]),
            (nomind, "log :lo/gos", "log lig:lo/gos",
             ["not-in-analysis", "not-in-generation", "wrong-key"]),
            (nomind, "log :", "2log :", ["order", "wrong-key"]),
            (nomind, "log :", "lo^g :", ["wrong-key"]),
            (nomind, "log :", "lga log:", ["wrong-key"]),
            (nomind, ":os_ou:masc", ":os_ou:hs_es:masc", ["two-values"]),
            (nomind, ":masc", ":masc:not:doric", ["two-values"]),
            (nomind, "2naus ", "2naus\t", ["incomplete"]),
            (vbind, "mid:pass", "act:pass", ["two-values"]),
            (vbind, "1st:sg", "1st:sg:pl", ["two-values"]),
            (vbind, "1st:sg", "1st:2nd:sg", ["two-values"]),
            (vbind, "1st:sg", "1st:pers1:sg:singular", []),
            (vbind, "3fil", "2fil", ["no-class", "wrong-index"]),
            (vbind, "lu :", "r)r(u :", ["double-rho"]),
            (derivind, "h :w_stem", "h :ew_denom", ["no-class"]),
            (derivind, "h :w_stem", "A :w_stem", ["order"]),
            (derivind, "h :w_stem", "a :w_stem", ["key-twice"]),
            ("stemsrc/vbs.cmp.ml", "a)po/-lu/w ", "a)na/-lu/w ", ["key-twice"]),
            ("stemsrc/vbs.cmp.ml", "a)po/-lu/w ", "a)/-lu/w ", ["order"]),
            (stemtypes, "hs_es 01 adj3", "os_ou 05 adj3", ["declared-twice"]),
            (stemtypes, "hs_es 01 adj3", "eh_ehs 06 noun2", ["same-number"]),
            (stemtypes, "hs_es 01 adj3", "hs_es 01 adj9", ["no-kind"]),
        ):
            with self.subTest(old=old, new=new):
                self.edit(name, old, new)
                rules_found = self.rules()
                (self.root / "Greek" / name).write_text(FILES[name], "utf-8")
                self.assertEqual(rules_found, rules)

    def test_generation_index(self):
        for record, rules in (
            (("lo/gos", 1, "log", "os_ou masc sg dual pl"), ["different", "two-values"]),
            (("lo/gos", 1, "log", "os_ou masc is_group"), ["different"]),
            (("lo/gos", 1, "log", "os_ou masculine end:ois"), []),
            (("lo/gos", 1, "loγ".encode().decode("latin-1"), "os_ou masc"),
             ["not-ascii", "not-in-analysis", "not-in-generation"]),
            (("lo/gos", 1, "log", "os_oy masc"), ["no-class", "not-in-generation",
                                                  "unknown-label"]),
            (("lo/gos", 4, "log", "os_ou masc"), ["wrong-key"]),
            (("lo/gos", 1, "log", "hs_es masc"), ["not-in-analysis", "not-in-generation"]),
        ):
            with self.subTest(record=record):
                self.generate([RECORDS[0], record, *RECORDS[2:]])
                self.assertEqual(self.rules(), rules)

    def test_one_record_as_several_entries(self):
        self.edit("steminds/nomind", "fem:nom:sg",
                  "fem:nom:sg nau=s:nau=s:irreg_decl3:fem:voc:sg")
        self.assertEqual(self.rules(), ["different"])
        self.generate([*RECORDS[:3], ("nau=s", 4, "nau=s", "irreg_decl3 fem nom voc sg")])
        self.assertEqual(self.rules(), [])

    def test_nu_movable_and_proclitics(self):
        self.edit("steminds/nomind", "2naus ", "2e)k e)/k:e)k:indecl_noun:proclitic\n2naus ")
        self.edit("steminds/nomind", "lab| ",
                  "2nausin nausi/n:nau=s:irreg_decl3:fem:dat:pl:nu_movable\nlab| ")
        self.generate([("e)k", 4, "e)k", "indecl_noun proclitic"), *RECORDS])
        self.assertEqual(self.rules(), [])

    def test_exceptions(self):
        exceptions = self.root / "exceptions.tsv"

        def run(*options):
            output = StringIO()
            with redirect_stdout(output):
                status = check.main(["--language", "greek", "--exceptions", str(exceptions),
                                     *options, str(self.root)])
            return status, output.getvalue()

        other = "latin\torder\tnomind\tb after c\tkept\n"
        exceptions.write_text(check.HEADER + other, "utf-8")
        self.edit("steminds/nomind", "masc", "mascc")
        status, output = run()
        self.assertEqual(status, 1)
        self.assertIn("new: unknown-label: nomind:3: mascc", output)
        self.assertEqual(run("--write")[0], 0)
        self.assertIn(other, exceptions.read_text("utf-8"))
        # The reason of a new exception has to be given.
        with self.assertRaises(SystemExit):
            run()
        exceptions.write_text(exceptions.read_text("utf-8").replace("\t?\n", "\t#1\n"), "utf-8")
        self.assertEqual(run()[0], 0)
        self.edit("steminds/nomind", "2naus ", "2a a:a:indecl_noun\n2naus ")
        self.assertEqual(run()[0], 1)
        self.edit("steminds/nomind", "2a a:a:indecl_noun\n", "")
        self.assertEqual(run()[0], 0)
        # An exception that no longer applies has to go.
        self.edit("steminds/nomind", "mascc", "masc")
        status, output = run()
        self.assertEqual(status, 1)
        self.assertIn("gone, remove it from the exceptions: unknown-label", output)
        run("--write")
        self.assertEqual(exceptions.read_text("utf-8"), check.HEADER + other)

    def test_wrong_language(self):
        (self.root / "gener.index").write_bytes(generation_index(RECORDS, 2))
        with self.assertRaises(SystemExit):
            self.rules()

    def test_unusable_arguments(self):
        exceptions = self.root / "exceptions.tsv"
        exceptions.write_text("greekk\torder\tnomind\tb after c\t#1\n", "utf-8")
        with self.assertRaises(SystemExit):
            check.read_exceptions(exceptions)
        with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
            check.main(["--language", "latin", str(self.root)])


if __name__ == "__main__":
    unittest.main()
