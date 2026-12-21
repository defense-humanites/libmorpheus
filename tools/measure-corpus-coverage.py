#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Share of the words of annotated corpora that libmorpheus leaves without analysis.

The corpora are four public treebanks, at the revisions below. Only their words are
read: their lemmas and their morphology play no part in the measure. A work that
several of them hold is read in one. docs/corpus-coverage.md says how the words are
put back as they are printed, and which are left out.

  git clone https://github.com/PerseusDL/treebank_data CORPORA/treebank_data   (and so on)
  python3 tools/measure-corpus-coverage.py --corpora CORPORA --library libmorpheus.so \
    --greek STEMLIB --latin STEMLIB --output report.json

The report holds counts only. --unanalyzed writes the words themselves, for a private
reading: the licences of the corpora do not allow them in this repository.
Needs the Python packages libmorpheus and greek-conversion.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import unicodedata
import xml.etree.ElementTree as ET

REVISIONS = {
    'treebank_data': ('PerseusDL/treebank_data', 'bf4334f0af5e13d16b04c1cccd6237e683ac6f5f'),
    'gorman-trees': ('perseids-publications/gorman-trees', '83d93a554a46ff6e9a34a15a9e0be2dff270a612'),
    'pedalion-trees': ('perseids-publications/pedalion-trees', '5f941b4d2f327fa535445ed742ed625f6dd20625'),
    'proiel-treebank': ('proiel/proiel-treebank', '8e388967a1335ed12335ddc655fe46993ee7d57a'),
}
AGDT, LDT = 'treebank_data/v2.1/Greek/texts/', 'treebank_data/v2.1/Latin/texts/'
GORMAN, PEDALION, PROIEL = 'gorman-trees/public/xml/', 'pedalion-trees/public/xml/', 'proiel-treebank/'

