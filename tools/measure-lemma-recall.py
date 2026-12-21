#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""How often the lemma that annotators chose is among those that libmorpheus proposes.

Reads the works of tools/measure-corpus-coverage.py, at the same revisions and by the
same rules, with their lemmas. docs/corpus-coverage.md says how two lemmas are compared,
and what the figures are worth.

  python3 tools/measure-lemma-recall.py --corpora CORPORA --library libmorpheus.so \
    --greek STEMLIB --latin STEMLIB --output report.json

The report holds counts only. --missing writes the words and their lemmas, for a private
reading. Needs the Python packages libmorpheus and greek-conversion.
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
coverage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(coverage)

CORPORA = [('AGDT and LDT', 'treebank_data/'), ('Gorman', 'gorman-trees/'),
           ('Pedalion', 'pedalion-trees/'), ('PROIEL', 'proiel-treebank/')]


def lemmatized(path):
    """The sentences of a file, as the coverage measure reads them, with `tag, lemma` for a tag."""
    for tokens, found in zip(coverage.sentences(path), lemmas_of(path)):
        if len(tokens) != len(found):
            raise SystemExit(f'{path.name}: {len(tokens)} words and {len(found)} lemmas in a sentence')
        yield [(form, f'{tag}\0{lemma}', joined) for (form, tag, joined), lemma in zip(tokens, found)]


def lemmas_of(path):
    """The lemmas of the words that coverage.sentences() gives, sentence by sentence."""
    root = ET.parse(path).getroot()
    kind = 'word' if root.find('.//token') is None else 'token'
    for sentence in root.iter('sentence'):
        yield [word.get('lemma') or '' for word in sentence.iter(kind)
               if (word.get('artificial') is None and word.get('insertion_id') is None and word.get('form', '').strip()
                   if kind == 'word' else word.get('form'))]


def key(lemma, language):
    """A lemma without what tells homographs apart, nor quantities; Latin with one letter for u and v, i and j."""
    lemma = re.sub(r'#?\d+$', '', re.sub(r'\(.*?\)|#.*', '', lemma)).strip()
    if language == 'latin':
        lemma = ''.join(c for c in unicodedata.normalize('NFD', lemma) if not unicodedata.combining(c))
        return lemma.translate(str.maketrans('vjVJ', 'uiUI')).replace('^', '').replace('_', '')
    return lemma.replace('_', '').replace('^', '').replace('\\', '/')


def letters(lemma):
    """What is left of a lemma without its accents, breathings, capital, and hyphens."""
    return re.sub(r'[^a-z]', '', lemma.lower())


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for option in ('--corpora', '--library', '--greek', '--latin', '--output'):
        parser.add_argument(option, type=Path, required=True)
    parser.add_argument('--missing', type=Path, help='write the words whose lemma is missing here, for a private reading')
    arguments = parser.parse_args()
    coverage.check_revisions(arguments.corpora)

    from greek_conversion import convert
    from libmorpheus import Language, Library
    library = Library(arguments.library)
    contexts = {'greek': library.context(arguments.greek, Language.GREEK),
                'latin': library.context(arguments.latin, Language.LATIN)}
    known, golds = {}, {}

    def candidates(language, word):
        if (language, word) not in known:
            typed = convert(word, 'greek', 'beta-code').replace('’', "'") if language == 'greek' else word
            known[language, word] = {key(a.lemma, language) for a in contexts[language].analyze(typed)}
        return known[language, word]

    def gold(language, lemma):
        if (language, lemma) not in golds:
            plain = re.sub(r'#?\d+$', '', re.sub(r'\(.*?\)|#.*', '', lemma)).strip()
            typed = convert(plain, 'greek', 'beta-code') if language == 'greek' and plain else plain
            golds[language, lemma] = key(typed, language)
        return golds[language, lemma]

    counts, missing = {}, Counter()
    for language, group, works in coverage.WORKS:
        prepare = coverage.greek_word if language == 'greek' else coverage.latin_word
        for _, *patterns in works:
            for path in sorted({path for pattern in patterns for path in arguments.corpora.glob(pattern)}):
                corpus = next(name for name, start in CORPORA if f'/{start}' in f'/{path.relative_to(arguments.corpora)}')
                row = counts.setdefault((language, group, corpus), Counter())
                for tokens in lemmatized(path):
                    for word, tag, joined in coverage.words(tokens, path.name):
                        tag, lemma = tag.split('\0')
                        read, reason = prepare(word, tag, joined and corpus == 'Pedalion')
                        if reason:
                            continue
                        if not (wanted := gold(language, lemma)):
                            row['without_lemma'] += 1
                            continue
                        found = candidates(language, read)
                        row['words'] += 1
                        row['lemmas_proposed'] += len(found)
                        row['one_lemma'] += len(found) == 1
                        outcome = ('found' if wanted in found else 'unanalyzed' if not found else
                                   'other_marks' if letters(wanted) in map(letters, found) else 'other_lemma')
                        row[outcome] += 1
                        if outcome in ('other_marks', 'other_lemma'):
                            missing[language, corpus, outcome, word, lemma, ' '.join(sorted(found))] += 1

    fields = ('words', 'found', 'other_marks', 'other_lemma', 'unanalyzed', 'lemmas_proposed', 'one_lemma', 'without_lemma')
    report = {'corpora': {repository: revision for repository, revision in coverage.REVISIONS.values()},
              'library_sha256': hashlib.sha256(arguments.library.read_bytes()).hexdigest(),
              'greek_files_sha256': coverage.tree_digest(arguments.greek / 'Greek'),
              'latin_files_sha256': coverage.tree_digest(arguments.latin / 'Latin'),
              'options': 'default'}
    lines = ',\n  '.join(json.dumps({'language': language, 'group': group, 'corpus': corpus,
                                     **{field: row[field] for field in fields}}, ensure_ascii=False)
                         for (language, group, corpus), row in counts.items())
    head = json.dumps(report, ensure_ascii=False, indent=1).removesuffix('\n}')
    arguments.output.write_text(f'{head},\n "rows": [\n  {lines}\n ]\n}}\n', encoding='utf-8')
    if arguments.missing:
        arguments.missing.write_text(''.join('\t'.join((*entry, str(count))) + '\n' for entry, count
                                             in missing.most_common()), encoding='utf-8')


if __name__ == '__main__':
    main()
