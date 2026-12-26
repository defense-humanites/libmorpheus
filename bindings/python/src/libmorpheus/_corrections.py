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

#: Greek entries that analysis never finds, or that no ending joins, with what
#: they should be. First, those whose class the source misspells, so that the
#: indexer dropped it: the class that is meant, then the key and the lemma of
#: each entry.
_MISSPELLED_CLASSES = {
    "gc_gos": (
        ("a)lalu", "a)la/lugc"), ("a)maru", "a)ma/rugc"), ("a)stli", "a)/stligc"),
        ("baqusmhri", "baqusmh=rigc"), ("baqusphlu", "baqusph=lugc"), ("bdellolaru", "bdellola/rugc"),
        ("e)risalpi", "e)risa/lpigc"), ("e)usmhri", "e)usmh=rigc"), ("fausi", "fau=sigc"),
        ("fwti", "fw=tigc"), ("h(dufaru", "h(dufa/rugc"), ("i)li", "i)=ligc"),
        ("kusti", "ku/stigc"), ("melirraqami", "melirraqa/migc"), ("mhri", "mh=rigc"),
        ("o)stli", "o)/stligc"), ("pantofaru", "pantofa/rugc"), ("polurraqami", "polurraqa/migc"),
        ("polustrofali", "polustro/faligc"), ("puli", "pu/ligc"), ("smhri", "smh=rigc"),
        ("taxustrofali", "taxustrofa/ligc"), ("yalti", "ya/ltigc"), ("yafi", "ya=figc"),
    ),
    "hs_ou": (("*)ampelid", "*)ampeli/dhs"),),
    "s_dos": (("*)oresqa", "*)/oresqas"),),
    "wn_onos": (("*sill", "*si/llwn"),),
    "os_h_on": (("*skelmi", "*ske/lmios"), ("xalki", "xa/lkeos"),),
    "h_hs": (("metallourgi", "metallourgi/a"),),
    "ws_wn": (("monoker", "mono/kerws"),),
}
#: The other ones: the index, the key and the entry, or ``None`` to add one, then
#: the key and the entry that take its place, or ``None`` to leave it out.
_MOVED_ENTRIES = (
    # A Greek alpha in the key, which also hid the five lines after it.
    ("nomind", "2*xo\u00ce\u00b1s", "*xo\u00ce\u00b1=s:*xo/es:irreg_decl3:masc:acc:pl", "2*xoas", "*xoa=s:*xo/es:irreg_decl3:masc:acc:pl"),
    # Classes whose stem meets the ending elsewhere. The other cases of Τυφῶν have
    # an entry of their own.
    ("nomind", "*)anigri", ":*)anigria/des:fem:pl:pers_name", "*)anigria", ":*)anigria/des:s_dos:fem:pl:pers_name:stem_acc"),
    ("nomind", "*fugamo", ":*fugamou/s:masc:suff_acc", "*fugam", ":*fugamou/s:oeis_oentos:masc:suff_acc"),
    ("nomind", "*tuf", ":*tufw=n:masc", "*tufw", "*tufw=:*tufw=n:n_nos:masc:nom/voc:sg"),
    ("nomind", "a)glao", ":a)glao/pais", "a)glaopai", ":a)glao/pais:s_dos"),
    ("nomind", "a)kanqi", ":a)kanqi/wn:masc", "a)kanqiw", ":a)kanqi/wn:n_nos:masc"),
    ("nomind", "filobou", ":filobou/pais", "filoboupai", ":filobou/pais:s_dos"),
    ("nomind", "o)brimo", ":o)brimo/pais", "o)brimopai", ":o)brimo/pais:s_dos"),
    ("nomind", "mello", ":mello/pais:masc/fem", "mellopai", ":mello/pais:s_dos:masc/fem"),
    ("nomind", "xqono", ":xqono/pais:masc/fem", "xqonopai", ":xqono/pais:s_dos:masc/fem"),
    # Whole forms, whose key begins with 2.
    ("nomind", "*(onwrem", "*(onw=rem:*(/onwr:irreg_decl3:masc:acc:sg", "2*(onwrem", "*(onw=rem:*(/onwr:irreg_decl3:masc:acc:sg"),
    ("nomind", "*beqhl", "*beqh=l:*beqh/l:indecl_noun:neut:sg", "2*beqhl", "*beqh=l:*beqh/l:indecl_noun:neut:sg"),
    ("nomind", "*beqhl", ":*beqh/l:indecl_noun:neut:sg", "2*beqhl", "*beqh/l:*beqh/l:indecl_noun:neut:sg"),
    ("nomind", "*xaleb", "*xale/b:*xa/lebos:indecl_noun:masc:sg:pers_name", "2*xaleb", "*xale/b:*xa/lebos:indecl_noun:masc:sg:pers_name"),
    # Of several numbers, only the last one counts: the singular was lost.
    ("nomind", "*)aktoriw", None, "*)aktoriw", ":*)aktori/wn:n_nos:masc:sg:pers_name"),
    # A stray mark in the lemma, and double rhos written with their breathings. The
    # correct key of the last five is already there.
    ("nomind", "a(lei", "::le:a(liei/a:h_hs:fem:stem_acc", "a(lei", ":a(liei/a:h_hs:fem:stem_acc"),
    ("nomind", "*dor)r(axi", ":*durra/xion:os_ou:neut", "*dorraxi", ":*durra/xion:os_ou:neut"),
    ("nomind", "*ser)r(aipol", ":*serrai/polis:is_ews:fem", "*ser)r(aipol", None),
    ("nomind", "qar)r(ht", ":qarshte/on:verb_adj2:suff_acc", "qar)r(ht", None),
    ("vbind", "3o)r)r(", ":o)ro/w:ow_denom:comp_only", "3o)r)r(", None),
    ("vbind", "o)r)r(", ":o)ro/w:ow_pr:ow_denom:comp_only", "o)r)r(", None),
    ("vbind", "e)r)r(", ":r(e/w:ew_pr:has_augment", "e)r)r(", None),
)
#: The class that the entry of the perfects in -λκα lacks, and a type declared twice.
_PERFECT_STEM = ("\nulk :ullw\n", "\nulk :perf_act:ullw\n")
_DECLARED_TWICE = "illw 037 reg_deriv\n"
#: Greek entries that lack labels which their source gives them: the index, the
#: labels, then the key and the entry of each one.
_LOST_LABELS = (
    ("nomind", "fem", (
        ("*)wreiqui", ":*)wrei/quia:a_hs"), ("2naun", "nau=n:nau=s:irreg_decl3:acc:sg:attic"),
        ("2naus", "nau=s:nau=s:irreg_decl3:acc:pl:attic"), ("2naus", "nau=s:nau=s:irreg_decl3:nom:sg:attic"),
        ("2nausi", "nausi/:nau=s:irreg_decl3:dat:pl:attic"),
        ("2nausin", "nausi/n:nau=s:irreg_decl3:dat:pl:attic:nu_movable"),
        ("2nees", "ne/es:nau=s:irreg_decl3:nom:pl:attic"),
        ("2neoin", "neoi=n:nau=s:irreg_decl3:gen/dat:dual:attic"),
        ("2newn", "new=n:nau=s:irreg_decl3:gen:pl:attic"), ("2news", "new/s:nau=s:irreg_decl3:gen:sg:attic"),
        ("2nhes", "nh=es:nau=s:irreg_decl3:nom:pl:attic"), ("2nhi", "nhi/:nau=s:irreg_decl3:dat:sg:attic"),
        ("a)nqrwp", ":a)nqrwpe/h:eh_ehs:ionic"), ("a)pori", ":a)pori/a:h_hs:ionic"),
        ("a)rthri", ":a)rthri/a:h_hs:ionic"), ("h(b", ":h(/bh:h_hs:doric"), ("i)te", ":i)te/a:h_hs:ionic"),
        ("li", "li_:li/s2:s_tos:acc:sg"), ("mast", ":ma/stis:is_ews:acc:sg:*od."),
        ("mast", ":ma/stis:is_ews:dat:sg:*il."), ("nwxeli", ":nwxeli/a:h_hs:ionic"),
        ("swfrosun", ":swfrosu/nh:h_hs:doric"), ("u(peropli", ":u(peropli/a:h_hs:dat:pl:epic"),
    )),
    ("nomind", "masc", (
        ("*)ifitiw", ":*)ifiti/wn:n_nos"), ("*)ifitiw", ":*)ifiti/wn:n_nos:sg"),
        ("*boukefal", ":*boukefa/las:hs_ou:gen:sg:doric:stem_acc"),
        ("a)ristotexn", ":a)ristote/xnhs:hs_ou:voc:sg"),
        ("a)rxier", ":a)rxiereu/s:eus_ews:gen:sg:ionic:suff_acc"), ("gel", ":ge/lws:aos_aou:acc:sg"),
        ("gel", ":ge/lws:aos_aou:dat:sg:epic"), ("i(pparx", ":i(ppa/rxhs:hs_ou:gen:sg:ionic"),
        ("polu", ":polu/pous2:pous_podos:acc:pl"), ("polu", ":polu/pous2:pous_podos:nom:pl"),
        ("stigmati", ":stigmati/as:hs_ou:ionic"), ("xalk", ":xalkeu/s:eus_ews:acc:pl:epic:suff_acc"),
        ("xalk", ":xalkeu/s:eus_ews:nom:pl:attic:suff_acc"),
        ("xalk", ":xalkeu/s:eus_ews:nom:pl:epic:suff_acc"), ("xalk", ":xalkeu/s:eus_ews:nom:pl:suff_acc"),
    )),
    ("nomind", "neut", (
        ("e)pihr", ":e)pi/hra:os_ou:sg:poetic"), ("e)reb", ":e)/rebos:hs_eos:gen:ionic"),
        ("kter", ":kte/rea:hs_eos"), ("qu", ":qu/os:hs_eos:epic"), ("qu", ":qu/os:hs_eos:epic:*hes."),
        ("thlikout", ":thlikou=tos:art_adj:dat"),
    )),
    ("nomind", "masc/fem", (
        ("eu)n", ":eu)=nis1:is_idos:pl"),
    )),
    ("nomind", "masc/neut", (
        ("ple", ":ple/ws:ws_wn:dat:sg"),
    )),
    ("nomind", "masc/fem/neut", (
        ("2w(ntinwn", "w(ntinw=n:o(/stis:relative:gen:pl:late"), ("trof", ":tro/fis:is_ews:gen:sg"),
    )),
    ("nomind", "geog_name", (
        ("*)antigoni", ":*)antigoni/a:h_hs:fem"), ("*)antioxei", ":*)antio/xeia:a_hs:fem"),
        ("*galeri", ":*galeri/a:h_hs:fem"), ("*gisxal", ":*gi/sxala:os_ou:neut:pl"),
        ("*puqi", ":*pu/qia:os_ou:neut:pl"), ("2*puqoi", "*pu_qoi=:*puqw/:adverb"),
    )),
    ("nomind", "pers_name", (
        ("*foufeti", ":*foufe/tios:os_ou:masc"), ("*pamul", ":*pamu/lhs:hs_ou:masc"),
    )),
    ("nomind", "irreg_superl", (
        ("a)fhlikestat", ":a)fh=lic:os_h_on"), ("e)leuqerikowtat", ":e)leuqeriko/s:os_h_on"),
        ("e)mmetrwtat", ":e)/mmetros:os_h_on"),
    )),
    ("nomind", "stem_acc", (
        ("a)ntiper", ":a)ntipe/ra:h_hs:fem"), ("a)ntiper", ":a)ntipe/ra:h_hs:fem:epic"),
        ("gowd", ":gow/dhs:hs_es"), ("i(ppoxarm", ":i(ppoxa/rmhs:hs_ou:masc"),
    )),
    ("nomind", "irreg_comp", (
        ("e)mmetrwter", ":e)/mmetros:os_h_on"),
    )),
    ("nomind", "aeolic", (
        ("2e)ndoi", "e)/ndoi:e)/ndoi:adverb:doric"),
    )),
    ("nomind", "ionic", (
        ("khlwnhi", ":kh/lwn:os_ou:neut"), ("koter", ":po/teros:os_h_on"),
    )),
    ("nomind", "diminutive", (
        ("nhpiax", ":nhpi/axos:os_on:epic"), ("qrani", "qra_ni:qra=nos:os_ou:neut:*ar.:stem_acc"),
        ("qulaki", "qu_laki:qula/kion:os_ou:neut"), ("xameun", ":xameu/nh:is_idos:fem:*theocr.:suff_acc"),
    )),
    ("nomind", "poetic", (
        ("2speatessi", "spea/tessi:spe/os:hs_eos:neut:dat:pl"),
    )),
    ("nomind", "gen:dat:acc", (
        ("ai)gilo", ":ai)gi/lwy:y_pos:masc:ant_acc"), ("saut", ":sautou=:art_adj:suff_acc"),
        ("seaut", ":sautou=:art_adj:suff_acc"), ("sewt", ":sautou=:art_adj:ionic:suff_acc"),
    )),
    ("vbind", "3rd:sg", (
        ("1doi", "doi=:di/dwmi:omi_aor:aor:opt:act:comp_only:late"),
        ("1h)mpesxe", "h)mpe/sxe:a)mpe/xw:aor2:aor:ind:act"),
    )),
    ("vbind", "1st:sg", (
        ("1e)leusiw", "e)leusi/w:e)leu/qw:reg_fut:fut:ind:act:doric"),
        ("1e)pieisomai", "e)piei/somai:e)piei/somai:reg_fut:fut:ind:mid:epic"),
        ("1h)mpesxon", "h)mpe/sxon:a)mpe/xw:aor2:aor:ind:act"),
    )),
    ("vbind", "imperat", (
        ("1e)reio", "e)/reio:e)rw=:ath_secondary:aor:mid:2nd:sg:epic"),
    )),
    ("vbind", "2nd:sg", (
        ("1i)e", ":ei)=mi:irreg_mi:pres:imperat:act:late"),
    )),
    ("vbind", "imperf", (
        ("1u(poaktainonto", "u(poaktai/nonto:u(poaktai/nomai:w_stem:ind:mp:3rd:pl"),
        ("h)x", "h)=x:e)/xw:w_stem:ind:act:doric:has_augment"),
    )),
    ("vbind", "doric", (
        ("3a(l", ":h(lo/w:ow_denom:comp_only"), ("a(l", ":h(lo/w:ow_pr:ow_denom:comp_only"),
    )),
    ("vbind", "has_augment", (
        ("a)pekatestaq", ":a)pokaqi/sthmi:aor_pass:ind:late:double_aug"),
        ("e)w|gnu", ":oi)/gw:w_stem:syll_augment:late"),
    )),
    ("vbind", "attic", (
        ("3lip", ":lipa/w:aw_denom:late"), ("lip", ":lipa/w:aw_pr:aw_denom:late"),
    )),
    ("vbind", "unaugmented", (
        ("ei)wq", ":ei)/wqa:perf_act:plup"),
    )),
    # Up to native 0.10.0, the engine also gave these to the other readings of the word.
    ("nomind", "unasp_preverb", (
        ("2katoti", "kato/ti:kaqo/ti:adverb:ionic"), ("2katoti", "kato/ti:kato/ti:adverb:ionic"),
        ("a)nthli", ":a)nth/lios:os_on"),
    )),
    ("vbind", "dissimilation", (
        ("tref", ":tre/fw:hs_es:reg_conj:comp_only"),
    )),
    ("nomind", "apocope", (
        ("2a)g", "a)/g:a)na/:prep:epic"), ("2a)m", "a)/m:a)na/:prep:epic"),
        ("2a)mmiga", "a)/mmiga:a)na/miga:adverb:poetic"), ("2dai", "da/i+:da/i+s:s_tos:fem:dat:sg:epic:*il."),
        ("2dain", "da/i+n:da/i+s:s_tos:fem:acc:sg:epic:*call."), ("2kad", "ka/d:kata/:prep:poetic"),
        ("2kag", "ka/g:kata/:prep:poetic"), ("2kak", "ka/k:kata/:prep:poetic"),
        ("2kal", "ka/l:kata/:prep:poetic"), ("2kam", "ka/m:kata/:prep:poetic"),
        ("2kan", "ka/n:ka/n:prep:poetic"), ("2kap", "ka/p:kata/:prep:poetic"),
        ("2kar", "ka/r:kata/:prep:poetic"), ("2kat", "ka/t:kata/:prep:poetic"),
        ("2w(ntinoun", "w(ntinou=n:o(/stis:relative:masc/fem/neut:gen:pl:late"),
        ("a)gkris", ":a)na/krisis:is_ews:fem:poetic"), ("a)gkrous", ":a)na/krousis:is_ews:fem"),
        ("a)mbat", ":a)nabato/s:os_on:epic"), ("a)mbat", ":a)nabato/s:os_on:epic:suff_acc"),
        ("a)mboa", "a)mboa_:a)nabo/ama:ma_matos:neut"), ("a)mbol", ":a)nabolh/:h_hs:fem:suff_acc:poetic"),
        ("a)mbola", ":a)mbola/s:s_dos:fem:stem_acc"), ("a)mfug", ":a)nafugh/:h_hs:fem:suff_acc:poetic"),
        ("a)mpal", ":a)/mpalos:os_ou:masc"), ("a)mpausthri", ":a)napausth/rios:os_on:ionic"),
        ("a)mpneu", ":a)na/pneuma:ma_matos:neut:poetic"), ("a)mpno", ":a)napnoh/:h_hs:fem:suff_acc:poetic"),
        ("a)mptux", ":a)naptuxh/:h_hs:fem:suff_acc:poetic"), ("a)mpwt", ":a)/mpwtis:is_ews:fem"),
        ("a)nde", ":a)nade/smh:ma_matos:neut:poetic"), ("a)ndh", ":a)na/dhma:ma_matos:neut"),
        ("a)nqe", ":a)na/qema:ma_matos:neut:poetic"), ("a)nsxet", ":a)nasxeto/s:os_on:epic:suff_acc"),
        ("a)ntit", ":a)/ntitos:os_on:poetic"), ("a)ntol", ":a)natolh/:h_hs:fem:suff_acc:poetic"),
        ("a)ntoli", ":a)natolh/:h_hs:fem:suff_acc:poetic"),
        ("parbasi", ":para/basis:h_hs:fem:stem_acc:poetic"), ("parbat", ":paraba/ths:hs_ou:masc:stem_acc"),
        ("parbat", ":parabato/s:os_on:suff_acc"), ("parmon", ":para/monos:os_on"),
    )),
    ("nomind", "dissimilation", (
        ("2trixa", "tri/xa:qri/c:c_xos:fem:acc:sg"), ("2trixas", "tri/xas:qri/c:c_xos:fem:acc:pl"),
        ("2trixe", "tri/xe:qri/c:c_xos:fem:nom/voc/acc:dual"),
        ("2trixes", "tri/xes:qri/c:c_xos:fem:nom/voc:pl"),
        ("2trixesi", "tri/xesi:qri/c:c_xos:fem:dat:pl:poetic"),
        ("2trixesin", "tri/xesin:qri/c:c_xos:fem:dat:pl:nu_movable:poetic"),
        ("2trixessi", "tri/xessi:qri/c:c_xos:fem:dat:pl:epic:aeolic"),
        ("2trixessin", "tri/xessin:qri/c:c_xos:fem:dat:pl:epic:aeolic:nu_movable"),
        ("2trixi", "trixi/:qri/c:c_xos:fem:dat:sg"),
        ("2trixoiin", "tri/xoii+n:qri/c:c_xos:fem:gen/dat:dual:epic"),
        ("2trixoin", "trixoi=n:qri/c:c_xos:fem:gen/dat:dual"), ("2trixos", "trixo/s:qri/c:c_xos:fem:gen:sg"),
        ("2trixwn", "trixw=n:qri/c:c_xos:fem:gen:pl"),
    )),
)
#: Greek headwords without their breathing, or with a stray mark: the index, the
#: key and the entry, then what they should be, or None where the right entry is
#: already there.
_WRONG_HEADWORDS = (
    ("nomind", "*)olumpia", ":*o)lumpia/s:s_dos:fem:stem_acc", "*)olumpia", None),
    ("nomind", "*)olumpiak", ":*o)lumpiako/s:os_h_on:suff_acc", "*)olumpiak", None),
    ("nomind", "*a)dou", "*a)dou_:*a)dou=oi:os_ou:masc:pl", "*)adou", "*)adou_:*)adou=oi:os_ou:masc:pl"),
    ("nomind", "*a)gei", ":*a)/geion:os_ou:neut", "*)agei", ":*)/ageion:os_ou:neut"),
    ("nomind", "*a)ra", ":*)arao/s:os_ou:masc:suff_acc:pers_name", "*)ara", ":*)arao/s:os_ou:masc:suff_acc:pers_name"),
    ("nomind", "*a)reopagitik", ":*a)reopagitiko/s:os_h_on:suff_acc", "*a)reopagitik", None),
    ("nomind", "*a)ttiki", ":*a)ttiki/wn:wn_onos:masc:stem_acc:diminutive", "*)attiki", ":*)attiki/wn:wn_onos:masc:stem_acc:diminutive"),
    ("nomind", "*ai)d", "*ai_)d:*ai=)dis:is_idos:fem", "*ai)d", "*ai_)d:*ai)=dis:is_idos:fem"),
    ("nomind", "*ai)n", "*ai_)n:*ai=)nos:os_ou:masc", "*ai)n", "*ai_)n:*ai)=nos:os_ou:masc"),
    ("nomind", "*aiginhtik", ":*aiginhtiko/s:os_h_on:suff_acc", "*aiginhtik", None),
    ("nomind", "*aigobol", ":*ai/gobo/los:os_ou:masc:sg:stem_acc:pers_name", "*aigobol", None),
    ("nomind", "*amfigen", ":*amfigeneu/s:eus_ews:masc:suff_acc", "*)amfigen", ":*)amfigeneu/s:eus_ews:masc:suff_acc"),
    ("nomind", "*amfoter", ":*amfotero/s:os_ou:masc:suff_acc:pers_name", "*amfoter", None),
    ("nomind", "*amuni", ":*amuni/as:hs_ou:masc:pers_name", "*amuni", None),
    ("nomind", "*annib", ":*anni/bas:hs_ou:masc:stem_acc", "*)annib", ":*)anni/bas:hs_ou:masc:stem_acc"),
    ("nomind", "*aqhnai", ":*aqhnai=os:os_h_on:stem_acc", "*aqhnai", None),
    ("nomind", "*asswri", ":*assw/rion:os_ou:neut", "*)asswri", ":*)assw/rion:os_ou:neut"),
    ("nomind", "*eptanom", ":*eptanomi/s:is_idos:fem:suff_acc", "*(eptanom", ":*(eptanomi/s:is_idos:fem:suff_acc"),
    ("nomind", "*ermai", ":*ermai/a:a_hs:fem:stem_acc", "*(ermai", ":*(ermai/a:a_hs:fem:stem_acc"),
    ("nomind", "*erwtik", ":*erwtiko/s:os_h_on:suff_acc", "*)erwtik", ":*)erwtiko/s:os_h_on:suff_acc"),
    ("nomind", "*eu)rut", "*eu\\)rut:*eu\\)rutos:os_ou:masc:sg:pers_name", "*eu)rut", None),
    ("nomind", "*eudwr", "*eu\\dwr:*eu\\/dwros:os_ou:masc:sg:pers_name", "*eudwr", None),
    ("nomind", "*euripid", ":*euripi/dhs:hs_ou:masc:stem_acc", "*euripid", None),
    ("nomind", "*euwnumit", "*euwnumi_t:*euwnumi=tai:h_hs:fem:pl", "*eu)wnumit", "*eu)wnumi_t:*eu)wnumi=tai:h_hs:fem:pl"),
    ("nomind", "*exin", "*exi_n:*exi=nos:os_ou:masc:stem_acc", "*)exin", "*)exi_n:*)exi=nos:os_ou:masc:stem_acc"),
    ("nomind", "*i)ermanik", ":*i)ermaniko/s:os_ou:masc:suff_acc", "*)iermanik", ":*)iermaniko/s:os_ou:masc:suff_acc"),
    ("nomind", "*ia)", ":*)ia/podes:pous_podos:masc", "*ia)", None),
    ("nomind", "*ialussi", ":*ialu/ssios:os_ou:masc", "*)ialussi", ":*)ialu/ssios:os_ou:masc"),
    ("nomind", "*iapet", ":*iapeto/s:os_ou:masc:suff_acc", "*iapet", None),
    ("nomind", "*ierapolit", "*ierapoli_t:*ierapoli/ths:hs_ou:masc:stem_acc", "*(ierapolit", "*(ierapoli_t:*(ierapoli/ths:hs_ou:masc:stem_acc"),
    ("nomind", "*ifikl", ":*i/fiklos:os_ou:masc", "*ifikl", None),
    ("nomind", "*kadousi", "*kadou\\si:*kadou\\sioi:os_ou:masc:pl", "*kadousi", None),
    ("nomind", "*ogxhst", ":*ogxhsto/s:os_ou:masc:suff_acc", "*ogxhst", None),
    ("nomind", "*oixali", ":*oixalieu/s:eus_ews:masc:sg:suff_acc:pers_name", "*oixali", None),
    ("nomind", "*olumpiak", ":*olumpiako/s:os_h_on:suff_acc", "*olumpiak", None),
    ("nomind", "*wrwp", ":*wrwpo/s:os_ou:masc:suff_acc", "*wrwp", None),
    ("nomind", "2*abba", ":a)bba=:indecl", "2*abba", None),
    ("nomind", "2*abba", ":a)bba=:indecl_noun:masc:sg", "2*abba", None),
    ("nomind", "2*erebosde", "*erebo/sde:*erebo/sde:adverb", "2*)erebosde", "*)erebo/sde:*)erebo/sde:adverb"),
    ("nomind", "isodeci", ":isode/cios:os_on", "i)sodeci", ":i)sode/cios:os_on"),
    ("nomind", "isodendr", ":iso/dendros:os_on", "isodendr", None),
    ("nomind", "isodiait", ":isodi/aitos:os_on", "isodiait", None),
    ("nomind", "isodiastat", ":isodia/statos:os_on", "i)sodiastat", ":i)sodia/statos:os_on"),
    ("nomind", "isodoc", ":iso/docos:os_on", "i)sodoc", ":i)so/docos:os_on"),
    ("nomind", "isodom", ":iso/domos:os_on", "i)sodom", ":i)so/domos:os_on"),
    ("nomind", "isodoul", ":iso/doulos:os_on", "i)sodoul", ":i)so/doulos:os_on"),
    ("nomind", "isodrom", ":iso/dromos:os_on", "isodrom", None),
    ("nomind", "o)mbr", ":o/)mbros:os_ou:masc", "o)mbr", None),
    ("nomind", "odel", ":o)belo/s:os_ou:masc:doric:suff_acc", "o)del", ":o)belo/s:os_ou:masc:doric:suff_acc"),
    ("nomind", "optik", ":optiko/s:os_h_on:suff_acc", "optik", None),
    ("nomind", "ufaim", ":ufai/mwn:wn_on", "u(faim", ":u(fai/mwn:wn_on"),
    ("vbind", "1ea)twsan", "ea)/twsan:e)a/w:aw_pr:a_stem:pres:imperat:act:3rd:pl:attic", "1ea)twsan", None),
    ("vbind", "1ememneato", "ememne/ato:mimnh/skw:perfp_vow:plup:mp:3rd:pl:ionic", "1ememneato", None),
    ("vbind", "3isodrom", ":isodrome/w:ew_denom", "3i)sodrom", ":i)sodrome/w:ew_denom"),
    ("vbind", "isodrom", ":isodrome/w:ew_pr:ew_denom", "i)sodrom", ":i)sodrome/w:ew_pr:ew_denom"),
)

