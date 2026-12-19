# SPDX-License-Identifier: AGPL-3.0-or-later
"""The corrections applied to the analysis data of a dataset when it is
acquired (``docs/analysis-data-corrections.md``).

They are rules and a few entries: the files that they need are read from the
verified archive, and the digests of the files that they write are pinned in
``_manifest.py``. The ``@libmorpheus/data`` package applies the same rules
(``internal/analysis-corrections.js``), checked against the same digests.
"""

from __future__ import annotations

import hashlib
import re
import struct
from collections.abc import Iterable, Mapping
from typing import NamedTuple

#: The inflection classes that Greek records use and that ``stemtypes.table``
#: does not declare, with their number and declension. The numbers are those
#: that Alpheios gave them in August 2026.
_CLASSES = {
    "as_a": ("05", "noun1"),
    "hs_h": ("076", "noun1"),
    "aCs_a": ("077", "noun1"),
    "i_iou": ("06", "noun2"),
    "wCs_w": ("076", "noun3"),
    "wn_nos_irr": ("077", "noun3"),
}

#: Entries of the stem indices with an error: the index, the key of the line,
#: the entry, and what it should be.
_ENTRIES = (
    # The Attic genitive plural of ναῦς has a circumflex.
    ("nomind", "2newn", "new/n:nau=s:irreg_decl3:gen:pl:attic", "new=n:nau=s:irreg_decl3:gen:pl:attic"),
    # The stem of καυχός is filed under χαλκός.
    ("nomind", "kaux", ":xalko/s:os_ou:masc:suff_acc", ":kauxo/s:os_ou:masc:suff_acc"),
    # Forms that are not enclitic. ἄττα is the Attic one, and ἄσσα that of the epic.
    ("nomind", "2a)ssa", "a)/ssa:tis:indef:neut:nom/acc:pl:epic:enclitic", "a)/ssa:tis:indef:neut:nom/acc:pl:epic"),
    ("nomind", "2a)tta", "a)/tta:tis:indef:neut:nom/acc:pl:epic:enclitic", "a)/tta:tis:indef:neut:nom/acc:pl:attic"),
    ("vbind", "1e)asi", "e)a_si:ei)mi/:irreg_mi:pres:ind:act:3rd:pl:epic:enclitic", "e)/a_si:ei)mi/:irreg_mi:pres:ind:act:3rd:pl:epic"),
    ("vbind", "1e)asin", "e)a_sin:ei)mi/:irreg_mi:pres:ind:act:3rd:pl:epic:enclitic:nu_movable", "e)/a_sin:ei)mi/:irreg_mi:pres:ind:act:3rd:pl:epic:nu_movable"),
)

#: Lines of the list of compound verbs whose key misspells the simple verb.
_COMPOUND_SPELLINGS = {
    "a)mfi/,peri/-ai)wrew a)mfiperiaiwre/w": "a)mfi/,peri/-ai)wre/w a)mfiperiaiwre/w",
    "a)na/-zwo/|w a)nazwo/w": "a)na/-zw|o/w a)nazwo/w",
    "a)nti/,para/-o(deuw a)ntiparodeuw": "a)nti/,para/-o(deu/w a)ntiparodeu/w",
    "a)po/-suri/ggow a)posuri/ggow": "a)po/-suriggo/w a)posuriggo/w",
    "dia/,e)k-re/w diekre/w": "dia/,e)k-r(e/w diekre/w",
    "e)k,a)na/-eli/ssw e)caneli/ssw": "e)k,a)na/-e(li/ssw e)caneli/ssw",
    "e)k-a)gi/zw e)cagi/zw": "e)k-a(gi/zw e)cagi/zw",
    "e)k-o)fe/llw e)cofe/llw": "e)k-o)fe/llw2 e)cofe/llw",
    "e)n-kterei/zw e)gkterei/zw": "e)n-kterei/+zw e)gkterei/zw",
    "e)pi/,kata/-oru/ssw e)pikatoru/ssomai": "e)pi/,kata/-o)ru/ssw e)pikatoru/ssomai",
    "e)pi/-kterei/zw e)pikterei/zw": "e)pi/-kterei/+zw e)pikterei/zw",
    "meta/,kata/-opli/zw metakaqopli/zw": "meta/,kata/-o(pli/zw metakaqopli/zw",
    "para/,ei)s-x(e/w pareisxe/w": "para/,ei)s-xe/w pareisxe/w",
    "para/-eukhle/w pareukhle/w": "para/-eu)khle/w pareukhle/w",
    "pro/,dia/-u(liz/w prodiuli/zw": "pro/,dia/-u(li/zw prodiuli/zw",
    "pro/-plh/mmele/w proplhmmele/w": "pro/-plhmmele/w proplhmmele/w",
    "pro/s-a)stei/zomai prosastei/zomai": "pro/s-a)stei/+zomai prosastei/zomai",
    "su/n-e)ni/zw suneni/zw": "su/n-e(ni/zw suneni/zw",
    "su/n-geloiaz/w suggeloia/zw": "su/n-geloia/zw suggeloia/zw",
    "su/n-lhi/zomai sullhi/zomai": "su/n-lhi/+zomai sullhi/zomai",
}

