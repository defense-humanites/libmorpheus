#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Sort the Latin words the coverage measure leaves without analysis by cause.

The words are those of tools/measure-corpus-coverage.py, read from its corpora at
its revisions; their lemma is the one the annotators gave the same form in the
same work. Each word is filed under the first cause that fits, in this order:

  capitalized           begins with a capital (names, praenomina, places)
  edition_spelling      an edition spelling (archaic u for i, vo for ve, quoi
                        for cui, an unassimilated or a doubled consonant, ae for
                        e) whose usual form the analyzer reads under that lemma
  class_without_endings every record of the lemma names a stem class that has
                        no table of endings, so none of its forms is read
  article_without_stem  the lemma is an article of ls.nom that received no
                        stem, and no other source file holds it
  form_not_read         the stem library holds the lemma, not this form
  lemma_absent          no source file holds the lemma
  no_lemma              the annotators gave no lemma to the form

Counts only; --private writes the words, outside the repository, for a reading.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
CAUSES = ('capitalized', 'edition_spelling', 'class_without_endings', 'article_without_stem',
          'form_not_read', 'lemma_absent', 'no_lemma')
# An edition spelling and its usual form; each is tried where it occurs.
SPELLINGS = (('umu', 'imu'), ('uma', 'ima'), ('vor', 'ver'), ('vos', 'ves'), ('quoi', 'cui'),
             ('conp', 'comp'), ('conl', 'coll'), ('inl', 'ill'), ('inr', 'irr'), ('inb', 'imb'),
             ('inm', 'imm'), ('adsp', 'asp'), ('aps', 'abs'), ('apsc', 'absc'), ('e', 'ae'))
ENCLITICS = ('que', 'ne', 've')


