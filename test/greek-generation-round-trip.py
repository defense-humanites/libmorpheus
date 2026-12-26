#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Greek generation and analysis agree, on the data that the packages acquire.

Usage: greek-generation-round-trip.py LIBRARY SOURCE_DIR ROOT

ROOT is the corrected Alpheios data with the generation index, as
analysis-data-corrections.py leaves them. The contract
(docs/public-api.md, "Greek lemma generation"):

- analysis reads every generated form under its lemma, with its tense and mood;
- by default the forms are those that the tables give the lemma, and an
  exhaustive request adds the rest of what analysis recognizes.
"""
from collections import Counter
from pathlib import Path
import random
import sys

library_path, source, root = sys.argv[1], *map(Path, sys.argv[2:])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source / 'bindings/python/src'))
import libmorpheus as m  # noqa: E402

EVERYTHING = m.GenerationOptions(exhaustive=True)
# Forms that texts have, and that a lemma must give without options.
GIVEN = {
    'lu/w': 'lu/w e)/luse lelu/kamen luqh/setai lu/wn lu=on',
    'tima/w': 'timw= timh/sw tima/sw e)ti/mhsen tetimhme/nos',
    'poie/w': 'poiw= poih/sw e)poi/hse pepoi/hka poihqei/s',
    'qhra/w': 'qhrw= e)qh/rasa',
    'nomi/zw': 'nomi/zw nomiw= e)no/misa neno/mistai',
    'pra/ssw': 'pra/ssein pra/ttein e)/praca pe/praktai',
    'a)/nqrwpos': 'a)/nqrwpos a)nqrw/pou a)nqrw/poisin',
    'tis': 'tis tinos tino/s tinw=n',
    'ei)mi/': 'ei)mi/ e)sti/ e)/stin ei)si/n',
    'a)ni/sthmi': 'a)ne/sthn a)nasta/s a)nsta/ntes',
    'katati/qhmi': 'kate/qhka ka/tqesan',
    'parati/qhmi': 'pare/qhke parqe/menoi',
    'kataba/llw': 'kate/balon ka/bbale',
    'a)mfiba/llw': 'a)mfe/bale a)mfie/bale',
    'sunti/qhmi': 'sune/qesan cune/qento cu/nqesan',
    'sunepiti/qhmi': 'sunepe/qeto cunepe/qeto',
    'a)fikne/omai': 'a)fi/keto a)pi/keto',
    'proba/llw': 'proe/ballon prou)/ballon prou)ba/lleto',
    # Several preverbs: each of their variants has to read back.
    'sumparabai/nw': 'sumpare/bainon cumpare/bainon',
    'prosanaba/llw': 'prosane/ballon proshne/ballon',
    'proegkatalei/pw': 'proegkate/lipon',
    'proe/xw': 'proe/xein prou)/xein',
    'su/mmaxos': 'su/mmaxos cumma/xwn',
    # Homographs that the data number: le/gw2, ce/nos1 and 2, o(do/s1 and 2, w(/ra2.
    'le/gw': 'le/gei le/cw e)/legon',
    'ce/nos': 'ce/nos cei=nos ce/nwn',
    'o(do/s': 'o(do/s o(do/n o(dou=',
    'w(/ra': 'w(/ra w(/ran',
    'sumfora/': 'sumfora/ cumfora=s',
}
# Forms that analysis recognizes and no text has: an exhaustive request alone.
EXHAUSTIVE = {
    'poie/w': 'poia/sw',
    'nomi/zw': 'nomi/cw',
    'tima/w': 'timou=',
    'a)podi/dwmi': 'a)pdi/dwmi',
    'sumba/llw': 'sunba/llw sumbba/llw',
    'a)polh/gw': 'a)pollh/gw',
    'h(/lios': 'a(li/oio',
}
# Verbs with a form of agreeing dialects beside a mixed one, or one of other
# dialects, of the same reading: e)neike/ato, a)/xqen, gra^ye/ato.
SEVERAL_DIALECTS = 'fe/rw a)/gw gra/fw au)da/zomai dakru/w kaqi/hmi katade/w'.split()
# Forms that two variants give in different dialects, the first of them epic,
# and that a request for Ionic must find: lemma, form, a flag of the form.
IN_IONIC = [
    ('e)/xw', 'e)/xon', 'unaugmented'),
    ('gra/fw', 'gra^/ya', 'unaugmented'),
    ('ba/llw', 'beblh/kein', 'unaugmented'),
]
# A verb whose variants give forms without a dialect after others with one, and
# the same forms many times: a Doric form, and how many records come in all.
NEUTRAL = ('a)norqo/w', 'h)nw/rqoun', 2075)
# Spellings that analysis tolerates, and that no request returns.
TOLERATED = {'tis': 'ti/na tou= tw=|', 'su=kon': 'cu=kon', 'proei=pon': 'prou)i=pon'}
COMPOUNDS = 'a)podi/dwmi sumba/llw sunepiti/qhmi proba/llw'.split()
SAMPLE = 400
# The forms of the sample that do not read back, by lemma.
KNOWN = {}

failures = []


def check(condition, message):
    if not condition:
        failures.append(message)


def plain(surface):
    return surface.replace('_', '').replace('^', '')


ANY_DIALECT = 0xFFFF


def reading(form):
    return (
        form.surface, form.tense, form.mood, form.voice, form.person,
        form.number, form.grammatical_case, form.gender, form.degree,
    )


def canonical(lemma):
    """The name that generation reports: analysis keeps a diaeresis."""
    return plain(lemma).replace('-', '').replace('+', '')


with m.Library(library_path) as library, library.context(root, m.Language.GREEK) as context:
    def surfaces(lemma, options=m.GenerationOptions()):
        return {plain(form.surface) for form in context.generate(lemma, options)}

    def unread(lemma, forms):
        """How many of at most 400 forms, spread over all, do not read back."""
        count = 0
        for form in forms[::len(forms) // 400 + 1]:
            analyses = context.analyze(plain(form.surface))
            # In a nominal, analysis tries cu- for su- only when it finds nothing.
            if form.mood is None and 'sigma-to-ci' in form.morph_flags and analyses:
                continue
            count += not any(
                canonical(analysis.lemma) == form.lemma and analysis.tense == form.tense and analysis.mood == form.mood
                for analysis in analyses
            )
        return count

    for lemma, forms in GIVEN.items():
        generated = surfaces(lemma)
        for form in forms.split():
            check(form in generated, f'{lemma} does not give {form}')
    for lemma, forms in EXHAUSTIVE.items():
        ordinary, everything = surfaces(lemma), surfaces(lemma, EVERYTHING)
        check(ordinary < everything, f'{lemma}: the exhaustive request does not add to the ordinary one')
        for form in forms.split():
            check(form not in ordinary, f'{lemma} gives {form} without being asked')
            check(form in everything, f'the exhaustive {lemma} does not give {form}')
    for lemma, forms in TOLERATED.items():
        check(not surfaces(lemma, EVERYTHING) & set(forms.split()), f'{lemma} gives one of {forms}')

    # The exhaustive request has every form of the ordinary one, in each of its
    # dialects, as a filter would ask for them.
    for lemma in SEVERAL_DIALECTS:
        given = {}
        for form in context.generate_raw(lemma, EVERYTHING):
            if not m.has_morph_flag(form, 'mixed-dialects'):
                given.setdefault(reading(form), []).append(form.dialect or ANY_DIALECT)
        for form in context.generate_raw(lemma):
            wanted = form.dialect or ANY_DIALECT
            for dialect in given.get(reading(form), ()):
                wanted &= ~dialect
            check(not wanted, f'the exhaustive {lemma} lacks {form.surface} in the dialects {wanted:#x}')

    for lemma, surface, flag in IN_IONIC:
        for request in m.GenerationOptions(), EVERYTHING:
            options = m.GenerationOptions(dialect=m.Dialect.IONIC, exhaustive=request.exhaustive)
            check(any(form.surface == surface and flag in form.morph_flags
                      for form in context.generate(lemma, options)),
                  f'{lemma} does not give {surface} in Ionic (exhaustive: {request.exhaustive})')

    lemma, surface, count = NEUTRAL
    doric = context.generate(lemma, m.GenerationOptions(dialect=m.Dialect.DORIC))
    check(any(form.surface == surface for form in doric), f'{lemma} does not give {surface} in Doric')
    records = len(context.generate_raw(lemma))
    check(records == count, f'{lemma} has {records} records, not {count}')

    names = []
    with open(source / 'stemlib/Greek/stemsrc/lemlist', encoding='latin-1') as lines:
        names = sorted({line.split()[0] for line in lines if line.strip()})
    reviewed = list(GIVEN)
    found = {}
    for lemma in reviewed + random.Random(1).sample(names, SAMPLE):
        forms = context.generate(lemma)
        check(not any('mixed-dialects' in form.morph_flags for form in forms), f'{lemma} has forms of mixed dialects')
        bad = unread(lemma, forms)
        if bad:
            found[lemma] = bad
    check(found == KNOWN, f'forms that do not read back: {found}, not {KNOWN}')
    for lemma in COMPOUNDS:
        forms = context.generate(lemma, EVERYTHING)
        bad = unread(lemma, forms)
        check(not bad, f'the exhaustive {lemma}: {bad} of {len(forms)} forms do not read back')
        kinds = Counter(flag for form in forms for flag in form.morph_flags)
        check(kinds['doubled-consonant'] or kinds['raw-preverb'], f'the exhaustive {lemma} has no variant by the sounds')

if failures:
    sys.exit('\n'.join(failures))