#: Lines of the same list that give a second name to a key. The search never
#: returned them, but for ἐγξύω and συνεκβοηθέω: it gave these two in place of
#: ἐγξέω and συνεκβοάω, which the key means. And two lines that it did not find,
#: each of which would give its name a second, wrong paradigm: one has κατα-
#: twice, and the other is a verb in -όω.
_COMPOUNDS_LEFT_OUT = frozenset({
    "e)k-kuno/w e)kkune/w",
    "su/n,para/,kata/-ka/qhmai sumparaka/qhmai",
    "e)k-ei)/lw e)ceile/w",
    "e)k-qeio/w e)kqeio/w",
    "e)n-ce/w e)ncu/w",
    "e)n-ei)/lw e)nei/llw",
    "kata/-a)ndri/zw katandri/zomai",
    "pro/-kuli/ndw prokulinde/omai",
    "pro/-ne/w prone/w2",
    "pro/s-de/w2 prosde/w2",
    "pro/s-sta/zw potista/zw",
    "su/n,e)k-boa/w sunekbohqe/w",
    "su/n-e)nqousia/zw sunenqousia/w",
})

# Fields of a compiled ending record.
_TABLE_MAGIC = 44440001
# After the ending: its form, its stem type, its flags, and its domains.
_RECORD_SIZE = 18 + 12 + 21
_DECLENSIONS = {"noun1": 0o10100, "noun2": 0o10200, "noun3": 0o10400}
_NUMBERS = {"sg": 1, "dual": 2, "pl": 4}
_CASES = {"nom": 1, "gen": 2, "dat": 4, "acc": 8, "voc": 16}
_GENDERS = {"masc": 1, "fem": 2, "neut": 4}
_DIALECTS = {"attic": 0o2, "ionic": 0o10, "aeolic": 0o20, "epic": 0o2100}
# Bits of its morphology flags.
_R_E_I_ALPHA = 1 << 17
_NU_MOVABLE = 1 << 27
_POETIC = 1 << 30

# -έω, -έῃς, -έῃ, -έητον, -έωμεν, -έητε, -έωσι(ν).
_UNCONTRACTED_SUBJUNCTIVE = re.compile(r"e/(?:w|h\|s?|hton|wmen|hte|wsin?)")


class _Ending(NamedTuple):
    """One record of an ending table."""

    ending: str
    form: int
    dialect: int
    flags: int


def _bits(keys: Iterable[str], table: Mapping[str, int]) -> int:
    bits = 0
    for key in keys:
        for part in key.split("/"):
            bits |= table.get(part, 0)
    return bits


def _collation_key(ending: str) -> str:
    """Order of the ending tables and indices: no accents, iota subscript as iota."""
    return re.sub(r"[/\\=]", "", ending).replace("|", "i")


def _read(files: Mapping[str, bytes], path: str) -> str:
    return files[path].decode("latin-1")


def _source_lines(text: str) -> list[list[str]]:
    """The lines of an ending source, split into words, without the comments."""
    lines = (line.split("#")[0].split() for line in text.split("\n"))
    return [line for line in lines if line]


def _accentuate(ending: str) -> str:
    """Write the recessive accent on ``ending``, unless it falls on the stem."""
    if re.search(r"[/\\=]", ending):
        return ending
    vowels = list(re.finditer(r"[aeou]i(?!\+)|[aeoh]u|[aehiouw]", ending))
    if not vowels:
        return ending
    last = vowels[-1][0]
    rest = ending[vowels[-1].end():]
    is_short_diphthong = last in ("ai", "oi") and rest == ""
    is_long = (len(last) > 1 and not is_short_diphthong) or last in ("h", "w") or rest[:1] in ("_", "|")
    position = 2 if is_long else 3
    if len(vowels) < position:
        return ending
    at = vowels[-position].end()
    return f"{ending[:at]}/{ending[at:]}"


def _read_endings(name: str, sources: Mapping[str, bytes]) -> list[tuple[str, list[str]]]:
    """The endings of a class with their keys; ``stem@table`` takes those of a basic table."""
    endings: list[tuple[str, list[str]]] = []
    for head, *line in _source_lines(_read(sources, f"endtables/source/{name}.end")):
        keys = [key for key in line if key != name]
        stem, reference, table = head.partition("@")
        if not reference:
            endings.append((head, keys))
            continue
        for ending, *basic_keys in _source_lines(_read(sources, f"endtables/basics/{table}.end")):
            joined = stem[:-1] if stem.endswith("n") and ending.startswith("s") else stem
            endings.append((joined + ending, [*basic_keys, *keys]))
    return endings


def _ending_records(name: str, sources: Mapping[str, bytes]) -> list[_Ending]:
    """The records of an ending table, in its order."""
    records: list[_Ending] = []
    for source, keys in _read_endings(name, sources):
        ending = _accentuate(source)
        form = _bits(keys, _NUMBERS) << 14 | _bits(keys, _CASES) << 17 | _bits(keys, _GENDERS) << 25
        dialect = _bits(keys, _DIALECTS)
        flags = _POETIC if "poetic" in keys else 0
        records.append(_Ending(ending, form, dialect, flags))
        if "dat" in keys and "pl" in keys and source.endswith("si"):
            records.append(_Ending(f"{ending}n", form, dialect, flags | _NU_MOVABLE))
        # First declension: Attic alpha for eta after epsilon, iota, or rho.
        if _CLASSES[name][1] == "noun1" and re.fullmatch(r"h[^/=]*", source):
            records.append(_Ending(f"a_{source[1:]}", form, _DIALECTS["attic"], flags | _R_E_I_ALPHA))
    return sorted(records, key=lambda record: _collation_key(record.ending))


