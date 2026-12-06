#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Measure what two open policy decisions bear on, over a candidate's lost forms.

The residual loss attribution sizes each open decision by the lemma of the
lost readings. Two of the decisions are policies, and their headings alone
do not say what a choice would recover. This diagnostic adds, for the forms
the candidate no longer recognizes at all, what each policy would have to
rest on. It changes no candidate and admits nothing.

Decision 1, changed-definition dossiers. A lost form read under a curated
lemma that still has a candidate block was read through a stem of the
witness. That stem is absent from the candidate block, written there with v
where the witness also writes u, or present in it, the form being then lost
for a reason this screen does not name (a class, a part). For each such stem the article of the lemma
is searched for a whole word that the baseline itself reads under that lemma
through that stem: in the head of the article (before its first sense), in a
Latin quotation, or elsewhere in its text. Failing a word, the stem may
still begin with an alternate spelling the header writes (a second ``orth``,
whole or reduced to a prefix). Such a word or spelling is what a per-dossier
proof could quote; its absence means the record rests on the witness alone.
This is a screen, not a proof: prose can support a record without writing a
whole form, and a word found is not yet a reading of the passage. Lemmas whose witness block derives one stem both as an active and
as a deponent are counted apart, with the voice-only readings they explain.

Decision 2, native preverb compositions. A lost composition names a preverb
and a base lemma. The base is classified as the attribution classifies any
lemma, so that a composition lost with its base is counted under the
decision that governs the base; the composed stem is looked up in the
base's candidate block; and the literal join of preverb and base is looked
up among the projected headers and the candidate blocks, to tell a
composition without any article from a compound that has one.

The witness supplies membership and the stems the baseline reads through;
no stem, form or lemma is published. Only counts and categories are.
"""
from collections import Counter, defaultdict
import json
import re

NOTATION = str.maketrans('', '', '_^-+')
TIERS = ('article_head', 'latin_quotation', 'elsewhere_in_article')
EVIDENCE = (*TIERS, 'alternate_spelling_of_the_header', 'nothing_in_article', 'no_article_join')
DOSSIER = 'curated_lemma_with_candidate_definition'
COMPOSITION = 'native_preverb_identifier:'
SCOPE = ('completely lost forms of the candidate only; decision 1: witness stems of the changed-definition dossiers, whole '
         'words of the joined article that the baseline reads through them and alternate spellings of its header, a screen '
         'and not a proof; decision 2: base lemma, '
         'base stem and literal compound name of each lost composition; witness used for membership and for the stems the '
         'baseline reads through; no candidate changed, nothing admitted')


def bare(text):
    """A stem, lemma or word with its quantity marks and separators removed."""
    return text.translate(NOTATION).lower()


def unnumbered(lemma):
    return re.sub(r'#\d+$', '', lemma)


def block_writes(records, stem, respelled=False):
    """Whether a block writes the stem, or a derivation (:de:) whose stem begins it.

    The engine reports a derived form under its derived stem, the stem of
    the derivation followed by a suffix, so a derivation is matched as a
    beginning. With respelled, u and v are not told apart: the witness
    writes some stems a second time with u for v."""
    fold = (lambda text: text.replace('v', 'u')) if respelled else (lambda text: text)
    stem = fold(stem)
    for line in records:
        parts = line[4:].split()
        if parts:
            own = fold(bare(parts[0].decode('ascii', 'replace')))
            if own == stem or (line.startswith(b':de:') and own and stem.startswith(own)):
                return True
    return False


def stem_state(stem, candidate, witness):
    """Where a stem the baseline read a lost form through stands in the two blocks of its lemma."""
    if not block_writes(witness, stem):
        return 'stem_outside_the_witness_block'
    if block_writes(candidate, stem):
        return 'witness_stem_in_candidate_block'
    if block_writes(candidate, stem, respelled=True):
        return 'witness_stem_respells_a_candidate_stem_with_u_or_v'
    return 'witness_stem_absent_from_candidate_block'


def voice_doublet(records):
    """Whether a block derives one stem, in one class, both without and with the deponent mark."""
    marks = defaultdict(set)
    for line in records:
        parts = line[4:].split()
        if len(parts) >= 2:
            marks[(line[:4], bare(parts[0].decode('ascii', 'replace')), parts[1])].add(b'dep' in parts[2:])
    return any(len(found) == 2 for found in marks.values())


def article_words(entry, normalize):
    """The words of an article by where it writes them: its head, its Latin quotations, the rest of its text.

    The head ends where the first sense begins. References (bibl) are left
    out: they hold author and work abbreviations, not forms. A hyphen inside
    a word is a separator of the headword's notation and is dropped."""
    from lxml import etree
    words = {tier: set() for tier in TIERS}
    head = True

    def add(text, context):
        if not text or context is None:
            return
        chain = [context, *context.iterancestors()]
        if any(node.tag == 'bibl' for node in chain):
            return
        tier = ('latin_quotation' if any(node.tag == 'quote' and node.get('lang') == 'la' for node in chain)
                else 'article_head' if head else 'elsewhere_in_article')
        for word in re.findall(r'[^\W\d_]+(?:-[^\W\d_]+)*', text, re.UNICODE):
            projected = normalize(word)
            if projected:
                words[tier].add(projected)

    for event, node in etree.iterwalk(entry, events=('start', 'end')):
        if event == 'start':
            if node.tag == 'sense':
                head = False
            add(node.text, node)
        elif node is not entry:
            add(node.tail, node.getparent())
    return words