# language, group, then (work, files...)
WORKS = [
    ('greek', 'Epic', [
        ('Homer, Iliad', AGDT + 'tlg0012.tlg001.*'), ('Homer, Odyssey', AGDT + 'tlg0012.tlg002.*'),
        ('Hesiod, Theogony', AGDT + 'tlg0020.tlg001.*'), ('Hesiod, Works and Days', AGDT + 'tlg0020.tlg002.*'),
        ('Hesiod, Shield', AGDT + 'tlg0020.tlg003.*'), ('Homeric Hymn to Demeter', AGDT + 'tlg0013.tlg002.*'),
        ('Batrachomyomachia', PEDALION + 'batracho.xml')]),
    ('greek', 'Tragedy', [
        ('Aeschylus', AGDT + 'tlg0085.*'), ('Sophocles', AGDT + 'tlg0011.*'),
        ('Euripides, Medea', PEDALION + 'euripides_medea.xml'), ('Ezechiel, Exagoge', PEDALION + 'ez.xml')]),
    ('greek', 'Comedy', [
        ('Aristophanes, Acharnians', PEDALION + 'achar.xml'),
        ('Aristophanes, Thesmophoriazusae', PEDALION + 'thesmo.xml'),
        ('Menander, Dyskolos', PEDALION + 'menander_dyskolos.xml')]),
    ('greek', 'Classical prose', [
        ('Herodotus, 1 and 4-8', PROIEL + 'hdt.xml'), ('Thucydides, 1 and 3.1-40', AGDT + 'tlg0003.*', GORMAN + 'thuc-3-*'),
        ('Antiphon', GORMAN + 'antiphon-*'), ('Lysias', GORMAN + 'lysias-*', PEDALION + 'lysias_or24.xml'),
        ('Aeschines, 1', GORMAN + 'aeschines-*'), ('Demosthenes', GORMAN + 'demosthenes-*', GORMAN + 'dem-59-*'),
        ('Isocrates, Letter 3', PEDALION + 'iso.xml'),
        ('Plato, with the Clitophon', AGDT + 'tlg0059.*', GORMAN + 'plato-apology.xml', PEDALION + 'crit.xml',
         PEDALION + 'pseudoplato_cleitophon.xml'),
        ('Xenophon, with the Constitution of the Athenians', GORMAN + 'xen-*', GORMAN + 'ps-xen-*', PEDALION + 'xenmem.xml'),
        ('Aristotle, Politics 1-2', GORMAN + 'aristotle-*'), ('Aeneas Tacticus', PEDALION + 'aeneas.xml'),
        ('Theophrastus, Characters', PEDALION + 'theophr.xml')]),
    ('greek', 'Hellenistic and imperial prose', [
        ('Epicurus, To Menoeceus', PEDALION + 'epicurus1.xml'),
        ('Polybius, 1, 2, 6, 9, 10, and 21', AGDT + 'tlg0543.*', GORMAN + 'polybius-*'), ('Diodorus, 11', AGDT + 'tlg0060.*'),
        ('Dionysius of Halicarnassus, 1', GORMAN + 'dion-hal-*'), ('Josephus, Jewish War 1', GORMAN + 'josephus-*'),
        ('Plutarch', AGDT + 'tlg0007.*', GORMAN + 'plut-fortuna-*', GORMAN + 'plutarch-alex-*'),
        ('Appian, Civil Wars 1', GORMAN + 'appian-*'), ('Epictetus', PEDALION + 'epictetus.xml'),
        ('Phlegon', PEDALION + 'phlegon.xml'), ('Heron, Automata', PEDALION + 'heron.xml'),
        ('Lucian, with the Ass', PEDALION + 'lucian_*.xml', PEDALION + 'pseudo-lucian_themule.xml'),
        ('Athenaeus, 12-13', AGDT + 'tlg0008.*'), ('Sextus Empiricus, Against the Professors 1', PEDALION + 'sextus.xml'),
        ('Chariton, 1', PEDALION + 'charb1.xml'), ('Chion, Letters', PEDALION + 'chion.xml'),
        ('Longus', PEDALION + 'longus.xml'), ('Aesop', AGDT + 'tlg0096.*', PEDALION + 'aesop1.xml'),
        ('Apollodorus, 1', AGDT + 'tlg0548.*')]),
    ('greek', 'Greek Bible', [
        ('Septuagint, Genesis', PEDALION + 'genesis*.xml'), ('New Testament', PROIEL + 'greek-nt.xml')]),
    ('greek', 'Late antique and Byzantine prose', [
        ('Julian', PEDALION + 'julian.xml'), ('Paeanius', PEDALION + 'paean.xml'),
        ('Procopius, Wars 1', PEDALION + 'procopius.xml'), ('Sphrantzes, Chronicle', PROIEL + 'chron.xml')]),
    ('greek', 'Sappho', [('Sappho, fragments', PEDALION + 'sappho.xml')]),
    ('greek', 'Elegy, iambus, and bucolic', [
        ('Semonides', PEDALION + 'semonides.xml'),
        ('Mimnermus', PEDALION + 'mimn.xml'), ('Theocritus', PEDALION + 'theoc.xml')]),
    ('latin', 'Classical prose', [
        ('Caesar, Gallic War 1-6', PROIEL + 'caes-gal.xml'), ('Cicero, Against Catiline 1-2', LDT + 'phi0474.*'),
        ('Cicero, On Duties 1', PROIEL + 'cic-off.xml'), ('Cicero, Letters to Atticus 1-7', PROIEL + 'cic-att.xml'),
        ('Sallust, Catiline', LDT + 'phi0631.*'), ('Augustus, Res gestae', LDT + 'phi1221.*'),
        ('Petronius, 26-78', LDT + 'phi0972.*'), ('Tacitus, Histories 1', LDT + 'phi1351.*'),
        ('Suetonius, Augustus', LDT + 'phi1348.*')]),
    ('latin', 'Verse', [
        ('Virgil, Aeneid 6.1-295', LDT + 'phi0690.*'), ('Propertius, 1', LDT + 'phi0620.*'),
        ('Ovid, Metamorphoses 1', LDT + 'phi0959.*'), ('Phaedrus, 1-3', LDT + 'phi0975.*')]),
    ('latin', 'Vulgate', [('New Testament', PROIEL + 'latin-nt.xml')]),
    ('latin', 'Late prose', [('Palladius, 1-3', PROIEL + 'pal-agr.xml'), ('Egeria', PROIEL + 'per-aeth.xml')]),
]