def _compile_table(name: str, records: list[_Ending]) -> bytes:
    number, declension = _CLASSES[name]
    width = max(7, *(len(record.ending) + 1 for record in records))
    table = [struct.pack("<II", _TABLE_MAGIC, width)]
    for ending, form, dialect, flags in records:
        stem_type = _DECLENSIONS[declension] | int(number, 8)
        table.append(struct.pack(f"<{width}sIHIIII29x", ending.encode("latin-1"), form, dialect, 0, stem_type, 0, flags))
    return b"".join(table)


def _declare_classes(text: str) -> str:
    """Declare the classes after the first two of ``stemtypes.table``."""
    lines = text.split("\n")
    lines[2:2] = [f"{name} {number} {declension}" for name, (number, declension) in _CLASSES.items()]
    return "\n".join(lines)


def _index_endings(text: str, tables: Mapping[str, list[_Ending]]) -> str:
    """Add the classes to the index of nominal endings."""
    index: dict[str, set[str]] = {}
    for line in text.split("\n"):
        if line:
            ending, *names = line.split()
            index[ending] = set(names)
    for name, records in tables.items():
        for record in records:
            index.setdefault(re.sub(r"[/\\=_^+]", "", record.ending), set()).add(name)
    return "".join(
        f"{' '.join([ending, *sorted(index[ending])])}\n" for ending in sorted(index, key=_collation_key)
    )


def _records_of_classes(stem_sources: Iterable[str]) -> dict[str, list[tuple[str, set[str]]]]:
    """The keys of the records that name one of the classes, by lemma."""
    records: dict[str, list[tuple[str, set[str]]]] = {}
    for text in stem_sources:
        lemma = None
        for line in text.split("\n"):
            if line.startswith(":le:"):
                lemma = line[4:].strip()
                continue
            record = re.match(r":(?:no|aj|wd):\S+\s+(\S.*)", line)
            if record is None or lemma is None:
                continue
            keys = re.split(r"[\s,/]+", record[1].strip())
            name = next((key for key in keys if key in _CLASSES), None)
            if name is not None:
                records.setdefault(lemma, []).append((name, set(keys)))
    return records


def _restore_classes(text: str, stem_sources: Iterable[str], declared: set[str]) -> str:
    """Put back, in the entries ``stem:lemma:keys`` of the stem index, the
    class that its indexer left out because it was not declared. The record of
    an entry is the one of the lemma that has all its keys and the fewest
    others."""
    records = _records_of_classes(stem_sources)
    lines = text.split("\n")
    for number, line in enumerate(lines):
        key, *entries = line.split(" ")
        changed = False
        for position, entry in enumerate(entries):
            stem, _, rest = entry.partition(":")
            lemma, _, keys = rest.partition(":")
            if lemma not in records or not keys:
                continue
            known = set(re.split(r"[:/]", keys))
            if known & declared:
                continue
            candidates = [(len(record), name) for name, record in records[lemma] if known <= record]
            if candidates:
                entries[position] = f"{stem}:{lemma}:{min(candidates)[1]}:{keys}"
                changed = True
        if changed:
            trailing = [""] if entries[-1] == "" else []
            lines[number] = " ".join([key, *sorted(filter(None, entries)), *trailing])
    return "\n".join(lines)


def _index_lines(text: str) -> bytes:
    """The sidecar of a stem index: one key of eight bytes, with its offset,
    every ten lines."""
    entries: list[bytes] = []
    count, previous, offset = 11, "", 0
    for line in re.findall(r"[^\n]*\n|[^\n]+", text):
        if line.strip() and not line.startswith("#"):
            key = re.match(r"\S{1,8}", line)[0]  # type: ignore[index]
            count += 1
            if count >= 10 and key.replace("|", "i") != previous.replace("|", "i"):
                entries.append(struct.pack("<8sI", key.encode("latin-1"), offset))
                count = 0
            previous = key
        offset += len(line)
    return b"".join(entries)


def _correct_entries(name: str, text: str) -> str:
    """The entries of ``_ENTRIES`` for one index, in the order of its tool."""
    corrections = {key: (error, correct) for index, key, error, correct in _ENTRIES if index == name}
    lines = text.split("\n")
    for number, line in enumerate(lines):
        key, *entries = line.split(" ")
        if key in corrections:
            error, correct = corrections[key]
            lines[number] = " ".join([key, *sorted(correct if entry == error else entry for entry in entries)])
    return "\n".join(lines)


def _correct_compounds(text: str) -> str:
    """The list of compound verbs, where each line has a key, ``preverbs-verb``,
    and the name of the compound: in order, as the binary search of the engine
    needs it, and with one line for each key."""
    lines = {_COMPOUND_SPELLINGS.get(line, line) for line in text.split("\n") if line and line not in _COMPOUNDS_LEFT_OUT}
    return "".join(f"{line}\n" for line in sorted(lines))