# Fields of a compiled ending record.
_TABLE_MAGIC = 44440001
# After the ending: its form, its stem type, its flags, and its domains.
_RECORD_SIZE = 18 + 12 + 21
_DECLENSIONS = {"noun1": 0o10100, "noun2": 0o10200, "noun3": 0o10400}
#: Of the form of a record: its mood, two values of it, and its cases.
_MOOD_BITS = 0b1111 << 3
_INDICATIVE = 1 << 3
_PARTICIPLE = 6 << 3
_CASE_BITS = 0xFF << 17
#: Among its flags, the accent on the stem.
_STEM_ACCENT = 1 << 5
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


def _replace_once(path: str, text: str, error: str, correct: str) -> str:
    """``text`` with ``error``, which it has once, replaced."""
    if text.count(error) != 1:
        raise ValueError(f"{path} does not have {error!r} as expected")
    return text.replace(error, correct)


def _entries_of(text: str) -> dict[str, list[str]]:
    """The entries of a stem index, by key."""
    return {key: entries for key, *entries in (line.split(" ") for line in text.split("\n") if line)}


def _replace_entry(
    name: str, lines: dict[str, list[str]], key: str, entry: str | None, new_key: str, new_entry: str | None,
) -> None:
    """Replace an entry, or add it if ``entry`` is None, or remove it if ``new_entry`` is."""
    if entry is not None:
        entries = lines.get(key, [])
        if entries.count(entry) != 1:
            raise ValueError(f"{name} does not have the entry {key} {entry} as expected")
        entries.remove(entry)
        if not entries:
            del lines[key]
    if new_entry is None:
        return
    entries = lines.get(new_key, [])
    if new_entry in entries:
        raise ValueError(f"{name} already has the entry {new_key} {new_entry}")
    lines[new_key] = sorted([*entries, new_entry])


