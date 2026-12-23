#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Name the entries of a corrected stem library that the engine cannot use.

Usage: check-stemlib-data.py --language {greek,latin} [--write] DIRECTORY

The engine skips a wrong entry in silence. This reads the same files strictly,
and compares the index of analysis with that of generation, since a correction
has to be made in both. DIRECTORY is a stem library as the data packages
prepare it, with its generation index.

Known defects are in stemlib-data-exceptions.tsv, by their content rather than
their line, which moves with each correction. The check fails on a defect that
is not listed, and on a listed one that is gone. --write brings the file up to
date for the language and keeps the last column, to be filled in for new lines.

docs/stemlib-data-check.md describes the rules.
"""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re
import struct
import sys


ROOT = Path(__file__).resolve().parents[1]
EXCEPTIONS = ROOT / "tools/stemlib-data-exceptions.tsv"
MORPH_KEYS = ROOT / "src/morphlib/morphkeys.h"
LANGUAGES = {"greek": ("Greek", "gener.index", 1), "latin": ("Latin", "Latin/gener.index", 2)}
HEADER = "# SPDX-License-Identifier: MPL-2.0\n# language\trule\tfile\tdefect\treference\n"

# Properties that hold one value: each label replaces the one before. The
# others (gender, case, dialect…) add up. See src/morphlib/new_val.c.
SINGLE = {"number", "tense", "mood", "person", "degree"}
TAGS = {1: ":no:", 2: ":aj:", 3: ":vs:", 4: ":wd:", 5: ":vb:"}
NOMINAL = {1, 2, 4}


def engine_labels(source):
    """The labels and the kinds of classes of morphkeys.h.

    {label: (property, {value, …})} and {kind: {flag, …}}
    """
    source = re.sub(r"/\*.*?\*/", "", source, flags=re.S)
    labels, kinds = {}, {}
    for name, body in re.findall(r"arg_(\w+)\[\] = \{(.*?)\n\};", source, flags=re.S):
        if name == "stemclass":
            for kind, flags in re.findall(r'"([^"]+)"\s*,\s*\(?([A-Z0-9_|]+)', body):
                kinds[kind] = frozenset(flags.split("|"))
            continue
        for label, value in re.findall(r'"([^"]+)"\s*,\s*([A-Z0-9_|]+)\s*,\s*new_', body):
            labels[label] = (name, frozenset(value.split("|")))
    missing = SINGLE | {"gender", "case", "voice", "dialect", "morphflags"}
    missing -= {name for name, _ in labels.values()}
    if missing or not kinds:
        raise SystemExit(f"{MORPH_KEYS}: not read: {', '.join(sorted(missing)) or 'classes'}")
    return labels, kinds


def table(path):
    """[(line, name, number and kind)] of a rule table."""
    rows = []
    for number, line in enumerate(path.read_text("latin-1").splitlines(), 1):
        if line.strip() and not line.startswith("#"):
            name, *value = line.split()
            rows.append((number, name, " ".join(value[:2])))
    return rows


def collation(key):
    """The order of morphstrcmp(): bytes, with | (iota subscript) as i."""
    return key.replace("|", "i").encode("latin-1")


def bare(text):
    """A lemma or stem without quantities, hyphens and diaereses."""
    return re.sub(r"[\^_+-]", "", text).replace("|", "i")


def search_key(stem):
    """The key under which the engine looks for a stem or a form."""
    return re.sub(r"[\^_+/\\=-]", "", stem).replace("|", "i")


def generation_records(path, language):
    """Yield (lemma, kind, stem, labels) from a generation index."""
    data = path.read_bytes()
    if data[:8] != b"MORPHGEN" or struct.unpack_from("<II", data, 8) != (1, language):
        raise SystemExit(f"{path}: not a version 1 generation index of this language")
    lemmas, blocks, records = struct.unpack_from("<3Q", data, 16)
    first_block = 64 + lemmas * 24
    first_record = first_block + blocks * 16
    strings = first_record + records * 24

    def string(offset):
        start = strings + offset
        return data[start:data.index(b"\0", start)].decode("latin-1")

    for lemma in range(lemmas):
        key, block, count = struct.unpack_from("<QQI", data, 64 + lemma * 24)
        for index in range(block, block + count):
            record, size = struct.unpack_from("<QI", data, first_block + index * 16)
            for position in range(record, record + size):
                kind, _, stem, labels = struct.unpack_from(
                    "<IIQQ", data, first_record + position * 24)
                yield string(key), kind, string(stem), string(labels)


class Check:
    def __init__(self, directory, language):
        name, generation, self.number = LANGUAGES[language]
        self.root = Path(directory) / name
        self.generation = Path(directory) / generation
        self.defects = defaultdict(list)
        self.labels, kinds = engine_labels(MORPH_KEYS.read_text("utf-8"))
        stems = []
        for line, name, value in table(self.root / "rule_files/stemtypes.table"):
            number, _, kind = value.partition(" ")
            if kind not in kinds:
                self.add("no-kind", "stemtypes.table", f"{name} {value}", line)
            # Two kinds can be one for the engine: adj1 and adj2.
            flags = "|".join(sorted(kinds.get(kind, ())))
            stems.append((line, name, f"{number} {flags}"))
        derivations = table(self.root / "rule_files/derivtypes.table")
        domains = table(self.root / "rule_files/domainlist.table")
        self.classes = {label: number for _, label, number in stems}
        self.derivations = {label for _, label, _ in derivations}
        self.domains = {label for _, label, _ in domains}
        # Classes of whole forms, which take no ending.
        self.whole = {label for label, value in self.classes.items()
                      if label.startswith("irreg") or "INDECL" in value}
        # (lemma, stem): [(classes, values, entry, file, line, digit, not only
        # with a movable nu)]
        self.analysis = defaultdict(list)
        self.tables({"stemtypes.table": stems, "derivtypes.table": derivations})

    def add(self, rule, file, defect, line=None):
        # Files are read byte by byte, as the engine does. Show UTF-8 as such.
        defect = defect.encode("latin-1").decode("utf-8", "replace")
        self.defects[rule, file, " ".join(defect.split())].append(line)

    def run(self):
        self.index("nomind")
        self.index("vbind")
        self.derivation_index()
        self.compounds()
        self.compare()
        return self.defects

    def tables(self, tables):
        for file, rows in tables.items():
            numbers, names = defaultdict(set), defaultdict(set)
            lines = {}
            for line, name, number in rows:
                if name in lines:
                    self.add("declared-twice", file, name, line)
                lines[name] = line
                numbers[name].add(number)
                names[number].add(name)
            for number, shared in names.items():
                if len(shared) > 1:
                    self.add("same-number", file, f"{number} {' '.join(sorted(shared))}",
                             max(lines[name] for name in shared))

    def read_labels(self, labels):
        """(classes, values, unknown labels, properties with two values)."""
        classes, values, unknown, double = [], set(), [], set()
        single, voice = {}, set()
        labels = iter(labels)
        for label in labels:
            if not label:
                continue
            if label in ("crasis", "pb", "rpb"):
                next(labels, None)      # what follows is the crasis or the preverb
            elif label.startswith(("end:", "pb:", "rpb:")):
                pass
            elif label == "not":
                double.add("not")       # what follows excludes endings, and too many
                break
            elif label in self.classes:
                classes.append(label)
            elif label in self.labels:
                name, value = self.labels[label]
                if name in SINGLE and single.setdefault(name, value) != value:
                    double.add(name)
                if name == "voice":
                    # mid and pass add up to mp, but act and they do not.
                    active = value == {"ACTIVE"}
                    if voice and voice != {active}:
                        double.add(name)
                    voice.add(active)
                values |= {(name, one) for one in value}
            elif label not in self.derivations and label not in self.domains:
                unknown.append(label)
        return classes, values, unknown, double

    def index(self, file):
        previous = None
        path = self.root / "steminds" / file
        for number, line in enumerate(path.read_bytes().decode("latin-1").split("\n"), 1):
            if not line.strip():
                continue
            key, *entries = line.split()
            digit = key[0] if key[0] in "123" else ""
            if not line.isascii():
                self.add("not-ascii", file, line, number)
            if previous is not None:
                if key == previous:
                    self.add("key-twice", file, key, number)
                elif collation(key) < collation(previous):
                    self.add("order", file, f"{key} after {previous}", number)
            previous = key
            if digit and (digit == "2") != (file == "nomind"):
                self.add("wrong-index", file, line, number)
            if "r)r(" in key:
                self.add("double-rho", file, line, number)
            if not line.startswith(key + " "):
                self.add("incomplete", file, f"no space after {key}", number)
            for entry in entries:
                self.entry(file, number, key, digit, entry)

    def entry(self, file, number, key, digit, entry):
        stem, _, rest = entry.partition(":")
        lemma, *labels = rest.split(":")
        where = f"{key} {entry}"
        if not lemma or not labels:
            self.add("incomplete", file, where, number)
            return
        first = labels[0]
        expected = self.derivations if digit == "3" else self.classes
        if first not in expected:
            self.add("no-class", file, where, number)
        if not digit and first in self.whole:
            self.add("whole-form", file, where, number)
        classes, values, unknown, double = self.read_labels(labels)
        for label in unknown:
            self.add("unknown-label", file, label, number)
        for name in sorted(double):
            self.add("two-values", file, f"{name}: {where}", number)
        if len(classes) > 1:
            self.add("two-values", file, f"class: {where}", number)
        stem = stem or key[len(digit):]
        if search_key(stem) != key[len(digit):].replace("|", "i"):
            self.add("wrong-key", file, where, number)
        stem = bare(stem)
        if "proclitic" in labels:
            stem = stem.replace("/", "")    # the index gives them an accent
        self.analysis[bare(lemma), stem].append(
            ({self.classes[one] for one in classes}, values, where, file, number,
             digit, "nu_movable" not in labels))

    def derivation_index(self):
        file = "derivind"       # searched by halves, as the compounds are
        path = self.root / "derivs/indices" / file
        previous = None
        for number, line in enumerate(path.read_text("latin-1").splitlines(), 1):
            if not line.strip():
                continue
            key, *entries = line.split()
            if key == previous:
                self.add("key-twice", file, key, number)
            elif previous is not None and collation(key + " ") < collation(previous + " "):
                self.add("order", file, f"{key} after {previous}", number)
            previous = key
            for entry in entries:
                labels = entry.split(":")[1:]
                if not labels or labels[0] not in self.classes:
                    self.add("no-class", file, f"{key} {entry}", number)
                for label in self.read_labels(labels)[2]:
                    self.add("unknown-label", file, label, number)

    def compounds(self):
        file = "vbs.cmp.ml"
        previous, seen = None, set()
        path = self.root / "stemsrc" / file
        for number, line in enumerate(path.read_text("latin-1").splitlines(), 1):
            if len(line.split()) < 2:
                continue
            key = line.split()[0]       # compared with its space, byte by byte
            if key in seen:
                self.add("key-twice", file, key, number)
            elif previous is not None and \
                    (key + " ").encode("latin-1") < (previous + " ").encode("latin-1"):
                self.add("order", file, f"{key} after {previous}", number)
            seen.add(key)
            previous = key

    def compare(self):
        """Check the generation index, then compare it with the analysis one."""
        file = "gener.index"
        generated = defaultdict(list)       # {(lemma, stem): [(classes, values)]}
        for lemma, kind, stem, text in generation_records(self.generation, self.number):
            where = f"{lemma} {TAGS[kind]}{stem} {text}"
            if not where.isascii():
                self.add("not-ascii", file, where)
            classes, values, unknown, double = self.read_labels(re.split(r"[\s,]+", text))
            for label in unknown:
                self.add("unknown-label", file, label)
            for name in sorted(double):
                self.add("two-values", file, f"{name}: {where}")
            if not classes:
                self.add("no-class", file, where)
                continue
            # Records of verbs are not compared: the generation index spells
            # out the principal parts that analysis derives.
            if kind not in NOMINAL:
                continue
            numbers = {self.classes[one] for one in classes}
            key = bare(lemma), bare(stem)
            if ("morphflags", "PROCLITIC") in values:
                key = key[0], key[1].replace("/", "")
            generated[key].append((numbers, values))
            same = [one for one in self.analysis.get(key, ()) if one[0] & numbers]
            if not same:
                self.add("not-in-analysis", file, where)
            # A record :wd: is a whole form, under a key that begins with 2.
            elif not any((one[5] == "2") == (kind == 4) for one in same):
                self.add("wrong-key", file, f"{where} | analysis {same[0][2]}")
            # One record can be several entries, one for each case.
            elif set().union(*(one[1] for one in same if one[1] <= values)) != values:
                closest = min(same, key=lambda one: (len(one[1] ^ values), one[2]))
                lost = sorted(f"-{value}" for _, value in values - closest[1])
                more = sorted(f"+{value}" for _, value in closest[1] - values)
                self.add("different", file,
                         f"{where} | analysis {' '.join(lost + more).lower()}: {closest[2]}")
        for key, entries in self.analysis.items():
            for classes, values, where, index, number, digit, comparable in entries:
                if index != "nomind" or digit == "3" or not comparable or not classes:
                    continue
                same = [one[1] for one in generated.get(key, ()) if one[0] & classes]
                if not same:
                    self.add("not-in-generation", index, where, number)
                elif not any(values <= one for one in same):
                    closest = min(same, key=lambda one: (len(values - one), sorted(one)))
                    more = " ".join(sorted(f"+{value}" for _, value in values - closest))
                    self.add("different", index, f"{where} | analysis {more.lower()}", number)


def read_exceptions(path, unfinished=False):
    rows = {}
    for number, line in enumerate(path.read_text("utf-8").splitlines(), 1):
        if not line or line.startswith("#"):
            continue
        fields = line.split("\t")
        if len(fields) != 5 or not fields[4].strip() or fields[4] == "?" and not unfinished:
            raise SystemExit(f"{path}:{number}: five columns expected, the last one filled in")
        if fields[0] not in LANGUAGES:
            raise SystemExit(f"{path}:{number}: unknown language {fields[0]}")
        rows[tuple(fields[:4])] = fields[4]
    return rows


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n", maxsplit=1)[0])
    parser.add_argument("directory", type=Path)
    parser.add_argument("--language", choices=sorted(LANGUAGES), required=True)
    parser.add_argument("--exceptions", type=Path, default=EXCEPTIONS)
    parser.add_argument("--write", action="store_true", help="update the exceptions")
    options = parser.parse_args(arguments)

    name, generation, _ = LANGUAGES[options.language]
    for needed in (options.directory / name / "steminds/nomind", options.directory / generation):
        if not needed.is_file():
            parser.error(f"{needed} not found: prepare the data with their generation index")

    found = {(options.language, *defect): lines
             for defect, lines in Check(options.directory, options.language).run().items()}
    known = (read_exceptions(options.exceptions, options.write)
             if options.exceptions.exists() else {})
    if options.write:
        rows = {key: text for key, text in known.items() if key[0] != options.language}
        rows |= {key: known.get(key, "?") for key in found}
        options.exceptions.write_text(
            HEADER + "".join("\t".join((*key, rows[key])) + "\n" for key in sorted(rows)), "utf-8")

    new = sorted(set(found) - set(known))
    gone = sorted(key for key in known if key[0] == options.language and key not in found)
    for _, rule, file, defect in new:
        lines = [str(line) for line in found[options.language, rule, file, defect] if line]
        print(f"new: {rule}: {file}{':' + lines[0] if lines else ''}: {defect}"
              + (f" ({len(lines)} times)" if len(lines) > 1 else ""))
    for _, rule, file, defect in gone:
        print(f"gone, remove it from the exceptions: {rule}: {file}: {defect}")
    count = Counter(key[1] for key in found)
    print(f"{options.language}: {len(found)} defects, {len(new)} new, {len(gone)} gone "
          f"({', '.join(f'{rule} {number}' for rule, number in sorted(count.items()))})")
    return int(bool(new or gone) and not options.write)


if __name__ == "__main__":
    sys.exit(main())