def _label_subjunctives(table: bytes) -> bytes:
    """The endings of the second aorist passive, where the uncontracted
    subjunctives in -έω have no dialect: they are Ionic and epic. The Doric
    -έωμες and -έωντι, which another line of the source gives, are there twice."""
    width = struct.unpack_from("<I", table, 4)[0]
    size = width + _RECORD_SIZE
    records = [table[:8]]
    doric: set[str] = set()
    for at in range(8, len(table), size):
        record = bytearray(table[at:at + size])
        ending = record[:record.index(0)].decode("latin-1")
        if _UNCONTRACTED_SUBJUNCTIVE.fullmatch(ending) and struct.unpack_from("<H", record, width + 4)[0] == 0:
            struct.pack_into("<H", record, width + 4, _DIALECTS["ionic"] | _DIALECTS["epic"])
        if ending in ("e/wmes", "e/wnti"):
            if ending in doric:
                continue
            doric.add(ending)
        records.append(bytes(record))
    return b"".join(records)


def _declare_missing_classes(files: Mapping[str, bytes], sources: Mapping[str, bytes]) -> dict[str, bytes]:
    """The Greek files that declaring the six classes changes or adds."""
    tables = {name: _ending_records(name, sources) for name in _CLASSES}
    stem_types = _read(files, "rule_files/stemtypes.table")
    declared = {line.split()[0] for line in stem_types.split("\n") if line.strip()}
    stem_sources = [_read(files, path) for path in files if re.fullmatch(r"stemsrc/(?:nom[^/]*|lsj\.nom)", path)]
    return {
        "rule_files/stemtypes.table": _declare_classes(stem_types).encode("latin-1"),
        "endtables/indices/nendind": _index_endings(_read(files, "endtables/indices/nendind"), tables).encode("latin-1"),
        "steminds/nomind": _restore_classes(_read(files, "steminds/nomind"), stem_sources, declared).encode("latin-1"),
        **{f"endtables/out/{name}.out": _compile_table(name, records) for name, records in tables.items()},
    }


def _correct_compound_verbs(files: Mapping[str, bytes], sources: Mapping[str, bytes]) -> dict[str, bytes]:
    """The list of the compound verbs, in order and with its keys corrected."""
    del sources
    path = "stemsrc/vbs.cmp.ml"
    return {path: _correct_compounds(_read(files, path)).encode("latin-1")}


def _correct_labels(files: Mapping[str, bytes], sources: Mapping[str, bytes]) -> dict[str, bytes]:
    """The stem indexes and the ending table with the mislabeled records corrected."""
    del sources
    corrected: dict[str, bytes] = {}
    for name in ("nomind", "vbind"):
        path = f"steminds/{name}"
        index = _correct_entries(name, _read(files, path))
        corrected[path] = index.encode("latin-1")
        corrected[f"{path}.lindex"] = _index_lines(index)
    table = "endtables/out/aor2_pass.out"
    corrected[table] = _label_subjunctives(files[table])
    return corrected


# Latin ---------------------------------------------------------------------

#: The Latin classes that ``stemtypes.table`` declares and that have no table of
#: endings in the Perseids data, with their number, their declension and the
#: source of their table. ``as_anis`` shared the number of ``aLs_aris``, which
#: its indexer gave to the records of ``as_anis``; it takes the next free one.
#: Each source has the third-declension form of the class's name, and the
#: endings of ``endtables/basics/decl3.end`` or ``decl3_i.end``.
_LATIN_CLASSES = {
    "es_idis": ("072", "noun3", "es\tmasc fem nom/voc sg\nid@decl3\n"),
    "s_dis_adj": ("022", "adj3", "s\tmasc fem neut nom/voc sg\ns\tneut acc sg\nd@decl3_i masc fem neut\ndi_\tmasc fem neut abl sg\n"),
    "aLs_aris": ("073", "noun3", "a_s\tnom/voc sg\nar@decl3\n"),
    "as_anis": ("074", "noun3", "as\tnom/voc sg\nan@decl3\n"),
}
_LATIN_RENUMBERED = ("as_anis 073 noun3", "as_anis 074 noun3")
#: Entries of the stem index that the tables would bring to life, with a word
#: that does not exist: ``expors`` is a misreading of ``exsors, sortis``, and the
#: genitive of ``merces`` is ``mercedis``, which another entry has.
_LATIN_LEFT_OUT = ("\nexpor :expors:s_dis_adj\n", " :merces1:es_idis:fem")
_LATIN_DECLENSIONS = {"noun3": 0o10400, "adj3": 0o4400}
_LATIN_CASES = {**_CASES, "abl": 32}


def _latin_ending_records(name: str, files: Mapping[str, bytes]) -> list[_Ending]:
    """The records of a Latin ending table, as ``buildend -L`` writes them: the
    keys of a line restrict those of the basic endings that it takes, and a
    basic ending none of whose keys of a kind it allows is left out."""
    records: list[_Ending] = []
    for head, *line in _source_lines(_LATIN_CLASSES[name][2]):
        keys = [key for key in line if key != name]
        stem, reference, table = head.partition("@")
        endings = [(head, [])] if not reference else [
            (stem + ending, basic_keys)
            for ending, *basic_keys in _source_lines(_read(files, f"endtables/basics/{table}.end"))
        ]
        for ending, basic_keys in endings:
            fields = []
            for table_of_keys in (_NUMBERS, _LATIN_CASES, _GENDERS):
                basic, own = _bits(basic_keys, table_of_keys), _bits(keys, table_of_keys)
                fields.append(basic & own if basic and own else basic | own)
                if basic and own and not fields[-1]:
                    break
            else:
                number, case, gender = fields
                records.append(_Ending(ending, number << 14 | case << 17 | gender << 25, 0, 0))
    return sorted(records, key=lambda record: record.ending)


