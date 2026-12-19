#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""What another Greek stem library changes in the analyses of annotated corpora.

The same engine analyzes the words of the treebanks of measure-corpus-coverage.py with
a baseline and with each candidate. The report counts, for each candidate, the words
that gain or lose an analysis, a lemma, a reading, or a dialect, and how often the
analyses hold the lemma and the morphology that the annotators chose.
docs/alpheios-revision-comparison.md says how to read it.

  python3 tools/compare-stemlib-revisions.py --corpora CORPORA --library libmorpheus.so \\
    --baseline STEMLIB --candidate NAME=STEMLIB --output report.json

The report holds counts only. --details writes the words, for a private reading.
"""
import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import unicodedata
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location('coverage', Path(__file__).with_name('measure-corpus-coverage.py'))
coverage = importlib.util.module_from_spec(spec); spec.loader.exec_module(coverage)

FIELDS = ('person', 'number', 'tense', 'mood', None, 'gender', 'case')  # positions 2 to 8 of a Perseus postag
VALUES = {
    'person': {'1': 'first', '2': 'second', '3': 'third'}, 'number': {'s': 'singular', 'p': 'plural', 'd': 'dual'},
    'tense': {'p': 'present', 'i': 'imperfect', 'r': 'perfect', 'l': 'pluperfect', 't': 'future-perfect', 'f': 'future',
              'a': 'aorist'},
    'mood': {'i': 'indicative', 's': 'subjunctive', 'o': 'optative', 'n': 'infinitive', 'm': 'imperative',
             'p': 'participle'},
    'gender': {'m': 'masculine', 'f': 'feminine', 'n': 'neuter'},
    'case': {'n': 'nominative', 'g': 'genitive', 'd': 'dative', 'a': 'accusative', 'v': 'vocative'}}


def letters(lemma):
    """The letters of a Greek lemma, without its marks, its number, nor the hyphen of a compound."""
    plain = unicodedata.normalize('NFD', lemma).lower().replace('ς', 'σ')
    return re.sub(r'[^α-ωϝ]', '', plain)


def morphology(postag):
    """The features of a Perseus postag, or None for a tag of another kind."""
    if not re.fullmatch(r'[a-z-][\w-]{7,}', postag or '') or postag.startswith('u'):
        return None
    return {field: VALUES[field][mark] for field, mark in zip(FIELDS, postag[1:8]) if field and mark in VALUES[field]}


def agrees(reading, features):
    """Whether a reading has the features annotated. What either leaves out does not count, but for the mood."""
    _, _, person, number, genders, cases, tense, mood, *_ = reading
    wanted = features.get('mood')
    if wanted != mood:
        return False
    if wanted and features.get('tense') not in (None, (tense or '').replace(' ', '-')):
        return False
    if wanted not in (None, 'participle', 'infinitive') and features.get('person') not in (None, person):
        return False
    return all(features.get(field) is None or not given or features[field] in given
               for field, given in (('number', number and (number,)), ('gender', genders), ('case', cases)))


def annotated(path):
    """(word, lemma, postag) for each word that the annotators left whole."""
    root = ET.parse(path).getroot()
    proiel = root.find('.//token') is not None
    for token in root.iter('token' if proiel else 'word'):
        form, lemma, tag = (token.get('form') or '').strip(), token.get('lemma'), token.get('postag') or ''
        if not form or not lemma or token.get('artificial') or token.get('insertion_id') or tag.startswith('u') \
                or token.get('relation') == 'XSEG' or form.startswith('-') or form.endswith('-') or ' ' in form:
            continue
        word, _ = coverage.greek_word(form, tag, False)
        if word:
            yield word, lemma, '' if proiel else tag


def read_corpora(corpora):
    """The words as printed, and the words with their annotation: two counters."""
    forms, gold = Counter(), Counter()
    for language, _, works in coverage.WORKS:
        if language != 'greek':
            continue
        for _, *patterns in works:
            for path in sorted({path for pattern in patterns for path in corpora.glob(pattern)}):
                for tokens in coverage.sentences(path):
                    for word, tag, joined in coverage.words(tokens, path.name):
                        read, _ = coverage.greek_word(word, tag, joined and coverage.PEDALION in path.as_posix())
                        if read:
                            forms[read] += 1
                gold.update(annotated(path))
    return forms, gold


def compare(forms, before, after):
    """Words that change, by kind: {kind: Counter(word)}. before and after: word -> {reading: dialects}."""
    changes = {kind: Counter() for kind in ('lose_every_analysis', 'gain_a_first_analysis', 'lose_a_lemma',
                                            'gain_a_lemma', 'lose_a_reading', 'gain_a_reading', 'change_dialects')}
    for word, count in forms.items():
        old, new = before[word], after[word]
        old_lemmas, new_lemmas = {reading[0] for reading in old}, {reading[0] for reading in new}
        common = old_lemmas & new_lemmas
        for kind, changed in (
                ('lose_every_analysis', old and not new), ('gain_a_first_analysis', new and not old),
                ('lose_a_lemma', new and old_lemmas - new_lemmas), ('gain_a_lemma', old and new_lemmas - old_lemmas),
                ('lose_a_reading', any(reading[0] in common and reading not in new for reading in old)),
                ('gain_a_reading', any(reading[0] in common and reading not in old for reading in new)),
                ('change_dialects', any(reading in new and new[reading] != old[reading] for reading in old))):
            if changed:
                changes[kind][word] += count
    return changes


def agreement(gold, analyses, lemma_letters):
    """Counts of the words whose analyses hold the annotation. Attic: with a reading that is Attic or unlabelled."""
    counts, held = Counter(), {}
    for (word, lemma, tag), count in gold.items():
        readings, wanted, features = analyses[word], letters(lemma), morphology(tag)
        right = [reading for reading in readings if lemma_letters(reading[0]) == wanted]
        attic = [reading for reading, dialects in readings.items()
                 if any(not names or 'attic' in names for names in dialects)]
        counts['annotated'] += count
        counts['lemma_held'] += count * bool(right)
        counts['lemma_held_attic'] += count * any(reading in attic for reading in right)
        counts['readings'] += count * len(readings)
        counts['readings_attic'] += count * len(attic)
        if features is not None:
            counts['annotated_morphology'] += count
            counts['morphology_held'] += count * any(agrees(reading, features) for reading in right)
        held[word, lemma, tag] = bool(right)
    return counts, held


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for option in ('--corpora', '--library', '--baseline', '--output'):
        parser.add_argument(option, type=Path, required=True)
    parser.add_argument('--candidate', action='append', required=True, metavar='NAME=STEMLIB')
    parser.add_argument('--details', type=Path, help='write the words here, for a private reading')
    arguments = parser.parse_args()
    from greek_conversion import convert
    from libmorpheus import Language, Library
    library = Library(arguments.library)
    forms, gold = read_corpora(arguments.corpora)
    typed = {word: convert(word, 'greek', 'beta-code').replace('’', "'") for word in forms.keys() | {key[0] for key in gold}}
    known = {}

    def lemma_letters(lemma):
        if lemma not in known:
            known[lemma] = letters(convert(re.sub(r'[\d^_,/-]|#\d', '', lemma), 'beta-code', 'greek'))
        return known[lemma]

    def analyze(stemlib):
        context, result = library.context(stemlib, Language.GREEK), {}
        for word, beta in typed.items():
            readings = result.setdefault(word, {})
            for a in context.analyze(beta):
                key = (a.lemma, a.part_of_speech, a.person, a.grammatical_number, a.genders, a.grammatical_cases, a.tense,
                       a.mood, a.voices, a.degree)
                readings.setdefault(key, set()).add(a.dialects)
        return result

    def describe(stemlib, analyses):
        counts, held = agreement(gold, analyses, lemma_letters)
        return {'files_sha256': coverage.tree_digest(stemlib / 'Greek'), **counts}, held

    before = analyze(arguments.baseline)
    described, held_before = describe(arguments.baseline, before)
    report = {'corpora': {repository: revision for repository, revision in coverage.REVISIONS.values()},
              'library_sha256': hashlib.sha256(arguments.library.read_bytes()).hexdigest(),
              'words': sum(forms.values()), 'forms': len(forms), 'baseline': described, 'candidates': {}}
    details = []
    for candidate in arguments.candidate:
        name, _, stemlib = candidate.partition('=')
        after = analyze(Path(stemlib))
        described, held = describe(Path(stemlib), after)
        changes = compare(forms, before, after)
        described['annotated_lemma_gained'] = sum(n for key, n in gold.items() if held[key] and not held_before[key])
        described['annotated_lemma_lost'] = sum(n for key, n in gold.items() if held_before[key] and not held[key])
        described['changes'] = {kind: {'words': sum(words.values()), 'forms': len(words)} for kind, words in changes.items()}
        report['candidates'][name] = described
        details += [f'{name}\t{kind}\t{word}\t{count}\n' for kind, words in changes.items() for word, count in words.most_common()]
        details += [f"{name}\tannotated_lemma_{'lost' if held_before[key] else 'gained'}\t{key[0]}={key[1]}\t{count}\n"
                    for key, count in gold.most_common() if held[key] != held_before[key]]
    arguments.output.write_text(json.dumps(report, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    if arguments.details:
        arguments.details.write_text(''.join(details), encoding='utf-8')


if __name__ == '__main__':
    main()