ENCLITICS = {'que', 've', 'ue', 'u', 'ne', 'n', 'c', 'met', 'cum', 'nam', 'modi', 'iurandum', 'iurando', 'περ', 'γε'}
NEGATIONS = {'μη': ('δέ',), 'οὐ': ('δέ',), 'οὔ': ('τε',), 'εἴ': ('τε',), 'μή': ('τε',)}  # AGDT cuts μηδέ, οὐδέ, οὔτε, εἴτε, μήτε
PRONOUNS = {'me', 'te', 'se', 'nobis', 'vobis', 'quo', 'qua', 'qui', 'quibus'}  # those that -cum follows
CONJUNCTION_FIRST = ('phi0631.', 'phi0959.', 'phi0972.')  # LDT files that put -que before its word
ABBREVIATIONS = {'kal', 'kalend', 'ian', 'ianuar', 'febr', 'februar', 'mart', 'apr', 'april', 'mai', 'iun', 'iul',
                 'quint', 'quintil', 'sext', 'sextil', 'sept', 'septembr', 'oct', 'octobr', 'nov', 'novembr', 'dec',
                 'decembr', 'id', 'non', 'ser', 'ti', 'sp'}
SHORT_CRASES = {'κου', 'κει', 'χω', 'χη', 'χοι', 'χαι'}  # the words whose last letter a crasis gives a breathing
SMOOTH, ROUGH, APOSTROPHES = '\u0313', '\u0314', "'\u2019\u1fbd\u1fbf\u02bc"


def sentences(path):
    """The tokens of each sentence: (form, part of speech or postag, joined to the token before)."""
    root = ET.parse(path).getroot()
    if root.find('.//token') is None:
        for sentence in root.iter('sentence'):
            # An artificial node is a word that the annotators supplied.
            printed = [(word.get('form', '').strip(), word.get('postag', ''), word.get('relation') == 'XSEG')
                       for word in sentence.iter('word')
                       if word.get('artificial') is None and word.get('insertion_id') is None]
            # XSEG is the relation of the beginning of a word that the edition cuts, with a hyphen after it.
            yield [(form + '-' if cut and re.search(r'\w$', form) and after[0] == '-' else form, tag, False)
                   for (form, tag, cut), after in zip(printed, printed[1:] + [('', '', False)]) if form]
        return
    for sentence in root.iter('sentence'):
        tokens, open_ = [], False
        for token in sentence.iter('token'):
            if form := token.get('form'):
                number = (token.get('lemma') or '') in ('calendar expression', 'monetary expression')
                tokens.append((form, 'number' if number else token.get('part-of-speech', ''),
                               open_ and not token.get('presentation-before')))
                open_ = not token.get('presentation-after')
        yield tokens


def words(tokens, name):
    """The words as they are printed: (word, tag, whether it was joined to the beginning before it)."""
    result, start, first = [], '', name.startswith(CONJUNCTION_FIRST)
    for index, (form, tag, joined) in enumerate(tokens):
        if form == '-' and start:
            continue
        if tag.startswith('u') or not re.search(r'\w', form):
            # The elision of the beginning of the next word, ἢ ’πί, unless it is a quotation mark: "̓ ὦ ξεῖν’".
            start = '’' if form == SMOOTH and index and re.search(r'\w', tokens[index - 1][0]) else ''
            continue
        if name.startswith('phi') and form in ('que', 've', 'c'):
            if first:
                start = '+' + form
                continue
            joined = True
        elif joined:
            joined = form in ENCLITICS and (form != 'cum' or bool(result) and result[-1][0].lower() in PRONOUNS)
        elif name.startswith('tlg') and result:
            plain = with_apostrophes(form).replace('ὲ', 'έ')
            joined = any(plain in (end, end[0] + '’') for end in NEGATIONS.get(result[-1][0].lower(), ()))
        for part in form.split():
            if not start and (joined or part.startswith('-') and len(part) > 1):
                if result:
                    result[-1][0] += part.lstrip('-')
                    joined = False
                    continue
            if part.endswith('-') and len(part) > 1:
                start = part[:-1]
                continue
            part = part.lstrip('-')
            word = part + start[1:] if start.startswith('+') else start + part
            result.append([re.sub(r'ς(?=\w)', 'σ', word) if start else word, tag, bool(start)])
            start = ''
    return result