def _compile_latin_table(name: str, records: list[_Ending]) -> bytes:
    number, declension, _ = _LATIN_CLASSES[name]
    width = max(len(record.ending) + 1 for record in records)
    stem_type = _LATIN_DECLENSIONS[declension] | int(number, 8)
    table = [struct.pack("<II", _TABLE_MAGIC, width)]
    for record in records:
        table.append(struct.pack(f"<{width}sIHIIII29x", record.ending.encode("latin-1"), record.form, 0, 0, stem_type, 0, 0))
    return b"".join(table)


def _give_back_renumbered(text: str, stem_sources: Iterable[str]) -> str:
    """Give the entries of the stem index whose lemma has an ``as_anis``
    record the class that the indexer replaced with ``aLs_aris``."""
    lemmas = set()
    for source in stem_sources:
        lemma = None
        for line in source.split("\n"):
            if line.startswith(":le:"):
                lemma = line[4:].strip()
            elif lemma and re.match(r":no:\S+\s+as_anis(?:\s|$)", line):
                lemmas.add(lemma)
    lines = text.split("\n")
    for number, line in enumerate(lines):
        replaced = re.sub(
            r"(?<=:)([^\s:]+):aLs_aris(?=[:\s]|$)",
            lambda entry: f"{entry[1]}:as_anis" if entry[1] in lemmas else entry[0],
            line,
        )
        lines[number] = replaced
    return "\n".join(lines)


def _leave_out(text: str) -> str:
    for entry in _LATIN_LEFT_OUT:
        if text.count(entry) != 1:
            raise ValueError(f"nomind does not have the entry {entry.strip()} as expected")
        text = text.replace(entry, "\n" if entry.endswith("\n") else "")
    return text


def _complete_latin_classes(files: Mapping[str, bytes], sources: Mapping[str, bytes]) -> dict[str, bytes]:
    """The Latin files that the tables of the four classes change or add.

    ``files`` holds the dataset, by path relative to the Latin stemlib; the
    rule reads nothing beside it, and ``sources`` is empty.
    """
    del sources
    stem_types = _read(files, "rule_files/stemtypes.table")
    if stem_types.count(_LATIN_RENUMBERED[0]) != 1:
        raise ValueError("stemtypes.table does not number as_anis as expected")
    tables = {name: _latin_ending_records(name, files) for name in _LATIN_CLASSES}
    stem_sources = [_read(files, path) for path in files if re.fullmatch(r"stemsrc/(?:nom[^/]*|ls\.nom)", path)]
    stems = _leave_out(_give_back_renumbered(_read(files, "steminds/nomind"), stem_sources))
    return {
        "rule_files/stemtypes.table": stem_types.replace(*_LATIN_RENUMBERED).encode("latin-1"),
        "endtables/indices/nendind": _index_endings(_read(files, "endtables/indices/nendind"), tables).encode("latin-1"),
        "steminds/nomind": stems.encode("latin-1"),
        "steminds/nomind.lindex": _index_lines(stems),
        **{f"endtables/out/{name}.out": _compile_latin_table(name, records) for name, records in tables.items()},
    }


