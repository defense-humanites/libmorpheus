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
GENER_INDEX_SHA256 = "daaeecf5eddb7dd09812db54d0e740c1ddd639ebed75fa8a8f72e2933edca18d"
#: The same for the Latin index, prepared from the pinned Perseids revision
#: (``Latin/gener.index``).
LATIN_GENER_INDEX_SHA256 = "6fa62f92d39c96eae98e80e1470f42984250133800bb8309bc1ed342177fb342"


@dataclass(frozen=True)
class NativeTarget:
    """One prebuilt native archive of the declared release."""

    system: str
    machine: str
    name: str
    asset: str
    #: SHA-256 of the archive, which this package carries: the checksum
    #: published beside an archive would be replaced along with it.
    #: ``tools/pin-native-archives.py`` writes it.
    sha256: str
    archive_root: str
    library_path: str


def _native_target(system: str, machine: str, name: str, suffix: str, library: str, digest: str) -> NativeTarget:
    stem = f"libmorpheus-{MORPHEUS_NATIVE_VERSION}-{suffix}"
    return NativeTarget(
        system=system,
        machine=machine,
        name=name,
        asset=f"{stem}.tar.gz",
        sha256=digest,
        archive_root=f"{stem}/",
        library_path=library,
    )


NATIVE_TARGETS: tuple[NativeTarget, ...] = (
    _native_target(
        "linux", "x86_64", "linux-x86_64-glibc", "Linux-x86_64-glibc", "lib/libmorpheus.so",
        "c0760515816409d82a068ea7557f081dbcf0a818125bc2c1f80c75d6e11fdf09",
    ),
    _native_target(
        "linux", "aarch64", "linux-aarch64-glibc", "Linux-aarch64-glibc", "lib/libmorpheus.so",
        "e6eff3d11b5371e7d2b128f3533b3cd9655321f7d18ade3851f45b01f7037294",
    ),
    _native_target(
        "darwin", "arm64", "macos-arm64", "macOS-arm64", "lib/libmorpheus.dylib",
        "9e567eaf0bd4392aa1c7ecbe48c83f2b04f0a4f63faf3eb90d2efc43ea9c08ec",
    ),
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
            names=("undeclared-classes", "compound-verbs", "mislabeled-records", "unread-entries", "lost-labels", "wrong-headwords", "future-perfect-participles"),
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
                "steminds/nomind": "5fe4610eb46f81e520f25b5ed6997b8d588eabf01748893c18fb1296ab0f64e4",
                "endtables/out/as_a.out": "d8ec5205ba712ebe5057785c8329711494bb9aee72bd88dd78e5241ccf2843b2",
                "endtables/out/hs_h.out": "833f1ccb3ecc1662fc2b6d16a8fcb310f9ee3a31b5cef39d68c2de39fcaa0d79",
                "endtables/out/aCs_a.out": "35f4167f4f73d833d1b4d61c986c274613b8d6a9fe61674eb816a6cc1f94fc52",
                "endtables/out/i_iou.out": "f4eb4ee39da0c28fdaf379aff59825cc6c677ccfb56a10462de4343d5bf1f07a",
                "endtables/out/wCs_w.out": "e3579f5b77253ebfb772ebcbbe93b99ee033c322c83628cf33d5c1efab017558",
                "endtables/out/wn_nos_irr.out": "21c0d11576b88d17ce2f70dd66075f1d731313300c78e1f166beb26febd9a780",
                "steminds/nomind.lindex": "b3b11ebfa76643a93ebde2654a8f957f77c0f366befaf7cabdcf303759d62013",
                "steminds/vbind": "44c265d1f6cc62c7c699eeb44618b112e311591e8b09dc6462ffe18c0c0bdafa",
                "steminds/vbind.lindex": "90904ecddc271e318bcce35adb1df8475b0339affd2a8ab6362dfb7a4ed9c9e1",
                "stemsrc/vbs.cmp.ml": "9c9c576c88e0ba0640fec9d609a5e33d2332767ae65aaf50300b69f80685ce07",
                "endtables/out/aor2_pass.out": "900bdc61a65d60d891aa956a641df7e4ba43b13f76aae5c26c1f991d2882491d",
                "endtables/out/fut_perf.out": "0d3ffac7fdaee466446d09b7ab817c60d7a4572fc9393b8e3299b60f14b0c736",
                "derivs/indices/derivind": "f3f821d0a25ac10f7ef55c78ff94cc0bca4c06196171f21130b79ee51697c06c",
                "rule_files/derivtypes.table": "b560932c68d0b446213d42eea4354d95f926a57d4d38b630bcadd6d90e31082c",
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
            names=(
                "latin-classes-without-endings",
                "latin-unknown-classes",
                "latin-mislabeled-records",
                "latin-empty-stem",
                "latin-ending-tables",
                "latin-wrong-records",
                "latin-compound-verbs",
                "latin-unread-entries",
                "latin-lost-labels",
                "latin-short-cases",
            ),
            source_prefix="stemlib/Latin/",
            target_prefix="Latin/",
            sources=MappingProxyType({}),
            files=MappingProxyType({
                "rule_files/stemtypes.table": "18fce70165760d6dc565c833cb545ce546cde8e452f8c17dae311a528433253e",
                "endtables/indices/nendind": "2c3c2d397e7935c9a20853a71bbc309dacb8e246b04e89fca3cbb28fbf7f9e88",
                "endtables/indices/vbendind": "7f315ed8168c69b4f0eb9077bc36dc7c34cc4713cc4c874a3ed622ec00e90206",
                "steminds/nomind": "884674a7a1a976e3fa383ca73425377c4d449dec7ed85455685dcfd49d7d2dea",
                "steminds/nomind.lindex": "22b7ff6cac7fdfe9891ed39a8ec1ea74143f97fe6af301b18d48f91b5c283493",
                "steminds/vbind": "319a3eb3c8c4c3d962ff0c3a44df177ffa3eeacf0b4e67c2006aa2e9f5f3ac70",
                "steminds/vbind.lindex": "52b14a364d24b10bef8bec824108562146d85c4addbd11d3e7ea2e89ec689c57",
                "stemsrc/vbs.cmp.ml": "4ce221e29da5c035c93a56297b5fa88ca8c26896696e73dee0f999222d9a8c3b",
                "endtables/out/0_a_um.out": "7999a5652ca8c3ed2c0babe87278dc89c136f776929e2b978854ddf2d48c27d8",
                "endtables/out/0_adj3.out": "1d12d2aa2a9c303c4c7ffb2eaa4e4906993a96151bc182b4a5f70bda26a971ea",
                "endtables/out/0_i.out": "62f87efe2e8b46d3d83a07f537acf7e2fb7ed4a0d7ddbd656b1065361199d2ad",
                "endtables/out/0_is.out": "9f1f89f6c62ba2a15526f9972992e4828ad3b81ffccb0db6a925b5c500e21924",
                "endtables/out/aLs_aris.out": "0678ae69595f0c00f76e39ed40037798dfc3892cedf8625c988b3ba6cf401b98",
                "endtables/out/ans_adj.out": "ade5d4e6e7029327c539d505643e65fea525d98c3a517e50183d5241812058d1",
                "endtables/out/as_anis.out": "8e4868657ed21df611dab61d3198b422444503c830df4c600445388d6e355ff9",
                "endtables/out/ax_adj.out": "572629b48b4ed5ba5e4037eece7740647d6442c3e00f64442a13af8bc175d22d",
                "endtables/out/conj1.out": "707d8c64947e624f7f7e69cd87e9b1e484c55178719bdda75dc8831574ed10ac",
                "endtables/out/conj2.out": "a6bd61321d89281c1e9571bb3b97428b2a1e7cc18c5af2678ea290aed2b18757",
                "endtables/out/conj3.out": "43d257ad0e800cb3eb76b6ebdc8a3e3e990097bdc36536e2406e36eb30fc2282",
                "endtables/out/conj3_io.out": "eeb4c36ef2d74a9b454db5fce74f9238b5bb4555b8e7cfd1dad650456093fcdf",
                "endtables/out/conj4.out": "4f217990ff0fa3446f398b52ed690b0e2d027646da3f55d42c912d307945a50e",
                "endtables/out/e_is.out": "3acc9e675b5052fd54162145f892031727ba92226043367b8928b6390ac4c34c",
                "endtables/out/en_inis.out": "78d5ea0d39413ed8460412390ca0d0297815287442407f69b71a4e9aabb6d1b8",
                "endtables/out/ens_adj.out": "a411bc11603f0a17f62be390168b67df3a3de51cf4119bae42912a91638e150a",
                "endtables/out/eps_ipis.out": "0b92d0435ab3ee74383ce94d372fc911ba327ba73ec0a3ec78337ee4acaabe12",
                "endtables/out/eps_ipitis.out": "5d60a9afbbd0f37b03fab0ea106d338fa98f424a70ab771c20614eab58f3f412",
                "endtables/out/er_era_erum.out": "5716d57bb26daed1ad33198b3d2ca05c4bc052ff4afc3cc13645857f314915c2",
                "endtables/out/er_ra_rum.out": "cd7d716e094eec2647402f44ba7d7d6cee61e63400a7759eb95b35aa68a97318",
                "endtables/out/er_ri.out": "881caa29a0131e3cee5bad9ea7f1fdfc5532da48700eb9e1757360e891ba78ba",
                "endtables/out/er_ris_re.out": "d569e676f2e8bf44afb33c51282860f5169c31b51d2abd01dd7a20984dbe3199",
                "endtables/out/es_eLdis.out": "12f1ed9895b20972ccb28c5201ab124ce92b995d5428cff6cf29dbfe1ea13be5",
                "endtables/out/es_eLi.out": "93d636b3f0148144061bef4a6b71ef1a442f6db565a0b623fd3c0ba88a213445",
                "endtables/out/es_ei.out": "5b67dcf4cf340ed86a75a9e4ba8617098b7843a8e0c9fedb43093d0c95c76250",
                "endtables/out/es_idis.out": "49a5968bfebbd287402b311a3c2ec2af58b9cd711384b41d6fb1fc29eb63e531",
                "endtables/out/es_is.out": "c2ee33086d24ef56125c77f95a86e5a9da5a52b1e5992a55048b0412696fbc48",
                "endtables/out/es_itis.out": "dc9578e9f5dd6bdfaf293030feeaa371ad26702376bd2ec4bad56fdd2a37dbe0",
                "endtables/out/eus_ei.out": "572649ed4c893d9ff66ba38961a255793a89aadb8974b03f8e81883cf85bc84f",
                "endtables/out/evperf.out": "03834da8c93cc4f349d5548b1ad99cb92d1b8b54cf9fa8d1fed642fcfd991587",
                "endtables/out/ex_icis.out": "4ea6baefd32a1d6b22972c6f698b51ccae9dd05dbf1732dfca745c0159feb209",
                "endtables/out/ex_icis_adj.out": "0f2cc787af22b7ec95ddf2b7c864b0c125a38e59d0123caab0e66b90a6535cca",
                "endtables/out/ex_igis.out": "6ff658cc35ef9ed804e4f0c694518f4dd416bc9f03e149203d46dee555ad9c1b",
                "endtables/out/ios_i.out": "555559056cc58d98cc5fe62ed13541f1d2206b9ff9c502006754f745b4842db9",
                "endtables/out/is_e.out": "25d2aade64568e6f4d0bcb44b59e3bf70bd8efad88add2cf6e4f150d9dd30cd3",
                "endtables/out/is_eris.out": "abc57279d724e6bcf4448e1749829fae0f0b4860bb7807cb930f1ad3d6173370",
                "endtables/out/is_idis.out": "ef9ea4aa679443bc93e47c9a4280558dcef727cb27a78c8a9a2946373e454b96",
                "endtables/out/is_is.out": "f54680757779604351a6fbc5d961adc2f63c74706ebd71093c9dfcee6d7061f4",
                "endtables/out/is_is_C.out": "c29c12c11ec56f2e82317240e42eee86a4141a63bb6c5e138a8aca05476f3633",
                "endtables/out/ius_i.out": "01e0456e0cad1ed8f6bb6cdc43c6806361c7460c6372d7a76b5d7069bf3f6d1a",
                "endtables/out/ius_ia_ium.out": "5bed1b2e1dea2c080e8dbf887ad1a260306518f022b74588a793fde6e507f5a4",
                "endtables/out/ix_adj.out": "58a02446d23cf93d6f5c9871d4428f1c2fb6d5d6cf185e3de0fc4c161a08f789",
                "endtables/out/ma_matis.out": "e83691d9ddaea3abcf0dad3fed93566c8df4aa57899d9b3d0f4e1c80788047f0",
                "endtables/out/o_eLnis.out": "b8e4de7be939040ec2546b6141be55aa941acf0e47e90ac4acb8de89cca39f31",
                "endtables/out/o_inis.out": "3158657941f7731f0627038274cbb0d701b9526b30617ce46afbc790cdfcd941",
                "endtables/out/o_onis.out": "c0508676e62c438183b194dac45f4b62c712fa800df7700f530c7f63f7fa1874",
                "endtables/out/os_i.out": "71de201ac159c1d03451271492d039af1d34de9c13ee819135335efb82db2333",
                "endtables/out/ox_adj.out": "244cc775def8ed1965c9e1a9ea5e4363b396f51bbed3b150c3b7b1bb612efd4b",
                "endtables/out/pp4.out": "56a804cbf5b425709dbdd59eec2f342ee610d8ead1b200e30fbbe648acc09554",
                "endtables/out/s_dis.out": "a712deee0e09bb7579c393ee23c4a4342f9f543eeaf9cd3289252d0b1876d700",
                "endtables/out/s_dis_adj.out": "b503d113f8956a660559031e68e822300a8e8552ba8cd47a41aee72d028fd525",
                "endtables/out/s_nis.out": "b01cf6807835f1bdc54046a4c4ffc6d3d5b1194f1fa55fffd32ef3e5bd8281c5",
                "endtables/out/s_tis.out": "8da4b0f67afa4d088a71cddb54198b31f057b84dba0fccf1e841e50036c242eb",
                "endtables/out/s_tis_adj.out": "7e23d4e924a7a1191b6be6ce9de5baa2dc60ec8a333a9ccc8daed52fa58363ad",
                "endtables/out/tas_tatis.out": "7b400c03a62f38fe85997272f62f3e6b371151779773b1a95ac993c606bf9b62",
                "endtables/out/us_a_um.out": "9bc0f6ecacf4e213d7742365b98d6db70ca8ca20c1b9a9cccfc1f3cd748ff874",
                "endtables/out/us_i.out": "84ba4432268e658ad33f054a12a53c092781895d9510269d94deb21f69d33ee6",
                "endtables/out/us_us.out": "2c7e21ab96c4c77d2587343bba6698e3083a1027ec558156043c8e5f01092cb6",
                "endtables/out/x_cis.out": "a7e0573793fa87e422ffcd438c8cfd8ffc651f7a2387033145d4711cd74eaf6c",
                "endtables/out/x_gis.out": "f69c74e5d2d1125d22ba9ad20f6785ed097c5363e5c21207003842f1e5165749",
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
# the ending and derivation indices, and the compound verb list) plus what
# analysis and generation read lazily (the ending tables by stem class and
# the generation indices).
_RUNTIME_FILE = re.compile(
    r"^(?:rule_files/[^/]+\.table|steminds/(?:nomind|vbind)(?:\.lindex)?"
    r"|endtables/(?:indices|out)/[^/]+|derivs/indices/derivind"
    r"|stemsrc/vbs\.cmp\.ml)$"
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