def latin_word(projection):
    """A normalizer of article words: the projection used for headers, reduced to bare lower-case letters."""
    def normalize(word):
        projected = projection(word, 'Latin')
        if projected is None:
            return None
        word = bare(projected)
        return word if re.fullmatch(r'[a-z]+', word) else None
    return normalize


def header_spellings(entry, projection, headword):
    """Alternate spellings a header writes after its headword: prefixes (ending in a hyphen) and whole words.

    A spelling the headword itself begins with, or is, says nothing new and
    is left out."""
    prefixes = set(); alternates = set(); headword = unnumbered(bare(headword))
    for node in entry.findall('orth')[1:]:
        projected = projection(' '.join(''.join(node.itertext()).split()), 'Latin')
        if projected is None or ' ' in projected:
            continue
        spelling = bare(projected)
        if not re.fullmatch(r'[a-z]+', spelling):
            continue
        if projected.endswith('-'):
            if not headword.startswith(spelling):
                prefixes.add(spelling)
        elif spelling != headword:
            alternates.add(spelling)
    return prefixes, alternates


def spelled_by_header(stem, prefixes, alternates):
    """Whether a stem begins with a prefix spelling of the header, or is the root of one of its whole alternates."""
    if any(len(prefix) >= 2 and stem.startswith(prefix) for prefix in prefixes):
        return True
    for alternate in alternates:
        root = alternate[:-2] if alternate.endswith('or') else alternate[:-1] if alternate.endswith('o') else alternate
        if len(root) >= 3 and (stem.startswith(root) or (root.startswith(stem) and len(root) - len(stem) <= 1)):
            return True
    return False


def stem_evidence(article, readings_of, lemma, stems):
    """For each stem, the first tier where the article writes a word the baseline reads under the lemma through it.

    Failing a word, an alternate spelling of the header that the stem begins
    with."""
    found = {}
    for tier in TIERS:
        for word in sorted(article['words'][tier]):
            for read_lemma, preverb, stem in readings_of(word):
                if read_lemma == lemma and not preverb and stem in stems:
                    found.setdefault(stem, tier)
    for stem in stems:
        if stem not in found and spelled_by_header(stem, article['prefixes'], article['alternates']):
            found[stem] = 'alternate_spelling_of_the_header'
    return found


def lost_readings(delta_path, readings_of):
    """Baseline readings (lemma, preverb, bare stem) of every form the candidate no longer recognizes at all."""
    lost = {}
    for line in delta_path.read_bytes().splitlines():
        row = json.loads(line)
        if row['removed'] and row['rebuilt_count'] == 0:
            lost[row['form']] = sorted(set(readings_of(row['form'])))
    return lost


def reader_readings(reader):
    """Readings of a form by an analysis reader, as (lemma, preverb, bare stem); cached, since articles repeat words."""
    cache = {}

    def readings(form):
        if form not in cache:
            cache[form] = [(row.lemma.decode('ascii', 'replace'), row.preverb.decode('ascii', 'replace'),
                            bare(row.stem.decode('ascii', 'replace')))
                           for row in reader.analyses(form.encode('ascii'), require_untruncated=True)]
        return cache[form]
    return readings