def _index_text(lines: Mapping[str, list[str]]) -> str:
    """The text of a stem index, in the order of the engine, where an iota
    subscript is an iota. The sort is stable, and leaves the lines of the
    published index where they are."""
    return "\n".join(" ".join([key, *lines[key]]) for key in sorted(lines, key=lambda key: key.replace("|", "i")))


def _move_entries(name: str, text: str, declared: set[str]) -> str:
    """One stem index, with the entries that analysis did not find put in their place."""
    lines = _entries_of(text)
    for index, *change in _MOVED_ENTRIES:
        if index == name:
            _replace_entry(name, lines, *change)
    if name == "nomind":
        for stem_type, records in _MISSPELLED_CLASSES.items():
            for key, lemma in records:
                found = [
                    entry for entry in lines.get(key, [])
                    if entry.split(":")[1] == lemma and (entry.split(":") + [""])[2] not in declared
                ]
                if len(found) != 1:
                    raise ValueError(f"{name} has no single entry of {lemma} without a class")
                stem, _, *keys = found[0].split(":")
                _replace_entry(name, lines, key, found[0], key, ":".join([stem, lemma, stem_type, *keys]))
    return _index_text(lines)


def _correct_unread_entries(files: Mapping[str, bytes], sources: Mapping[str, bytes]) -> dict[str, bytes]:
    """The Greek indices with the entries that analysis did not find."""
    del sources
    corrected = {}
    declared = {line.split()[0] for line in _read(files, "rule_files/stemtypes.table").split("\n") if line.strip()}
    for name in ("nomind", "vbind"):
        path = f"steminds/{name}"
        index = _move_entries(name, _read(files, path), declared)
        corrected[path] = index.encode("latin-1")
        corrected[f"{path}.lindex"] = _index_lines(index)
    for path, error, correct in (
        ("derivs/indices/derivind", *_PERFECT_STEM),
        ("rule_files/derivtypes.table", _DECLARED_TWICE, ""),
    ):
        corrected[path] = _replace_once(path, _read(files, path), error, correct).encode("latin-1")
    return corrected


