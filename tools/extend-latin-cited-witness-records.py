#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Copy into the candidate the witness records that the article of their lemma attests.

Third extension, and the recipe decision 1 calls for (10 December 2026): a
record of the curated witness enters the candidate per dossier, on a proof
drawn from the article of its lemma. It is the first recipe to copy a
witness record: the witness supplies the record, the article the proof.

A witness record (``:vs:``, ``:de:`` or ``:vb:``) of lemma L is copied when

1. exactly one projected header has L as its headword, and the candidate
   holds at most one block for L;
2. the candidate block of L does not write the record's stem (notation
   aside; a derivation is matched as a beginning, as the engine reports a
   derived stem);
3. the article of that header writes a word, before its first sense or in a
   Latin quotation, that the baseline reads under L, without preverb, through
   that record: the reading's stem is the record's stem, and its tense and
   mood are ones the record's kind yields (a perfect stem yields the active
   perfect system, a supine stem the perfect participle, the supine and the
   future participle, a present stem the rest; a derivation or a whole word
   any);
4. a word taken from the head of the article is read as a principal part:
   first person present or perfect, present infinitive, supine, or perfect
   participle in -us or -um; a whole-word record is attested by its own form;
5. the candidate before this extension reads that word under no reading of
   L, and, where it has no block for L, under no reading at all.

Words elsewhere in the article are not taken: they are unmarked for
language. The three lemmas left out of the second extension by decision
(*translego*, *effero*, *desilio*) stay out. A lemma whose article belongs to another headword (an active
lemma under a deponent article) has no article of its own and gets nothing:
no lemma-identity rule is added. A copied record is inserted after the
records of its lemma's block; a lemma without block gets a new block at the
end of the candidate.

The proof is mechanical. It reads the engine on the baseline and on a trial
of the candidate before the extension, so its output depends on the runtime
the qualification pins. No lexical value is published: the report holds
counts only.
"""
import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import re

REPO = Path(__file__).resolve().parents[1]
WITNESS = REPO / 'stemlib/Latin/stemsrc/vbs.latin'
RECORD = (b':vs:', b':de:', b':vb:')
TIERS = ('article_head', 'latin_quotation')
# Engine codes: tense 1 present, 2 imperfect, 3 future, 5 perfect, 6 pluperfect, 7 future perfect;
# mood 2 gerundive, 4 indicative, 5 infinitive, 7 participle, 8 subjunctive, 9 supine.
PERFECT_SYSTEM = {5, 6, 7}
# Left out of the second extension by decision (6 December 2026), and kept out (10 December 2026).
LEFT_OUT = ('translego', 'effero', 'desilio')
NEEDS_ENGINE = True
SCOPE = ('extension, not repair: witness records copied into the candidate when the article of their lemma writes, in its '
         'head or in a Latin quotation, a word the baseline reads through that record and the candidate before does not '
         'read under the lemma; one article per lemma; no lemma-identity rule; alternates not expanded')


def sibling(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), Path(__file__).with_name(name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def measures():
    return sibling('measure-latin-open-decisions')


def kind(record):
    """What a record yields: 'derivation', 'word', 'perfect', 'supine', 'present', or None for a kind not named."""
    parts = record[4:].split()
    if len(parts) < 2:
        return None
    if record.startswith(b':de:'):
        return 'derivation'
    if record.startswith(b':vb:'):
        return 'word'
    if parts[1] == b'perfstem':
        return 'perfect'
    if parts[1] == b'pp4':
        return 'supine'
    if re.fullmatch(rb'conj[1-4](?:_io)?', parts[1]):
        return 'present'
    return None


def fits(record_kind, reading):
    """Whether a record of this kind yields a reading of this tense and mood."""
    tense, mood = reading['tense'], reading['mood']
    if record_kind in ('derivation', 'word'):
        return True
    if record_kind == 'perfect':
        return tense in PERFECT_SYSTEM and mood not in (7, 9)
    if record_kind == 'supine':
        return mood == 9 or (mood == 7 and tense in (5, 3))
    if record_kind == 'present':
        return tense not in PERFECT_SYSTEM and mood != 9 and not (mood == 7 and tense == 3)
    return False


def principal(reading):
    """Whether a reading is one a dictionary head writes: a principal part."""
    tense, mood = reading['tense'], reading['mood']
    first_singular = reading['person'] == 1 and reading['number'] == 1
    return ((mood == 4 and tense in (1, 5) and first_singular) or (mood == 5 and tense == 1) or mood == 9 or
            (mood == 7 and tense == 5 and reading['ending'].rstrip('_^').endswith(('us', 'um'))))


def through(record, reading, bare):
    """Whether a reading's stem is the record's: equal, or beginning with a derivation's stem."""
    stem = bare(record[4:].split()[0].decode('ascii', 'replace'))
    if record.startswith(b':de:'):
        return bool(stem) and reading['stem'].startswith(stem)
    return reading['stem'] == stem


def proof(record, lemma, article, base_readings, candidate_readings, has_block, bare):
    """The tier of the first word that proves a record, or None."""
    record_kind = kind(record)
    if record_kind is None:
        return None
    form = bare(record[4:].split()[0].decode('ascii', 'replace')) if record_kind == 'word' else None
    for tier in TIERS:
        for word in sorted(article['words'][tier]):
            if form is not None and word != form:
                continue
            readings = [r for r in base_readings(word) if r['lemma'] == lemma and not r['preverb']
                        and (form is not None or (through(record, r, bare) and fits(record_kind, r)))
                        and (tier != 'article_head' or form is not None or principal(r))]
            if not readings:
                continue
            others = candidate_readings(word)
            if any(r['lemma'] == lemma for r in others) or (not has_block and others):
                continue
            return tier
    return None


