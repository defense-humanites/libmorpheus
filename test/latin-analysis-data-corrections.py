#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Latin corrections of the analysis data, read by the engine.

Usage: latin-analysis-data-corrections.py LIBRARY SOURCE_DIR GENER_INDEX WORK_DIR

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

library_path, source, gener_index, work = sys.argv[1], *map(Path, sys.argv[2:])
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
    # The ending tables.
    'ax_adj': ('audax', ('audacia', 'audacium')),
    'conj1, imperative': ('amo', ('amator', 'amantor')),
    # Records of the stem indices.
    '0_is, animal': ('animal', ('animalia', 'animalium')),
    '0_is, bacanal': ('Bacchanal', ('baccanalia',)),
    'irreg_nom3, pes': ('pes', ('pedum', 'pede')),
    'irreg_nom3, os': ('os#2', ('ossa', 'osse')),
    'entity, Philomusus': ('Philomusus', ('Philomusum',)),
    'words that only false compounds named': ('proceres', ('procerum',)),
    # The list of compound verbs, in order and without nouns.
    'compounds, redeo': ('redeo', ('redeo', 'redeunt')),
    'compounds, prodeo': ('prodeo', ('prodeunt',)),
    'compounds, revereor': ('revereor', ('reveretur',)),
    'compounds, reverto': ('reverto', ('revertit', 'reverti')),
    'compounds, comedo': ('comedo', ('comedit', 'comedunt', 'comederunt', 'comesse')),
    'compounds, exedo': ('exedo', ('exesa', 'exederunt')),
    'compounds, ambedo': ('ambedo', ('ambesa',)),
    # Entries that analysis never found, or found under another headword.
    'hs_ou, Antagoras': ('Antagoras', ('Antagoras', 'Antagorae', 'Antagoram')),
    'hs_ou, Athyras': ('Athyras', ('Athyras', 'Athyrae')),
    'ix_igis, Adiatorix': ('Adiatorix', ('Adiatorix', 'Adiatorigis')),
    'es_eLtis_adj, Ilerges': ('Ilerges', ('Ilergetes', 'Ilergetum')),
    'as_atis, Libertas': ('Libertas', ('Libertatis',)),
    'er_i, progener': ('progener', ('progener', 'progeneri')),
    'whole form, nostras': ('nostras', ('nostras',)),
    'whole form, sion': ('sion#1', ('sion', 'sii', 'sio')),
    'other index, licenter': ('licet', ('licenter',)),
    'headword, Herbesus': ('Herbesus', ('Herbesus', 'Herbessum')),
    'headword, Aristarete': ('Aristarete', ('Aristarete',)),
}
# Forms, with features that the published data do not give them.
FEATURES = (
    ('ferrem', 'fero', 'imperfect subjunctive'),
    ('auferret', 'aufero', 'imperfect subjunctive'),
    ('ferre', 'fero', 'indicative passive second'),
    ('fiebam', 'fio', 'imperfect indicative'),
    ('inquiebat', 'inquam', 'imperfect indicative'),
    ('ite', 'eo#1', 'imperative plural'),
    ('audire', 'audio', 'indicative passive second'),
    ('amatum', 'amo', 'supine accusative'),
    ('amatu', 'amo', 'supine ablative'),
    ('consul', 'consul', 'vocative'),
    ('poema', 'poema', 'accusative'),
    ('acerrima', 'acer', 'superlative feminine nominative'),
    ('celebris', 'celeber', 'nominative feminine'),
    ('audaci', 'audax', 'ablative'),
    ('manu', 'manus#1', 'dative'),
    ('vi', 'vis', 'ablative'),
    ('nata', 'nascor', 'participle'),
    ('proderis', 'prosum', 'future indicative'),
    # Labels that the source gives, and that the index lacked.
    ('compotis', 'compos', 'feminine neuter genitive'),
    ('faxo', 'facio', 'future-perfect indicative'),
)
# Lemmas that the corrected data do not give any more: the neuter has no
# vocative in -e, senator is no verb, and the others are not Latin.
NO_MORE = (
    ('belle', 'bellum'), ('senatat', 'senator'), ('auret', 'auris'), ('audaca', 'audax'), ('tegiotote', 'tego'),
    ('tegitunto', 'tego'), ('ferreretur', 'fero'), ('sin', 'si'), ('pepulsi', 'pello'), ('redit', 're-eo#1'),
    ('reveretur', 'reverendus'), ('Herbesum', 'Hegeas'), ('comedit', 'con-edo#1'), ('exesa', 'ex-edo#1'),
    ('interfusa', 'inter-fundo#1'),
)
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
                            'latin-mislabeled-records', 'latin-empty-stem', 'latin-ending-tables',
                            'latin-wrong-records', 'latin-compound-verbs',
                            'latin-unread-entries', 'latin-lost-labels', 'latin-short-cases'], receipt

