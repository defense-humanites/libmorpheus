#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Measure the Latin baseline and a candidate on annotated corpora: recognition and lemma.

Each corpus is read from pinned files outside the repository and is never
copied into it; only aggregate counts are reported. A word is measured when
its form is made of ASCII letters only; its gold lemma is found when one
reading names it once case, numbering, hyphens, u and v, i and j, and prefix
assimilation are set aside. The two analyzers read the same forms with the
same engine; the union counts a lemma found by either, an approximation of a
stem library that would keep the baseline and add the candidate.
"""

from collections import Counter
import hashlib
import importlib.util
from pathlib import Path
import re
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
SCOPE = ('annotated words whose form is made of ASCII letters, read by the baseline and by the candidate; '
         'aggregate counts only, no corpus text kept')
# Pinned corpora: repository, commit, licence and the sha256 of every file read.
CORPORA = {
    'proiel': {
        'title': 'PROIEL Treebank, Latin texts',
        'repository': 'https://github.com/syntacticus/syntacticus-treebank-data',
        'commit': '525cee4fb40590d7d514376c11acaed1bdd91c15', 'license': 'CC BY-NC-SA 4.0', 'format': 'proiel',
        'files': {
            'proiel/caes-gal.xml': '1c666ea866167fa9dd3e0302b69a839a8bce88b90ca68b5ad2cd0e63a0e189f3',
            'proiel/cic-att.xml': '9a60fe6f47514caaf2cd3b954813ef4ca92163a0a2bbdc3661dff05fca5c2339',
            'proiel/cic-off.xml': '51b0844969d714627814a47b3f5ea3a1494194f8fdc9fda4acfb611ba1ad34b5',
            'proiel/latin-nt.xml': '8622b5af6c6e0effc86e64a43a859b959437c305b40fcab32fc93576e5ebe07d',
            'proiel/pal-agr.xml': 'b210f04426231c93ea07165c9a13bf592860ab45a236e7bae231c3e96d37cfb7',
            'proiel/per-aeth.xml': '9d5cc1791385b98005f461f706c9dacddb4ea0d4d2750c4bb3511c9c193453ed',
        }},
    'ldt': {
        'title': 'Latin Dependency Treebank 2.1 (AGLDT)',
        'repository': 'https://github.com/PerseusDL/treebank_data',
        'commit': 'bf4334f0af5e13d16b04c1cccd6237e683ac6f5f', 'license': 'CC BY-SA 3.0 US', 'format': 'agldt',
        'files': {
            'v2.1/Latin/texts/phi0448.phi001.perseus-lat1.tb.xml': '74b0fd8486ca71501a5f57c4363bfb321330bb5678923f6dbe08e48075f6dd75',
            'v2.1/Latin/texts/phi0474.phi013.perseus-lat1.tb.xml': '55b12883b48e5c8489e8cd7ebc0f34fc1892642571121f1783bae5f1df43d24a',
            'v2.1/Latin/texts/phi0620.phi001.perseus-lat1.tb.xml': 'a61ffec0631c8dd46a2109c0a4e7e715d08dd16460dc17829d7b8e3e2a3c2b29',
            'v2.1/Latin/texts/phi0631.phi001.perseus-lat1.tb.xml': '07febef0f140f508a1978a94a79d3c82a672a8c2ef094c1e49c63f36ef715ea1',
            'v2.1/Latin/texts/phi0690.phi003.perseus-lat1.tb.xml': 'cb2a94852cd8320e8f4ac63cb941899a7381e581fc62138c52d9eb1bbbed24c0',
            'v2.1/Latin/texts/phi0959.phi006.perseus-lat1.tb.xml': '3372ca14b792d4e888307b77eb6f4175b0dec4be56d0953d01ac627a8f6c32e1',
            'v2.1/Latin/texts/phi0972.phi001.perseus-lat1.xml': 'edcaa56832a116904905c6fc5bb66dc8fbfd34b8597a38f8ac3ff0f82c7dfa46',
            'v2.1/Latin/texts/phi0975.phi001.perseus-lat1.tb.xml': '5e2d99af8fd3a7fd56d7cd14c21cd23271247712785c29155cb6a69d43a4a929',
            'v2.1/Latin/texts/phi1221.phi007.perseus-lat1.tb.xml': '9130f3e018588eafa7295b717507104cc409d38d887b39d318aae85c460e1760',
            'v2.1/Latin/texts/phi1348.abo012.perseus-lat1.tb.xml': 'e974a30eb87cac19ad4ccedc37f9784d11f663ebab25f6b62134ba703e667aaa',
            'v2.1/Latin/texts/phi1351.phi005.perseus-lat1.tb.xml': 'eb1cd0d7ea6bfb7a9184e8ac4eb6405d2c6a0e547fde06b4a194a835668696ab',
            'v2.1/Latin/texts/tlg0031.tlg027.perseus-lat1.tb.xml': 'e81b2b6849561bbd720c0c34244cc33aeb3159d6eff3b20db7c7d27fee135820',
        }},
    # UD Latin-Perseus and UD Latin-PROIEL are conversions of the two corpora
    # above; the four other UD Latin treebanks are measured each on its own.
    'ud_ittb': {
        'title': 'UD Latin-ITTB (Index Thomisticus)',
        'repository': 'https://github.com/UniversalDependencies/UD_Latin-ITTB',
        'commit': '16cc97fce6969cdec628544c57194938281fbcdf', 'license': 'CC BY-NC-SA 3.0', 'format': 'conllu',
        'files': {
            'la_ittb-ud-dev.conllu': '6cf0438d04f1419cdd4b75b908eb260d73c0d683ab8868a921e0fb7d673d6acc',
            'la_ittb-ud-test.conllu': 'e813e8859f2097e83ec2f7944b49f4cbb74ae5869be7110a2e730b53d4600f45',
            'la_ittb-ud-train.conllu': '7a8ed5d4a3391e918213ffa988f0930364e009e97a4ae4c3c820837fb3cfe29a',
        }},
    'ud_llct': {
        'title': 'UD Latin-LLCT (Late Latin Charter Treebank)',
        'repository': 'https://github.com/UniversalDependencies/UD_Latin-LLCT',
        'commit': '9c3ae5a1f9cae9cd4380cff7d98a34409f2a07d7', 'license': 'CC BY-SA 4.0', 'format': 'conllu',
        'files': {
            'la_llct-ud-dev.conllu': '040457f2e47265a5676c83ce236e1d625af41eda8f779812841e8ba84e28480c',
            'la_llct-ud-test.conllu': '81d9f57de66d83303ad4df54a60cd445ac089b50070d369831a632b4cf948e64',
            'la_llct-ud-train.conllu': 'c2a5d35cbec2c93e9772a8bbddbf963c7f438570a430e316bc47071214012d51',
        }},
    'ud_udante': {
        'title': 'UD Latin-UDante',
        'repository': 'https://github.com/UniversalDependencies/UD_Latin-UDante',
        'commit': '7acfe95ccff6ac8f122ba4695391ed03cfb29f89', 'license': 'CC BY-NC-SA 3.0', 'format': 'conllu',
        'files': {
            'la_udante-ud-dev.conllu': '11d96611add7862a886ca77bebc4bb32c8d314a2f6eec6f1a6a2d116abaae7e4',
            'la_udante-ud-test.conllu': '04776291b43c9dfafe88310977e4019b1659ea4d08a89fe3965dc53444145d02',
            'la_udante-ud-train.conllu': '7308e1b9145bc5c4e6febc1149722a8fed89b2cf5a59a9a83ec53744de57744f',
        }},
    'ud_circse': {
        'title': 'UD Latin-CIRCSE',
        'repository': 'https://github.com/UniversalDependencies/UD_Latin-CIRCSE',
        'commit': '751d21140362d503de8d6108058d7bb70cd7ef8e', 'license': 'CC BY-SA 4.0', 'format': 'conllu',
        'files': {
            'la_circse-ud-dev.conllu': 'b9d9b609841e630c86a582b1679a220b92edc7e4ed1b7d88d6e2fb132196e414',
            'la_circse-ud-test.conllu': 'f492948f750925f597fd0cb8054e20bd6e628d75737cf0065259ca81f0f6a1cb',
            'la_circse-ud-train.conllu': '56d92508d9d1a7d29f32ad4cdde79377b04f78a0392cfdee2235d99eee44ee6e',
        }},
}
LETTERS = re.compile(r'[A-Za-z]+')
CELLS = ('words', 'words_left_out_not_ascii_letters', 'words_without_gold_lemma',
         'recognized_baseline', 'recognized_candidate', 'recognized_either',
         'lemma_found_baseline', 'lemma_found_candidate', 'lemma_found_either',
         'beyond_baseline', 'beyond_baseline_lemma_found', 'lost', 'lost_lemma_found_by_baseline',
         'lemma_gained_on_recognized_words', 'lemma_lost_on_recognized_words')
_beyond = None


def beyond():
    global _beyond
    if _beyond is None:
        spec = importlib.util.spec_from_file_location('measure_latin_beyond_baseline', HERE / 'measure-latin-beyond-baseline.py')
        _beyond = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_beyond)
    return _beyond


def proiel_words(data):
    """(form, lemma, verb) of each token with a form; empty tokens have none."""
    for element in ET.fromstring(data).iter('token'):
        form = element.get('form')
        if form is None or element.get('empty-token-sort') is not None:
            continue
        yield form, element.get('lemma') or '', element.get('part-of-speech', '').startswith('V')


def agldt_words(data):
    """(form, lemma, verb) of each word written in the text; elliptic insertions and punctuation are left out."""
    for element in ET.fromstring(data).iter('word'):
        form = element.get('form')
        postag = element.get('postag') or ''
        if form is None or element.get('artificial') is not None or postag.startswith('u'):
            continue
        yield form, element.get('lemma') or '', postag.startswith('v')


def conllu_words(data):
    """(form, lemma, verb) of each syntactic word; multiword-token lines and punctuation are left out."""
    for line in data.decode('utf-8').splitlines():
        if not line or line.startswith('#'):
            continue
        fields = line.split('\t')
        if len(fields) != 10:
            raise ValueError('CoNLL-U line without ten fields')
        if not fields[0].isdigit() or fields[3] == 'PUNCT':
            continue
        yield fields[1], fields[2], fields[3] in ('VERB', 'AUX')


READERS = {'proiel': proiel_words, 'agldt': agldt_words, 'conllu': conllu_words}


def corpus_words(root, corpus):
    """The words of a pinned corpus; refuses a file that differs from its pin."""
    for name, digest in corpus['files'].items():
        data = (root / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError('annotated corpus file differs from its pin: %s' % name)
        yield from READERS[corpus['format']](data)


def names(lemma):
    """The keys a lemma matches under: lower case, no numbering or hyphen, u for v, i for j, prefix assimilation."""
    name = re.sub(r'(#\d+|\d+)$', '', lemma.strip().lower())
    name = re.sub(r'[^a-z]', '', name)
    return beyond().spellings(name) if name else set()


def lemma_keys(readings):
    keys = set()
    for lemma in readings:
        keys |= names(lemma)
    return keys


def measure_corpus(words, baseline_lemmas, candidate_lemmas):
    """Counts of one corpus; *_lemmas(form) give the lemma names a form is read under (empty when unrecognized)."""
    counts = {'all': Counter(), 'verbs': Counter()}
    forms = {'all': {}, 'verbs': {}}
    for form, lemma, verb in words:
        scopes = ('all', 'verbs') if verb else ('all',)
        if not LETTERS.fullmatch(form):
            for scope in scopes:
                counts[scope]['words_left_out_not_ascii_letters'] += 1
            continue
        gold = names(lemma)
        before = baseline_lemmas(form)
        after = candidate_lemmas(form)
        found_before = bool(gold & lemma_keys(before))
        found_after = bool(gold & lemma_keys(after))
        cells = ['words']
        if not gold:
            cells.append('words_without_gold_lemma')
        cells += [name for name, value in (('recognized_baseline', before), ('recognized_candidate', after),
                                           ('recognized_either', before or after)) if value]
        cells += [name for name, value in (('lemma_found_baseline', found_before), ('lemma_found_candidate', found_after),
                                           ('lemma_found_either', found_before or found_after)) if value]
        if after and not before:
            cells.append('beyond_baseline')
            if found_after:
                cells.append('beyond_baseline_lemma_found')
        if before and not after:
            cells.append('lost')
            if found_before:
                cells.append('lost_lemma_found_by_baseline')
        if before and after and found_after and not found_before:
            cells.append('lemma_gained_on_recognized_words')
        if before and after and found_before and not found_after:
            cells.append('lemma_lost_on_recognized_words')
        for scope in scopes:
            counts[scope].update(cells)
            for cell in ('beyond_baseline', 'lost'):
                if cell in cells:
                    forms[scope].setdefault(cell, set()).add(form)
    report = {}
    for scope in counts:
        report[scope] = {cell: counts[scope][cell] for cell in CELLS}
        for cell in ('beyond_baseline', 'lost'):
            report[scope][cell + '_distinct_forms'] = len(forms[scope].get(cell, ()))
    return report


def measure(root, baseline_lemmas, candidate_lemmas, corpora=CORPORA):
    """Every pinned corpus under root/<name>; the lemma functions are cached by the caller or here."""
    before, after = cached(baseline_lemmas), cached(candidate_lemmas)
    report = {'scope': SCOPE, 'corpora': {}}
    for name, corpus in corpora.items():
        report['corpora'][name] = {'title': corpus['title'], 'repository': corpus['repository'], 'commit': corpus['commit'],
                                   'license': corpus['license'], 'files_sha256': dict(corpus['files']),
                                   **measure_corpus(corpus_words(root / name, corpus), before, after)}
    return report


def cached(lemmas):
    cache = {}

    def lookup(form):
        if form not in cache:
            cache[form] = frozenset(lemmas(form))
        return cache[form]
    return lookup


def reader_lemmas(reader):
    """Lemma names of the readings a native reader gives a form."""
    return lambda form: {row.lemma.decode('ascii', 'replace') for row in reader.analyses(form.encode('ascii'), require_untruncated=True)}
