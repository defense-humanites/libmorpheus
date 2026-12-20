# SPDX-License-Identifier: AGPL-3.0-or-later
"""Pinned acquisition sources: native release targets and upstream datasets.

The values mirror the Node.js binding's ``internal/native-manifest.js`` and
the ``@libmorpheus/data`` package's ``internal/data-manifest.js`` and
``internal/runtime-subset.js``; the CMake guard ``python_package_metadata``
keeps the revisions and digests identical across the bindings.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from types import MappingProxyType

from ._version import MORPHEUS_NATIVE_ABI_VERSION, MORPHEUS_NATIVE_VERSION

MORPHEUS_NATIVE_REPOSITORY = "https://github.com/defense-humanites/libmorpheus"
MORPHEUS_NATIVE_SCHEMA_VERSION = 2
MORPHEUS_DATA_SCHEMA_VERSION = 1
MORPHEUS_MANIFEST_SCHEMA_VERSION = 1

NATIVE_RECEIPT_FILE = "MORPHEUS-NATIVE.json"
DATA_RECEIPT_FILE = "MORPHEUS-DATA.json"
DATA_LICENSE_FILE = "UPSTREAM-LICENSE"
DATA_MANIFEST_FILE = "stemlib-manifest.json"

#: SHA-256 of the experimental Greek generation index prepared from the
#: pinned Alpheios and Perseids revisions (``gener.index``). The Python package
#: does not prepare the index itself; it verifies and installs one.
GENER_INDEX_SHA256 = "ddd173ed643060acb93cb21396944f602b8669cd8994786f797990e2e7bbe9c3"
#: The same for the Latin index, prepared from the pinned Perseids revision
#: (``Latin/gener.index``).
LATIN_GENER_INDEX_SHA256 = "092e52adb8aba5d626abe7e2d9ec3da3f486d4c68bfc624e3b38b2a1c6765aad"


@dataclass(frozen=True)
class NativeTarget:
    """One prebuilt native archive of the declared release."""

    system: str
    machine: str
    name: str
    asset: str
    archive_root: str
    library_path: str


def _native_target(system: str, machine: str, name: str, suffix: str, library: str) -> NativeTarget:
    stem = f"libmorpheus-{MORPHEUS_NATIVE_VERSION}-{suffix}"
    return NativeTarget(
        system=system,
        machine=machine,
        name=name,
        asset=f"{stem}.tar.gz",
        archive_root=f"{stem}/",
        library_path=library,
    )


NATIVE_TARGETS: tuple[NativeTarget, ...] = (
    _native_target("linux", "x86_64", "linux-x86_64-glibc", "Linux-x86_64-glibc", "lib/libmorpheus.so"),
    _native_target("linux", "aarch64", "linux-aarch64-glibc", "Linux-aarch64-glibc", "lib/libmorpheus.so"),
    _native_target("darwin", "arm64", "macos-arm64", "macOS-arm64", "lib/libmorpheus.dylib"),
)


def select_native_target(system: str, machine: str, libc: str | None) -> NativeTarget:
    """Select the archive for ``system``/``machine`` (``platform`` module names).

    On Linux ``libc`` is the C library name reported by ``platform.libc_ver()``;
    the prebuilt archives link against glibc, so musl hosts are refused rather
    than given an incompatible binary.
    """
    if system == "linux" and libc != "glibc":
        raise ValueError("the libmorpheus native runtime requires glibc on Linux")
    for target in NATIVE_TARGETS:
        if target.system == system and target.machine == machine:
            return target
    raise ValueError(f"unsupported native platform: {system}/{machine}")


@dataclass(frozen=True)
class Corrections:
    """The corrections of a dataset (``docs/analysis-data-corrections.md``):
    the SHA-256 of the files of the archive that they read beside the dataset,
    and of the files that they change or add."""

    names: tuple[str, ...]
    source_prefix: str
    target_prefix: str
    sources: MappingProxyType[str, str]
    files: MappingProxyType[str, str]


@dataclass(frozen=True)
class Dataset:
    """One audited upstream stem dataset, pinned to a revision."""

    name: str
    repository: str
    revision: str
    archive_url: str
    archive_root: str
    data_prefix: str
    file_count: int
    tree_sha256: str
    license_path: str
    license_sha256: str
    languages: tuple[str, ...]
    generation: bool
    corrections: Corrections | None = None
    #: The language of the generation index that goes with the dataset.
    generation_language: str = "grc"


_ALPHEIOS_REVISION = "4632415fe93c85e9fdca47a0c5a13f31385f0023"
_PERSEIDS_REVISION = "ab6898ffed335fc6169fa02c9940657a9b5a78e0"

DATASETS: MappingProxyType[str, Dataset] = MappingProxyType({
    "alpheios": Dataset(
        name="alpheios",
        repository="https://github.com/alpheios-project/morpheus",
        revision=_ALPHEIOS_REVISION,
        archive_url=f"https://codeload.github.com/alpheios-project/morpheus/tar.gz/{_ALPHEIOS_REVISION}",
        archive_root=f"morpheus-{_ALPHEIOS_REVISION}/",
        data_prefix="dist/stemlib/",
        file_count=237,
        tree_sha256="ab3b52c50a0c970647a81cd2dce56317fd7502eab697caa58da4dd97cec743a0",
        license_path="LICENSE",
        license_sha256="f27c9386a3a6dcad6e733e951aadb7dd548fcdde7518de82f60ac6ed5da67951",
        languages=("grc",),
        generation=True,
        corrections=Corrections(
            names=("undeclared-classes", "compound-verbs", "mislabeled-records"),
            source_prefix="stemlib/Greek/",
            target_prefix="Greek/",
            sources=MappingProxyType({
                "endtables/source/as_a.end": "d27837c2d052dfa2c37f5a30d5fff41f599af880bcaeb62cf6ca177e8d8ca136",
                "endtables/source/hs_h.end": "1407983b4a625e055a10d70ca09f63cacb9da1a04385aff2a726833ddde39baf",
                "endtables/source/aCs_a.end": "6041eeafaf4ee846976675513ae4535390d19a4bfb8b0e79e5b5e814e3655c83",
                "endtables/source/i_iou.end": "95faf8ea4c9e6aac5c0479dbff209e7bf82aeebbd99cad7b582507d2a318337f",
                "endtables/source/wCs_w.end": "96837ec52ccf3de58eb8f7c89daf3ec39bf74feef7cb925117e25b6d38204659",
                "endtables/source/wn_nos_irr.end": "c4f9d673bcc2b155649e20a603ccc11bd961e6c38a549735c4b7c84a169a9719",
                "endtables/basics/decl3.end": "5e40c41a3d8ff21d6fab931ff04e4acc00e8f1299e2a0623a302e851f15356f9",
            }),
            files=MappingProxyType({
                "rule_files/stemtypes.table": "7f1263895e296a2edaa29e8a0ba9df113075fbfcbd7e057e3d51406abdc9b179",
                "endtables/indices/nendind": "9b1f9c317b050538d32636f2bb7ca4d0be1cd014d540903f501d01a95b02920d",
                "steminds/nomind": "d38e58d434933cf34e64d2ee7b530916a817fd7b00f379d91a45f98f7e99a3b4",
                "endtables/out/as_a.out": "d8ec5205ba712ebe5057785c8329711494bb9aee72bd88dd78e5241ccf2843b2",
                "endtables/out/hs_h.out": "833f1ccb3ecc1662fc2b6d16a8fcb310f9ee3a31b5cef39d68c2de39fcaa0d79",
                "endtables/out/aCs_a.out": "35f4167f4f73d833d1b4d61c986c274613b8d6a9fe61674eb816a6cc1f94fc52",
                "endtables/out/i_iou.out": "f4eb4ee39da0c28fdaf379aff59825cc6c677ccfb56a10462de4343d5bf1f07a",
                "endtables/out/wCs_w.out": "e3579f5b77253ebfb772ebcbbe93b99ee033c322c83628cf33d5c1efab017558",
                "endtables/out/wn_nos_irr.out": "21c0d11576b88d17ce2f70dd66075f1d731313300c78e1f166beb26febd9a780",
                "steminds/nomind.lindex": "9e623f3a5a2e3efeb4d54625308308b70c24bea47efcf52b57637cbbc5d8755d",
                "steminds/vbind": "c71c6771d740f0ad3bf1b2756ac7d6cd4e4cf46da79034cff98552af246d5003",
                "steminds/vbind.lindex": "d96a332a188975b8764991a99737ad417769b0f80c0fea5a8840d7d388ecfeee",
                "stemsrc/vbs.cmp.ml": "9c9c576c88e0ba0640fec9d609a5e33d2332767ae65aaf50300b69f80685ce07",
                "endtables/out/aor2_pass.out": "900bdc61a65d60d891aa956a641df7e4ba43b13f76aae5c26c1f991d2882491d",
            }),
        ),
    ),
    "perseids": Dataset(
        name="perseids",
        repository="https://github.com/perseids-tools/morpheus",
        revision=_PERSEIDS_REVISION,
        archive_url=f"https://codeload.github.com/perseids-tools/morpheus/tar.gz/{_PERSEIDS_REVISION}",
        archive_root=f"morpheus-{_PERSEIDS_REVISION}/",
        data_prefix="stemlib/",
        file_count=1083,
        tree_sha256="b1ee71e27f00f6f69ec3c162bfb504b5165264d4de5515842e546242d597e7d2",
        license_path="LICENSE",
        license_sha256="1f256ecad192880510e84ad60474eab7589218784b9a50bc7ceee34c2b91f1d5",
        languages=("grc", "lat"),
        generation=True,
        generation_language="lat",
        corrections=Corrections(
            names=("latin-classes-without-endings", "latin-unknown-classes", "latin-mislabeled-records", "latin-empty-stem"),
            source_prefix="stemlib/Latin/",
            target_prefix="Latin/",
            sources=MappingProxyType({}),
            files=MappingProxyType({
                "rule_files/stemtypes.table": "18fce70165760d6dc565c833cb545ce546cde8e452f8c17dae311a528433253e",
                "endtables/indices/nendind": "f1a7d414029078bc0b65b692f53fcfccb3e1eda88ace1f97fce7296ebcfd718c",
                "steminds/nomind": "04e1c354279af078477180292c1215cbb01c150077eb747c9eda7d6803371280",
                "steminds/nomind.lindex": "b6e2d0450d589a756b9ab5f53e22a1d848cc0ccb8036321f43ee45269934297c",
                "steminds/vbind": "e846ae2a679029b5f63d31fbb0ac326323ac39e8e2e30e3154862cf2a6395bfe",
                "steminds/vbind.lindex": "a87f8d3b3d326350348db196c54f0b1ef3a81b7988b08e0e060128a1a91effb1",
                "endtables/out/es_idis.out": "49a5968bfebbd287402b311a3c2ec2af58b9cd711384b41d6fb1fc29eb63e531",
                "endtables/out/s_dis_adj.out": "b503d113f8956a660559031e68e822300a8e8552ba8cd47a41aee72d028fd525",
                "endtables/out/aLs_aris.out": "0678ae69595f0c00f76e39ed40037798dfc3892cedf8625c988b3ba6cf401b98",
                "endtables/out/as_anis.out": "8e4868657ed21df611dab61d3198b422444503c830df4c600445388d6e355ff9",
            }),
        ),
    ),
})

#: Stemlib directory of each ISO 639-3 language code the datasets declare.
LANGUAGE_DIRECTORIES: MappingProxyType[str, str] = MappingProxyType({"grc": "Greek", "lat": "Latin"})

#: Path and pinned digest of the generation index of each language. The Greek
#: one is at the stemlib root, where it was before there was another.
GENERATION_INDICES: MappingProxyType[str, tuple[str, str]] = MappingProxyType({
    "grc": ("gener.index", GENER_INDEX_SHA256),
    "lat": ("Latin/gener.index", LATIN_GENER_INDEX_SHA256),
})

# The subset of a stemlib that the libmorpheus runtime reads: what open()
# validates (the rule tables, the stem indices and their pre-index sidecars,
# the ending and derivation indices) plus what analysis and generation read
# lazily (the ending tables by stem class, the compound verb list, the
# dictionary entries, and the generation indices).
_RUNTIME_FILE = re.compile(
    r"^(?:rule_files/[^/]+|steminds/(?:nomind|vbind)(?:\.lindex)?"
    r"|endtables/(?:indices|out)/[^/]+|derivs/indices/derivind"
    r"|stemsrc/(?:vbs\.cmp\.ml|lemlist))$"
)


def _language_of(path: str) -> str | None:
    """The language whose directory holds ``path``, or None if none does."""
    directory, separator, _ = path.partition("/")
    for code, name in LANGUAGE_DIRECTORIES.items():
        if separator and name == directory:
            return code
    return None


def is_language_file(path: str, languages: tuple[str, ...] | list[str]) -> bool:
    """Whether the full subset of ``languages`` keeps ``path``: all but the
    directories of the other languages."""
    language = _language_of(path)
    return language is None or language in languages


def is_runtime_file(path: str, languages: tuple[str, ...] | list[str]) -> bool:
    """Whether ``path`` (relative to the stemlib root) is read at run time
    for one of ``languages``."""
    if path == GENERATION_INDICES["grc"][0]:
        return True
    if path == GENERATION_INDICES["lat"][0]:
        return "lat" in languages
    return _language_of(path) in languages and _RUNTIME_FILE.match(path.partition("/")[2]) is not None


def select_languages(requested: list[str] | tuple[str, ...] | None, available: tuple[str, ...]) -> tuple[str, ...]:
    """Validate ISO 639-3 codes against a dataset's languages, keeping the
    dataset's own order."""
    if requested is None:
        return tuple(available)
    codes = list(dict.fromkeys(requested))
    if not codes:
        raise ValueError("at least one language is required")
    for code in codes:
        if code not in LANGUAGE_DIRECTORIES:
            raise ValueError(f"unknown language: {code}")
        if code not in available:
            raise ValueError(f"language {code} is not in this dataset")
    return tuple(code for code in available if code in codes)


__all__ = [
    "Corrections",
    "DATASETS",
    "DATA_LICENSE_FILE",
    "DATA_MANIFEST_FILE",
    "DATA_RECEIPT_FILE",
    "Dataset",
    "GENERATION_INDICES",
    "GENER_INDEX_SHA256",
    "LANGUAGE_DIRECTORIES",
    "LATIN_GENER_INDEX_SHA256",
    "MORPHEUS_DATA_SCHEMA_VERSION",
    "MORPHEUS_MANIFEST_SCHEMA_VERSION",
    "MORPHEUS_NATIVE_ABI_VERSION",
    "MORPHEUS_NATIVE_REPOSITORY",
    "MORPHEUS_NATIVE_SCHEMA_VERSION",
    "MORPHEUS_NATIVE_VERSION",
    "NATIVE_RECEIPT_FILE",
    "NATIVE_TARGETS",
    "NativeTarget",
    "is_language_file",
    "is_runtime_file",
    "select_languages",
    "select_native_target",
]