def _restore_labels(files: Mapping[str, bytes], lost: Iterable[tuple]) -> dict[str, bytes]:
    """The stem indices with the labels that the sources give, and that their entries lack."""
    corrected = {}
    for name in ("nomind", "vbind"):
        path = f"steminds/{name}"
        lines = {key: entries for key, *entries in (line.split(" ") for line in _read(files, path).split("\n"))}
        for index, labels, records in lost:
            if index != name:
                continue
            for key, entry in records:
                entries = lines.get(key, [])
                if entry not in entries:
                    raise ValueError(f"{name} does not have the entry {key} {entry} as expected")
                # Once only: the index may repeat it, or have it with these labels already.
                lines[key] = sorted({*entries, f"{entry}:{labels}"} - {entry})
        text = "\n".join(" ".join([key, *entries]) for key, entries in lines.items())
        corrected[path] = text.encode("latin-1")
        corrected[f"{path}.lindex"] = _index_lines(text)
    return corrected


def _change_entries(files: Mapping[str, bytes], changes: Iterable[tuple]) -> dict[str, bytes]:
    """The stem indices with ``changes`` made: for each one the index, then what ``_replace_entry`` takes."""
    corrected = {}
    for name in ("nomind", "vbind"):
        path = f"steminds/{name}"
        lines = _entries_of(_read(files, path))
        for index, *change in changes:
            if index == name:
                _replace_entry(name, lines, *change)
        text = _index_text(lines)
        corrected[path] = text.encode("latin-1")
        corrected[f"{path}.lindex"] = _index_lines(text)
    return corrected