#: Latin records whose class the data do not know, by file, line and digest of
#: the line, with the class that they mean: a misspelling of a declared class
#: (``eLr_eLis``, ``iregg_decl3``, ``o_enis``) or a name that no table has for a
#: declared class of the same paradigm (``0_e`` for the adjectives in *-color*,
#: like *par*, *vigil*; ``er_i`` for *onager*, *onagri*; ``e_ae`` for Greek
#: names in *-e*, *-es*). The indexer kept their entries and dropped the class,
#: so that no ending joins them. These are the type substitutions of the
#: production graph's staging corrections (``tools/stemlib-lexical-corrections.tsv``),
#: but for those that give forms that do not exist (*progenri*, *Liberttatis*,
#: *Thelyphrontis*, *Mosei*) or a paradigm that the lemma does not have
#: (*Androgeos*, *Nympho*), and for two that change no entry.
_LATIN_RECORDS = (
    ("stemsrc/ls.nom", 6671, "a95c96cc03ea1e7e8d31c10cac01a8f732ac6a8791c9fcbe6c406fdd8533f4ef", "0_adj3"),
    ("stemsrc/ls.nom", 18964, "309ade118741e13442c5de9cef25078d5579e09f57412177eb6ca688aec51d5b", "0_adj3"),
    ("stemsrc/ls.nom", 19936, "ac9f1377079988bdc0fe9148db0895a367fb3aabad25ea143acf201eeb2d2cd5", "0_adj3"),
    ("stemsrc/ls.nom", 29743, "50733fb8a9eb78f7175d1006cfa09a51ea702450422c7c960c6f2ffd6cd304ae", "eLr_eLris"),
    ("stemsrc/ls.nom", 33222, "80a458dbae589dc0c3383c1f0e10a3b5f3da8c40661a4a46d46211511c492cc3", "eLr_eLris"),
    ("stemsrc/ls.nom", 33788, "510e831e3cbf59204c16fb887919be0f152684239d286e8130dd3a9b9fc7b023", "eLr_eLris"),
    ("stemsrc/ls.nom", 36256, "4f2be18c7d7222a76a3763c7d3ded969e8ef27357ff482ab0ad250882b18fc6c", "eLr_eLris"),
    ("stemsrc/ls.nom", 39817, "5122c8cc7d20b91b75f9c9384ca28c37f051d762f067c04178dc43a416f8cc50", "eLr_eLris"),
    ("stemsrc/ls.nom", 40049, "1298b4fba272ca127f39a23263f350c31db553b499f83c63a2266966247d2c45", "eLr_eLris"),
    ("stemsrc/ls.nom", 50223, "30e1efbda15cea052cea2efa623577cd03068b71e15649f45e28ad61112cd6f9", "eLr_eLris"),
    ("stemsrc/ls.nom", 61629, "889f9977fa01fee39db17b6cece55c62a7b9ce5b7586d57af388df7dd3d36ba0", "0_adj3"),
    ("stemsrc/ls.nom", 61630, "b2ce37b758a3f9e7be9f3d4718b9a01deeed1b28872fa06bcf346dc52a1ba810", "0_adj3"),
    ("stemsrc/ls.nom", 76693, "dcb4e6e57629bcbe852cca0964cbdc1a091fb10a9ff7e2e02d3045693f672db6", "0_adj3"),
    ("stemsrc/ls.nom", 84719, "711cae595e82fd32fc05f9eb3919f4a4c0b2693c1adbe70168ebb9d850cf9ceb", "eLr_eLris"),
    ("stemsrc/ls.nom", 84888, "e082457c0026d89452ad60ffd9edd12b0c0a78de058bf6548393e53d02216f83", "eLr_eLris"),
    ("stemsrc/ls.nom", 104650, "8b9842d742730b9b0bf6f42e254448e9776220ad4b08287067da842601274735", "0_adj3"),
    ("stemsrc/ls.nom", 108051, "aa556b0931a26d6749084ff8380dcc4f8a62766697ae5ca5cd8691719c24bafa", "0_adj3"),
    ("stemsrc/ls.nom", 110666, "51b23741be3b21b0fb67431c4d2e590009a94d10fb1b42261e03bd7f62b527c5", "er_ri"),
    ("stemsrc/ls.nom", 116359, "9382e115a3e2ac013af42fc2b905eb4f2b2386713fb5ba9a13dc2f4ddfaada7c", "eLr_eLris"),
    ("stemsrc/ls.nom", 123173, "b72c4b0baee7c83a8640ffab45ed99c8d00ff97285b6e3ea795082a49669af7d", "er_ri"),
    ("stemsrc/ls.nom", 126482, "2a81afd03e85240ce8a98834436439828e7856c930e8af53a78ebbde2746882e", "eLr_eLris"),
    ("stemsrc/ls.nom", 126487, "fcc2c88b2831dede21da7548814fcf7ce2ee86305336488d629cbb9d48ec4dfb", "eLr_eLris"),
    ("stemsrc/ls.nom", 128852, "56cb3404b5dc2cdd1f49081f9527f2dab26368e84603b8337b2738d3ca736e6c", "0_adj3"),
    ("stemsrc/ls.nom", 134017, "a6337425b71daa772907f734b660c802ca842d6adc8c80094b6dc938ceab5c5a", "0_adj3"),
    ("stemsrc/ls.nom", 134566, "620fe169cee95be52618ed6f27d02d0e07b97601ee31d32e0b1dfafff372921f", "0_adj3"),
    ("stemsrc/ls.nom", 140261, "dd36c20cc86033980bf2407741461eb52710aee134af1e09803af66c5aaca294", "0_adj3"),
    ("stemsrc/ls.nom", 140447, "8ebb97e21c209604243943d85e6bd262101275c8fc927c5f4c3328803993bc98", "er_ri"),
    ("stemsrc/ls.nom", 143109, "91aa2bbc26d462e4756e3e9094a528760590ef80ca10bc3d0a04e840ad4892b6", "0_adj3"),
    ("stemsrc/ls.nom", 145263, "de98991a62144d1cf11d067fde60be6b947b527a137179362665e8af49278079", "eLr_eLris"),
    ("stemsrc/ls.nom", 145700, "67120f0efe6a2b70be0c2fbdd024f9a37089c53bda16e9c61707c8d98a4e4f28", "eLr_eLris"),
    ("stemsrc/ls.nom", 154346, "fdc5f76c7978e9b5cd7d6f362b0a8f715b87fa2a9aa5ba29874690ebb17458b0", "er_ri"),
    ("stemsrc/ls.nom", 154347, "00b7d43957694aa69d77593cace4d72842f670f796f1b6df84f39924aafee180", "er_ri"),
    ("stemsrc/ls.nom", 156343, "8d2a1729f70e71a94e4139248a2bc7205682352da2fd2ca3012c420e28997550", "eLr_eLris"),
    ("stemsrc/ls.nom", 164490, "7c466bc2176334a59469b579b128f44b167decb68fb6972423f331626f853ecc", "eLr_eLris"),
    ("stemsrc/ls.nom", 168975, "8745469a8a54dcfe981035a10cae8499a39cd3016824856a3c0262c4e30f29af", "0_adj3"),
    ("stemsrc/ls.nom", 191248, "bb4166a70e819839db20f85c00ab15f2d50000a8f1316c1e4f972938117f3147", "eLr_eLris"),
    ("stemsrc/ls.nom", 191913, "e48421baaa7d362241f8e7bb45b9882593c8254e474e182427a47ef614ebb6bd", "eLr_eLris"),
    ("stemsrc/ls.nom", 192069, "34424c793ca7c03d72e5be805bdc71f8cbca040bbe06d5d0299196fc6cd177aa", "eLr_eLris"),
    ("stemsrc/ls.nom", 192079, "60a61c10ad3aa62c7b2d45037af577ae86a1eab7ec4540e1d2da79432b34885c", "eLr_eLris"),
    ("stemsrc/ls.nom", 193127, "8f3e6f0abc6559a44378dbfa5fec7a56a29c2c1a9ace4d4aa219ff41d0d390a1", "eLr_eLris"),
    ("stemsrc/ls.nom", 212910, "d4690b77520fded754a3eed3e1ef054494102d502504c41c2672738fc64b68f4", "0_adj3"),
    ("stemsrc/ls.nom", 221011, "132fd36d471fa7941bb332616454bf07351a2945221bc870ca46e4fde5fc23e0", "eLr_eLris"),
    ("stemsrc/ls.nom", 221016, "e97cfa5617e13a8aec32aa9a341c70f8fef72960b7bc9e1a432d0fcec66a74f7", "eLr_eLris"),
    ("stemsrc/nom.04", 162, "b0b004339d7bab7b045e94de667db5a4d953229501a5bf2e4af5361ef7b13277", "as_ae"),
    ("stemsrc/nom.04", 217, "793bd27ece3ac9ed04e11e89615f5d1fe36b3c67ed86cc5d569984c351ee098f", "as_ae"),
    ("stemsrc/nom.cic.pname", 832, "e5ad946b386145bad29af57aab78bf4cc373fdd3fec1fd528820270afb9db22c", "o_eLnis"),
    ("stemsrc/nom.cic.pname", 949, "971bf74d81d21110d729242494653d213018a534b4c8c0e44ac31105b7122e30", "e_es"),
    ("stemsrc/nom.latin.bas", 669, "0b20720d627460028327c61edded99b409632510f199daac41aeb71df4e75398", "irreg_nom3"),
    ("stemsrc/nom.latin.bas", 670, "5a8caf0747556f4cc8186d342cc3874026e340a15ab60c9f31dd45447dfd2e24", "irreg_nom3"),
    ("stemsrc/nom.latin.bas", 671, "a23ab66bef9f05f87e08be6045dc01d38ee9a519e1be5491813756010cc0590e", "irreg_nom3"),
    ("stemsrc/nom.latin.bas", 672, "b666ebb1bafed00fa56237e03f3ad8e5825e9621bdecbfb39ad7546538c64c3d", "irreg_nom3"),
    ("stemsrc/nom.livy", 9, "475f1a55a65b6588a66b899c959f70cb6095f52cb9e6d054e487940c1d84b35a", "irreg_nom3"),
    ("stemsrc/nom.livy", 790, "4589967b0dd7dc629cd391d4b280b3bbdc868a46e5a2c5b35e618bb12f49ab58", "x_cis"),
    ("stemsrc/nom.livy", 1460, "6c500a0ab0a09d2dbca839a8488f921ad520d6577a32098dd0c3248274cf6d80", "e_es"),
)