def with_apostrophes(word):
    """Write as an apostrophe the elision that the Perseus files write as a smooth breathing: ἀλλ̓, οἷ̓, ̓κεῖνος."""
    result, consonant, breathing = '', False, False
    bare = re.sub(r'[\W_\u0300-\u036f]', '', unicodedata.normalize('NFD', word)).lower()
    groups = re.findall(r'\w[\u0300-\u036f]*|[\u0300-\u036f]+|[\W_]', unicodedata.normalize('NFD', word))
    for index, group in enumerate(groups):
        letter, marks = group[0].lower(), group[1:]
        if group in APOSTROPHES or group == SMOOTH:
            result += '’'
            continue
        is_vowel = letter in 'αεηιουω'
        if is_vowel:  # A breathing belongs to the first vowel of a word, or to a crasis, even inside it: καλοκἀγαθία.
            elided = index == len(groups) - 1 and (breathing or consonant or ROUGH in marks) \
                and bare not in SHORT_CRASES
        else:  # No consonant has a smooth breathing, but for ρ in older spelling: Πύῤῥος.
            elided = letter != 'ρ' or ROUGH in marks or 0 < index == len(groups) - 1
        elided = elided and SMOOTH in marks
        result += group.replace(SMOOTH, '', 1) + '’' if elided else group
        breathing = breathing or SMOOTH in marks or ROUGH in marks
        consonant = consonant or not is_vowel
    return unicodedata.normalize('NFC', result)


def greek_word(word, tag, undone):
    """(word to analyze, None), or (None, the reason to leave it out). undone: the annotators undid a crasis."""
    if re.search(r'[\[\]?…∠⏑–.\d_]', word):
        return None, 'damaged or marked'
    if undone:
        return None, 'crasis undone by the annotators'
    plain = unicodedata.normalize('NFD', word)
    if re.search(r"[ʹ͵\u0374]|\w-\w", word) or len(plain) == 1 or plain.isalpha() and plain.isupper():
        return None, 'letter or number'
    word = with_apostrophes(word)
    if not re.fullmatch(r'[\u0370-\u03ff\u1f00-\u1fff’\u0300-\u036f]+', word):
        return None, 'another script or sign'
    return word, None


def latin_word(word, tag, undone):
    """(word to analyze, None), or (None, the reason to leave it out)."""
    for ligature, letters in (('æ', 'ae'), ('œ', 'oe'), ('Æ', 'Ae'), ('Œ', 'Oe')):
        word = word.replace(ligature, letters)
    plain = ''.join(c for c in unicodedata.normalize('NFD', word) if not unicodedata.combining(c)).replace('-', '')
    if not re.fullmatch('[A-Za-z.]+', plain):
        return None, 'another script or sign'
    roman = re.fullmatch(r'[ivxlcdm]+', plain, re.I)
    if tag == 'number' or roman and (tag[:1] in ('m', 'M') or plain.isupper() and len(plain) > 1):
        return None, 'letter or number'
    if '.' in plain or not re.search('[aeiouy]', plain, re.I) or \
            plain[:1].isupper() and plain.lower() in ABBREVIATIONS and plain not in ('Id', 'Non'):
        return None, 'abbreviation'
    return plain, None


def tree_digest(directory):
    """One digest for the names and the contents of the files of a stem library."""
    digest = hashlib.sha256()
    for path in sorted(path for path in directory.rglob('*') if path.is_file()):
        digest.update(f'{path.relative_to(directory).as_posix()}\0{hashlib.sha256(path.read_bytes()).hexdigest()}\n'.encode())
    return digest.hexdigest()