def _correct_future_perfect(files: Mapping[str, bytes], sources: Mapping[str, bytes]) -> dict[str, bytes]:
    """The endings of the future perfect, where the active participles are indicatives."""
    del sources
    path = "endtables/out/fut_perf.out"
    table = bytearray(files[path])
    width = struct.unpack_from("<I", table, 4)[0]
    for at in range(8, len(table), width + _RECORD_SIZE):
        form = struct.unpack_from("<I", table, at + width)[0]
        # Only a participle has a case.
        if form & _CASE_BITS and form & _MOOD_BITS == _INDICATIVE:
            struct.pack_into("<I", table, at + width, form ^ _INDICATIVE | _PARTICIPLE)
            # Those in -ων and -ον keep the accent of the stem, as in the other tables.
            if table[at:table.index(0, at)] in (b"wn", b"on"):
                flags = struct.unpack_from("<I", table, at + width + 18)[0]
                struct.pack_into("<I", table, at + width + 18, flags | _STEM_ACCENT)
    return {path: bytes(table)}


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
#: (``eLr_eLis``, ``iregg_decl3``, ``c_cis``) or a name that no table has for a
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


#: Classes of the third, fourth and fifth declensions whose table has a
#: nominative without the vocative, which is the same in Latin. The Greek
#: declensions that have a vocative of their own are not here.
_LATIN_VOCATIVES = (
    "0_is", "e_is", "en_inis", "eps_ipis", "eps_ipitis", "es_eLdis", "es_eLi", "es_ei", "es_is", "es_itis",
    "ex_icis", "ex_icis_adj", "ex_igis", "is_eris", "is_idis", "is_is", "is_is_C", "ma_matis", "o_eLnis",
    "o_inis", "o_onis", "s_dis", "s_nis", "s_tis", "s_tis_adj", "tas_tatis", "us_us", "x_cis", "x_gis",
)
#: The other endings to leave out (``-``) and to add (``+``), by class, in the
#: notation of ``endtables/source``.
_LATIN_ENDINGS = {
    # The future imperative of the passive, which the tables do not have.
    "conj1": ("+a_tor fut imperat pass 2nd sg", "+a_tor fut imperat pass 3rd sg", "+antor fut imperat pass 3rd pl"),
    "conj2": ("+e_tor fut imperat pass 2nd sg", "+e_tor fut imperat pass 3rd sg", "+entor fut imperat pass 3rd pl"),
    "conj3": (
        "+itor fut imperat pass 2nd sg", "+itor fut imperat pass 3rd sg", "+untor fut imperat pass 3rd pl",
        # tegiotote, tegitunto: the table has the right forms, tegitote and tegunto, too.
        "-io_to_te fut imperat act 2nd pl", "-itunto_ fut imperat act 3rd pl",
    ),
    "conj3_io": ("+itor fut imperat pass 2nd sg", "+itor fut imperat pass 3rd sg", "+iuntor fut imperat pass 3rd pl"),
    "conj4": (
        "+i_tor fut imperat pass 2nd sg", "+i_tor fut imperat pass 3rd sg", "+iuntor fut imperat pass 3rd pl",
        # audire, not audiere.
        "-iere pres ind pass 2nd sg", "+i_re pres ind pass 2nd sg",
        "-iere pres imperat pass 2nd sg", "+i_re pres imperat pass 2nd sg",
    ),
    # A misspelled tense (plub); the same endings are there as pluperfects.
    "evperf": (
        "-e_ssem subj act 1st sg", "-e_sse_s subj act 2nd sg", "-e_sset subj act 3rd sg",
        "-e_sse_mus subj act 1st pl", "-e_sse_tis subj act 2nd pl", "-e_ssent subj act 3rd pl",
    ),
    # The supine is an accusative, and an ablative.
    "pp4": (
        "-um supine neut nom sg", "+um supine neut acc sg", "-u_ supine neut dat sg", "+u_ supine neut abl sg",
    ),
    # The accusative of a neuter is its nominative: poema, cornu, rete.
    "ma_matis": ("-ma nom/voc sg", "+ma nom/voc/acc sg"),
    "is_is_C": ("-e neut nom/voc sg", "+e neut nom/voc/acc sg"),
    # manu, cornu are datives too.
    "us_us": ("-u neut nom/voc sg", "+u neut nom/voc/acc sg", "+u_ dat sg"),
    # acris, celebris, not acis, celebis.
    "er_ris_re": ("-is masc fem nom/voc sg", "+ris masc fem nom/voc sg"),
    # Adjectives of one ending: audaci, audacia, audacium, not audaca.
    "ax_adj": ("-a_ca neut nom/voc/acc pl", "+a_cia neut nom/voc/acc pl", "+a_cium gen pl", "+a_ci_ abl sg", "+a_ci_s masc fem acc pl"),
    "ix_adj": ("-i_ca neut nom/voc/acc pl", "+i_cia neut nom/voc/acc pl", "+i_cium gen pl", "+i_ci_ abl sg", "+i_ci_s masc fem acc pl"),
    "ox_adj": ("-o_ca neut nom/voc/acc pl", "+o_cia neut nom/voc/acc pl", "+o_cium gen pl", "+o_ci_ abl sg", "+o_ci_s masc fem acc pl"),
    "0_adj3": ("+i_ masc fem neut abl sg",),
    # A misspelled case (able).
    "ex_icis_adj": ("-ice masc fem neut sg", "+ice masc fem neut abl sg", "+ici_ masc fem neut abl sg", "+ex neut acc sg"),
}
_LATIN_VOICES = {"act": 1, "pass": 4}
_LATIN_MOODS = {"ind": 1, "subj": 2, "imperat": 4, "supine": 8}
_LATIN_TENSES = {"pres": 1, "fut": 3}
_PERSONS = {"1st": 1, "2nd": 2, "3rd": 4}
_VOCATIVE_SINGULAR = 1 << 14 | 16 << 17
_CASE_MASK = 63 << 17
_DEGREE_MASK = 3 << 23
_SUPERLATIVE = 2 << 23
_NEUTER = 4 << 25
#: Where the stem type ends, in the fields that follow the form of a record.
_STEM_TYPE_END = 10


def _latin_form(keys: list[str]) -> int:
    """The morphology of an ending record, as ``buildend -L`` encodes it."""
    return (
        _bits(keys, _LATIN_VOICES) | _bits(keys, _LATIN_MOODS) << 3 | _bits(keys, _LATIN_TENSES) << 7
        | _bits(keys, _PERSONS) << 11 | _bits(keys, _NUMBERS) << 14 | _bits(keys, _LATIN_CASES) << 17
        | _bits(keys, _GENDERS) << 25
    )


def _ending_table(table: bytes) -> tuple[int, list[tuple[str, int, bytes]]]:
    """The width of an ending table, and its records: the ending, its form and
    the other fields."""
    width = struct.unpack_from("<I", table, 4)[0]
    size = width + _RECORD_SIZE
    return width, [
        (
            table[at:table.index(b"\0", at)].decode("latin-1"),
            struct.unpack_from("<I", table, at + width)[0],
            table[at + width + 4:at + size],
        )
        for at in range(8, len(table), size)
    ]


def _correct_latin_table(
    name: str, records: list[tuple[str, int, bytes]], superlatives: list[tuple[str, int, bytes]]
) -> list[tuple[str, int, bytes]]:
    """The records of one ending table, corrected."""
    if name == "er_ris_re":
        # acerrima was masculine and neuter, and acerrimus feminine: take the
        # endings of the regular superlative, levissimus, with their genders.
        own = records[0][2][:_STEM_TYPE_END]
        records = [record for record in records if not record[0].startswith("err")] + [
            ("err" + ending[3:], form, own + rest[_STEM_TYPE_END:])
            for ending, form, rest in superlatives if re.match(r"iss[iu]m(?!e_)", ending)
        ]
    corrected = []
    for ending, form, rest in records:
        if form & (_CASE_MASK | 7 << 14) == _VOCATIVE_SINGULAR and ending.endswith("e"):
            # The vocative in -e of the second declension is not of a neuter.
            if form & 15 << 25 == _NEUTER:
                continue
            if not form & 15 << 25:
                form |= 3 << 25
                if (ending, form, rest) in records:
                    continue
            form &= ~_NEUTER
        elif form & _DEGREE_MASK == _SUPERLATIVE:
            # sanctissime, and not sanctissimus.
            if ending.endswith("imus"):
                form &= ~(16 << 17)
        elif name in _LATIN_VOCATIVES and form & _CASE_MASK == 1 << 17:
            form |= 16 << 17
        corrected.append((ending, form, rest))
    for edit in _LATIN_ENDINGS.get(name, ()):
        ending, *keys = edit[1:].split(" ")
        form = _latin_form(keys)
        if edit[0] == "+":
            corrected.append((ending, form, min(rest for _, _, rest in corrected)))
            continue
        found = [number for number, record in enumerate(corrected) if record[:2] == (ending, form)]
        if not found:
            raise ValueError(f"the table of {name} does not have the ending {edit[1:]}")
        for number in reversed(found):
            del corrected[number]
    return corrected