def _class_back(files: Mapping[str, bytes], text: str) -> str:
    """Give each entry of the stem index of a record of ``_LATIN_RECORDS`` the
    class that the record means, after its lemma."""
    declared = {line.split()[0] for line in _read(files, "rule_files/stemtypes.table").split("\n") if line.split()}
    lines = text.split("\n")
    where = {line.split(" ", 1)[0]: number for number, line in enumerate(lines) if line}
    for path, number, digest, name in _LATIN_RECORDS:
        source = _read(files, path).split("\n")
        record = source[number - 1]
        if hashlib.sha256(record.encode("latin-1")).hexdigest() != digest:
            raise ValueError(f"{path}:{number} is not the expected record")
        lemma = next(line[4:].strip() for line in reversed(source[:number]) if line.startswith(":le:"))
        kind, stem = re.match(r":(no|aj|wd):(\S+)", record).groups()
        key = "2" + stem if kind == "wd" else re.sub(r"[_^-]", "", stem)
        written = stem if kind == "wd" else re.sub(r"[\^-]", "", stem)
        head = f"{'' if written == key or kind == 'wd' else written}:{lemma}"
        index = where[key]
        entries = lines[index].split(" ")
        found = [
            position for position, entry in enumerate(entries[1:], 1)
            if (entry == head or entry.startswith(head + ":")) and not set(entry.split(":")[2:3]) & declared
        ]
        if len(found) != 1:
            raise ValueError(f"the stem index has no single entry for {path}:{number}")
        fields = entries[found[0]].split(":")
        entries[found[0]] = ":".join([*fields[:2], name, *fields[2:]])
        trailing = entries[-1] == ""
        lines[index] = " ".join([entries[0], *sorted({entry for entry in entries[1:] if entry}), *([""] if trailing else [])])
    return "\n".join(lines)


def _correct_latin_classes(files: Mapping[str, bytes], sources: Mapping[str, bytes]) -> dict[str, bytes]:
    """The Latin stem index, with the classes of ``_LATIN_RECORDS`` given back."""
    del sources
    stems = _class_back(files, _read(files, "steminds/nomind"))
    return {"steminds/nomind": stems.encode("latin-1"), "steminds/nomind.lindex": _index_lines(stems)}