def dossiers(lost, category_of, candidate_blocks, witness_blocks, articles, readings_of, voice_only=None):
    """Decision 1: the witness stems the lost dossier forms were read through, and what the article writes of them.

    articles maps a lemma to its joined article (word tiers, prefix and whole
    alternate spellings of the header), to None when no header joins it, and
    to False when several do."""
    stems = defaultdict(set); forms = defaultdict(set); composed = set()
    for form, readings in lost.items():
        for lemma, preverb, stem in readings:
            if category_of(lemma) != DOSSIER:
                continue
            if preverb:
                # A composition vbs.cmp.ml reports under the dossier's name: its stem is the base's, not the dossier's.
                composed.add(form)
            else:
                stems[lemma].add(stem); forms[form].add((lemma, stem))
    state = {}; evidence = {}; join = Counter(); lemma_evidence = Counter()
    for lemma, used in sorted(stems.items()):
        key = lemma.encode('ascii', 'replace')
        for stem in used:
            state[(lemma, stem)] = stem_state(stem, candidate_blocks.get(key, []), witness_blocks.get(key, []))
        article = articles.get(lemma)
        if not article:
            join['no_article_join' if article is None else 'ambiguous_article_join'] += 1
            for stem in used:
                evidence[(lemma, stem)] = 'no_article_join'
            lemma_evidence['no_article_join'] += 1
            continue
        join['unique_article'] += 1
        found = stem_evidence(article, readings_of, lemma, used)
        for stem in used:
            evidence[(lemma, stem)] = found.get(stem, 'nothing_in_article')
        lemma_evidence['every_stem_written' if len(found) == len(used) else
                       'some_stems_written' if found else 'no_stem_written'] += 1
    order = {tier: index for index, tier in enumerate(EVIDENCE)}
    by_evidence = Counter(); by_state = Counter(); by_state_and_evidence = Counter(); written = 0
    for form, pairs in forms.items():
        best = min((evidence[pair] for pair in pairs), key=order.get)
        by_evidence[best] += 1
        for name in {state[pair] for pair in pairs}:
            by_state[name] += 1
        for name in {(state[pair], evidence[pair]) for pair in pairs}:
            by_state_and_evidence[name] += 1
        written += any(form in tier for lemma, _ in pairs for tier in (articles.get(lemma) or {'words': {}})['words'].values())
    doublets = {lemma.decode('ascii', 'replace') for lemma, records in witness_blocks.items()
                if voice_doublet(records) and candidate_blocks.get(lemma)}
    voice = Counter()
    for (lemma, pair), count in (voice_only or {}).items():
        if category_of(lemma) == DOSSIER:
            voice[('under_witness_voice_doublets' if lemma in doublets else 'under_other_dossiers', pair)] += count
    return {'lost_forms': len(forms), 'lemmas': len(stems), 'witness_stems': len(state),
            'lost_forms_read_only_through_a_composition_mapped_to_the_lemma': len(composed - set(forms)),
            'lemmas_by_article_join': dict(sorted(join.items())),
            'lemmas_by_article_evidence': dict(sorted(lemma_evidence.items())),
            'witness_stems_by_state': dict(sorted(Counter(state.values()).items())),
            'witness_stems_by_article_evidence': dict(sorted(Counter(evidence.values()).items())),
            'witness_stems_by_state_and_article_evidence': [
                {'stem_state': s, 'article_evidence': e, 'stems': n}
                for (s, e), n in sorted(Counter((state[p], evidence[p]) for p in state).items())],
            'lost_forms_by_stem_state': dict(sorted(by_state.items())),
            'lost_forms_by_best_article_evidence': dict(sorted(by_evidence.items())),
            'lost_forms_by_stem_state_and_article_evidence': [
                {'stem_state': s, 'article_evidence': e, 'forms': n} for (s, e), n in sorted(by_state_and_evidence.items())],
            'lost_forms_written_in_their_article': written,
            'witness_voice_doublets': {
                'dossier_lemmas': len(doublets),
                'dossier_lemmas_with_lost_forms': len(doublets & set(stems)),
                'lost_forms': sum(any(lemma in doublets for lemma, _ in pairs) for pairs in forms.values()),
                'voice_only_readings': [{'lemmas': where, 'voice_pair': pair, 'readings': count}
                                        for (where, pair), count in sorted(voice.items())]}}


def composition_base(lemma, preverb, compounds):
    """The base lemma of a composition: what follows the preverb in its literal name, or in the name vbs.cmp.ml maps."""
    names = [lemma] if '-' in unnumbered(lemma) else sorted(compounds.get(lemma, ()))
    bases = {name[len(preverb) + 1:] for name in names if preverb and name.startswith(preverb + '-') and len(name) > len(preverb) + 1}
    return bases.pop() if len(bases) == 1 else None