shutil.rmtree(work, ignore_errors=True)
for name, tree in (('published', files), ('corrected', corrected)):
    for path, content in {**tree, 'Latin/gener.index': gener_index.read_bytes()}.items():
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
        for form, lemma, features in FEATURES:
            def has_features(context):
                return any(
                    analysis.lemma == lemma and set(features.split()) <= {
                        analysis.tense, analysis.mood, *analysis.voices, analysis.person, analysis.grammatical_number,
                        *analysis.grammatical_cases, *analysis.genders, analysis.degree,
                    } for analysis in context.analyze(form))

            check(not has_features(before), f'{form} was already {features}')
            check(has_features(after), f'{form} is not {features} under {lemma}')
        for form, lemma in NO_MORE:
            check(lemma in lemmas(before, form), f'{form} did not have the lemma {lemma}')
            check(lemma not in lemmas(after, form), f'{form} still has the lemma {lemma}')
        for form in LEFT_OUT:
            check(not lemmas(after, form), f'{form} gives {sorted(lemmas(after, form))}')
        # A gender that the source gives, by m or f.
        for form, lemma, gender in (('litem', 'lis', 'feminine'), ('cancrum', 'cancer', 'masculine'),
                                    ('arietem', 'aries', 'masculine')):
            genders = {reading.genders for reading in after.analyze(form) if reading.lemma == lemma}
            check(genders == {(gender,)}, f'{form} of {lemma} is {genders}')
        # Generation reads the same list. The name of adedo would also go to adest.
        generated = {form.surface.replace('^', '').replace('_', '') for form in after.generate('comedo')}
        check({'comedit', 'comesse', 'comederunt'} <= generated and not before.generate('comedo'), 'comedo does not generate its forms')
        check(not after.generate('con-edo#1') and {form.lemma for form in after.generate('exedo')} == {'exedo'}, 'the former names are still there')
        check('adsum' in lemmas(after, 'adest') and 'adedo' not in lemmas(after, 'adest'), 'adest is a form of adedo')
        # The vowel of the nominative is long, and that of the other cases is short.
        for form, stems in (('abies', {'abie_s'}), ('abiete', {'abiete'}), ('aries', {'arie_s'}),
                            ('arietibus', {'arietibus'}), ('parietem', {'parietem'})):
            found = {reading.workword for reading in after.analyze(form)}
            check(found == stems, f'{form} is {found}')
        # A second record of Anio, without its mark, would replace the right one.
        check(after.analyze('Anienem') == before.analyze('Anienem') != (), 'Anienem changes')
        for form in UNCHANGED:
            gained = lemmas(after, form) - lemmas(before, form)
            check(lemmas(before, form) <= lemmas(after, form), f'{form} loses a lemma')
            check(gained <= {'con-cors', 'socors'}, f'{form} gains {sorted(gained)}')

if failures:
    sys.exit('\n'.join(failures))
print(f'{len(WORDS) + len(FEATURES) + len(NO_MORE)} Latin words analyzed')