#: Entries of the Latin verb index marked ``comp_only``, for compounds only,
#: that the simple verb has too: the impersonal passive of *eo*, *itur*, *eatur*,
#: *ibitur*, *iretur*, as *ibatur*, which has no such mark (*sic itur ad astra*).
#: The index, the key of the line, the entry, and what it should be.
_LATIN_MISLABELED = (
    ("vbind", "1itur", "i_tur:eo#1:irreg_pp1:pres:ind:pass:3rd:sg:comp_only", "i_tur:eo#1:irreg_pp1:pres:ind:pass:3rd:sg"),
    ("vbind", "1eatur", ":eo#1:irreg_pp1:pres:subj:pass:3rd:sg:comp_only", ":eo#1:irreg_pp1:pres:subj:pass:3rd:sg"),
    ("vbind", "1ibitur", "i_bitur:eo#1:irreg_pp1:fut:ind:pass:3rd:sg:comp_only", "i_bitur:eo#1:irreg_pp1:fut:ind:pass:3rd:sg"),
    ("vbind", "1iretur", "i_retur:eo#1:irreg_pp1:imperf:subj:pass:3rd:sg:comp_only", "i_retur:eo#1:irreg_pp1:imperf:subj:pass:3rd:sg"),
)

#: The record of *ens*, *entis* in ``stemsrc/ls.nom``, by line and digest: its
#: stem is empty, so that the indexer gave it no entry. Its forms, as whole
#: words: the endings of ``ens_entis.end`` and of ``decl3_i.end`` that a neuter
#: takes, with the class of the other whole-word nouns of the index.
_LATIN_EMPTY_STEM = ("stemsrc/ls.nom", 66734, "ceb5132e531e798336d69fa5f75e5750864a5ee13b73f253dbf1e1447b6506b2")
_LATIN_WHOLE_WORDS = (
    ("2ens", ":ens:irreg_nom3:neut:nom/voc/acc:sg"),
    ("2entis", ":ens:irreg_nom3:neut:gen:sg"),
    ("2enti", "enti_:ens:irreg_nom3:neut:dat:sg"),
    ("2enti", "enti_:ens:irreg_nom3:neut:abl:sg"),
    ("2ente", ":ens:irreg_nom3:neut:abl:sg"),
    ("2entia", ":ens:irreg_nom3:neut:nom/voc/acc:pl"),
    ("2entium", ":ens:irreg_nom3:neut:gen:pl"),
    ("2entum", ":ens:irreg_nom3:neut:gen:pl"),
    ("2entibus", ":ens:irreg_nom3:neut:dat:pl"),
    ("2entibus", ":ens:irreg_nom3:neut:abl:pl"),
)


def _correct_latin_labels(files: Mapping[str, bytes], sources: Mapping[str, bytes]) -> dict[str, bytes]:
    """The Latin verb index without the marks of ``_LATIN_MISLABELED``."""
    del sources
    lines = _read(files, "steminds/vbind").split("\n")
    where = {line.split(" ", 1)[0]: number for number, line in enumerate(lines) if line}
    for _, key, error, correct in _LATIN_MISLABELED:
        entries = lines[where[key]].split(" ")
        if entries.count(error) != 1:
            raise ValueError(f"vbind does not have the entry {error} as expected")
        lines[where[key]] = " ".join([key, *sorted(correct if entry == error else entry for entry in entries[1:])])
    index = "\n".join(lines)
    return {"steminds/vbind": index.encode("latin-1"), "steminds/vbind.lindex": _index_lines(index)}


def _index_empty_stem(files: Mapping[str, bytes], sources: Mapping[str, bytes]) -> dict[str, bytes]:
    """The Latin stem index with the whole words of ``_LATIN_WHOLE_WORDS``."""
    del sources
    path, number, digest = _LATIN_EMPTY_STEM
    record = _read(files, path).split("\n")[number - 1]
    if hashlib.sha256(record.encode("latin-1")).hexdigest() != digest:
        raise ValueError(f"{path}:{number} is not the expected record")
    text = _read(files, "steminds/nomind")
    lines = {line.split(" ", 1)[0]: line for line in text.split("\n") if line}
    for key, entry in _LATIN_WHOLE_WORDS:
        entries = lines.get(key, key).split(" ")[1:]
        if entry in entries:
            raise ValueError(f"nomind already has the entry {entry}")
        lines[key] = " ".join([key, *sorted([*filter(None, entries), entry])])
    index = "\n".join(lines[key] for key in sorted(lines)) + text[len(text.rstrip("\n")):]
    return {"steminds/nomind": index.encode("latin-1"), "steminds/nomind.lindex": _index_lines(index)}


#: The rules by the name that the receipts give them. A dataset applies those
#: that it names, in order; each one reads the files as the others left them, by
#: path relative to the stemlib of the language, and gives those that it changes
#: or adds.
RULES = {
    "undeclared-classes": _declare_missing_classes,
    "compound-verbs": _correct_compound_verbs,
    "mislabeled-records": _correct_labels,
    "latin-classes-without-endings": _complete_latin_classes,
    "latin-unknown-classes": _correct_latin_classes,
    "latin-mislabeled-records": _correct_latin_labels,
    "latin-empty-stem": _index_empty_stem,
}

__all__ = ["RULES"]