def sibling(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def key(lemma):
    """A lemma name with case, numbering, hyphens, u and v, i and j set aside."""
    name = re.sub(r'(#\d+|\d+)$', '', lemma.strip().lower())
    return re.sub(r'[^a-z]', '', name).replace('v', 'u').replace('j', 'i')


def variants(word):
    """Each form an edition spelling of word can stand for: one change at a time, and doubled or single consonants."""
    lower = word.lower()
    found = set()
    for edition, usual in SPELLINGS:
        for match in re.finditer(re.escape(edition), lower):
            found.add(lower[:match.start()] + usual + lower[match.end():])
    for index in range(1, len(lower)):
        letter = lower[index]
        if letter in 'aeiouy' or not letter.isalpha():
            continue
        if lower[index - 1] == letter:
            found.add(lower[:index] + lower[index + 1:])
        else:
            found.add(lower[:index] + letter + lower[index:])
    found.discard(lower)
    return found


def stem_sources(stemsrc):
    """(lemma keys with a record in any source, {lemma key: classes of its nominal records}, ls.nom articles without stem)."""
    held, classes = set(), defaultdict(set)
    for path in sorted(p for p in stemsrc.rglob('*') if p.is_file()):
        lemma = None
        for line in path.read_text(encoding='latin-1').splitlines():
            if line.startswith(':le:'):
                lemma = key(line[4:])
                held.add(lemma)
            elif lemma and (record := re.match(r':(no|aj):\S+[ \t]+(\S+)', line)):
                classes[lemma].add(record.group(2))
    without = set()
    article, stems = None, False
    for line in (stemsrc / 'ls.nom').read_text(encoding='latin-1').splitlines() + ['']:
        if not line.strip() or line.startswith(':'):
            stems = stems or line.startswith(':le:')
            continue
        if article and not stems:
            without.add(article)
        article, stems = key(re.sub(r'[\^_]', '', line.split('\t')[0])), False
    if article and not stems:
        without.add(article)
    return held, classes, without - held


def ending_classes(endtables):
    return {path.name[:-4] for path in (endtables / 'source').glob('*.end')}


def gold_lemmas(paths):
    """{form: Counter of the lemmas the annotators gave it} over the files of one work."""
    lemmas = defaultdict(Counter)
    for path in paths:
        for element in ET.parse(path).getroot().iter():
            if element.tag in ('token', 'word') and element.get('form'):
                lemmas[element.get('form')][element.get('lemma') or ''] += 1
    return lemmas


def lemma_of(word, lemmas):
    for form in (word, word.lower()):
        if lemmas.get(form):
            return lemmas[form].most_common(1)[0][0]
    for enclitic in ENCLITICS:
        if word.lower().endswith(enclitic) and len(word) > len(enclitic) + 1:
            return lemma_of(word[:-len(enclitic)], lemmas)
    return ''


def cause(word, lemma, read, names_of, held, classes, endings, without):
    """The first cause that fits; read(form) gives the lemma names the analyzer reads the form under."""
    if word[:1].isupper():
        return 'capitalized'
    gold = key(lemma)
    if not gold:
        return 'no_lemma'
    wanted = names_of(lemma)
    if any(wanted & {name for found in read(form) for name in names_of(found)} for form in variants(word)):
        return 'edition_spelling'
    if gold in classes and classes[gold] and not classes[gold] & endings:
        return 'class_without_endings'
    if gold in without:
        return 'article_without_stem'
    return 'form_not_read' if gold in held else 'lemma_absent'


def diagnose(corpora, read, stemlib_source, private=None):
    """One row per group of works, with the count of words under each cause."""
    coverage = sibling('measure-corpus-coverage')
    names_of = sibling('measure-latin-annotated-corpora').names
    held, classes, without = stem_sources(stemlib_source / 'stemsrc')
    endings = ending_classes(stemlib_source / 'endtables')
    groups = defaultdict(Counter)
    lemmas_by_cause = defaultdict(Counter)
    rows = []
    for language, group, works in coverage.WORKS:
        if language != 'latin':
            continue
        for work, *patterns in works:
            files = sorted({path for pattern in patterns for path in corpora.glob(pattern)})
            if not files:
                raise SystemExit(f'no file for {work}')
            lemmas = gold_lemmas(files)
            unanalyzed = Counter()
            for path in files:
                for tokens in coverage.sentences(path):
                    for word, tag, joined in coverage.words(tokens, path.name):
                        plain, reason = coverage.latin_word(word, tag, joined)
                        if reason:
                            continue
                        groups[group]['words'] += 1
                        if not read(plain):
                            unanalyzed[plain] += 1
            for word, count in unanalyzed.items():
                lemma = lemma_of(word, lemmas)
                found = cause(word, lemma, read, names_of, held, classes, endings, without)
                groups[group]['unanalyzed'] += count
                groups[group][found] += count
                lemmas_by_cause[found][re.sub(r'\d+$', '', lemma) or '-'] += count
                if private is not None:
                    private.append({'group': group, 'work': work, 'word': word, 'lemma': lemma,
                                    'cause': found, 'count': count})
    for group, counts in groups.items():
        rows.append({'group': group, 'words': counts['words'], 'unanalyzed': counts['unanalyzed'],
                     'causes': {name: counts[name] for name in CAUSES}})
    return {'groups': rows,
            'lemmas_by_cause': {name: len(lemmas_by_cause[name]) for name in CAUSES},
            'classes_without_endings': sorted({c for cs in classes.values() for c in cs} - endings),
            'ls_nom_articles_without_stem': len(without)}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--corpora', type=Path, required=True, help='the corpora of measure-corpus-coverage.py')
    parser.add_argument('--library', type=Path, required=True)
    parser.add_argument('--stemlib', type=Path, required=True, help='built Latin stem library (the directory holding Latin/)')
    parser.add_argument('--source', type=Path, required=True, help='stemlib/Latin of the repository')
    parser.add_argument('--private', type=Path, help='write the words here, outside the repository')
    arguments = parser.parse_args()
    native = sibling('qualify-latin-present-stages')
    reader = native.NativeRows(arguments.library, arguments.stemlib)
    known = {}

    def read(form):
        if form not in known:
            known[form] = {row.lemma.decode('ascii', 'replace') for row in reader.analyses(form.encode('ascii'))} \
                if re.fullmatch('[A-Za-z]+', form) else set()
        return known[form]
    private = [] if arguments.private else None
    report = diagnose(arguments.corpora, read, arguments.source, private)
    report['library_sha256'] = hashlib.sha256(arguments.library.read_bytes()).hexdigest()
    print(json.dumps(report, indent=1, sort_keys=True))
    if private is not None:
        target = arguments.private.resolve()
        if HERE.parent in target.parents:
            raise SystemExit('the private words must be written outside the repository')
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        with os.fdopen(os.open(target, flags, 0o600), 'w') as output:
            for row in private:
                output.write(json.dumps(row, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
