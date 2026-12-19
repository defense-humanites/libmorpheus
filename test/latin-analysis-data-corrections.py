#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Latin corrections of the analysis data, read by the engine.

Usage: latin-analysis-data-corrections.py LIBRARY SOURCE_DIR WORK_DIR

The Python package corrects the Perseids Latin data in this repository as it
does at acquisition, and the engine reads them: each class that had no table of
endings, and each record whose class the data do not know, must give the
analyses that it lacked, and the words of the other classes must keep theirs. The files the rule reads are those of the pinned
archive; four other Latin source files of this repository differ from it, and
the rule reads none of them.
"""
from pathlib import Path
import shutil
import sys

library_path, source, work = sys.argv[1], *map(Path, sys.argv[2:])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source / 'bindings/python/src'))
import libmorpheus as m  # noqa: E402
from libmorpheus._acquisition import _correct_dataset  # noqa: E402
from libmorpheus._manifest import DATASETS  # noqa: E402

# One lemma for each class, with forms that only the corrected data read.
WORDS = {
    'es_idis': ('obses', ('obses', 'obsidis', 'obsidibus', 'obsidum')),
    's_dis_adj': ('dis-cors', ('discors', 'discordi', 'discordium')),
    # Another lemma of the same class.
    's_dis_adj, vecors': ('vecors', ('vecors', 'vecordem')),
    'aLs_aris': ('semimas', ('semimas', 'semimaris')),
    'as_anis': ('Melas', ('Melas', 'Melanis', 'Melanem')),
    # Records whose class the data do not know, given back their class.
    'eLr_eLis, crater': ('crater', ('crateres', 'craterem')),
    'eLr_eLis, stater': ('stater', ('staterem', 'stateres')),
    'er_i, onager': ('onager', ('onagri', 'onagrum')),
    '0_e, albicolor': ('albicolor', ('albicoloris', 'albicolorem')),
    'irreg_decl3, paterfamilias': ('familia', ('paterfamilias', 'matresfamilias')),
    'iregg_decl3, Abel': ('Abel', ('Abel',)),
    # The impersonal passive of the simple verb, marked for compounds only.
    'comp_only, eo': ('eo#1', ('itur', 'eatur', 'ibitur', 'iretur')),
    # A record with an empty stem, as whole words.
    'empty stem, ens': ('ens', ('ens', 'entis', 'enti', 'entia', 'entium', 'entibus')),
}
# What two wrong entries of the index would give, and must not.
LEFT_OUT = ('expors', 'expordis', 'expordia', 'mercidis', 'mercidi',
            # and what the staging corrections left out would give.
            'progenri', 'Liberttatis', 'Thelyphrontis')
# Words of other classes, whose analyses must not change.
UNCHANGED = ('miles', 'militibus', 'Mela', 'aditur', 'ibatur', 'eunt', 'praesens', 'absentis', 'concordia', 'socordia', 'merces', 'mercedis', 'mercem', 'rex', 'amicus', 'arbor')

definition = DATASETS['perseids']
published = source / definition.data_prefix
files = {path.relative_to(published).as_posix(): path.read_bytes()
         for path in sorted(published.rglob('*')) if path.is_file()}
corrected, receipt = _correct_dataset(files, {}, definition.name, definition.corrections)
assert receipt['count'] == len(definition.corrections.files), receipt
assert receipt['names'] == ['latin-classes-without-endings', 'latin-unknown-classes',
                            'latin-mislabeled-records', 'latin-empty-stem'], receipt

shutil.rmtree(work, ignore_errors=True)
for name, tree in (('published', files), ('corrected', corrected)):
    for path, content in tree.items():
        if path.startswith('Latin/'):
            (work / name / path).parent.mkdir(parents=True, exist_ok=True)
            (work / name / path).write_bytes(content)

failures = []


def check(condition, message):
    if not condition:
        failures.append(message)


with m.Library(library_path) as library:
    with library.context(work / 'published', m.Language.LATIN) as before, \
            library.context(work / 'corrected', m.Language.LATIN) as after:
        def lemmas(context, form):
            return {analysis.lemma for analysis in context.analyze(form)}

        for name, (lemma, forms) in WORDS.items():
            for form in forms:
                check(lemma not in lemmas(before, form), f'{name}: {form} already had the lemma {lemma}')
                check(lemma in lemmas(after, form), f'{name}: {form} gives {sorted(lemmas(after, form))}, not {lemma}')
        for form in LEFT_OUT:
            check(not lemmas(after, form), f'{form} gives {sorted(lemmas(after, form))}')
        # A second record of Anio, without its mark, would replace the right one.
        check(after.analyze('Anienem') == before.analyze('Anienem') != (), 'Anienem changes')
        for form in UNCHANGED:
            gained = lemmas(after, form) - lemmas(before, form)
            check(lemmas(before, form) <= lemmas(after, form), f'{form} loses a lemma')
            check(gained <= {'con-cors', 'socors'}, f'{form} gains {sorted(gained)}')

if failures:
    sys.exit('\n'.join(failures))
print(f'{len(WORDS)} Latin words analyzed')