def _replace_endings(text: str, changed: Mapping[str, tuple[set[str], set[str]]]) -> str:
    """The index of the endings, with the classes that each one has in the
    corrected tables. ``changed`` gives, by class, its endings before and after."""
    index = {line.split()[0]: set(line.split()[1:]) for line in text.split("\n") if line.strip()}
    for name, (before, after) in changed.items():
        for ending in before - after:
            index[ending].discard(name)
        for ending in after - before:
            index.setdefault(ending, set()).add(name)
    return "".join(f"{' '.join([ending, *sorted(index[ending])])}\n" for ending in sorted(index) if index[ending])


def _correct_latin_endings(files: Mapping[str, bytes], sources: Mapping[str, bytes]) -> dict[str, bytes]:
    """The Latin ending tables with the errors of their sources corrected, and
    the indices of their endings."""
    del sources
    prefix = "endtables/out/"
    superlatives = _ending_table(files[f"{prefix}is_e.out"])[1]
    written: dict[str, bytes] = {}
    changed: dict[str, dict[str, tuple[set[str], set[str]]]] = {"nendind": {}, "vbendind": {}}
    for path in sorted(path for path in files if path.startswith(prefix) and path.endswith(".out")):
        name = path[len(prefix):-len(".out")]
        width, records = _ending_table(files[path])
        corrected = _correct_latin_table(name, records, superlatives)
        if corrected == records:
            continue
        corrected.sort(key=lambda record: record[0])
        width = max(width, *(len(ending) + 1 for ending, _, _ in corrected))
        written[path] = struct.pack("<II", _TABLE_MAGIC, width) + b"".join(
            ending.encode("latin-1").ljust(width, b"\0") + struct.pack("<I", form) + rest for ending, form, rest in corrected
        )
        kind = "vbendind" if re.fullmatch(r"conj\w+|\wvperf|perfstem|pp4", name) else "nendind"
        changed[kind][name] = tuple({re.sub("[_^]", "", ending) for ending, _, _ in side} for side in (records, corrected))
    for kind, tables in changed.items():
        path = f"endtables/indices/{kind}"
        written[path] = _replace_endings(_read(files, path), tables).encode("latin-1")
    return written


#: Labels of the Latin verb index to correct wherever they are: the entries that
#: have them, what is wrong, and what it should be.
_LATIN_LABELS = (
    # ferrem is a subjunctive, like amarem, and fiebam and inquiebat are
    # imperfects, like amabam.
    (r":(?:fero|aufero|refero):irreg_pp1:imperf:(?:act|pass):", ":imperf:", ":imperf:subj:"),
    (r":(?:fio|inquam):irreg_pp1:(?:ind|subj):act:", ":irreg_pp1:", ":irreg_pp1:imperf:"),
)
#: Entries of the Latin stem indices that give forms that do not exist.
_LATIN_FALSE_ENTRIES = {
    "nomind": (
        r":nu_movable",  # quasin: the nu of Greek
        r"^:dispergo:adverb$",  # a verb, whose article was misread
        r"^:nascor:us_i:",  # natus is its participle
        r":tribunal:is_is:",  # replaced below
    ),
    "vbind": (
        r":nu_movable",
        r":(?:fero|aufero|refero):conj3:imperf:subj$",  # ferreretur
        r"^re_tro:retroeo:ire_vb$",  # retroivi, not retrovi
        r"/ityp:",  # a mark of the dictionary in place of a stem
        r":(?:rapio|pello):perfstem:no_comp$",  # rapti, pepulsi: the perfects are rapui and pepuli
    ),
}
#: Other entries of the Latin stem indices: the index, the key of the line, the
#: entry or ``None`` to add one, and what it should be.
_LATIN_ENTRIES = (
    ("vbind", "1ite", "i_te:eo#1:irreg_pp1:pres:imperat:act:2nd:sg", "i_te:eo#1:irreg_pp1:pres:imperat:act:2nd:pl"),
    ("vbind", "1ferre", None, ":fero:irreg_pp1:pres:ind:pass:2nd:sg"),
    ("vbind", "1auferre", None, ":aufero:irreg_pp1:pres:ind:pass:2nd:sg"),
    ("vbind", "1referre", None, ":refero:irreg_pp1:pres:ind:pass:2nd:sg"),
    # Records whose class the data misspell, or whose tag is wrong.
    ("vbind", "enec", "e_nec:eneco:are_vb", None),
    ("vbind", "3enec", None, "e_nec:eneco:are_vb"),
    ("vbind", "explicu", None, ":explico:perfstem"),
    ("vbind", "necat", "neca_t:neco:no_comp", "neca_t:neco:pp4:no_comp"),
    ("vbind", "sil", ":salio#2:ire_vb:comp_only", None),
    ("vbind", "3sil", None, ":salio#2:ire_vb:comp_only"),
    ("vbind", "subrept", ":surripio", ":surripio:pp4"),
    ("vbind", "nat", None, "na_t:nascor:pp4"),
    ("vbind", "gnat", None, "gna_t:nascor:pp4"),
    # Words that only the list of compound verbs named (a-liquo, a-reno, pro-cero).
    ("nomind", "2aliquando", None, "aliquando_:aliquando:adverb"),
    ("nomind", "aren", None, "are_n:arena:a_ae:fem"),
    ("nomind", "concolor", None, ":concolor:0_adj3"),
    ("nomind", "discolor", None, ":discolor:0_adj3"),
    ("nomind", "2decies", None, "decie_s:decies:adverb"),
    ("nomind", "2deforis", None, "defori_s:deforis:adverb"),
    ("nomind", "2ador", None, ":ador:irreg_nom3:neut:nom/voc/acc:sg"),
    ("nomind", "alig", None, "a_lig:aliger:er_era_erum"),
    ("nomind", "astrig", None, ":astriger:er_era_erum"),
    ("nomind", "circuit", None, ":circuitor:or_oLris:masc"),
    ("nomind", "conflat", None, "confla_t:conflator:or_oLris:masc"),
    ("nomind", "devors", None, "de_vors:devorsor:or_oLris:masc"),
    ("nomind", "procer", None, ":proceres:0_is:masc:pl"),
    ("nomind", "coen", None, ":cena:a_ae:fem"),
    ("nomind", "2vi", None, "vi_:vis:irreg_nom3:fem:abl:sg"),
    ("nomind", "2vis", "vi_s:vis:irreg_nom3:fem:nom:sg", "vi_s:vis:irreg_nom3:fem:nom/voc:sg"),
    ("nomind", "2pedium", ":pes:irreg_nom3:masc:gen:pl", None),
    ("nomind", "2pedum", None, ":pes:irreg_nom3:masc:gen:pl"),
    ("nomind", "2pede", None, ":pes:irreg_nom3:masc:abl:sg"),
    ("nomind", "2os", "o_s:os#1:irreg_nom3:neut", "o_s:os#1:irreg_nom3:neut:nom/voc/acc:sg"),
    ("nomind", "2ossia", ":os#2:irreg_nom3:neut:nom/voc/acc:pl", None),
    ("nomind", "2ossa", None, ":os#2:irreg_nom3:neut:nom/voc/acc:pl"),
    ("nomind", "2osse", None, ":os#2:irreg_nom3:neut:abl:sg"),
    ("nomind", "2utrum", ":uter:irreg_adj1:neut:nom/voc:sg", ":uter:irreg_adj1:neut:nom/voc/acc:sg"),
    ("nomind", "2alterutrum", ":alteruter:irreg_adj1:neut:nom/voc:sg", ":alteruter:irreg_adj1:neut:nom/voc/acc:sg"),
    ("nomind", "2eidem", None, "ei_dem:idem:pron3:masc/fem/neut:dat:sg"),
    ("nomind", "2eodem", "eo_dem:idem:pron3:masc/fem/neut:dat:sg", None),
    ("nomind", "2iisdem", None, "ii_sdem:idem:pron3:masc/fem/neut:abl:pl"),
    ("nomind", "2isdem", None, "i_sdem:idem:pron3:masc/fem/neut:abl:pl"),
    # Names where an entity of the dictionary took the place of a letter.
    ("nomind", "Cu&sect;rt", ":Cu&sect;rtius:ius_i:masc:pers_name", None),
    ("nomind", "Curt", None, ":Curtius:ius_i:masc:pers_name"),
    ("nomind", "L&auml;niv", ":Lanuvium:ius_i:neut", None),
    ("nomind", "Laniv", None, "La_niv:Lanuvium:ius_i:neut"),
    ("nomind", "Philome&sect;l", ":Philome&sect;lus:us_i:masc:pers_name", None),
    ("nomind", "Philomu&sect;s", ":Philomu&sect;sus:us_i:masc:pers_name", None),
    ("nomind", "Philomus", None, ":Philomusus:us_i:masc:pers_name"),
)
#: The compounds of *eo* that have the endings of *audio* in the index. Their
#: forms are those of *eo*, which the list of compounds gives them; only the
#: imperfect *rediebam* and the future *rediam* are those of *audio*, in late
#: texts.
_LATIN_EO = re.compile(r"^(\S*:(?:ante|inter|intro|prae|prod|red|retro|sub)eo:conj4)(?::ire_vb)?$")
#: *prodero*, *proderis*... are forms of *prosum*, and not whole words.
_LATIN_WHOLE_VERBS = r"^(\S*:prosum):(fut:ind:act:)"
#: Neuters in *-al* and *-ar* that do not decline as *animal*, *animalia*.
_LATIN_SHORT_NEUTERS = frozenset({"baccar", "hyphear", "laccar", "nectar"})