def compositions(lost, category_of, candidate_blocks, compounds, headwords):
    """Decision 2: base lemma, base stem and compound name of each lost composition.

    compounds maps a mapped lemma name to the literal compositions it stands
    for; headwords holds the projected headwords, notation and numbering
    aside."""
    blocks = {unnumbered(bare(lemma.decode('ascii', 'replace'))) for lemma, records in candidate_blocks.items() if records}
    groups = defaultdict(lambda: {'readings': 0, 'forms': set(), 'names': set()})
    by_base = defaultdict(set); by_compound = defaultdict(set); by_stem = defaultdict(set); every = set(); names = set()
    for form, readings in lost.items():
        for lemma, preverb, stem in readings:
            category = category_of(lemma)
            if not category.startswith(COMPOSITION):
                continue
            base = composition_base(lemma, preverb, compounds)
            if base is None:
                base_category = base_stem = compound = 'base_not_identified'
            else:
                base_category = category_of(base)
                records = candidate_blocks.get(base.encode('ascii', 'replace'), [])
                base_stem = ('base_without_candidate_block' if not records else
                             'base_stem_in_candidate_block' if block_writes(records, stem) else
                             'base_stem_respells_a_candidate_stem_with_u_or_v' if block_writes(records, stem, respelled=True) else
                             'base_stem_absent_from_candidate_block')
                joined = bare(preverb) + unnumbered(bare(base))
                twin = joined[:-2] + 'o' if joined.endswith('or') else joined + 'r' if joined.endswith('o') else None
                compound = ('compound_name_has_candidate_block' if joined in blocks else
                            'compound_name_has_projected_header' if joined in headwords else
                            'other_voice_of_compound_name_has_article' if twin in blocks or twin in headwords else
                            'no_article_under_the_compound_name')
            group = groups[(category[len(COMPOSITION):], base_category, base_stem, compound)]
            group['readings'] += 1; group['forms'].add(form); group['names'].add(lemma)
            by_base[base_category].add(form); by_compound[compound].add(form); by_stem[base_stem].add(form)
            every.add(form); names.add(lemma)
    return {'lost_forms': len(every), 'names': len(names), 'readings': sum(g['readings'] for g in groups.values()),
            'lost_forms_by_base_category': {k: len(v) for k, v in sorted(by_base.items())},
            'lost_forms_by_base_stem': {k: len(v) for k, v in sorted(by_stem.items())},
            'lost_forms_by_compound_name': {k: len(v) for k, v in sorted(by_compound.items())},
            'groups': [{'identifier': kind, 'base_category': base, 'base_stem': stem, 'compound_name': compound,
                        'readings': g['readings'], 'forms': len(g['forms']), 'names': len(g['names'])}
                       for (kind, base, stem, compound), g in sorted(groups.items())]}


def compound_names(data):
    """vbs.cmp.ml as a map from the reported lemma name to the literal compositions it stands for."""
    names = defaultdict(set)
    for line in data.splitlines():
        parts = line.split()
        if len(parts) == 2:
            names[parts[1].decode('ascii', 'replace')].add(parts[0].decode('ascii', 'replace'))
    return names


def joined_articles(lemmas, rows, entries, projection):
    """The article each lemma joins, as word tiers and header spellings: None without a header, False with several."""
    by_head = defaultdict(list)
    for row in rows:
        if row.get('projection_error') is None:
            by_head[row['headword'].translate(str.maketrans('', '', '_^-'))].append(row)
    articles = {}
    for lemma in lemmas:
        heads = by_head.get(lemma, [])
        if len(heads) != 1:
            articles[lemma] = False if heads else None
            continue
        entry = entries[heads[0]['id']]
        prefixes, alternates = header_spellings(entry, projection, heads[0]['headword'])
        articles[lemma] = {'words': article_words(entry, latin_word(projection)), 'prefixes': prefixes, 'alternates': alternates}
    return articles


def measure(delta_path, readings_of, category_of, candidate_blocks, witness_blocks, compounds, rows, entries, projection,
            voice_only=None):
    lost = lost_readings(delta_path, readings_of)
    lemmas = {lemma for readings in lost.values() for lemma, preverb, _ in readings
              if not preverb and category_of(lemma) == DOSSIER}
    articles = joined_articles(lemmas, rows, entries, projection)
    headwords = {unnumbered(bare(row['headword'])) for row in rows if row.get('projection_error') is None}
    return {'scope': SCOPE, 'completely_lost_forms': len(lost),
            'decision_1_changed_definition_dossiers': dossiers(lost, category_of, candidate_blocks, witness_blocks, articles,
                                                               readings_of, voice_only),
            'decision_2_native_preverb_compositions': compositions(lost, category_of, candidate_blocks, compounds, headwords)}
