# SPDX-License-Identifier: AGPL-3.0-or-later
"""The corrections applied to the analysis data of a dataset when it is
acquired (``docs/analysis-data-corrections.md``).

They are rules: the files that they need are read from the verified archive,
and the digests of the files that they write are pinned in ``_manifest.py``.
The ``@libmorpheus/data`` package applies the same rules
(``internal/analysis-corrections.js``), checked against the same digests.
"""

from __future__ import annotations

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

# Fields of a compiled ending record.
_TABLE_MAGIC = 44440001
_DECLENSIONS = {"noun1": 0o10100, "noun2": 0o10200, "noun3": 0o10400}
_NUMBERS = {"sg": 1, "dual": 2, "pl": 4}
_CASES = {"nom": 1, "gen": 2, "dat": 4, "acc": 8, "voc": 16}
_GENDERS = {"masc": 1, "fem": 2, "neut": 4}
_DIALECTS = {"attic": 0o2, "ionic": 0o10, "aeolic": 0o20, "epic": 0o2100}
# Bits of its morphology flags.
_R_E_I_ALPHA = 1 << 17
_NU_MOVABLE = 1 << 27
_POETIC = 1 << 30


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


def declare_missing_classes(files: Mapping[str, bytes], sources: Mapping[str, bytes]) -> dict[str, bytes]:
    """The Greek files that declaring the six classes changes or adds.

    ``files`` holds the dataset, ``sources`` the ending sources of the same
    archive, both by path relative to the Greek stemlib.
    """
    tables = {name: _ending_records(name, sources) for name in _CLASSES}
    stem_types = _read(files, "rule_files/stemtypes.table")
    declared = {line.split()[0] for line in stem_types.split("\n") if line.strip()}
    stem_sources = [_read(files, path) for path in files if re.fullmatch(r"stemsrc/(?:nom[^/]*|lsj\.nom)", path)]
    stems = _restore_classes(_read(files, "steminds/nomind"), stem_sources, declared)
    return {
        "rule_files/stemtypes.table": _declare_classes(stem_types).encode("latin-1"),
        "endtables/indices/nendind": _index_endings(_read(files, "endtables/indices/nendind"), tables).encode("latin-1"),
        "steminds/nomind": stems.encode("latin-1"),
        "steminds/nomind.lindex": _index_lines(stems),
        **{f"endtables/out/{name}.out": _compile_table(name, records) for name, records in tables.items()},
    }


__all__ = ["declare_missing_classes"]