def _correct_latin_records(files: Mapping[str, bytes], sources: Mapping[str, bytes]) -> dict[str, bytes]:
    """The Latin stem indices with the wrong records of the lists above corrected."""
    del sources
    written = {}
    for name in ("nomind", "vbind"):
        text = _read(files, f"steminds/{name}")
        index = {line.split(" ", 1)[0]: line.split(" ")[1:] for line in text.split("\n") if line}
        false = re.compile("|".join(_LATIN_FALSE_ENTRIES[name]))
        for key in list(index):
            kept = [entry for entry in index[key] if not false.search(entry)]
            if name == "vbind":
                for pattern, error, correct in _LATIN_LABELS:
                    kept = [entry.replace(error, correct) if re.search(pattern, entry) else entry for entry in kept]
                for entry in [entry for entry in kept if _LATIN_EO.search(entry)]:
                    late = _LATIN_EO.sub(r"\1", entry)
                    kept.remove(entry)
                    kept += [f"{late}:imperf:ind:late", f"{late}:fut:ind:late"]
                if key.startswith("2"):
                    whole = [entry for entry in kept if re.search(_LATIN_WHOLE_VERBS, entry)]
                    kept = [entry for entry in kept if entry not in whole]
                    if whole:
                        index.setdefault("1" + key[1:], []).extend(
                            re.sub(_LATIN_WHOLE_VERBS, r"\1:irreg_pp1:\2", entry) for entry in whole
                        )
            elif re.search("a[lr]$", key) and key not in _LATIN_SHORT_NEUTERS:
                for entry in [entry for entry in kept if entry.endswith(":0_is:neut")]:
                    stem, lemma, *_ = entry.split(":")
                    long = re.sub("a([lr])$", r"a_\1", stem or key)
                    kept.remove(entry)
                    kept += [f"{entry}:nom/voc/acc:sg", f"{long}:{lemma}:e_is:neut:gen:abl/dat:sg", f"{long}:{lemma}:e_is:neut:pl"]
            index[key] = kept
        for _, key, error, correct in (entry for entry in _LATIN_ENTRIES if entry[0] == name):
            entries = index.setdefault(key, [])
            if error is not None:
                if entries.count(error) != 1:
                    raise ValueError(f"{name} does not have the entry {error} as expected")
                entries.remove(error)
            if correct is not None:
                if correct in entries:
                    raise ValueError(f"{name} already has the entry {correct}")
                entries.append(correct)
        stems = "\n".join(" ".join([key, *sorted(set(index[key]))]) for key in sorted(index) if index[key])
        stems += text[len(text.rstrip("\n")):]
        written[f"steminds/{name}"] = stems.encode("latin-1")
        written[f"steminds/{name}.lindex"] = _index_lines(stems)
    return written


#: Preverbs of the list of compound verbs that analysis does not look for: it
#: takes red-, prod- and op- for re-, pro- and ob-.
_LATIN_PREVERBS = {"red": "re", "prod": "pro", "op": "ob"}
#: Endings by which the dictionaries cite a verb (affero, affor, absum,
#: distaedet, depotitur, perodi, exrogare).
_LATIN_CITED = re.compile(r"(?:o|or|m|t|tur|i|re)(?:#[0-9])?\Z")
#: Names of the list with such an ending that are no verbs.
_LATIN_NOT_VERBS = frozenset({
    "ador", "aliquando", "autor", "circuitor", "concolor", "conflator", "devorsor", "discolor", "extremo",
    "immerito", "imparentem", "improviso", "incomitem", "intercisi", "intestato", "permulto", "semet", "supervacuo",
})
#: Verbs that the list names by a word of another kind, or by one of their forms, and keys
#: without the number that the index gives the simple verb: analysis looks for ``ex-edo#1``.
#: The keys of *adedo*, *obedo* and *subedo* stay without it: their name would also go to
#: *adest*, *obesse*, *subesse*, which are forms of *adsum*, *obsum*, *subsum*.
_LATIN_VERB_NAMES = {
    "amb-edo ambedo": "amb-edo#1 ambedo",
    "ex-edo exedo": "ex-edo#1 exedo",
    "inter-fundo interfundo": "inter-fundo#1 interfundo",
    "de-sponso desponsor": "de-sponso desponso",
    "per-opto peroptato": "per-opto peropto",
    "pro-cito#2 procitant": "pro-cito#2 procito",
    "trans-ito transitor": "trans-ito transito",
}
#: Second names of a verb, of which the search would give one at random. ``re-verto``
#: keeps both of its names, since both are in use: the search gives the first, reverto,
#: and generation knows revorto too.
_LATIN_SECOND_NAMES = frozenset({
    "ad-nasco adnascor", "ad-nasco annascor", "ad-nascor adnascor", "ex-edo exesto",
    "per-taedeo pertaedeo", "pro-cito#2 procitare", "se-pio sepio", "super-gradior supergradior",
})


def _correct_latin_compounds(files: Mapping[str, bytes], sources: Mapping[str, bytes]) -> dict[str, bytes]:
    """The Latin list of compound verbs: in order, as the binary search of the
    engine needs it, with the preverbs that the engine looks for, one name for
    each key, and without the names that are no verbs (*senator* as ``se-nato``)."""
    del sources
    lemmas: dict[str, set[str]] = {}
    for name in ("nomind", "vbind"):
        lemmas[name] = {
            re.sub("[_^-]", "", entry.split(":")[1])
            for line in _read(files, f"steminds/{name}").split("\n") for entry in line.split(" ")[1:] if ":" in entry
        }
    path = "stemsrc/vbs.cmp.ml"
    # retroeo was in the index with the endings of audio, and comedo as con-edo: neither is in the list.
    kept = {"con-edo#1 comedo", "retro-eo#1 retroeo"}
    for line in _read(files, path).split("\n"):
        if not line.strip() or line.startswith("#"):
            continue
        key, name = (line := " ".join(line.split())).split(" ")
        renamed = _LATIN_VERB_NAMES.get(line)
        if renamed:
            kept.add(renamed)
            continue
        plain = re.sub("[_^-]", "", name)
        cited = plain not in lemmas["nomind"] and plain not in _LATIN_NOT_VERBS and _LATIN_CITED.search(plain)
        if line in _LATIN_SECOND_NAMES or not (plain in lemmas["vbind"] or cited):
            continue
        preverb, hyphen, verb = key.partition("-")
        kept.add(f"{_LATIN_PREVERBS.get(preverb, preverb)}{hyphen}{verb} {name}")
    lines = "\n".join(sorted(kept)) + "\n"
    return {path: lines.encode("latin-1")}


