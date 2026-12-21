#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Measure scansion against verse that others have scanned.

The reference texts are read from pinned clones outside the repository and are
never copied into it: the receipt holds aggregate counts only. Each text has a
role. `work` texts may be looked at while the rules are written; `test` texts
are measured once the rules are frozen, and the tool refuses them without
--open-test-texts.

Usage:
  measure-scansion.py --references DIR check
  measure-scansion.py --references DIR historical --scando PROGRAM --greek DIR --latin DIR
  measure-scansion.py --references DIR library --library FILE --greek DIR --latin DIR
                      [--texts NAME,...] [--open-test-texts] [--sample N] [--output FILE]

DIR holds the clones named in REFERENCES, one directory for each key. --greek
and --latin name stem libraries, the directories that hold Greek/ and Latin/.

A syllable is counted only where its weight is known from the verse: the last
one of a verse, which is free, is left out everywhere.
"""

import argparse
from collections import Counter
import ctypes
import hashlib
import html
import json
import os
from pathlib import Path
import random
import re
import subprocess
import sys
import unicodedata
import xml.etree.ElementTree as ET


REFERENCES = {
    'hypotactic': {
        'title': 'Hypotactic, Greek verse scanned by David Chamberlain',
        'repository': 'https://github.com/Urdatorn/hypotactic',
        'commit': '64a900b60c4ce7feec9434ffc8e6d6bb9d1a529e',
        'license': 'CC BY 4.0', 'directory': 'hypotactic_htmls_greek'},
    'pedecerto': {
        'title': 'Pedecerto, Latin dactylic verse (Musisque Deoque)',
        'repository': 'https://github.com/bnagy/mqdq-parser',
        'commit': '84d053b68891deb158ddafe54f6e1f0e50655211',
        'license': 'CC BY-NC-ND 4.0', 'directory': 'mqdq'},
}


def _books(name, last, first=1):
    return [f'{name}{number}.html' for number in range(first, last + 1)]


# name: language, reference, role, files.
TEXTS = {
    'iliad': ('greek', 'hypotactic', 'work', _books('iliad', 24)),
    'odyssey': ('greek', 'hypotactic', 'work', _books('odyssey', 24)),
    'hesiod': ('greek', 'hypotactic', 'work', ['theogony.html', 'worksanddays.html', 'scutum.html']),
    'apollonius': ('greek', 'hypotactic', 'work', _books('apollonius', 4)),
    'aeschylus': ('greek', 'hypotactic', 'work',
                  ['persians.html', 'seven.html', 'prometheus.html', 'danaids.html',
                   'aeschAgamemnon.html', 'choephori.html', 'eumenides.html']),
    'elegy': ('greek', 'hypotactic', 'work', ['solon.html', 'theognis.html', 'tyrtaeus.html']),
    'virgil-aeneid': ('latin', 'pedecerto', 'work', ['VERG-aene.xml']),
    'ovid-metamorphoses': ('latin', 'pedecerto', 'work', ['OV-meta.xml']),
    'lucan': ('latin', 'pedecerto', 'work', ['LVCAN-phar.xml']),
    'lycophron': ('greek', 'hypotactic', 'test', ['lycophron.html']),
    'nonnus': ('greek', 'hypotactic', 'test', _books('dionysiaca', 48)),
    'quintus': ('greek', 'hypotactic', 'test', _books('qsmyrnaeus', 14)),
    'theocritus': ('greek', 'hypotactic', 'test', _books('theoc', 4)),
    'aratus': ('greek', 'hypotactic', 'test', ['aratus.html']),
    'callimachus': ('greek', 'hypotactic', 'test', ['callimachusHymns.html', 'callimachusEp.html']),
    'silius': ('latin', 'pedecerto', 'test', ['SIL-puni.xml']),
    'statius': ('latin', 'pedecerto', 'test', ['STAT-theb.xml']),
    'juvenal': ('latin', 'pedecerto', 'test', ['IVV-satu.xml']),
    'ovid-fasti': ('latin', 'pedecerto', 'test', ['OV-fast.xml']),
    'virgil-georgics': ('latin', 'pedecerto', 'test', ['VERG-geor.xml']),
}
METRES = {'hexameter': 'hexameter', 'pentameter': 'pentameter', 'ia6': 'trimeter', 'ia6g': 'trimeter',
          'H': 'hexameter', 'P': 'pentameter'}


# --- The references -------------------------------------------------------

BETA = dict(zip('αβγδεζηθικλμνξοπρσςτυφχψωϝϲ', 'abgdezhqiklmncoprsstufxywvs'))
MARKS = {'\u0313': ')', '\u0343': ')', '\u0314': '(', '\u0301': '/', '\u0300': '\\', '\u0342': '=',
         '\u0308': '+', '\u0345': '|'}
APOSTROPHES = '\'\u2019\u1fbd\u1fbf\u02bc\u1ffe\u02bd'


def beta(word):
    """One Greek word in Beta Code; whatever is neither a letter nor an elision is dropped."""
    out, letter, marks = [], None, []

    def flush():
        nonlocal letter, marks
        if letter is not None:
            signs = ''.join(sorted(marks, key=')(+/\\=|'.index))
            if letter[1]:
                out.append('*' + signs.replace('|', '') + letter[0] + ('|' if '|' in signs else ''))
            else:
                out.append(letter[0] + signs)
        letter, marks = None, []

    # An apostrophe is replaced before decomposition, which changes U+1FBD.
    for char in unicodedata.normalize('NFD', ''.join("'" if c in APOSTROPHES else c for c in word)):
        if char in MARKS:
            marks.append(MARKS[char])
            continue
        flush()
        if char.lower() in BETA:
            letter = (BETA[char.lower()], char != char.lower())
        elif char == "'":
            out.append("'")
    flush()
    return ''.join(out)


def unjoined(word):
    """Put back the space of mh\\ou), which the reference leaves out where two words make one syllable."""
    joined = re.match(r"([^']*[/\\=][^']*?)((?:[ae]i|[aeo]u|oi|[aehiouw])[)(].*)", word)
    return f'{joined.group(1)} {joined.group(2)}' if joined else word


# Each reader gives (metre, words, whole), a word being (letters, weights, whole): not whole when the verse takes one of
# its syllables away. A verse that is left out is counted in `dropped`, under the reason.

def hypotactic_verses(data, dropped):
    """Verses with syllables that an editor adds or deletes, or that have no weight, are left out."""
    text = data.decode('utf-8')
    for block in re.split(r'(?=<div\s+class="line\b)', text)[1:]:
        block = block.split('</div>')[0]
        named = re.search(r'data-metre="([^"]*)"', block)
        metre = METRES.get(named.group(1)) if named else None
        if not metre:
            continue
        words, usable = [], True
        for part in re.split(r'(?=<span\s+class="word\b)', block)[1:]:
            letters, weights = '', ''
            for syllable in re.split(r'(?=<span\s+class="syll[ "])', part)[1:]:
                classes = re.match(r'<span\s+class="syll([^"]*)"', syllable).group(1).split()
                if 'added' in classes or 'deleted' in classes or ('long' in classes) == ('short' in classes):
                    usable = False
                letters += html.unescape(re.sub(r'<[^>]*>|<[^>]*$', '', syllable))
                weights += '-' if 'long' in classes else 'u'
            words.append((letters, weights))
        words = [(beta(letters), weights) for letters, weights in words]
        if not usable:
            dropped['a syllable added, deleted or without a weight'] += 1
        elif not words or not all(word and weights for word, weights in words):
            dropped['no words, or one without letters or syllables'] += 1
        else:
            yield metre, [(unjoined(word), weights, "'" not in word) for word, weights in words]


def pedecerto_verses(data, dropped):
    """Syllables are numbered by foot; a verse without a regular pattern is left out."""
    for line in ET.fromstring(data).iter('line'):
        metre = METRES.get(line.get('metre') or '')
        pattern = line.get('pattern') or ''
        if not metre:
            dropped['another metre'] += 1
            continue
        if not re.fullmatch({'hexameter': '[DS]{4}S?', 'pentameter': r'[DS]{2}-\|DD-'}[metre], pattern):
            dropped['no regular pattern'] += 1
            continue
        words = []
        for word in line.iter('word'):
            letters = re.sub('[^A-Za-z]', '', word.text or '')
            syllables = re.findall(r'\d([ATXbc])', word.get('sy') or '')
            if letters:
                words.append((letters, ''.join('u' if place in 'bc' else '-' for place in syllables),
                              word.get('mf') is None))
        if words:
            yield metre, words


READERS = {'hypotactic': hypotactic_verses, 'pedecerto': pedecerto_verses}


def reference_root(references, key):
    root = references / key
    head = subprocess.run(['git', '-C', str(root), 'rev-parse', 'HEAD'], capture_output=True, text=True)
    if head.stdout.strip() != REFERENCES[key]['commit']:
        raise ValueError(f'{key}: expected {REFERENCES[key]["commit"]} in {root}')
    changed = subprocess.run(['git', '-C', str(root), 'status', '--porcelain', '--', REFERENCES[key]['directory']],
                             capture_output=True, text=True)
    if changed.returncode or changed.stdout.strip():
        raise ValueError(f'{key}: the clone in {root} is modified')
    return root / REFERENCES[key]['directory']


def verses(references, name, dropped=None):
    dropped = Counter() if dropped is None else dropped
    _, key, _, files = TEXTS[name]
    root = reference_root(references, key)
    for file in files:
        yield from READERS[key]((root / file).read_bytes(), dropped)


# --- The library ----------------------------------------------------------

class Options(ctypes.Structure):
    _fields_ = [(name, ctypes.c_uint32) for name in ('version', 'struct_size', 'meter', 'flags')] + [
        ('result_limit', ctypes.c_uint64)]


class Scansion(ctypes.Structure):
    _fields_ = [(name, ctypes.c_uint32) for name in ('struct_size', 'meter', 'penalty', 'syllable_count',
                                                     'word_count')]


class Syllable(ctypes.Structure):
    _fields_ = [(name, ctypes.c_uint32) for name in ('struct_size', 'word', 'word_offset', 'word_length',
                                                     'offset', 'length', 'quantity', 'evidence', 'weight',
                                                     'foot', 'flags')]


METER_CODES = {'none': 0, 'hexameter': 1, 'pentameter': 2, 'trimeter': 3}
SPELLING_ONLY = 1
ELIDED = 1


class Engine:
    """The few calls of the public C API that the measure needs."""

    def __init__(self, library, stemlib, language):
        self.library = ctypes.CDLL(str(library))
        self.library.morpheus_status_message.restype = ctypes.c_char_p
        self.library.morpheus_scansion_result_count.restype = ctypes.c_size_t
        for function, size in (('morpheus_scansion_size', Scansion), ('morpheus_syllable_size', Syllable)):
            getattr(self.library, function).restype = ctypes.c_size_t
            if getattr(self.library, function)() != ctypes.sizeof(size):
                raise ValueError('the library has other records than this tool')
        self.context = ctypes.c_void_p()
        path = os.fsencode(stemlib)
        self.check(self.library.morpheus_open_path(2, path, ctypes.c_size_t(len(path)),
                                                   {'greek': 0, 'latin': 1}[language], ctypes.byref(self.context)))

    def check(self, status):
        if status:
            raise ValueError(self.library.morpheus_status_message(status).decode())

    def scan(self, verse, meter='none', spelling_only=False, limit=2):
        """The scansions, best first: (penalty, syllables)."""
        text = verse.encode('ascii')
        options = Options(1, ctypes.sizeof(Options), METER_CODES[meter], SPELLING_ONLY if spelling_only else 0, limit)
        result = ctypes.c_void_p()
        self.check(self.library.morpheus_scan(self.context, text, ctypes.c_size_t(len(text)), ctypes.byref(options),
                                              ctypes.byref(result)))
        try:
            found = []
            for index in range(self.library.morpheus_scansion_result_count(result)):
                scansion = Scansion()
                self.check(self.library.morpheus_scansion_result_get(result, ctypes.c_size_t(index),
                                                                 ctypes.byref(scansion)))
                syllables = []
                for place in range(scansion.syllable_count):
                    syllable = Syllable()
                    self.check(self.library.morpheus_scansion_result_syllable(
                        result, ctypes.c_size_t(index), ctypes.c_size_t(place), ctypes.byref(syllable)))
                    syllables.append(syllable)
                found.append((scansion.penalty, syllables))
            return found
        finally:
            self.library.morpheus_scansion_result_free(result)


WEIGHTS = {1: 'u', 2: '-', 3: '?'}


def weights(syllables, span=None):
    """The weights of the syllables that are heard, or of those in a span of the text."""
    return ''.join(WEIGHTS[s.weight] for s in syllables
                   if not s.flags & ELIDED and (span is None or span[0] <= s.offset < span[1]))


# --- The measures ---------------------------------------------------------

# A verse is called sure when the next scansion is at least this much worse
# and the best one is at most this much worse than a verse without licence.
SURE_MARGIN, SURE_PENALTY = 300, 900

# What the weights of a verse can be. A reference that lost a diaeresis, say, is
# no verse: it is counted, and still held against the library.
POSSIBLE = {
    'hexameter': re.compile('(-(-|uu)){5}-.'),
    'pentameter': re.compile('(-(-|uu)){2}-(-uu){2}.'),
    'trimeter': re.compile('((-|u|uu)(-|uu)(u|uu)(-|uu)){2}(-|u|uu)(-|uu)u.'),
}


def measure_library(engine, selected, spelling_only=False):
    count = Counter()
    for metre, words in selected:
        text = ' '.join(word for word, _, _ in words)
        gold = ''.join(weight for _, weight, _ in words)
        count['verses'] += 1
        prosody = engine.scan(text, 'none', spelling_only)[0][1]
        end = -1
        last = max(index for index, (_, expected, _) in enumerate(words) if expected)
        for index, (word, expected, _) in enumerate(words):
            # The references join elided words to the next one, the library does not.
            start, end = end + 1, end + 1 + len(word)
            got = weights(prosody, (start, end))
            count['words'] += 1
            if len(got) != len(expected):
                count['words_syllable_count_wrong'] += 1
                count['syllables_unaligned'] += len(expected)
                continue
            for place, (mine, theirs) in enumerate(zip(got, expected)):
                if index == last and place == len(expected) - 1:
                    continue
                count['syllables'] += 1
                if mine == '?':
                    count['syllables_undetermined'] += 1
                else:
                    count['syllables_right' if mine == theirs else 'syllables_wrong'] += 1
        found = engine.scan(text, metre, spelling_only)
        possible = POSSIBLE[metre].fullmatch(gold)
        count['verses_reference_impossible'] += not possible
        if not found:
            count['verses_refused'] += 1
            continue
        right = weights(found[0][1])[:-1] == gold[:-1]
        count['verses_right' if right else 'verses_wrong'] += 1
        if not right and any(weights(other)[:-1] == gold[:-1] for _, other in found[1:]):
            count['verses_right_second'] += 1
        if sure(found):
            count['verses_sure'] += 1
            count['verses_sure_right'] += right
            count['verses_sure_reference_impossible'] += not possible
    return dict(sorted(count.items()))


def sure(found):
    return found[0][0] <= SURE_PENALTY and (len(found) == 1 or found[1][0] - found[0][0] >= SURE_MARGIN)


def measure_shuffled(engine, selected):
    """The same words in a random order: how often a meter is found where there is none, but for chance."""
    count = Counter()
    order = random.Random(2)
    for metre, words in selected:
        shuffled = [word for word, _, _ in words]
        order.shuffle(shuffled)
        found = engine.scan(' '.join(shuffled), metre)
        count['verses'] += 1
        count['verses_refused'] += not found
        count['verses_sure'] += bool(found) and sure(found)
    return dict(sorted(count.items()))


def measure_historical(scando, stemlib, language, selected):
    """The first scanner read one word at a time, so words are compared, without their last syllable."""
    pairs = []
    for _, words in selected:
        for word, expected, whole in words:
            # A word that the verse shortens is not in the reach of a scanner of words.
            if len(expected) > 1 and whole and ' ' not in word:
                pairs.append((word.lower() if language == 'latin' else word, expected))
    forms = sorted({word for word, _ in pairs})
    run = subprocess.run([str(scando)] + (['-L'] if language == 'latin' else []), input='\n'.join(forms) + '\n',
                         capture_output=True, text=True, env=dict(os.environ, MORPHLIB=str(stemlib)), check=True)
    answers = [line.split(':', 1)[1].strip() for line in run.stdout.splitlines() if line.startswith('scansion:')]
    if len(answers) != len(forms):
        raise ValueError('scando did not answer every word')
    answers = dict(zip(forms, answers))
    count = Counter()
    for word, expected in pairs:
        got = answers[word]
        count['words'] += 1
        if len(got) != len(expected):
            count['words_syllable_count_wrong'] += 1
            continue
        for mine, theirs in zip(got[:-1], expected[:-1]):
            count['syllables'] += 1
            count['syllables_right'] += mine == theirs
        count['words_right'] += got[:-1] == expected[:-1]
    return dict(sorted(count.items()))


def chosen(references, name, sample, dropped):
    every = list(verses(references, name, dropped))
    if sample and len(every) > sample:
        every = random.Random(1).sample(every, sample)
    return every


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--references', type=Path, required=True)
    parser.add_argument('system', choices=('check', 'historical', 'library'))
    parser.add_argument('--library', type=Path)
    parser.add_argument('--scando', type=Path)
    parser.add_argument('--greek', type=Path)
    parser.add_argument('--latin', type=Path)
    parser.add_argument('--texts', help='comma-separated names; by default, the working texts')
    parser.add_argument('--open-test-texts', action='store_true')
    parser.add_argument('--sample', type=int, default=0, help='verses drawn from each text (0: all)')
    parser.add_argument('--output', type=Path)
    options = parser.parse_args(arguments)
    names = options.texts.split(',') if options.texts else [
        name for name in TEXTS if options.system == 'check' or options.open_test_texts or TEXTS[name][2] == 'work']
    for name in names:
        if name not in TEXTS:
            parser.error(f'unknown text: {name}')
        if options.system != 'check' and TEXTS[name][2] == 'test' and not options.open_test_texts:
            parser.error(f'{name} is a test text')
    report = {'system': options.system, 'sample': options.sample,
              'sure': {'margin': SURE_MARGIN, 'penalty': SURE_PENALTY},
              'references': {key: {field: value for field, value in reference.items() if field != 'directory'}
                             for key, reference in REFERENCES.items()},
              'texts': {}}
    if options.system == 'library':
        report['library_sha256'] = hashlib.sha256(options.library.read_bytes()).hexdigest()
    engines = {}
    for name in names:
        language, reference, role, _ = TEXTS[name]
        stemlib = options.greek if language == 'greek' else options.latin
        dropped = Counter()
        selected = chosen(options.references, name, options.sample, dropped)
        entry = {'language': language, 'reference': reference, 'role': role, 'left_out': dict(sorted(dropped.items())),
                 'metres': {}}
        for metre in sorted({metre for metre, _ in selected}):
            lines = [verse for verse in selected if verse[0] == metre]
            if options.system == 'check':
                entry['metres'][metre] = {'verses': len(lines), 'words': sum(len(words) for _, words in lines)}
            elif options.system == 'historical':
                entry['metres'][metre] = measure_historical(options.scando, stemlib, language, lines)
            else:
                if language not in engines:
                    engines[language] = Engine(options.library, stemlib, language)
                entry['metres'][metre] = {
                    'with_stem_library': measure_library(engines[language], lines),
                    'spelling_only': measure_library(engines[language], lines, spelling_only=True),
                    'shuffled': measure_shuffled(engines[language], lines)}
        report['texts'][name] = entry
        print(name, json.dumps(entry['metres']), file=sys.stderr)
    text = json.dumps(report, indent=1, ensure_ascii=False) + '\n'
    if options.output:
        options.output.write_text(text, encoding='utf-8')
    else:
        sys.stdout.write(text)


if __name__ == '__main__':
    main()
