#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Compare the scansion of the library with that of two other projects.

  sedes       SEDES, Greek hexameters: a second reference beside Hypotactic. The
              library scans the text of SEDES, then the verses that both
              references have are compared three ways.
  macronizer  the Latin Macronizer of Johan Winge, another program: it scans the
              verses of Pedecerto that the library scans.

Both are read from pinned clones, named `sedes` and `macronizer` in the directory
that holds those of measure-scansion.py, and nothing of them is copied: the
receipt holds counts only.

Usage:
  compare-scansion.py --references DIR --library FILE --stemlib DIR sedes
                      [--texts NAME,...] [--output FILE]
  compare-scansion.py --references DIR --library FILE --stemlib DIR macronizer
                      [--texts NAME,...] [--sample N] [--draws N] [--output FILE]

The macronizer is used as its own front end uses it, with the list of words that
it ships and without Morpheus, but WITHOUT RFTagger, which it runs to choose the
first reading of a word. The readings are put in order by a tag drawn among those
that the word can have, --draws times, so as to see how much the order matters.
"""

import argparse
from collections import Counter
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import re
import subprocess
import sys
import warnings

_spec = importlib.util.spec_from_file_location('measure_scansion', Path(__file__).with_name('measure-scansion.py'))
measure = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(measure)

PROJECTS = {
    'sedes': {
        'title': 'SEDES, metrical position in Greek hexameter, by Stephen Sansom and David Fifield',
        'repository': 'https://github.com/sasansom/sedes',
        'commit': 'b4de03d9b31b21cf4fd7c96dc5502153c63414ae', 'license': 'none stated'},
    'macronizer': {
        'title': 'Latin Macronizer, by Johan Winge',
        'repository': 'https://github.com/Alatius/latin-macronizer',
        'commit': '81f95a10a46f394e43e0e45ab445c1e0fa2c06b5', 'license': 'GPL-3.0'},
}

# name: files of SEDES. The names are those of measure-scansion.py, but for the
# Homeric Hymns, which Hypotactic's texts of that tool leave out.
SEDES_TEXTS = {
    'iliad': ['iliad'], 'odyssey': ['odyssey'], 'hesiod': ['theogony', 'worksanddays', 'shield'],
    'apollonius': ['argonautica'], 'nonnus': ['nonnusdionysiaca'], 'quintus': ['quintussmyrnaeus'],
    'theocritus': ['theocritus'], 'aratus': ['aratus'], 'callimachus': ['callimachushymns'],
    'homeric-hymns': ['homerichymns'],
}


def project_root(references, key):
    root = references / key
    for command, expected in ((['rev-parse', 'HEAD'], PROJECTS[key]['commit']),
                              (['status', '--porcelain', '--untracked-files=no'], '')):
        run = subprocess.run(['git', '-C', str(root)] + command, capture_output=True, text=True)
        if run.returncode or run.stdout.strip() != expected:
            raise ValueError(f'{key}: expected an unmodified clone at {PROJECTS[key]["commit"]} in {root}')
    return root


# --- SEDES ----------------------------------------------------------------

def sedes_words(line):
    """The words of a line in Beta Code. A hyphen is dropped, any other sign ends a word."""
    parts = re.split(r'[^\w\u0300-\u036f' + measure.APOSTROPHES + ']+', line.replace('-', ''))
    return [word for word in map(measure.beta, parts) if re.search('[a-z]', word)]


def sedes_verses(files, dropped):
    """(words, weights, how): how is `manual` when a person scanned the verse. One without one scansion is left out."""
    for file in files:
        lines = {}
        with open(file, encoding='utf-8', newline='') as rows:
            for row in csv.DictReader(rows):
                lines.setdefault((row['work'], row['book_n'], row['line_n']), []).append(row)
        for rows in lines.values():
            weights = ''.join(row['metrical_shape'] for row in rows).replace('\u2013', '-').replace('\u23d1', 'u')
            if rows[0]['num_scansions'] != '1':
                dropped['without one scansion'] += 1
            elif not measure.POSSIBLE['hexameter'].fullmatch(weights):
                dropped['no hexameter'] += 1
            else:
                yield sedes_words(rows[0]['line_text']), weights, rows[0]['scanned']


def letters_of(words):
    """What tells that two editions have the same verse: its letters."""
    return re.sub('[^a-z]', '', ''.join(words))


def opinion(library, sedes, hypotactic):
    """Who agrees, the last syllable left out."""
    library, sedes, hypotactic = library[:-1], sedes[:-1], hypotactic[:-1]
    if library == sedes == hypotactic:
        return 'all_agree'
    if sedes == hypotactic:
        return 'library_alone'
    if library == sedes:
        return 'hypotactic_alone'
    return 'sedes_alone' if library == hypotactic else 'all_differ'


def compare_sedes(engine, references, name, dropped):
    root = project_root(references, 'sedes') / 'corpus'
    count, by_letters, repeated = Counter(), {}, set()
    for words, weights, how in sedes_verses([root / f'{file}.csv' for file in SEDES_TEXTS[name]], dropped):
        found = engine.scan(' '.join(words), 'hexameter')
        same = bool(found) and measure.weights(found[0][1])[:-1] == weights[:-1]
        count['verses'] += 1
        count['verses_same'] += same
        count['verses_refused'] += not found
        if found and measure.sure(found):
            count['verses_sure'] += 1
            count['verses_sure_same'] += same
        if how == 'manual':
            count['verses_by_hand'] += 1
            count['verses_by_hand_same'] += same
        key = letters_of(words)
        if key in by_letters:
            repeated.add(key)
        by_letters[key] = weights, how
    shared = Counter()
    if name in measure.TEXTS:
        for metre, words in measure.verses(references, name):
            key = letters_of(word for word, _, _ in words)
            if metre != 'hexameter' or key not in by_letters or key in repeated:
                continue
            weights, how = by_letters[key]
            found = engine.scan(' '.join(word for word, _, _ in words), metre)
            got = measure.weights(found[0][1]) if found else ''
            who = opinion(got, weights, ''.join(weight for _, weight, _ in words))
            shared['verses'] += 1
            shared[who] += 1
            if how == 'manual':
                shared[who + '_by_hand'] += 1
    return {'text_of_sedes': dict(sorted(count.items())), 'shared_with_hypotactic': dict(sorted(shared.items()))}


# --- The Latin Macronizer -------------------------------------------------

FEET = {'D': '-uu', 'S': '--', 'T': '-u', '-': '-'}


class Macronizer:
    def __init__(self, root):
        sys.path.insert(0, str(root))
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            from latin_macronizer import Macronizer as Program, meters, scansion, tokenization
        self.meters = {'hexameter': [meters.dactylichexameter], 'pentameter': [meters.dactylicpentameter]}
        self.feet, self.random = [], random.Random(0)
        self.program = Program()
        # The program keeps the feet of a verse to itself.
        scan_one = scansion.scanverse

        def scanverse(verse, automaton):
            pairs, feet = scan_one(verse, automaton)
            self.feet.append(feet)
            return pairs, feet

        scansion.scanverse = scanverse
        tokenization.Tokenization.addtags = lambda text: self.draw_tags(text)

    @staticmethod
    def prepared(verse):
        """Pedecerto writes u for v but V for a capital U, as in Vt, which the list of words does not have.

        The full stop is there so that the capital of the first word is not held for that of a name.
        """
        return verse.replace('V', 'U') + '.'

    def draw_tags(self, text):
        """In the place of RFTagger: a tag that the word can have."""
        known = self.program.wordlist.formtotaglemmaaccents
        for token in text.tokens:
            if not token.isspace:
                readings = known.get(token.text.lower()) or [('-' * 9, '', '')]
                token.tag = self.random.choice(readings)[0]

    def scan(self, verses, metre, seed):
        """The weights of each verse, '' when it does not scan."""
        self.feet, self.random = [], random.Random(seed)
        self.program.settext('\n'.join(map(self.prepared, verses)))
        self.program.scan(self.meters[metre])
        if len(self.feet) != len(verses):
            raise ValueError('the macronizer did not answer for every verse')
        return [''.join(FEET[foot] for foot in feet) for feet in self.feet]


def compare_macronizer(engine, macronizer, selected, draws):
    result = {}
    for metre in ('hexameter', 'pentameter'):
        chosen = [(' '.join(word for word, _, _ in words), ''.join(weight for _, weight, _ in words)[:-1])
                  for meter, words in selected if meter == metre]
        if not chosen:
            continue
        library = []
        for text, _ in chosen:
            found = engine.scan(text, metre)
            library.append(measure.weights(found[0][1])[:-1] if found else '')
        count = Counter(verses=len(chosen), library_same=sum(
            got == gold for got, (_, gold) in zip(library, chosen)))
        tries = []
        for seed in range(draws):
            other = [weights[:-1] for weights in macronizer.scan([text for text, _ in chosen], metre, seed)]
            tries.append(other)
            count[f'macronizer_same_{seed}'] = sum(got == gold for got, (_, gold) in zip(other, chosen))
            count[f'macronizer_refused_{seed}'] = sum(not got for got in other)
        for mine, theirs, (_, gold) in zip(library, tries[0], chosen):
            count['both_same' if mine == theirs == gold else 'library_only' if mine == gold else
                  'macronizer_only' if theirs == gold else
                  'neither_and_agree' if mine and mine == theirs else 'neither'] += 1
        count['macronizer_same_every_draw'] = sum(all(one[i] == chosen[i][1] for one in tries)
                                                  for i in range(len(chosen)))
        count['macronizer_same_some_draw'] = sum(any(one[i] == chosen[i][1] for one in tries)
                                                 for i in range(len(chosen)))
        result[metre] = dict(sorted(count.items()))
    return result


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--references', type=Path, required=True)
    parser.add_argument('--library', type=Path, required=True)
    parser.add_argument('--stemlib', type=Path, required=True)
    parser.add_argument('project', choices=sorted(PROJECTS))
    parser.add_argument('--texts', help='comma-separated names; all by default')
    parser.add_argument('--sample', type=int, default=0)
    parser.add_argument('--draws', type=int, default=3)
    parser.add_argument('--output', type=Path)
    options = parser.parse_args(arguments)
    latin = [name for name, text in measure.TEXTS.items() if text[0] == 'latin']
    every = list(SEDES_TEXTS) if options.project == 'sedes' else latin
    names = options.texts.split(',') if options.texts else every
    for name in names:
        if name not in every:
            parser.error(f'unknown text: {name}')
    report = {'project': PROJECTS[options.project],
              'library_sha256': hashlib.sha256(options.library.read_bytes()).hexdigest(), 'texts': {}}
    engine = measure.Engine(options.library, options.stemlib, 'greek' if options.project == 'sedes' else 'latin')
    if options.project == 'macronizer':
        report.update(sample=options.sample, draws=options.draws, rftagger=False)
        macronizer = Macronizer(project_root(options.references, 'macronizer'))
    for name in names:
        dropped = Counter()
        if options.project == 'sedes':
            result = compare_sedes(engine, options.references, name, dropped)
        else:
            selected = measure.chosen(options.references, name, options.sample, dropped)
            result = {'meters': compare_macronizer(engine, macronizer, selected, options.draws)}
        report['texts'][name] = dict(result, left_out=dict(sorted(dropped.items())))
        print(name, json.dumps(report['texts'][name]), file=sys.stderr, flush=True)
    text = json.dumps(report, indent=1) + '\n'
    if options.output:
        options.output.write_text(text, encoding='utf-8')
    else:
        print(text, end='')
    return 0


if __name__ == '__main__':
    sys.exit(main())
