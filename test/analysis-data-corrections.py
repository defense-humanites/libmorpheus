#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The corrections of the analysis data, read by the engine.

Usage: analysis-data-corrections.py LIBRARY SOURCE_DIR GENER_INDEX WORK_DIR

The Python package corrects the pinned Alpheios data as it does at
acquisition, and the engine reads them: each corrected class must give the
analyses that it lacked, and the paradigm that generation skipped, and each
corrected record and compound verb its new reading.
"""
from pathlib import Path
import shutil
import sys

library_path, source, gener_index, work = sys.argv[1], *map(Path, sys.argv[2:])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source / 'bindings/python/src'))
import libmorpheus as m  # noqa: E402
from libmorpheus._acquisition import _correct_dataset  # noqa: E402
from libmorpheus._manifest import DATASETS  # noqa: E402

# One lemma for each class, with a few of its forms, and one left as it was.
WORDS = {
    'as_a': ('*perpe/nnas', ('*perpe/nnas', '*perpe/nna')),
    'aCs_a': ('*barabba=s', ('*barabba=s', '*barabba=n')),
    'hs_h': ('*basila/khs', ('*basila/khs', '*basila/khn')),
    'i_iou': ('xrusa/fion', ('xrusa/fin',)),
    'wCs_w': ('o)rfw/s', ('o)rfw=|',)),
    'wn_nos_irr': ('*)apo/llwn', ('*)apo/llwnos', '*)apo/llwni', '*)apo/llwna', '*)/apollon')),
}
# Compound verbs that the search missed, or whose key was misspelled: a form,
# the lemma with the data as published, and the corrected one.
COMPOUNDS = (
    ('e)ce/deire', 'e)k-de/rw', 'e)kde/rw'),
    ('paremba/llein', 'para/-e)mba/llw', 'paremba/llw'),
    ('e)cagi/zei', 'e)k-a(gi/zw', 'e)cagi/zw'),
    ('e)gce/ei', 'e)ncu/w', 'e)gce/w'),
)
# Corrected records: a form, its lemma, and the reading, as its dialects and
# whether it is enclitic, that it had and that it has now.
RECORDS = (
    ('new/n', 'nau=s', (('attic',), False), None),
    ('new=n', 'nau=s', None, (('attic', 'ionic', 'doric', 'epic'), False)),
    ('kauxo/s', 'xalko/s', ((), False), None),
    ('kauxo/s', 'kauxo/s', None, ((), False)),
    ('a)/tta', 'tis', (('epic',), True), (('attic',), False)),
    ('e)/asi', 'ei)mi/', (('epic',), True), (('epic',), False)),
)
# Entries that analysis never found: a form, and the lemma that it gains.
UNREAD = (
    # a Greek letter in a key, and the lines that it hid
    ('*xoa=s', '*xo/es'), ('*xo/es', '*xo/es'), ('*xou=s', '*xo/es'), ('*xousi/n', '*xo/es'), ('*xow=n', '*xo/es'),
    # misspelled classes, and stems cut in the wrong place
    ('a)la/luggos', 'a)la/lugc'), ('fw/tiggi', 'fw=tigc'), ('metallourgi/as', 'metallourgi/a'), ('mono/kerw', 'mono/kerws'),
    ('*)ampeli/dou', '*)ampeli/dhs'), ('xa/lkion', 'xa/lkeos'), ('a)glao/paida', 'a)glao/pais'), ('*tufw=n', '*tufw=n'),
    ('*fugamou=ntos', '*fugamou/s'),
    # whole forms
    ('*(onw=rem', '*(/onwr'), ('*beqh/l', '*beqh/l'), ('*beqh=l', '*beqh/l'), ('*xale/b', '*xa/lebos'),
    # several numbers, a stray mark, a double rho
    ('*)aktori/wnos', '*)aktori/wn'), ('a(lei/as', 'a(liei/a'), ('*dorra/xion', '*durra/xion'),
)
# The perfect in -λκα of the verbs in -ύλλω, whose class was missing. Generation
# reads the sources of the derivations, where it still is.
PERFECT = ('e)/skulken', 'sku/llw')
# Forms that lose nothing by the entries left out.
SPARED = (('e)/rrei', 'r(e/w'), ('qarrhte/on', 'qarshte/on'), ('*)aktori/wne', '*)aktori/wn'), ('*tufw=nos', '*tufw=n'), ('*xa/leb', '*xa/lebos'))
# A form with a wrong accent, that the entry of the nominative must not bring.
WRONG = '*tufw=nwn'
# Labels that the source gives and that the entry lacked: a form, its lemma, and
# the field of the reading that it completes, before and after.
LABELS = (
    # a gender that the lines after the first one of a record lost
    ('new/s', 'nau=s', 'genders', (), ('feminine',)),
    ('xalkh=s', 'xalkeu/s', 'genders', ('feminine', 'masculine'), ('masculine',)),
    # a misspelled label: ioni, geog__name, 3sg, impf, imper
    ('ko/teron', 'po/teros', 'dialects', (), ('ionic',)),
    ('*)antio/xeian', '*)antio/xeia', 'morph_flags', (), ('geographic-name',)),
    ('h)mpe/sxe', 'a)mpe/xw', 'person', None, 'third'),
    ('u(poaktai/nonto', 'u(poaktai/nomai', 'tense', None, 'imperfect'),
    ('e)/reio', 'e)rw=', 'mood', None, 'imperative'),
)
# Labels of the preverb and of the stem, that the engine must keep for the entry that has
# them: a form, the label, the lemmas that have it, and those of the other readings.
OWN_LABELS = (
    ('tri/xa', 'dissimilation', {'qri/c'}, {'tri/xa'}), ('trixw=n', 'dissimilation', {'qri/c'}, {'trixo/w'}),
    ('ka/r', 'apocope', {'kata/'}, {'ka/r'}), ('a)ntolai/', 'apocope', {'a)natolh/'}, set()),
    ('a)nth/lioi', 'unaspirated-preverb', {'a)nth/lios'}, set()),
)
# Forms that only came from the lost labels: a superlative of a superlative, a noun
# in -ea with the plural of a feminine, λιπεῖν as an Ionic form of λιπάω.
ENDED = (('a)fhlikestatw/tata', 'a)fh=lic'), ('kte/reis', 'kte/rea'), ('lipei=n', 'lipa/w'))
# The lines of a numeral are for its three genders, though they follow a neuter.
GENDERS = ('triakontate/ssarsi', 'triakontate/ssares')
# Headwords that lacked their breathing: a form, and the lemma that it gains.
HEADWORDS = (('i)so/domon', 'i)so/domos'), ('i)sodromou/menoi', 'i)sodrome/w'), ('u(fai/mona', 'u(fai/mwn'), ('*(ierapoli=tai', '*(ierapoli/ths'), ('o)delo/s', 'o)belo/s'), ('*)attiki/wn', '*)attiki/wn'))
# Headwords that repeated a right one.
REPEATED = ('*euripi/dhs', '*aqhnai=os', 'iso/dromos', 'o/)mbros', '*o)lumpia/s')
# Active participles of the future perfect, which were indicatives.
PARTICIPLES = (('e(sth/cousan', 'i(/sthmi'), ('teqnh/contes', 'qnh/skw'))
# Names of groups: the headword is a singular, which generation gives, or a plural.
GROUPS = (('*sa/turos', True), ('*stwiko/s', True), ('*kai=sar', True), ('*neapoli/ths', True), ('*nu/mfai', False), ('*dio/skoroi', False))
UNCHANGED = ('*kai=sar', '*kai/saros')

definition = DATASETS['alpheios']
repository = source / 'vendor/alpheios-morpheus'
published = repository / definition.data_prefix
files = {path.relative_to(published).as_posix(): path.read_bytes() for path in sorted(published.rglob('*')) if path.is_file()}
sources = {path: (repository / definition.corrections.source_prefix / path).read_bytes() for path in definition.corrections.sources}
corrected, receipt = _correct_dataset(files, sources, definition.name, definition.corrections)
assert receipt['count'] == len(definition.corrections.files), receipt

shutil.rmtree(work, ignore_errors=True)
for name, tree in (('published', files), ('corrected', corrected)):
    for path, content in {**tree, 'gener.index': gener_index.read_bytes()}.items():
        (work / name / path).parent.mkdir(parents=True, exist_ok=True)
        (work / name / path).write_bytes(content)

failures = []


def check(condition, message):
    if not condition:
        failures.append(message)


with m.Library(library_path) as library:
    with library.context(work / 'published', m.Language.GREEK) as before, library.context(work / 'corrected', m.Language.GREEK) as after:
        def lemmas(context, form):
            return {analysis.lemma for analysis in context.analyze(form)}

        for name, (lemma, forms) in WORDS.items():
            for form in forms:
                check(lemma not in lemmas(before, form), f'{name}: {form} already had the lemma {lemma}')
                check(lemma in lemmas(after, form), f'{name}: {form} gives {sorted(lemmas(after, form))}, not {lemma}')
            old, new = before.generate(lemma), after.generate(lemma)
            gained = {generation.surface for generation in new} - {generation.surface for generation in old}
            check(gained, f'{name}: {lemma} gains no generated form')
            check(new.skipped_records < old.skipped_records, f'{name}: {lemma} still skips {new.skipped_records} records')
            for form in sorted(gained):
                check(lemma in lemmas(after, form), f'{name}: generated {form} does not analyze back to {lemma}')
        for form, error, lemma in COMPOUNDS:
            check(lemmas(before, form) >= {error} and lemma not in lemmas(before, form), f'{form} gave {sorted(lemmas(before, form))}')
            check(lemma in lemmas(after, form) and error not in lemmas(after, form), f'{form} gives {sorted(lemmas(after, form))}')
            check(form in {generation.surface.replace('^', '').replace('_', '') for generation in after.generate(lemma)}, f'{lemma} does not generate {form}')
        for form, lemma, old, new in RECORDS:
            readings = [{(reading.dialects, 'enclitic' in map(str, reading.morph_flags))
                         for reading in context.analyze(form) if reading.lemma == lemma} for context in (before, after)]
            check(old is None or old in readings[0] - readings[1], f'{form} of {lemma}: {readings} should lose {old}')
            check(new is None or new in readings[1] - readings[0], f'{form} of {lemma}: {readings} should gain {new}')
        for form, lemma in UNREAD:
            check(lemma not in lemmas(before, form), f'{form} already had the lemma {lemma}')
            check(lemma in lemmas(after, form), f'{form} gives {sorted(lemmas(after, form))}, not {lemma}')
            generated = {generation.surface.replace('^', '').replace('_', '') for generation in after.generate(lemma, m.GenerationOptions(exhaustive=True))}
            check(form in generated, f'{lemma} does not generate {form}')
        form, lemma = PERFECT
        check(not before.analyze(form) and lemmas(after, form) == {lemma}, f'{form} gives {sorted(lemmas(after, form))}')
        check(not after.analyze(WRONG), f'{WRONG} has an analysis')
        for form, lemma in SPARED:
            check(lemma in lemmas(after, form), f'{form} loses {lemma}')
            check(len(after.analyze(form)) == len(before.analyze(form)), f'{form} has other readings')
        for form, lemma, field, old, new in LABELS:
            readings = [{str(getattr(reading, field)) if isinstance(getattr(reading, field), str) else getattr(reading, field) and tuple(map(str, getattr(reading, field)))
                         for reading in context.analyze(form) if reading.lemma == lemma} for context in (before, after)]
            check(old in readings[0] and old not in readings[1] and new in readings[1], f'{form} of {lemma}: {readings}, not {old} and then {new}')
        for form, label, own, others in OWN_LABELS:
            check(not any(label in map(str, reading.morph_flags) for reading in before.analyze(form)), f'{form} already had {label}')
            found = {has: {reading.lemma for reading in after.analyze(form) if (label in map(str, reading.morph_flags)) == has} for has in (True, False)}
            check(found == {True: own, False: others}, f'{form}: {label} under {found[True]}, and not under {found[False]}')
        for form, lemma in ENDED:
            generated = {generation.surface.replace('^', '').replace('_', '') for generation in after.generate(lemma, m.GenerationOptions(exhaustive=True))}
            check(lemma in lemmas(before, form), f'{form} did not have the lemma {lemma}')
            check(lemma not in lemmas(after, form) and form not in generated, f'{form} is still a form of {lemma}')
        form, lemma = GENDERS
        genders = {gender for reading in after.analyze(form) if reading.lemma == lemma for gender in reading.genders}
        check(genders == {'masculine', 'feminine', 'neuter'}, f'{form} is only {genders}')
        for form, lemma in HEADWORDS:
            check(lemma not in lemmas(before, form) and lemma in lemmas(after, form), f'{form} gives {sorted(lemmas(after, form))}, not {lemma}')
            generated = {generation.surface.replace('^', '').replace('_', '') for generation in after.generate(lemma, m.GenerationOptions(exhaustive=True))}
            check(form in generated, f'{lemma} does not generate {form}')
        for lemma in REPEATED:
            check(not after.generate(lemma) and lemma not in lemmas(after, lemma), f'{lemma} is still a lemma')
        for form, lemma in PARTICIPLES:
            moods = [{str(reading.mood) for reading in context.analyze(form) if reading.lemma == lemma and str(reading.tense) == 'future-perfect'} for context in (before, after)]
            check(moods == [{'indicative'}, {'participle'}], f'{form} of {lemma}: {moods}')
        # The accent of their neuter is that of the stem.
        neuter = {generation.surface.replace('^', '').replace('_', '') for generation in after.generate('i(/sthmi', m.GenerationOptions(exhaustive=True))}
        check('e(sth=con' in neuter and 'e(/sthcon' not in neuter, 'the neuter participle of the future perfect of i(/sthmi has the wrong accent')
        check(after.analyze('e(sth=con') and not after.analyze('e(/sthcon'), 'e(sth=con is not read, or e(/sthcon is')
        for lemma, singular in GROUPS:
            generated = {generation.surface.replace('^', '').replace('_', ''): generation.grammatical_number for generation in after.generate(lemma, m.GenerationOptions(exhaustive=True))}
            check(lemma in generated and ('singular' in generated.values()) == singular, f'{lemma} generates {sorted(generated)}')
        # An uncontracted subjunctive is a form of the dialects.
        for context, ordinary in ((before, True), (after, False)):
            readings = [reading for reading in context.analyze('fane/wsi') if reading.lemma == 'fai/nw']
            check(readings and any(not reading.dialects for reading in readings) == ordinary, f'fane/wsi: {readings}')
        lemma, form = UNCHANGED
        check(lemmas(after, form) == lemmas(before, form) and lemma in lemmas(after, form), f'{form} changes')
        check(after.generate(lemma) == before.generate(lemma), f'the paradigm of {lemma} changes')

if failures:
    sys.exit('\n'.join(failures))
print(f'{len(WORDS)} classes, {len(COMPOUNDS)} compound verbs, {len(RECORDS)} records, {len(UNREAD)} unread entries, and {len(LABELS)} labels read as corrected')
