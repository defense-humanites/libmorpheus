#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Classify the forms a candidate recognizes and the controlled baseline does not.

Every measure of the Latin research so far looked at what the candidate
loses. This diagnostic looks at what it adds: forms the baseline does not
recognize at all and the candidate does. Each such form is filed under the
first class that fits its candidate readings, in this order:

1. ``witness_lemma_witness_stem``: a reading under a lemma of the curated
   witness, through a stem its witness block writes; the form is new to the
   baseline although lemma and stem are not (an ending, a class or a part
   the witness does not derive);
2. ``witness_lemma_new_stem``: a reading under a lemma of the witness,
   through a stem its witness block does not write;
3. ``spelling_of_a_witness_lemma``: a reading under a lemma the witness does
   not hold, whose name is a witness lemma once numbering, u and v, or the
   assimilation of a prefix are set aside;
4. ``composition``: a reading through a preverb, under a lemma the witness
   does not hold;
5. ``lemma_outside_witness``: a reading under a lemma the witness does not
   hold in any of these ways, that is vocabulary of the source the witness
   lacks.

Each form is also asked whether its candidate readings all come through an
enclitic retry, and whether the article of its lemma writes the form
itself, in its head, in a Latin quotation or elsewhere. Only counts and
class names are reported; no form, stem or lemma is published.
"""
from collections import Counter, defaultdict
import importlib.util
import json
from pathlib import Path
import re

CLASSES = ('witness_lemma_witness_stem', 'witness_lemma_new_stem', 'spelling_of_a_witness_lemma', 'composition',
           'lemma_outside_witness')
TIERS = ('article_head', 'latin_quotation', 'elsewhere_in_article')
ENCLITICS = ('que', 'ne', 've', 'cum')
# Assimilated spellings of a prefix, and the prefix they come from.
ASSIMILATED = (('ac', 'ad'), ('af', 'ad'), ('ag', 'ad'), ('al', 'ad'), ('ap', 'ad'), ('ar', 'ad'), ('as', 'ad'),
               ('at', 'ad'), ('col', 'con'), ('com', 'con'), ('cor', 'con'), ('il', 'in'), ('im', 'in'), ('ir', 'in'),
               ('oc', 'ob'), ('of', 'ob'), ('op', 'ob'), ('suc', 'sub'), ('suf', 'sub'), ('sug', 'sub'), ('sup', 'sub'),
               ('sur', 'sub'), ('ef', 'ex'), ('dif', 'dis'))
SCOPE = ('forms of the input the controlled baseline does not recognize and the candidate does, filed by the first '
         'class of their candidate readings; enclitic retries and the article of the lemma asked of each form; witness '
         'used for membership and stems; no lexical value published')


def measures():
    spec = importlib.util.spec_from_file_location('measure_latin_open_decisions',
                                                  Path(__file__).with_name('measure-latin-open-decisions.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def bare(text):
    return measures().bare(text)


def spellings(lemma):
    """The names a lemma can take once numbering, u and v, and prefix assimilation are set aside."""
    name = re.sub(r'#\d+$', '', bare(lemma)).replace('v', 'u').replace('j', 'i')
    names = {name}
    for assimilated, prefix in ASSIMILATED:
        if name.startswith(assimilated):
            names.add(prefix + name[len(assimilated):])
        if name.startswith(prefix):
            names.add(assimilated + name[len(prefix):])
    return names


def witness_names(witness_blocks):
    """Each witness lemma under every spelling it can take."""
    names = set()
    for key in witness_blocks:
        names |= spellings(key.decode('ascii', 'replace'))
    return names


def reading_class(reading, witness_blocks, names, block_writes):
    key = reading['lemma'].encode('ascii', 'replace')
    if key in witness_blocks:
        return 'witness_lemma_witness_stem' if block_writes(witness_blocks[key], reading['stem']) else 'witness_lemma_new_stem'
    if spellings(reading['lemma']) & names:
        return 'spelling_of_a_witness_lemma'
    if reading['preverb']:
        return 'composition'
    return 'lemma_outside_witness'


def through_enclitic(form, reading):
    """Whether the engine read the form by stripping an enclitic."""
    word = bare(reading['workword'])
    return word != form and any(form == word + enclitic for enclitic in ENCLITICS)


def attestation(form, lemmas, articles):
    """The first tier of the article of one of the lemmas that writes the form itself."""
    for tier in TIERS:
        for lemma in lemmas:
            article = articles.get(lemma)
            if article and form in article['words'][tier]:
                return tier
    return 'not_written_in_article' if any(articles.get(lemma) for lemma in lemmas) else 'no_article_of_the_lemma'


def beyond_forms(delta_path):
    """Forms of an audit delta that the baseline does not recognize at all and the candidate does."""
    forms = []
    for line in delta_path.read_bytes().splitlines():
        row = json.loads(line)
        if row['curated_count'] == 0 and row['rebuilt_count'] > 0:
            forms.append(row['form'])
    return forms


def classify(forms, candidate_readings, witness_blocks, articles):
    """Counts per class: forms, lemmas, readings, enclitic retries, attestation in the article."""
    m = measures()
    names = witness_names(witness_blocks)
    by_class = defaultdict(lambda: {'forms': 0, 'readings': 0, 'lemmas': set(), 'only_through_an_enclitic': 0,
                                    'attestation': Counter(), 'readings_by_part_of_speech': Counter()})
    order = {name: index for index, name in enumerate(CLASSES)}
    for form in forms:
        readings = candidate_readings(form)
        if not readings:
            continue
        classes = [reading_class(r, witness_blocks, names, m.block_writes) for r in readings]
        best = min(classes, key=order.get)
        group = by_class[best]
        chosen = [r for r, c in zip(readings, classes) if c == best]
        group['forms'] += 1; group['readings'] += len(chosen)
        group['lemmas'].update(r['lemma'] for r in chosen)
        group['only_through_an_enclitic'] += all(through_enclitic(form, r) for r in readings)
        group['attestation'][attestation(form, sorted({r['lemma'] for r in chosen}), articles)] += 1
        for r in chosen:
            group['readings_by_part_of_speech'][str(r['part_of_speech'])] += 1
    report = {}
    for name in CLASSES:
        group = by_class.get(name)
        if group is None:
            continue
        report[name] = {'forms': group['forms'], 'readings': group['readings'], 'lemmas': len(group['lemmas']),
                        'only_through_an_enclitic': group['only_through_an_enclitic'],
                        'attestation': dict(sorted(group['attestation'].items())),
                        'readings_by_part_of_speech': dict(sorted(group['readings_by_part_of_speech'].items()))}
    return report


def reader_readings(reader):
    """Candidate readings of a form, as dicts; cached."""
    cache = {}

    def readings(form):
        if form not in cache:
            cache[form] = [{'lemma': row.lemma.decode('ascii', 'replace'), 'preverb': row.preverb.decode('ascii', 'replace'),
                            'stem': bare(row.stem.decode('ascii', 'replace')), 'workword': row.workword.decode('ascii', 'replace'),
                            'part_of_speech': row.part_of_speech}
                           for row in reader.analyses(form.encode('ascii'), require_untruncated=True)]
        return cache[form]
    return readings


def measure(delta_path, candidate_readings, witness_blocks, rows, entries, projection):
    m = measures()
    forms = beyond_forms(delta_path)
    lemmas = {r['lemma'] for form in forms for r in candidate_readings(form)}
    articles = m.joined_articles(lemmas, rows, entries, projection)
    classes = classify(forms, candidate_readings, witness_blocks, articles)
    return {'scope': SCOPE, 'forms_recognized_beyond_the_baseline': len(forms),
            'forms_by_class': {name: group['forms'] for name, group in classes.items()}, 'classes': classes}