#: Greek names in -as that the Latin source gives the Greek class ``hs_ou``: they are
#: declined as Protagoras, in ``as_ae``. The stem of each one, for men, then for the others.
_LATIN_NAMES_IN_AS = {
    "masc:pers_name": (
        "Amelesagor", "Antagor", "Aristagor", "Chrysolor", "Crinagor", "Damagor", "Demagor", "Evagor", "Gor",
        "Gregor", "Harpocr", "Heragor", "Hippagor", "Isagor", "Ischagor", "Lagor", "Laogor", "Leogor",
        "Molpagor", "Nicagor", "Orthagor", "Pausir", "Peithagor", "Pter", "Saur", "Scir", "Stesagor", "Syadr",
        "Themistagor", "Timagor", "Zonar",
    ),
    "masc": (
        "Athyr", "Babr", "Baphyr", "Buphr", "Carcor", "Chabor", "Chrysocer", "Dar", "Dyr", "Evor", "Locr",
        "Macar", "Magor", "Mysocar", "Ochr", "Oenobar", "Omir", "Ottorocorr", "Parachoatr", "Pr", "Pydar",
        "Saocor", "Scyr", "Tamyr", "Tarsur", "Tharr",
    ),
}
#: Other Latin entries that analysis never finds, or finds under another headword: the
#: index, the key and the entry, or None to add one, then what they should be, or None.
_LATIN_UNREAD = (
    ("nomind", "Adiator", ":Adiatorix:masc", "Adiatori", ":Adiatorix:x_gis:masc"),
    ("nomind", "Ilerg", ":Ilerges", "Ilerg", ":Ilerges:es_eLtis:masc/fem/neut"),
    ("nomind", "Libert", ":Libertas:fem", "Liber", "Li_ber:Libertas:tas_tatis:fem"),
    ("nomind", "progen", "pro_gen:progener:masc", "progener", "pro_gener:progener:0_i:masc"),
    ("nomind", "nostras", ":nostras:irreg_adj3:masc/fem:nom:sg", "2nostras", ":nostras:irreg_adj3:masc/fem:nom:sg"),
    ("nomind", "sii", ":sion#1:irreg_nom2:neut:gen:sg", "2sii", ":sion#1:irreg_nom2:neut:gen:sg"),
    ("nomind", "sio", ":sion#1:irreg_nom2:neut:abl/dat:sg", "2sio", ":sion#1:irreg_nom2:neut:abl/dat:sg"),
    ("nomind", "sion", ":sion#1:irreg_nom2:neut:nom/voc/acc:sg", "2sion", ":sion#1:irreg_nom2:neut:nom/voc/acc:sg"),
    ("vbind", "2licenter", ":licet:adverb", "2licenter", None),
    ("nomind", "2licenter", None, "2licenter", ":licet:adverb"),
    ("vbind", "2quia", ":quia:conj", "2quia", None),
    ("nomind", "Herbes", ":Hegeas:us_i:masc:geog_name", "Herbes", ":Herbesus:us_i:masc:geog_name"),
    ("nomind", "Herbess", ":Hegeas:us_i:masc:geog_name", "Herbess", ":Herbesus:us_i:masc:geog_name"),
    ("nomind", "Herbesus", ":Hegeas", "Herbesus", None),
    ("nomind", "Arista.ret", ":Arista.rete:e_es:fem:pers_name", "Aristaret", ":Aristarete:e_es:fem:pers_name"),
    ("nomind", "L.jun", ":L.junius:ius_i:masc:pers_name", "L.jun", None),
    ("nomind", "Sex.aurel", ":Sex.aurelius:ius_i:masc:pers_name", "Sex.aurel", None),
    ("vbind", "1faxo", ":facio:perfstem:perf:ind:act:1st:sg", "1faxo", ":facio:perfstem:futperf:ind:act:1st:sg"),
)
#: Latin entries that lack a label which their source gives them, as ``_LOST_LABELS``.
_LATIN_LOST_LABELS = (
    ("nomind", "masc/fem/neut", (
        ("compo", ":compos:s_tis"), ("inson", ":insons:s_tis"), ("son", ":sons:s_tis"), ("tru", ":trux:x_cis"),
        ("perpe", ":perpes:s_tis"), ("inop", ":inops:s_is"), ("perno", ":pernox:x_ctis"),
        ("impar", ":impar:0_is"), ("inpar", ":impar:0_is"), ("div", "di_v:dives:es_itis"),
        ("Priverna", "Pri_verna_:Privernates:s_tis"), ("Priuerna", "Pri_uerna_:Privernates:s_tis"),
        ("anc", ":anceps:eps_ipitis"),
    )),
    ("nomind", "masc", (
        ("canc", ":cancer:er_ri"), ("Hercul", ":Hercules:es_is:nom"),
    )),
    ("nomind", "fem", (
        ("li", "li_:lis:s_tis"),
    )),
    ("nomind", "fem:neut", (
        ("2quaquam", "qua_quam:quisquam:indef:abl:sg"),
    )),
    ("nomind", "pers_name", (
        ("Euct", ":Euctus:us_i:masc"),
    )),
    ("nomind", "poetic", (
        ("2divom", "di_vom:deus:irreg_nom2:masc:gen:pl"),
    )),
    ("vbind", "syncope", (
        ("1isse", "i_sse:eo#1:irreg_pp2:perf:inf:act"),
        ("1deperisse", "de_peri_sse:depereo:irreg_pp2:perf:inf:act"),
        ("1disperisse", "disperi_sse:dispereo:irreg_pp2:perf:inf:act"),
    )),
)

#: Three nouns with the long vowel of their nominative in all their cases: *abies*, *abietis*,
#: whose *e* is short in the verse and in the dictionaries. As ``_LATIN_UNREAD``.
_LATIN_SHORT_CASES = (
    ("nomind", "abie", "abie_:abies:s_tis:fem", "abie", "abie_:abies:s_tis:fem:nom/voc:sg"),
    ("nomind", "abie", None, "abie", ":abies:s_tis:fem:gen:acc:abl/dat:sg"),
    ("nomind", "abie", None, "abie", ":abies:s_tis:fem:pl"),
    # Its source has <gen>m.</gen>, and the nominative of its class has no quantity.
    ("nomind", "ari", ":aries:es_eLtis:fem", "arie", "arie_:aries:s_tis:masc:nom/voc:sg"),
    ("nomind", "arie", None, "arie", ":aries:s_tis:masc:gen:acc:abl/dat:sg"),
    ("nomind", "arie", None, "arie", ":aries:s_tis:masc:pl"),
    ("nomind", "parie", "parie_:paries:s_tis:masc", "parie", "parie_:paries:s_tis:masc:nom/voc:sg"),
    ("nomind", "parie", None, "parie", ":paries:s_tis:masc:gen:acc:abl/dat:sg"),
    ("nomind", "parie", None, "parie", ":paries:s_tis:masc:pl"),
)


def _correct_latin_unread(files: Mapping[str, bytes], sources: Mapping[str, bytes]) -> dict[str, bytes]:
    """The Latin indices with the entries that analysis did not find."""
    del sources
    names = [
        ("nomind", stem, f":{stem}as:{keys}", stem, f":{stem}as:as_ae:{keys}")
        for keys, stems in _LATIN_NAMES_IN_AS.items() for stem in stems
    ]
    return _change_entries(files, [*names, *_LATIN_UNREAD])


#: The rules by the name that the receipts give them. A dataset applies those
#: that it names, in order; each one reads the files as the others left them, by
#: path relative to the stemlib of the language, and gives those that it changes
#: or adds.
RULES = {
    "undeclared-classes": _declare_missing_classes,
    "compound-verbs": _correct_compound_verbs,
    "mislabeled-records": _correct_labels,
    "unread-entries": _correct_unread_entries,
    "lost-labels": lambda files, sources: _restore_labels(files, _LOST_LABELS),
    "wrong-headwords": lambda files, sources: _change_entries(files, _WRONG_HEADWORDS),
    "future-perfect-participles": _correct_future_perfect,
    "latin-classes-without-endings": _complete_latin_classes,
    "latin-unknown-classes": _correct_latin_classes,
    "latin-mislabeled-records": _correct_latin_labels,
    "latin-empty-stem": _index_empty_stem,
    "latin-ending-tables": _correct_latin_endings,
    "latin-wrong-records": _correct_latin_records,
    "latin-compound-verbs": _correct_latin_compounds,
    "latin-unread-entries": _correct_latin_unread,
    "latin-lost-labels": lambda files, sources: _restore_labels(files, _LATIN_LOST_LABELS),
    "latin-short-cases": lambda files, sources: _change_entries(files, _LATIN_SHORT_CASES),
}

__all__ = ["RULES"]