def measure(corpora, analyze, unanalyzed=None):
    """One row of counts for each work. analyze(language, word) says: analyzed, accents, or none."""
    rows = []
    for language, group, works in WORKS:
        prepare = greek_word if language == 'greek' else latin_word
        for work, *patterns in works:
            files = sorted({path for pattern in patterns for path in corpora.glob(pattern)})
            if not files:
                raise SystemExit(f'no file for {work}')
            counts, left_out = Counter(), Counter()
            for path in files:
                for tokens in sentences(path):
                    for word, tag, joined in words(tokens, path.name):
                        # Pedalion writes the second word of a crasis as it is alone: κ- ἐγώ for κἀγώ.
                        read, reason = prepare(word, tag, joined and PEDALION in path.as_posix())
                        if reason:
                            left_out[reason] += 1
                            continue
                        counts['words'] += 1
                        outcome = analyze(language, read)
                        if outcome == 'analyzed':
                            continue
                        counts['unanalyzed'] += 1
                        counts['unanalyzed_capitalized'] += word[0].isupper()
                        counts['unanalyzed_whatever_the_accents'] += outcome == 'none'
                        if unanalyzed is not None:
                            unanalyzed[language, work, word] += 1
            rows.append({'language': language, 'group': group, 'work': work, 'files': len(files),
                         **{key: counts[key] for key in ('words', 'unanalyzed', 'unanalyzed_capitalized',
                                                         'unanalyzed_whatever_the_accents')},
                         'left_out': dict(sorted(left_out.items()))})
    return rows


def check_revisions(corpora):
    """Refuse clones at other revisions than those of the reports."""
    for directory, (_, revision) in REVISIONS.items():
        head = subprocess.run(['git', '-C', corpora / directory, 'rev-parse', 'HEAD'],
                              check=True, capture_output=True, text=True).stdout.strip()
        if head != revision:
            raise SystemExit(f'{directory} is at {head}, not at {revision}')


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for option in ('--corpora', '--library', '--greek', '--latin', '--output'):
        parser.add_argument(option, type=Path, required=True)
    parser.add_argument('--unanalyzed', type=Path, help='write the words themselves here, for a private reading')
    arguments = parser.parse_args()
    check_revisions(arguments.corpora)

    from greek_conversion import convert
    from libmorpheus import Language, Library, Option
    library = Library(arguments.library)
    contexts = {'greek': library.context(arguments.greek, Language.GREEK),
                'latin': library.context(arguments.latin, Language.LATIN)}
    known = {}

    def analyze(language, word):
        if (language, word) not in known:
            context = contexts[language]
            typed = convert(word, 'greek', 'beta-code').replace('’', "'") if language == 'greek' else word
            known[language, word] = ('analyzed' if context.analyze(typed) else
                                     'accents' if language == 'greek' and context.analyze(typed, Option.IGNORE_ACCENTS)
                                     else 'none')
        return known[language, word]

    unanalyzed = Counter()
    rows = measure(arguments.corpora, analyze, unanalyzed)
    report = {'corpora': {repository: revision for repository, revision in REVISIONS.values()},
              'library_sha256': hashlib.sha256(arguments.library.read_bytes()).hexdigest(),
              'greek_files_sha256': tree_digest(arguments.greek / 'Greek'),
              'latin_files_sha256': tree_digest(arguments.latin / 'Latin'),
              'options': 'default', 'works': rows}
    lines = ',\n  '.join(json.dumps(row, ensure_ascii=False) for row in report.pop('works'))
    head = json.dumps(report, ensure_ascii=False, indent=1).removesuffix('\n}')
    arguments.output.write_text(f'{head},\n "works": [\n  {lines}\n ]\n}}\n', encoding='utf-8')
    if arguments.unanalyzed:
        arguments.unanalyzed.write_text(''.join(f'{language}\t{work}\t{word}\t{count}\n' for (language, work, word), count
                                                in unanalyzed.most_common()), encoding='utf-8')


if __name__ == '__main__':
    main()