def engine_readings(reader):
    """Readings of a word by an engine reader, as dicts; cached, since articles repeat words."""
    cache = {}
    bare = measures().bare

    def readings(word):
        if word not in cache:
            cache[word] = [{'lemma': row.lemma.decode('ascii', 'replace'), 'preverb': row.preverb.decode('ascii', 'replace'),
                            'stem': bare(row.stem.decode('ascii', 'replace')), 'tense': row.tense, 'mood': row.mood,
                            'person': row.person, 'number': row.number, 'ending': row.ending.decode('ascii', 'replace')}
                           for row in reader.analyses(word.encode('ascii'), require_untruncated=True)]
        return cache[word]
    return readings


def transform(candidate, witness_blocks, articles, base_readings, candidate_readings):
    """Insert the proven witness records; articles maps a lemma to its article, None or False as the measures do."""
    m = measures()
    counts = Counter(); added = []; created = []
    lines = candidate.splitlines(keepends=True)
    heads = Counter(line[4:].strip() for line in lines if line.startswith(b':le:'))
    blocks = {}
    for index, line in enumerate(lines):
        if line.startswith(b':le:'):
            records = []
            for following in lines[index + 1:]:
                if not following.startswith(RECORD + (b':wd:',)):
                    break
                records.append(following.rstrip(b'\n'))
            blocks.setdefault(line[4:].strip(), (index, records))
    inserts = {}
    for key, records in witness_blocks.items():
        lemma = key.decode('ascii', 'replace')
        held = heads.get(key, 0)
        missing = [r for r in records if r.startswith(RECORD) and r[4:].split()
                   and not m.block_writes(blocks.get(key, (0, []))[1], m.bare(r[4:].split()[0].decode('ascii', 'replace')))]
        if not missing:
            continue
        counts['witness_records_on_a_stem_the_candidate_lacks'] += len(missing)
        article = articles.get(lemma)
        if m.unnumbered(lemma) in LEFT_OUT:
            counts['withheld_left_out_by_decision'] += len(missing); continue
        if held > 1:
            counts['withheld_candidate_block_not_unique'] += len(missing); continue
        if not article:
            counts['withheld_no_article_of_its_own' if article is None else 'withheld_article_not_unique'] += len(missing)
            continue
        proven = []
        for record in missing:
            if kind(record) is None:
                counts['withheld_record_kind_not_named'] += 1; continue
            tier = proof(record, lemma, article, base_readings, candidate_readings, held == 1, m.bare)
            if tier is None:
                counts['withheld_no_proving_word'] += 1; continue
            counts['proven_by_' + tier] += 1; proven.append(record)
        if not proven:
            continue
        if held:
            inserts[blocks[key][0] + len(blocks[key][1])] = proven
        else:
            created.extend([b':le:' + key] + proven); counts['created_lemma_blocks'] += 1
        added.extend(proven)
        counts['lemmas_with_copied_records'] += 1
    if created:
        inserts.setdefault(len(lines) - 1, []).extend(created)
    out = []
    for index, line in enumerate(lines):
        out.append(line)
        if index in inserts:
            if not line.endswith(b'\n'):
                out[-1] = line + b'\n'
            out.extend(record + b'\n' for record in inserts[index])
    counts['copied_records'] = len(added)
    return b''.join(out), dict(sorted(counts.items()))


def prepare(candidate, headers, lexica, filters, output, expected=None, engine=None):
    """Copy the proven witness records; engine names the library, the baseline and the native tools."""
    if engine is None:
        raise ValueError('the cited witness records need the engine: library, baseline and tools')
    m = measures()
    first = sibling('repair-latin-first-conjugation')
    prefix = sibling('qualify-latin-prefix-alternates')
    target = first.private_target(candidate, headers, lexica, output)
    rows, source, revision = first.source_rows(headers, lexica)
    entries, _, _ = first.review.load_entries(lexica)
    target.mkdir(mode=0o700)
    witness = WITNESS.read_bytes()
    witness_blocks = sibling('screen-latin-witness-backlog').blocks(witness)
    articles = m.joined_articles({key.decode('ascii', 'replace') for key in witness_blocks}, rows, entries,
                                 first.review.projection.normalize)
    trial = prefix.native.build_trial(engine['baseline'], candidate, engine['tools'], target / 'trial')
    readers = []
    try:
        readers.append(prefix.supines.direct.StrictRows(engine['library'], engine['baseline']))
        readers.append(prefix.supines.direct.StrictRows(engine['library'], target / 'trial'))
        data, counts = transform(candidate.read_bytes(), witness_blocks, articles,
                                 engine_readings(readers[0]), engine_readings(readers[1]))
    finally:
        for reader in readers:
            reader.close()
    if expected is not None and counts.get('copied_records', 0) != expected:
        raise ValueError('unexpected copied record count')
    report = {'schema': 1, 'scope': SCOPE, 'source_revision': revision, 'counts': counts,
              'input_sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (candidate, headers, source, WITNESS)},
              'trial_indexes_sha256': trial,
              'output_sha256': hashlib.sha256(data).hexdigest()}
    first.write_private(target / 'after.stems', data)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('candidate', 'headers', 'lexica', 'filters', 'private-output', 'library', 'baseline', 'tools'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--expected', type=int)
    args = parser.parse_args()
    engine = {'library': args.library, 'baseline': args.baseline, 'tools': args.tools}
    print(json.dumps(prepare(args.candidate, args.headers, args.lexica, args.filters, args.private_output, args.expected,
                             engine), sort_keys=True))


if __name__ == '__main__':
    main()
