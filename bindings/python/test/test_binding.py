# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import os
from pathlib import Path
import pickle
import subprocess
import tempfile
import unittest

from libmorpheus import (
    AnalysisOption,
    GenerationOptions,
    Generations,
    Language,
    Library,
    Meter,
    MorpheusError,
    Number,
    Option,
    PartOfSpeech,
    ScansionOptions,
    Scansion,
    Status,
    Syllable,
    TruncatedField,
    has_morph_flag,
)


class BindingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        repository = Path(__file__).resolve().parents[3]
        Path(tempfile.gettempdir()).mkdir(parents=True, exist_ok=True)
        cls.temporary = tempfile.TemporaryDirectory(
            prefix="libmorpheus-python-test-"
        )
        cls.library_path = Path(cls.temporary.name) / "libmorpheus-fixture.so"
        # A library from before the skipped-record count, without that symbol.
        cls.earlier_library_path = (
            Path(cls.temporary.name) / "libmorpheus-fixture-earlier.so"
        )
        for path, definitions in (
            (cls.library_path, []),
            (cls.earlier_library_path, ["-DMORPHEUS_FIXTURE_WITHOUT_SKIPPED_RECORDS", "-DMORPHEUS_FIXTURE_WITHOUT_SCAN"]),
        ):
            subprocess.run(
                [
                    os.environ.get("CC", "cc"),
                    "-std=c17",
                    "-shared",
                    "-fPIC",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    *definitions,
                    f"-I{repository / 'include'}",
                    str(Path(__file__).with_name("fixture.c")),
                    "-o",
                    str(path),
                ],
                check=True,
            )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temporary.cleanup()

    def test_preserves_multiple_analyses_nulls_masks_and_dual(self) -> None:
        with Library(self.library_path) as library:
            with library.context("fixture-stemlib", Language.GREEK) as context:
                raw = context.analyze_raw("bi/ou", AnalysisOption.STRICT_CASE)
                analyses = context.analyze("bi/ou", AnalysisOption.STRICT_CASE)

        self.assertEqual(len(raw), 2)
        self.assertEqual(len(analyses), 2)
        self.assertIsNone(analyses[0].person)
        self.assertEqual(analyses[0].dialects, ("epic",))
        self.assertEqual(analyses[1].dialects, ("attic", "ionic"))
        self.assertEqual(analyses[1].grammatical_number, "dual")
        self.assertEqual(analyses[1].genders, ("feminine", "masculine"))
        self.assertEqual(
            analyses[1].grammatical_cases,
            ("accusative", "nominative"),
        )
        self.assertEqual(analyses[1].truncated_fields, ("lemma",))
        self.assertTrue(has_morph_flag(raw, 36))
        self.assertTrue(has_morph_flag(analyses, "rare"))
        self.assertFalse(has_morph_flag(analyses, "enclitic"))
        self.assertEqual(raw[1].truncated_fields, int(TruncatedField.LEMMA))

    def test_keeps_the_former_name_of_the_options(self) -> None:
        self.assertIs(Option, AnalysisOption)

    def test_scans_and_names_the_syllables(self) -> None:
        with Library(self.library_path) as library:
            with library.context("fixture-stemlib", Language.LATIN) as context:
                plain = context.scan("ta to te ti tu")
                verse = context.scan(
                    "ta to", ScansionOptions(meter=Meter.HEXAMETER, result_limit=2)
                )

        self.assertEqual(len(plain), 1)
        self.assertIsInstance(plain[0], Scansion)
        self.assertIsNone(plain[0].meter)
        self.assertEqual(plain[0].penalty, 0)
        self.assertEqual(plain[0].word_count, 5)
        self.assertEqual(plain[0].pattern, "u-?x")
        first, second, third, fourth, fifth = plain[0].syllables
        self.assertIsInstance(first, Syllable)
        self.assertEqual(
            (first.word, first.offset, first.length, first.text),
            (0, 1, 1, "a"),
        )
        self.assertEqual((first.quantity, first.weight), ("short", "light"))
        self.assertEqual(second.flags, ("closed", "lengthened"))
        self.assertEqual((third.weight, third.evidence), ("either", "readings"))
        self.assertEqual((fourth.weight, fourth.flags), ("none", ("elided",)))
        self.assertEqual(fifth.flags, ("verse-end",))
        self.assertEqual(fifth.word_offset, 12)
        self.assertEqual([item.penalty for item in verse], [10, 400])
        self.assertEqual(verse[0].meter, "hexameter")
        self.assertEqual(verse[0].syllables[0].foot, 1)

    def test_scan_checks_its_options_and_its_text(self) -> None:
        with Library(self.library_path) as library:
            with library.context("fixture-stemlib", Language.LATIN) as context:
                for limit in (-1, 17, True, 1.0):
                    with self.assertRaisesRegex(ValueError, "result_limit"):
                        context.scan("ta", ScansionOptions(result_limit=limit))
                for meter in (9, True, 1.0):
                    with self.assertRaisesRegex(ValueError, "unknown meter"):
                        context.scan("ta", ScansionOptions(meter=meter))
                with self.assertRaises(MorpheusError) as caught:
                    context.scan("μῆνιν")
                self.assertEqual(caught.exception.status, Status.INVALID_ARGUMENT)

    def test_scan_needs_a_library_that_can_scan(self) -> None:
        with Library(self.earlier_library_path) as library:
            with library.context("fixture-stemlib", Language.LATIN) as context:
                self.assertIsInstance(context.analyze("ta"), tuple)
                with self.assertRaisesRegex(RuntimeError, "0.9.0"):
                    context.scan("ta")

    def test_reports_skipped_generation_records(self) -> None:
        with Library(self.library_path) as library:
            with library.context("fixture-stemlib", Language.GREEK) as context:
                generations = context.generate("lo/gos")
                partial = context.generate("partial")
                raw_partial = context.generate_raw("partial")
                missing = context.generate("missing")

        self.assertIsInstance(generations, Generations)
        self.assertIsInstance(generations, tuple)
        self.assertEqual(generations.skipped_records, 0)
        self.assertEqual(len(partial), 0)
        self.assertEqual(partial.skipped_records, 2)
        self.assertEqual(raw_partial.skipped_records, 2)
        self.assertEqual(missing, ())
        self.assertEqual(missing.skipped_records, 0)
        restored = pickle.loads(pickle.dumps(partial))
        self.assertEqual(restored.skipped_records, 2)

    def test_reports_no_skipped_records_with_an_earlier_library(self) -> None:
        # Earlier libraries fail the request instead of skipping a record.
        with Library(self.earlier_library_path) as library:
            with library.context("fixture-stemlib", Language.GREEK) as context:
                partial = context.generate("partial")
                generations = context.generate("lo/gos")

        self.assertEqual(partial.skipped_records, 0)
        self.assertEqual(len(generations), 3)
        self.assertEqual(generations.skipped_records, 0)

    def test_preserves_multiple_generations_masks_and_duals(self) -> None:
        with Library(self.library_path) as library:
            with library.context("fixture-stemlib", Language.GREEK) as context:
                raw = context.generate_raw("lo/gos")
                generations = context.generate("lo/gos")
                duals = context.generate(
                    "lo/gos", GenerationOptions(number=Number.DUAL)
                )
                singulars = context.generate(
                    "lo/gos", GenerationOptions(exclude_duals=True)
                )

        self.assertEqual(len(raw), 3)
        self.assertEqual(len(generations), 3)
        self.assertEqual(len(duals), 2)
        self.assertEqual(len(singulars), 1)
        self.assertEqual(generations[0].grammatical_number, "singular")
        self.assertEqual(generations[1].grammatical_number, "dual")
        self.assertEqual(generations[1].dialects, ("attic", "ionic"))
        self.assertEqual(generations[1].genders, ("feminine", "masculine"))
        self.assertEqual(
            generations[1].grammatical_cases,
            ("accusative", "nominative"),
        )
        self.assertEqual(generations[1].surface, generations[2].surface)
        self.assertNotEqual(
            generations[1].grammatical_cases,
            generations[2].grammatical_cases,
        )
        self.assertTrue(has_morph_flag(raw, "rare"))
        self.assertTrue(has_morph_flag(generations, "rare"))
        self.assertEqual(generations[2].truncated_fields, ("surface",))
        self.assertEqual(
            raw[2].truncated_fields,
            int(TruncatedField.WORKWORD),
        )

    def test_normalized_records_share_their_name_tuples(self) -> None:
        with Library(self.library_path) as library:
            with library.context("fixture-stemlib", Language.GREEK) as context:
                first = context.generate("lo/gos")
                second = context.generate("lo/gos")
                raw = context.generate_raw("lo/gos")

        # The same codes give the same tuple object, across calls; tuples are
        # immutable, so sharing them changes nothing for callers.
        for left, right in zip(first, second):
            self.assertIs(left.dialects, right.dialects)
            self.assertIs(left.genders, right.genders)
            self.assertIs(left.grammatical_cases, right.grammatical_cases)
            self.assertIs(left.morph_flags, right.morph_flags)
            self.assertIs(left.truncated_fields, right.truncated_fields)
        self.assertEqual(first, second)
        for normalized, record in zip(first, raw):
            for name in normalized.morph_flags:
                self.assertTrue(has_morph_flag(record, name))

    def test_direct_decoding_matches_normalized_raw_records(self) -> None:
        # analyze() and generate() decode the record bytes directly; they must
        # agree with normalizing the raw records field for field.
        from libmorpheus._types import normalize_analysis, normalize_generation

        with Library(self.library_path) as library:
            with library.context("fixture-stemlib", Language.GREEK) as context:
                analyses = context.analyze("bi/ou", AnalysisOption.STRICT_CASE)
                raw_analyses = context.analyze_raw("bi/ou", AnalysisOption.STRICT_CASE)
                generations = context.generate("lo/gos")
                raw_generations = context.generate_raw("lo/gos")

        self.assertTrue(analyses)
        self.assertEqual(analyses, tuple(map(normalize_analysis, raw_analyses)))
        self.assertEqual(generations, tuple(map(normalize_generation, raw_generations)))

    def test_generation_filters_limits_and_empty_results(self) -> None:
        with Library(self.library_path) as library:
            with library.context("fixture-stemlib", Language.GREEK) as context:
                self.assertEqual(context.generate("missing"), ())
                self.assertEqual(
                    context.generate(
                        "lo/gos",
                        GenerationOptions(part_of_speech=PartOfSpeech.VERB),
                    ),
                    (),
                )
                with self.assertRaises(MorpheusError) as caught:
                    context.generate(
                        "lo/gos", GenerationOptions(result_limit=1)
                    )
        self.assertEqual(caught.exception.status, Status.RESULT_LIMIT_EXCEEDED)

    def test_generation_flags_reach_the_native_options(self) -> None:
        from libmorpheus._library import _generation_options

        self.assertEqual(_generation_options(GenerationOptions()).flags, 0)
        self.assertEqual(
            _generation_options(GenerationOptions(exclude_duals=True)).flags, 1
        )
        self.assertEqual(
            _generation_options(
                GenerationOptions(exclude_preverb_variants=True)
            ).flags,
            2,
        )
        self.assertEqual(
            _generation_options(GenerationOptions(exhaustive=True)).flags, 4
        )

    def test_reports_native_status_and_enforces_lifetimes(self) -> None:
        library = Library(self.library_path)
        context = library.context("fixture-stemlib", Language.LATIN)
        with self.assertRaisesRegex(RuntimeError, "Close all Morpheus contexts"):
            library.close()
        with self.assertRaises(MorpheusError) as caught:
            context.analyze("error")
        self.assertEqual(caught.exception.status, Status.INPUT_TOO_LONG)
        context.close()
        context.close()
        with self.assertRaisesRegex(RuntimeError, "context is closed"):
            context.analyze("bi/ou", AnalysisOption.STRICT_CASE)
        library.close()
        library.close()
        with self.assertRaisesRegex(RuntimeError, "library is closed"):
            library.context("fixture-stemlib", Language.GREEK)

    def test_names_the_stemlib_and_language_a_context_fails_to_open(self) -> None:
        with Library(self.library_path) as library:
            with self.assertRaises(MorpheusError) as caught:
                library.context("missing-stemlib", Language.LATIN)
        self.assertEqual(caught.exception.status, Status.STEMLIB_ERROR)
        self.assertEqual(
            str(caught.exception),
            "opening missing-stemlib for Latin failed: "
            "stemlib is unavailable or incomplete",
        )

    def test_validates_python_inputs_before_native_calls(self) -> None:
        with Library(self.library_path) as library:
            with self.assertRaisesRegex(ValueError, "NUL byte"):
                library.context("fixture\0stemlib", Language.GREEK)
            with library.context("fixture-stemlib", Language.GREEK) as context:
                with self.assertRaisesRegex(ValueError, "NUL byte"):
                    context.analyze("bi\0ou")
                with self.assertRaisesRegex(ValueError, "exceed uint64"):
                    context.analyze("bi/ou", AnalysisOption(1 << 64))
                with self.assertRaisesRegex(ValueError, "NUL byte"):
                    context.generate("lo\0gos")
                for value in (-1, True, 65_537):
                    with self.subTest(result_limit=value):
                        with self.assertRaisesRegex(ValueError, "result_limit"):
                            context.generate(
                                "lo/gos", GenerationOptions(result_limit=value)
                            )

    def test_refuses_codes_that_ctypes_would_change(self) -> None:
        # 2**32 would be 0, no filter or Greek, and 1.9 would be 1.
        with Library(self.library_path) as library:
            for value, error in ((2**32, ValueError), (-1, ValueError), (1.9, TypeError), ("1", TypeError), (None, TypeError)):
                with self.subTest(value), self.assertRaisesRegex(error, "language must be one of its values"):
                    library.context("fixture-stemlib", value)
            with library.context("fixture-stemlib", Language.GREEK) as context:
                for value, error in ((2**32, ValueError), (-1, ValueError), (1.9, TypeError), ("1", TypeError)):
                    with self.subTest(value), self.assertRaisesRegex(error, "tense must be one of its values"):
                        context.generate("lo/gos", GenerationOptions(tense=value))
                for value in (1.5, "1", None):
                    with self.subTest(value), self.assertRaisesRegex(TypeError, "options must be"):
                        context.analyze("bi/ou", value)


if __name__ == "__main__":
    unittest.main()
