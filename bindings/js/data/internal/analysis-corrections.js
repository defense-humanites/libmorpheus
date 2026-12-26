// SPDX-License-Identifier: AGPL-3.0-or-later
//
// The corrections applied to the analysis data of a dataset when it is
// acquired (docs/analysis-data-corrections.md). They are rules and a few
// entries: the files that they need are read from the verified archive, and the
// digests of the files that they write are pinned in data-manifest.js. The
// Python package applies the same rules (_corrections.py), checked against the
// same digests.

import { createHash } from "node:crypto";

/**
 * The inflection classes that Greek records use and that `stemtypes.table`
 * does not declare, with their number and declension. The numbers are those
 * that Alpheios gave them in August 2026.
 */
const CLASSES = {
  as_a: ["05", "noun1"],
  hs_h: ["076", "noun1"],
  aCs_a: ["077", "noun1"],
  i_iou: ["06", "noun2"],
  wCs_w: ["076", "noun3"],
  wn_nos_irr: ["077", "noun3"],
};
const NAMES = Object.keys(CLASSES);

/**
 * Entries of the stem indices with an error: the index, the key of the line,
 * the entry, and what it should be.
 */
const ENTRIES = [
  // The Attic genitive plural of ναῦς has a circumflex.
  ["nomind", "2newn", "new/n:nau=s:irreg_decl3:gen:pl:attic", "new=n:nau=s:irreg_decl3:gen:pl:attic"],
  // The stem of καυχός is filed under χαλκός.
  ["nomind", "kaux", ":xalko/s:os_ou:masc:suff_acc", ":kauxo/s:os_ou:masc:suff_acc"],
  // Forms that are not enclitic. ἄττα is the Attic one, and ἄσσα that of the epic.
  ["nomind", "2a)ssa", "a)/ssa:tis:indef:neut:nom/acc:pl:epic:enclitic", "a)/ssa:tis:indef:neut:nom/acc:pl:epic"],
  ["nomind", "2a)tta", "a)/tta:tis:indef:neut:nom/acc:pl:epic:enclitic", "a)/tta:tis:indef:neut:nom/acc:pl:attic"],
  ["vbind", "1e)asi", "e)a_si:ei)mi/:irreg_mi:pres:ind:act:3rd:pl:epic:enclitic", "e)/a_si:ei)mi/:irreg_mi:pres:ind:act:3rd:pl:epic"],
  ["vbind", "1e)asin", "e)a_sin:ei)mi/:irreg_mi:pres:ind:act:3rd:pl:epic:enclitic:nu_movable", "e)/a_sin:ei)mi/:irreg_mi:pres:ind:act:3rd:pl:epic:nu_movable"],
];

/** Lines of the list of compound verbs whose key misspells the simple verb. */
const COMPOUND_SPELLINGS = {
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
};

/**
 * Lines of the same list that give a second name to a key. The search never
 * returned them, but for ἐγξύω and συνεκβοηθέω: it gave these two in place of
 * ἐγξέω and συνεκβοάω, which the key means. And two lines that it did not find,
 * each of which would give its name a second, wrong paradigm: one has κατα-
 * twice, and the other is a verb in -όω.
 */
const COMPOUNDS_LEFT_OUT = new Set([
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
]);

/**
 * Greek entries that analysis never finds, or that no ending joins, with what
 * they should be. First, those whose class the source misspells, so that the
 * indexer dropped it: the class that is meant, then the key and the lemma of
 * each entry.
 */
const MISSPELLED_CLASSES = {
  gc_gos: [
    ["a)lalu", "a)la/lugc"], ["a)maru", "a)ma/rugc"], ["a)stli", "a)/stligc"],
    ["baqusmhri", "baqusmh=rigc"], ["baqusphlu", "baqusph=lugc"], ["bdellolaru", "bdellola/rugc"],
    ["e)risalpi", "e)risa/lpigc"], ["e)usmhri", "e)usmh=rigc"], ["fausi", "fau=sigc"],
    ["fwti", "fw=tigc"], ["h(dufaru", "h(dufa/rugc"], ["i)li", "i)=ligc"],
    ["kusti", "ku/stigc"], ["melirraqami", "melirraqa/migc"], ["mhri", "mh=rigc"],
    ["o)stli", "o)/stligc"], ["pantofaru", "pantofa/rugc"], ["polurraqami", "polurraqa/migc"],
    ["polustrofali", "polustro/faligc"], ["puli", "pu/ligc"], ["smhri", "smh=rigc"],
    ["taxustrofali", "taxustrofa/ligc"], ["yalti", "ya/ltigc"], ["yafi", "ya=figc"],
  ],
  hs_ou: [["*)ampelid", "*)ampeli/dhs"]],
  s_dos: [["*)oresqa", "*)/oresqas"]],
  wn_onos: [["*sill", "*si/llwn"]],
  os_h_on: [["*skelmi", "*ske/lmios"], ["xalki", "xa/lkeos"]],
  h_hs: [["metallourgi", "metallourgi/a"]],
  ws_wn: [["monoker", "mono/kerws"]],
};
/**
 * The other ones: the index, the key and the entry, or null to add one, then
 * the key and the entry that take its place, or null to leave it out.
 */
const MOVED_ENTRIES = [
  // A Greek alpha in the key, which also hid the five lines after it.
  ["nomind", "2*xo\u00ce\u00b1s", "*xo\u00ce\u00b1=s:*xo/es:irreg_decl3:masc:acc:pl", "2*xoas", "*xoa=s:*xo/es:irreg_decl3:masc:acc:pl"],
  // Classes whose stem meets the ending elsewhere. The other cases of Τυφῶν have
  // an entry of their own.
  ["nomind", "*)anigri", ":*)anigria/des:fem:pl:pers_name", "*)anigria", ":*)anigria/des:s_dos:fem:pl:pers_name:stem_acc"],
  ["nomind", "*fugamo", ":*fugamou/s:masc:suff_acc", "*fugam", ":*fugamou/s:oeis_oentos:masc:suff_acc"],
  ["nomind", "*tuf", ":*tufw=n:masc", "*tufw", "*tufw=:*tufw=n:n_nos:masc:nom/voc:sg"],
  ["nomind", "a)glao", ":a)glao/pais", "a)glaopai", ":a)glao/pais:s_dos"],
  ["nomind", "a)kanqi", ":a)kanqi/wn:masc", "a)kanqiw", ":a)kanqi/wn:n_nos:masc"],
  ["nomind", "filobou", ":filobou/pais", "filoboupai", ":filobou/pais:s_dos"],
  ["nomind", "o)brimo", ":o)brimo/pais", "o)brimopai", ":o)brimo/pais:s_dos"],
  ["nomind", "mello", ":mello/pais:masc/fem", "mellopai", ":mello/pais:s_dos:masc/fem"],
  ["nomind", "xqono", ":xqono/pais:masc/fem", "xqonopai", ":xqono/pais:s_dos:masc/fem"],
  // Whole forms, whose key begins with 2.
  ["nomind", "*(onwrem", "*(onw=rem:*(/onwr:irreg_decl3:masc:acc:sg", "2*(onwrem", "*(onw=rem:*(/onwr:irreg_decl3:masc:acc:sg"],
  ["nomind", "*beqhl", "*beqh=l:*beqh/l:indecl_noun:neut:sg", "2*beqhl", "*beqh=l:*beqh/l:indecl_noun:neut:sg"],
  ["nomind", "*beqhl", ":*beqh/l:indecl_noun:neut:sg", "2*beqhl", "*beqh/l:*beqh/l:indecl_noun:neut:sg"],
  ["nomind", "*xaleb", "*xale/b:*xa/lebos:indecl_noun:masc:sg:pers_name", "2*xaleb", "*xale/b:*xa/lebos:indecl_noun:masc:sg:pers_name"],
  // Of several numbers, only the last one counts: the singular was lost.
  ["nomind", "*)aktoriw", null, "*)aktoriw", ":*)aktori/wn:n_nos:masc:sg:pers_name"],
  // A stray mark in the lemma, and double rhos written with their breathings. The
  // correct key of the last five is already there.
  ["nomind", "a(lei", "::le:a(liei/a:h_hs:fem:stem_acc", "a(lei", ":a(liei/a:h_hs:fem:stem_acc"],
  ["nomind", "*dor)r(axi", ":*durra/xion:os_ou:neut", "*dorraxi", ":*durra/xion:os_ou:neut"],
  ["nomind", "*ser)r(aipol", ":*serrai/polis:is_ews:fem", "*ser)r(aipol", null],
  ["nomind", "qar)r(ht", ":qarshte/on:verb_adj2:suff_acc", "qar)r(ht", null],
  ["vbind", "3o)r)r(", ":o)ro/w:ow_denom:comp_only", "3o)r)r(", null],
  ["vbind", "o)r)r(", ":o)ro/w:ow_pr:ow_denom:comp_only", "o)r)r(", null],
  ["vbind", "e)r)r(", ":r(e/w:ew_pr:has_augment", "e)r)r(", null],
];
/** The class that the entry of the perfects in -λκα lacks, and a type declared twice. */
const PERFECT_STEM = ["\nulk :ullw\n", "\nulk :perf_act:ullw\n"];
const DECLARED_TWICE = "illw 037 reg_deriv\n";

/**
 * Greek entries that lack labels which their source gives them: the index, the
 * labels, then the key and the entry of each one.
 */
const LOST_LABELS = [
  ["nomind", "fem", [
    ["*)wreiqui", ":*)wrei/quia:a_hs"], ["2naun", "nau=n:nau=s:irreg_decl3:acc:sg:attic"],
    ["2naus", "nau=s:nau=s:irreg_decl3:acc:pl:attic"], ["2naus", "nau=s:nau=s:irreg_decl3:nom:sg:attic"],
    ["2nausi", "nausi/:nau=s:irreg_decl3:dat:pl:attic"],
    ["2nausin", "nausi/n:nau=s:irreg_decl3:dat:pl:attic:nu_movable"],
    ["2nees", "ne/es:nau=s:irreg_decl3:nom:pl:attic"],
    ["2neoin", "neoi=n:nau=s:irreg_decl3:gen/dat:dual:attic"],
    ["2newn", "new=n:nau=s:irreg_decl3:gen:pl:attic"], ["2news", "new/s:nau=s:irreg_decl3:gen:sg:attic"],
    ["2nhes", "nh=es:nau=s:irreg_decl3:nom:pl:attic"], ["2nhi", "nhi/:nau=s:irreg_decl3:dat:sg:attic"],
    ["a)nqrwp", ":a)nqrwpe/h:eh_ehs:ionic"], ["a)pori", ":a)pori/a:h_hs:ionic"],
    ["a)rthri", ":a)rthri/a:h_hs:ionic"], ["h(b", ":h(/bh:h_hs:doric"], ["i)te", ":i)te/a:h_hs:ionic"],
    ["li", "li_:li/s2:s_tos:acc:sg"], ["mast", ":ma/stis:is_ews:acc:sg:*od."],
    ["mast", ":ma/stis:is_ews:dat:sg:*il."], ["nwxeli", ":nwxeli/a:h_hs:ionic"],
    ["swfrosun", ":swfrosu/nh:h_hs:doric"], ["u(peropli", ":u(peropli/a:h_hs:dat:pl:epic"],
  ]],
  ["nomind", "masc", [
    ["*)ifitiw", ":*)ifiti/wn:n_nos"], ["*)ifitiw", ":*)ifiti/wn:n_nos:sg"],
    ["*boukefal", ":*boukefa/las:hs_ou:gen:sg:doric:stem_acc"],
    ["a)ristotexn", ":a)ristote/xnhs:hs_ou:voc:sg"], ["a)rxier", ":a)rxiereu/s:eus_ews:gen:sg:ionic:suff_acc"],
    ["gel", ":ge/lws:aos_aou:acc:sg"], ["gel", ":ge/lws:aos_aou:dat:sg:epic"],
    ["i(pparx", ":i(ppa/rxhs:hs_ou:gen:sg:ionic"], ["polu", ":polu/pous2:pous_podos:acc:pl"],
    ["polu", ":polu/pous2:pous_podos:nom:pl"], ["stigmati", ":stigmati/as:hs_ou:ionic"],
    ["xalk", ":xalkeu/s:eus_ews:acc:pl:epic:suff_acc"], ["xalk", ":xalkeu/s:eus_ews:nom:pl:attic:suff_acc"],
    ["xalk", ":xalkeu/s:eus_ews:nom:pl:epic:suff_acc"], ["xalk", ":xalkeu/s:eus_ews:nom:pl:suff_acc"],
  ]],
  ["nomind", "neut", [
    ["e)pihr", ":e)pi/hra:os_ou:sg:poetic"], ["e)reb", ":e)/rebos:hs_eos:gen:ionic"],
    ["kter", ":kte/rea:hs_eos"], ["qu", ":qu/os:hs_eos:epic"], ["qu", ":qu/os:hs_eos:epic:*hes."],
    ["thlikout", ":thlikou=tos:art_adj:dat"],
  ]],
  ["nomind", "masc/fem", [
    ["eu)n", ":eu)=nis1:is_idos:pl"],
  ]],
  ["nomind", "masc/neut", [
    ["ple", ":ple/ws:ws_wn:dat:sg"],
  ]],
  ["nomind", "masc/fem/neut", [
    ["2w(ntinwn", "w(ntinw=n:o(/stis:relative:gen:pl:late"], ["trof", ":tro/fis:is_ews:gen:sg"],
  ]],
  ["nomind", "geog_name", [
    ["*)antigoni", ":*)antigoni/a:h_hs:fem"], ["*)antioxei", ":*)antio/xeia:a_hs:fem"],
    ["*galeri", ":*galeri/a:h_hs:fem"], ["*gisxal", ":*gi/sxala:os_ou:neut:pl"],
    ["*puqi", ":*pu/qia:os_ou:neut:pl"], ["2*puqoi", "*pu_qoi=:*puqw/:adverb"],
  ]],
  ["nomind", "pers_name", [
    ["*foufeti", ":*foufe/tios:os_ou:masc"], ["*pamul", ":*pamu/lhs:hs_ou:masc"],
  ]],
  ["nomind", "irreg_superl", [
    ["a)fhlikestat", ":a)fh=lic:os_h_on"], ["e)leuqerikowtat", ":e)leuqeriko/s:os_h_on"],
    ["e)mmetrwtat", ":e)/mmetros:os_h_on"],
  ]],
  ["nomind", "stem_acc", [
    ["a)ntiper", ":a)ntipe/ra:h_hs:fem"], ["a)ntiper", ":a)ntipe/ra:h_hs:fem:epic"],
    ["gowd", ":gow/dhs:hs_es"], ["i(ppoxarm", ":i(ppoxa/rmhs:hs_ou:masc"],
  ]],
  ["nomind", "irreg_comp", [
    ["e)mmetrwter", ":e)/mmetros:os_h_on"],
  ]],
  ["nomind", "aeolic", [
    ["2e)ndoi", "e)/ndoi:e)/ndoi:adverb:doric"],
  ]],
  ["nomind", "ionic", [
    ["khlwnhi", ":kh/lwn:os_ou:neut"], ["koter", ":po/teros:os_h_on"],
  ]],
  ["nomind", "diminutive", [
    ["nhpiax", ":nhpi/axos:os_on:epic"], ["qrani", "qra_ni:qra=nos:os_ou:neut:*ar.:stem_acc"],
    ["qulaki", "qu_laki:qula/kion:os_ou:neut"], ["xameun", ":xameu/nh:is_idos:fem:*theocr.:suff_acc"],
  ]],
  ["nomind", "poetic", [
    ["2speatessi", "spea/tessi:spe/os:hs_eos:neut:dat:pl"],
  ]],
  ["nomind", "gen:dat:acc", [
    ["ai)gilo", ":ai)gi/lwy:y_pos:masc:ant_acc"], ["saut", ":sautou=:art_adj:suff_acc"],
    ["seaut", ":sautou=:art_adj:suff_acc"], ["sewt", ":sautou=:art_adj:ionic:suff_acc"],
  ]],
  ["vbind", "3rd:sg", [
    ["1doi", "doi=:di/dwmi:omi_aor:aor:opt:act:comp_only:late"],
    ["1h)mpesxe", "h)mpe/sxe:a)mpe/xw:aor2:aor:ind:act"],
  ]],
  ["vbind", "1st:sg", [
    ["1e)leusiw", "e)leusi/w:e)leu/qw:reg_fut:fut:ind:act:doric"],
    ["1e)pieisomai", "e)piei/somai:e)piei/somai:reg_fut:fut:ind:mid:epic"],
    ["1h)mpesxon", "h)mpe/sxon:a)mpe/xw:aor2:aor:ind:act"],
  ]],
  ["vbind", "imperat", [
    ["1e)reio", "e)/reio:e)rw=:ath_secondary:aor:mid:2nd:sg:epic"],
  ]],
  ["vbind", "2nd:sg", [
    ["1i)e", ":ei)=mi:irreg_mi:pres:imperat:act:late"],
  ]],
  ["vbind", "imperf", [
    ["1u(poaktainonto", "u(poaktai/nonto:u(poaktai/nomai:w_stem:ind:mp:3rd:pl"],
    ["h)x", "h)=x:e)/xw:w_stem:ind:act:doric:has_augment"],
  ]],
  ["vbind", "doric", [
    ["3a(l", ":h(lo/w:ow_denom:comp_only"], ["a(l", ":h(lo/w:ow_pr:ow_denom:comp_only"],
  ]],
  ["vbind", "has_augment", [
    ["a)pekatestaq", ":a)pokaqi/sthmi:aor_pass:ind:late:double_aug"],
    ["e)w|gnu", ":oi)/gw:w_stem:syll_augment:late"],
  ]],
  ["vbind", "attic", [
    ["3lip", ":lipa/w:aw_denom:late"], ["lip", ":lipa/w:aw_pr:aw_denom:late"],
  ]],
  ["vbind", "unaugmented", [
    ["ei)wq", ":ei)/wqa:perf_act:plup"],
  ]],
  // Up to native 0.10.0, the engine also gave these to the other readings of the word.
  ["nomind", "unasp_preverb", [
    ["2katoti", "kato/ti:kaqo/ti:adverb:ionic"], ["2katoti", "kato/ti:kato/ti:adverb:ionic"],
    ["a)nthli", ":a)nth/lios:os_on"],
  ]],
  ["vbind", "dissimilation", [
    ["tref", ":tre/fw:hs_es:reg_conj:comp_only"],
  ]],
  ["nomind", "apocope", [
    ["2a)g", "a)/g:a)na/:prep:epic"], ["2a)m", "a)/m:a)na/:prep:epic"],
    ["2a)mmiga", "a)/mmiga:a)na/miga:adverb:poetic"], ["2dai", "da/i+:da/i+s:s_tos:fem:dat:sg:epic:*il."],
    ["2dain", "da/i+n:da/i+s:s_tos:fem:acc:sg:epic:*call."], ["2kad", "ka/d:kata/:prep:poetic"],
    ["2kag", "ka/g:kata/:prep:poetic"], ["2kak", "ka/k:kata/:prep:poetic"], ["2kal", "ka/l:kata/:prep:poetic"],
    ["2kam", "ka/m:kata/:prep:poetic"], ["2kan", "ka/n:ka/n:prep:poetic"], ["2kap", "ka/p:kata/:prep:poetic"],
    ["2kar", "ka/r:kata/:prep:poetic"], ["2kat", "ka/t:kata/:prep:poetic"],
    ["2w(ntinoun", "w(ntinou=n:o(/stis:relative:masc/fem/neut:gen:pl:late"],
    ["a)gkris", ":a)na/krisis:is_ews:fem:poetic"], ["a)gkrous", ":a)na/krousis:is_ews:fem"],
    ["a)mbat", ":a)nabato/s:os_on:epic"], ["a)mbat", ":a)nabato/s:os_on:epic:suff_acc"],
    ["a)mboa", "a)mboa_:a)nabo/ama:ma_matos:neut"], ["a)mbol", ":a)nabolh/:h_hs:fem:suff_acc:poetic"],
    ["a)mbola", ":a)mbola/s:s_dos:fem:stem_acc"], ["a)mfug", ":a)nafugh/:h_hs:fem:suff_acc:poetic"],
    ["a)mpal", ":a)/mpalos:os_ou:masc"], ["a)mpausthri", ":a)napausth/rios:os_on:ionic"],
    ["a)mpneu", ":a)na/pneuma:ma_matos:neut:poetic"], ["a)mpno", ":a)napnoh/:h_hs:fem:suff_acc:poetic"],
    ["a)mptux", ":a)naptuxh/:h_hs:fem:suff_acc:poetic"], ["a)mpwt", ":a)/mpwtis:is_ews:fem"],
    ["a)nde", ":a)nade/smh:ma_matos:neut:poetic"], ["a)ndh", ":a)na/dhma:ma_matos:neut"],
    ["a)nqe", ":a)na/qema:ma_matos:neut:poetic"], ["a)nsxet", ":a)nasxeto/s:os_on:epic:suff_acc"],
    ["a)ntit", ":a)/ntitos:os_on:poetic"], ["a)ntol", ":a)natolh/:h_hs:fem:suff_acc:poetic"],
    ["a)ntoli", ":a)natolh/:h_hs:fem:suff_acc:poetic"], ["parbasi", ":para/basis:h_hs:fem:stem_acc:poetic"],
    ["parbat", ":paraba/ths:hs_ou:masc:stem_acc"], ["parbat", ":parabato/s:os_on:suff_acc"],
    ["parmon", ":para/monos:os_on"],
  ]],
  ["nomind", "dissimilation", [
    ["2trixa", "tri/xa:qri/c:c_xos:fem:acc:sg"], ["2trixas", "tri/xas:qri/c:c_xos:fem:acc:pl"],
    ["2trixe", "tri/xe:qri/c:c_xos:fem:nom/voc/acc:dual"], ["2trixes", "tri/xes:qri/c:c_xos:fem:nom/voc:pl"],
    ["2trixesi", "tri/xesi:qri/c:c_xos:fem:dat:pl:poetic"],
    ["2trixesin", "tri/xesin:qri/c:c_xos:fem:dat:pl:nu_movable:poetic"],
    ["2trixessi", "tri/xessi:qri/c:c_xos:fem:dat:pl:epic:aeolic"],
    ["2trixessin", "tri/xessin:qri/c:c_xos:fem:dat:pl:epic:aeolic:nu_movable"],
    ["2trixi", "trixi/:qri/c:c_xos:fem:dat:sg"], ["2trixoiin", "tri/xoii+n:qri/c:c_xos:fem:gen/dat:dual:epic"],
    ["2trixoin", "trixoi=n:qri/c:c_xos:fem:gen/dat:dual"], ["2trixos", "trixo/s:qri/c:c_xos:fem:gen:sg"],
    ["2trixwn", "trixw=n:qri/c:c_xos:fem:gen:pl"],
  ]],
];

/**
 * Greek headwords without their breathing, or with a stray mark: the index, the
 * key and the entry, then what they should be, or null where the right entry is
 * already there.
 */
const WRONG_HEADWORDS = [
  ["nomind", "*)olumpia", ":*o)lumpia/s:s_dos:fem:stem_acc", "*)olumpia", null],
  ["nomind", "*)olumpiak", ":*o)lumpiako/s:os_h_on:suff_acc", "*)olumpiak", null],
  ["nomind", "*a)dou", "*a)dou_:*a)dou=oi:os_ou:masc:pl", "*)adou", "*)adou_:*)adou=oi:os_ou:masc:pl"],
  ["nomind", "*a)gei", ":*a)/geion:os_ou:neut", "*)agei", ":*)/ageion:os_ou:neut"],
  ["nomind", "*a)ra", ":*)arao/s:os_ou:masc:suff_acc:pers_name", "*)ara", ":*)arao/s:os_ou:masc:suff_acc:pers_name"],
  ["nomind", "*a)reopagitik", ":*a)reopagitiko/s:os_h_on:suff_acc", "*a)reopagitik", null],
  ["nomind", "*a)ttiki", ":*a)ttiki/wn:wn_onos:masc:stem_acc:diminutive", "*)attiki", ":*)attiki/wn:wn_onos:masc:stem_acc:diminutive"],
  ["nomind", "*ai)d", "*ai_)d:*ai=)dis:is_idos:fem", "*ai)d", "*ai_)d:*ai)=dis:is_idos:fem"],
  ["nomind", "*ai)n", "*ai_)n:*ai=)nos:os_ou:masc", "*ai)n", "*ai_)n:*ai)=nos:os_ou:masc"],
  ["nomind", "*aiginhtik", ":*aiginhtiko/s:os_h_on:suff_acc", "*aiginhtik", null],
  ["nomind", "*aigobol", ":*ai/gobo/los:os_ou:masc:sg:stem_acc:pers_name", "*aigobol", null],
  ["nomind", "*amfigen", ":*amfigeneu/s:eus_ews:masc:suff_acc", "*)amfigen", ":*)amfigeneu/s:eus_ews:masc:suff_acc"],
  ["nomind", "*amfoter", ":*amfotero/s:os_ou:masc:suff_acc:pers_name", "*amfoter", null],
  ["nomind", "*amuni", ":*amuni/as:hs_ou:masc:pers_name", "*amuni", null],
  ["nomind", "*annib", ":*anni/bas:hs_ou:masc:stem_acc", "*)annib", ":*)anni/bas:hs_ou:masc:stem_acc"],
  ["nomind", "*aqhnai", ":*aqhnai=os:os_h_on:stem_acc", "*aqhnai", null],
  ["nomind", "*asswri", ":*assw/rion:os_ou:neut", "*)asswri", ":*)assw/rion:os_ou:neut"],
  ["nomind", "*eptanom", ":*eptanomi/s:is_idos:fem:suff_acc", "*(eptanom", ":*(eptanomi/s:is_idos:fem:suff_acc"],
  ["nomind", "*ermai", ":*ermai/a:a_hs:fem:stem_acc", "*(ermai", ":*(ermai/a:a_hs:fem:stem_acc"],
  ["nomind", "*erwtik", ":*erwtiko/s:os_h_on:suff_acc", "*)erwtik", ":*)erwtiko/s:os_h_on:suff_acc"],
  ["nomind", "*eu)rut", "*eu\\)rut:*eu\\)rutos:os_ou:masc:sg:pers_name", "*eu)rut", null],
  ["nomind", "*eudwr", "*eu\\dwr:*eu\\/dwros:os_ou:masc:sg:pers_name", "*eudwr", null],
  ["nomind", "*euripid", ":*euripi/dhs:hs_ou:masc:stem_acc", "*euripid", null],
  ["nomind", "*euwnumit", "*euwnumi_t:*euwnumi=tai:h_hs:fem:pl", "*eu)wnumit", "*eu)wnumi_t:*eu)wnumi=tai:h_hs:fem:pl"],
  ["nomind", "*exin", "*exi_n:*exi=nos:os_ou:masc:stem_acc", "*)exin", "*)exi_n:*)exi=nos:os_ou:masc:stem_acc"],
  ["nomind", "*i)ermanik", ":*i)ermaniko/s:os_ou:masc:suff_acc", "*)iermanik", ":*)iermaniko/s:os_ou:masc:suff_acc"],
  ["nomind", "*ia)", ":*)ia/podes:pous_podos:masc", "*ia)", null],
  ["nomind", "*ialussi", ":*ialu/ssios:os_ou:masc", "*)ialussi", ":*)ialu/ssios:os_ou:masc"],
  ["nomind", "*iapet", ":*iapeto/s:os_ou:masc:suff_acc", "*iapet", null],
  ["nomind", "*ierapolit", "*ierapoli_t:*ierapoli/ths:hs_ou:masc:stem_acc", "*(ierapolit", "*(ierapoli_t:*(ierapoli/ths:hs_ou:masc:stem_acc"],
  ["nomind", "*ifikl", ":*i/fiklos:os_ou:masc", "*ifikl", null],
  ["nomind", "*kadousi", "*kadou\\si:*kadou\\sioi:os_ou:masc:pl", "*kadousi", null],
  ["nomind", "*ogxhst", ":*ogxhsto/s:os_ou:masc:suff_acc", "*ogxhst", null],
  ["nomind", "*oixali", ":*oixalieu/s:eus_ews:masc:sg:suff_acc:pers_name", "*oixali", null],
  ["nomind", "*olumpiak", ":*olumpiako/s:os_h_on:suff_acc", "*olumpiak", null],
  ["nomind", "*wrwp", ":*wrwpo/s:os_ou:masc:suff_acc", "*wrwp", null],
  ["nomind", "2*abba", ":a)bba=:indecl", "2*abba", null],
  ["nomind", "2*abba", ":a)bba=:indecl_noun:masc:sg", "2*abba", null],
  ["nomind", "2*erebosde", "*erebo/sde:*erebo/sde:adverb", "2*)erebosde", "*)erebo/sde:*)erebo/sde:adverb"],
  ["nomind", "isodeci", ":isode/cios:os_on", "i)sodeci", ":i)sode/cios:os_on"],
  ["nomind", "isodendr", ":iso/dendros:os_on", "isodendr", null],
  ["nomind", "isodiait", ":isodi/aitos:os_on", "isodiait", null],
  ["nomind", "isodiastat", ":isodia/statos:os_on", "i)sodiastat", ":i)sodia/statos:os_on"],
  ["nomind", "isodoc", ":iso/docos:os_on", "i)sodoc", ":i)so/docos:os_on"],
  ["nomind", "isodom", ":iso/domos:os_on", "i)sodom", ":i)so/domos:os_on"],
  ["nomind", "isodoul", ":iso/doulos:os_on", "i)sodoul", ":i)so/doulos:os_on"],
  ["nomind", "isodrom", ":iso/dromos:os_on", "isodrom", null],
  ["nomind", "o)mbr", ":o/)mbros:os_ou:masc", "o)mbr", null],
  ["nomind", "odel", ":o)belo/s:os_ou:masc:doric:suff_acc", "o)del", ":o)belo/s:os_ou:masc:doric:suff_acc"],
  ["nomind", "optik", ":optiko/s:os_h_on:suff_acc", "optik", null],
  ["nomind", "ufaim", ":ufai/mwn:wn_on", "u(faim", ":u(fai/mwn:wn_on"],
  ["vbind", "1ea)twsan", "ea)/twsan:e)a/w:aw_pr:a_stem:pres:imperat:act:3rd:pl:attic", "1ea)twsan", null],
  ["vbind", "1ememneato", "ememne/ato:mimnh/skw:perfp_vow:plup:mp:3rd:pl:ionic", "1ememneato", null],
  ["vbind", "3isodrom", ":isodrome/w:ew_denom", "3i)sodrom", ":i)sodrome/w:ew_denom"],
  ["vbind", "isodrom", ":isodrome/w:ew_pr:ew_denom", "i)sodrom", ":i)sodrome/w:ew_pr:ew_denom"],
];

// Fields of a compiled ending record.
const TABLE_MAGIC = 44440001;
// After the ending: its form, its stem type, its flags, and its domains.
const RECORD_SIZE = 18 + 12 + 21;
const DECLENSIONS = { noun1: 0o10100, noun2: 0o10200, noun3: 0o10400 };
// Of the form of a record: its mood, two values of it, and its cases.
const MOOD_BITS = 0b1111 << 3;
const INDICATIVE = 1 << 3;
const PARTICIPLE = 6 << 3;
const CASE_BITS = 0xff << 17;
// Among its flags, the accent on the stem.
const STEM_ACCENT = 1 << 5;
const NUMBERS = { sg: 1, dual: 2, pl: 4 };
const CASES = { nom: 1, gen: 2, dat: 4, acc: 8, voc: 16 };
const GENDERS = { masc: 1, fem: 2, neut: 4 };
const DIALECTS = { attic: 0o2, ionic: 0o10, aeolic: 0o20, epic: 0o2100 };
// Bits of its morphology flags.
const R_E_I_ALPHA = 1 << 17;
const NU_MOVABLE = 1 << 27;
const POETIC = 1 << 30;

// -έω, -έῃς, -έῃ, -έητον, -έωμεν, -έητε, -έωσι(ν).
const UNCONTRACTED_SUBJUNCTIVE = /^e\/(?:w|h\|s?|hton|wmen|hte|wsin?)$/;

const decode = (bytes) => Buffer.from(bytes).toString("latin1");
const encode = (text) => Buffer.from(text, "latin1");
const compare = (left, right) => (left < right ? -1 : left === right ? 0 : 1);
const words = (line) => line.split(/\s+/).filter(Boolean);
const matchesOf = (keys, table) =>
  keys.flatMap((key) => key.split("/")).reduce((bits, key) => bits | (Object.hasOwn(table, key) ? table[key] : 0), 0);

/** Order of the ending tables and indices: no accents, iota subscript as iota. */
const collationKey = (ending) => ending.replace(/[/\\=]/g, "").replaceAll("|", "i");

function read(files, path) {
  const content = files.get(path);
  if (content === undefined) throw new Error(`correction source is missing: ${path}`);
  return decode(content);
}

/** The lines of an ending source, split into words, without the comments. */
const sourceLines = (text) => text.split("\n").map((line) => words(line.split("#")[0])).filter((line) => line.length > 0);

/** Writes the recessive accent on `ending`, unless it falls on the stem. */
function accentuate(ending) {
  if (/[/\\=]/.test(ending)) return ending;
  const vowels = [...ending.matchAll(/(?:[aeou]i(?!\+)|[aeoh]u|[aehiouw])/g)];
  if (vowels.length === 0) return ending;
  const last = vowels.at(-1);
  const rest = ending.slice(last.index + last[0].length);
  const isShortDiphthong = /^[ao]i$/.test(last[0]) && rest === "";
  const isLong = (last[0].length > 1 && !isShortDiphthong) || /[hw]/.test(last[0]) || /^[_|]/.test(rest);
  const accented = vowels.at(isLong ? -2 : -3);
  if (accented === undefined) return ending;
  const at = accented.index + accented[0].length;
  return `${ending.slice(0, at)}/${ending.slice(at)}`;
}

/** The endings of a class with their keys; `stem@table` takes those of a basic table. */
function readEndings(name, sources) {
  const endings = [];
  for (const [head, ...line] of sourceLines(read(sources, `endtables/source/${name}.end`))) {
    const keys = line.filter((key) => key !== name);
    const at = head.indexOf("@");
    if (at === -1) {
      endings.push([head, keys]);
      continue;
    }
    const stem = head.slice(0, at);
    for (const [ending, ...basicKeys] of sourceLines(read(sources, `endtables/basics/${head.slice(at + 1)}.end`))) {
      const joined = stem.endsWith("n") && ending.startsWith("s") ? stem.slice(0, -1) : stem;
      endings.push([joined + ending, [...basicKeys, ...keys]]);
    }
  }
  return endings;
}

/** The records of an ending table, in its order. */
function endingRecords(name, sources) {
  const records = [];
  for (const [source, keys] of readEndings(name, sources)) {
    const ending = accentuate(source);
    const form = (matchesOf(keys, NUMBERS) << 14) | (matchesOf(keys, CASES) << 17) | (matchesOf(keys, GENDERS) << 25);
    const dialect = matchesOf(keys, DIALECTS);
    const flags = keys.includes("poetic") ? POETIC : 0;
    records.push({ ending, form, dialect, flags });
    if (keys.includes("dat") && keys.includes("pl") && source.endsWith("si")) {
      records.push({ ending: `${ending}n`, form, dialect, flags: flags | NU_MOVABLE });
    }
    // First declension: Attic alpha for eta after epsilon, iota, or rho.
    if (CLASSES[name][1] === "noun1" && /^h[^/=]*$/.test(source)) {
      records.push({ ending: `a_${source.slice(1)}`, form, dialect: DIALECTS.attic, flags: flags | R_E_I_ALPHA });
    }
  }
  return records.sort((left, right) => compare(collationKey(left.ending), collationKey(right.ending)));
}

function compileTable(name, records) {
  const [number, declension] = CLASSES[name];
  const width = Math.max(7, ...records.map(({ ending }) => ending.length + 1));
  const header = Buffer.alloc(8);
  header.writeUInt32LE(TABLE_MAGIC, 0);
  header.writeUInt32LE(width, 4);
  return Buffer.concat([header, ...records.map(({ ending, form, dialect, flags }) => {
    const record = Buffer.alloc(width + RECORD_SIZE);
    record.write(ending, 0, "latin1");
    record.writeUInt32LE(form, width);
    record.writeUInt16LE(dialect, width + 4);
    record.writeUInt32LE(DECLENSIONS[declension] | Number.parseInt(number, 8), width + 10);
    record.writeUInt32LE(flags, width + 18);
    return record;
  })]);
}

/** Declares the classes after the first two of `stemtypes.table`. */
function declareClasses(text) {
  const lines = text.split("\n");
  lines.splice(2, 0, ...NAMES.map((name) => [name, ...CLASSES[name]].join(" ")));
  return lines.join("\n");
}

/** Adds the classes to the index of nominal endings. */
function indexEndings(text, tables) {
  const index = new Map(text.split("\n").filter(Boolean).map((line) => {
    const [ending, ...names] = words(line);
    return [ending, names];
  }));
  for (const [name, records] of tables) {
    for (const { ending } of records) {
      const key = ending.replace(/[/\\=_^+]/g, "");
      index.set(key, [...new Set([...(index.get(key) ?? []), name])].sort(compare));
    }
  }
  return [...index.keys()]
    .sort((left, right) => compare(collationKey(left), collationKey(right)))
    .map((ending) => `${[ending, ...index.get(ending)].join(" ")}\n`)
    .join("");
}

/** The keys of the records that name one of the classes, by lemma. */
function recordsOfClasses(stemSources) {
  const records = new Map();
  for (const text of stemSources) {
    let lemma;
    for (const line of text.split("\n")) {
      if (line.startsWith(":le:")) {
        lemma = line.slice(4).trim();
        continue;
      }
      const record = /^:(?:no|aj|wd):\S+\s+(\S.*)/.exec(line);
      if (record === null || lemma === undefined) continue;
      const keys = new Set(record[1].trim().split(/[\s,/]+/));
      const name = [...keys].find((key) => Object.hasOwn(CLASSES, key));
      if (name !== undefined) records.set(lemma, [...(records.get(lemma) ?? []), { name, keys }]);
    }
  }
  return records;
}

/**
 * Puts back, in the entries `stem:lemma:keys` of the stem index, the class
 * that its indexer left out because it was not declared. The record of an
 * entry is the one of the lemma that has all its keys and the fewest others.
 */
function restoreClasses(text, stemSources, declared) {
  const records = recordsOfClasses(stemSources);
  return text.split("\n").map((line) => {
    const [key, ...entries] = line.split(" ");
    let changed = false;
    const restored = entries.map((entry) => {
      const [, stem, lemma, keys] = /^([^\s:]*):([^\s:]+):(\S+)$/.exec(entry) ?? [];
      if (!records.has(lemma)) return entry;
      const known = new Set(keys.split(/[:/]/));
      if ([...known].some((name) => declared.has(name))) return entry;
      const candidates = records.get(lemma)
        .filter((record) => [...known].every((name) => record.keys.has(name)))
        .sort((left, right) => left.keys.size - right.keys.size || compare(left.name, right.name));
      if (candidates.length === 0) return entry;
      changed = true;
      return `${stem}:${lemma}:${candidates[0].name}:${keys}`;
    });
    if (!changed) return line;
    const trailing = restored.at(-1) === "" ? [""] : [];
    return [key, ...restored.filter(Boolean).sort(compare), ...trailing].join(" ");
  }).join("\n");
}

/** The sidecar of a stem index: one key of eight bytes, with its offset, every ten lines. */
function indexLines(text) {
  const entries = [];
  let count = 11;
  let previous = "";
  let offset = 0;
  for (const line of text.split(/(?<=\n)/)) {
    if (line.trim() !== "" && !line.startsWith("#")) {
      const key = /^\S{1,8}/.exec(line)[0];
      count++;
      if (count >= 10 && key.replaceAll("|", "i") !== previous.replaceAll("|", "i")) {
        const entry = Buffer.alloc(12);
        entry.write(key, 0, "latin1");
        entry.writeUInt32LE(offset, 8);
        entries.push(entry);
        count = 0;
      }
      previous = key;
    }
    offset += line.length;
  }
  return Buffer.concat(entries);
}

/** The entries of `ENTRIES` for one index, in the order of its tool. */
function correctEntries(name, text) {
  const corrections = new Map(ENTRIES.filter(([index]) => index === name).map(([, key, ...change]) => [key, change]));
  return text.split("\n").map((line) => {
    const [key, ...entries] = line.split(" ");
    if (!corrections.has(key)) return line;
    const [error, correct] = corrections.get(key);
    return [key, ...entries.map((entry) => (entry === error ? correct : entry)).sort(compare)].join(" ");
  }).join("\n");
}

/**
 * The list of compound verbs, where each line has a key, `preverbs-verb`, and
 * the name of the compound: in order, as the binary search of the engine
 * needs it, and with one line for each key.
 */
function correctCompounds(text) {
  const lines = text.split("\n").filter((line) => line !== "" && !COMPOUNDS_LEFT_OUT.has(line));
  return `${[...new Set(lines.map((line) => COMPOUND_SPELLINGS[line] ?? line))].sort(compare).join("\n")}\n`;
}

/**
 * The endings of the second aorist passive, where the uncontracted
 * subjunctives in -έω have no dialect: they are Ionic and epic. The Doric
 * -έωμες and -έωντι, which another line of the source gives, are there twice.
 */
function labelSubjunctives(table) {
  const width = table.readUInt32LE(4);
  const size = width + RECORD_SIZE;
  const records = [];
  const doric = new Set();
  for (let at = 8; at < table.length; at += size) {
    const record = Buffer.from(table.subarray(at, at + size));
    const ending = record.toString("latin1", 0, record.indexOf(0));
    if (UNCONTRACTED_SUBJUNCTIVE.test(ending) && record.readUInt16LE(width + 4) === 0) {
      record.writeUInt16LE(DIALECTS.ionic | DIALECTS.epic, width + 4);
    }
    if (ending === "e/wmes" || ending === "e/wnti") {
      if (doric.has(ending)) continue;
      doric.add(ending);
    }
    records.push(record);
  }
  return Buffer.concat([table.subarray(0, 8), ...records]);
}

/** The Greek files that declaring the six classes changes or adds. */
function declareMissingClasses(files, sources) {
  const tables = NAMES.map((name) => [name, endingRecords(name, sources)]);
  const stemTypes = read(files, "rule_files/stemtypes.table");
  const declared = new Set(stemTypes.split("\n").map((line) => words(line)[0]).filter(Boolean));
  const stemSources = [...files.keys()]
    .filter((path) => /^stemsrc\/(?:nom[^/]*|lsj\.nom)$/.test(path))
    .map((path) => read(files, path));
  return [
    ["rule_files/stemtypes.table", encode(declareClasses(stemTypes))],
    ["endtables/indices/nendind", encode(indexEndings(read(files, "endtables/indices/nendind"), tables))],
    ["steminds/nomind", encode(restoreClasses(read(files, "steminds/nomind"), stemSources, declared))],
    ...tables.map(([name, records]) => [`endtables/out/${name}.out`, compileTable(name, records)]),
  ];
}

/** The list of the compound verbs, in order and with its keys corrected. */
function correctCompoundVerbs(files) {
  const path = "stemsrc/vbs.cmp.ml";
  return new Map([[path, encode(correctCompounds(read(files, path)))]]);
}

/** The stem indexes and the ending table with the mislabeled records corrected. */
function correctLabels(files) {
  const corrected = new Map();
  for (const name of ["nomind", "vbind"]) {
    const path = `steminds/${name}`;
    const index = correctEntries(name, read(files, path));
    corrected.set(path, encode(index));
    corrected.set(`${path}.lindex`, indexLines(index));
  }
  const table = "endtables/out/aor2_pass.out";
  corrected.set(table, labelSubjunctives(files.get(table)));
  return corrected;
}

/** `text` with `error`, which it has once, replaced. */
function replaceOnce(path, text, error, correct) {
  if (text.split(error).length !== 2) throw new Error(`${path} does not have ${JSON.stringify(error)} as expected`);
  return text.replace(error, () => correct);
}

/** The entries of a stem index, by key. */
function entriesOf(text) {
  return new Map(text.split("\n").filter(Boolean).map((line) => {
    const [key, ...entries] = line.split(" ");
    return [key, entries];
  }));
}

/** Replaces an entry, or adds it if `entry` is null, or removes it if `newEntry` is. */
function replaceEntry(name, lines, key, entry, newKey, newEntry) {
  if (entry !== null) {
    const entries = lines.get(key) ?? [];
    if (entries.filter((other) => other === entry).length !== 1) {
      throw new Error(`${name} does not have the entry ${key} ${entry} as expected`);
    }
    if (entries.length === 1) lines.delete(key);
    else lines.set(key, entries.filter((other) => other !== entry));
  }
  if (newEntry === null) return;
  const entries = lines.get(newKey) ?? [];
  if (entries.includes(newEntry)) throw new Error(`${name} already has the entry ${newKey} ${newEntry}`);
  lines.set(newKey, [...entries, newEntry].sort(compare));
}

/**
 * The text of a stem index, in the order of the engine, where an iota subscript is
 * an iota. The sort is stable, and leaves the lines of the published index where
 * they are.
 */
function indexText(lines) {
  const order = (key) => key.replaceAll("|", "i");
  return [...lines.keys()].sort((left, right) => compare(order(left), order(right)))
    .map((key) => [key, ...lines.get(key)].join(" ")).join("\n");
}

/** One stem index, with the entries that analysis did not find put in their place. */
function moveEntries(name, text, declared) {
  const lines = entriesOf(text);
  for (const [index, ...change] of MOVED_ENTRIES) if (index === name) replaceEntry(name, lines, ...change);
  if (name === "nomind") {
    for (const [type, records] of Object.entries(MISSPELLED_CLASSES)) {
      for (const [key, lemma] of records) {
        const found = (lines.get(key) ?? []).filter((entry) => {
          const [, own, first] = entry.split(":");
          return own === lemma && !declared.has(first);
        });
        if (found.length !== 1) throw new Error(`${name} has no single entry of ${lemma} without a class`);
        const [stem, , ...keys] = found[0].split(":");
        replaceEntry(name, lines, key, found[0], key, [stem, lemma, type, ...keys].join(":"));
      }
    }
  }
  return indexText(lines);
}

/** The Greek indices with the entries that analysis did not find. */
function correctUnreadEntries(files) {
  const corrected = new Map();
  const declared = new Set(read(files, "rule_files/stemtypes.table").split("\n").map((line) => words(line)[0]).filter(Boolean));
  for (const name of ["nomind", "vbind"]) {
    const path = `steminds/${name}`;
    const index = moveEntries(name, read(files, path), declared);
    corrected.set(path, encode(index));
    corrected.set(`${path}.lindex`, indexLines(index));
  }
  for (const [path, error, correct] of [
    ["derivs/indices/derivind", ...PERFECT_STEM],
    ["rule_files/derivtypes.table", DECLARED_TWICE, ""],
  ]) {
    corrected.set(path, encode(replaceOnce(path, read(files, path), error, correct)));
  }
  return corrected;
}

/** The stem indices with the labels that the sources give, and that their entries lack. */
function restoreLabels(files, lost) {
  const corrected = new Map();
  for (const name of ["nomind", "vbind"]) {
    const path = `steminds/${name}`;
    const lines = new Map(read(files, path).split("\n").map((line) => {
      const [key, ...entries] = line.split(" ");
      return [key, entries];
    }));
    for (const [index, labels, records] of lost) {
      if (index !== name) continue;
      for (const [key, entry] of records) {
        const entries = lines.get(key) ?? [];
        if (!entries.includes(entry)) throw new Error(`${name} does not have the entry ${key} ${entry} as expected`);
        // Once only: the index may repeat it, or have it with these labels already.
        const kept = new Set(entries.filter((other) => other !== entry)).add(`${entry}:${labels}`);
        lines.set(key, [...kept].sort(compare));
      }
    }
    const text = [...lines].map(([key, entries]) => [key, ...entries].join(" ")).join("\n");
    corrected.set(path, encode(text));
    corrected.set(`${path}.lindex`, indexLines(text));
  }
  return corrected;
}

/** The stem indices with `changes` made: for each one the index, then what replaceEntry() takes. */
function changeEntries(files, changes) {
  const corrected = new Map();
  for (const name of ["nomind", "vbind"]) {
    const path = `steminds/${name}`;
    const lines = entriesOf(read(files, path));
    for (const [index, ...change] of changes) if (index === name) replaceEntry(name, lines, ...change);
    const text = indexText(lines);
    corrected.set(path, encode(text));
    corrected.set(`${path}.lindex`, indexLines(text));
  }
  return corrected;
}

/** The endings of the future perfect, where the active participles are indicatives. */
function correctFuturePerfect(files) {
  const path = "endtables/out/fut_perf.out";
  const table = Buffer.from(files.get(path));
  const width = table.readUInt32LE(4);
  for (let at = 8; at < table.length; at += width + RECORD_SIZE) {
    const form = table.readUInt32LE(at + width);
    // Only a participle has a case.
    if (form & CASE_BITS && (form & MOOD_BITS) === INDICATIVE) {
      table.writeUInt32LE((form ^ INDICATIVE) | PARTICIPLE, at + width);
      // Those in -ων and -ον keep the accent of the stem, as in the other tables.
      if (["wn", "on"].includes(table.toString("latin1", at, table.indexOf(0, at)))) {
        table.writeUInt32LE(table.readUInt32LE(at + width + 18) | STEM_ACCENT, at + width + 18);
      }
    }
  }
  return new Map([[path, table]]);
}

// Latin ----------------------------------------------------------------------

/**
 * The Latin classes that `stemtypes.table` declares and that have no table of
 * endings in the Perseids data, with their number, their declension and the
 * source of their table. `as_anis` shared the number of `aLs_aris`, which its
 * indexer gave to the records of `as_anis`; it takes the next free one. Each
 * source has the third-declension form of the class's name, and the endings of
 * `endtables/basics/decl3.end` or `decl3_i.end`.
 */
const LATIN_CLASSES = {
  es_idis: ["072", "noun3", "es\tmasc fem nom/voc sg\nid@decl3\n"],
  s_dis_adj: ["022", "adj3", "s\tmasc fem neut nom/voc sg\ns\tneut acc sg\nd@decl3_i masc fem neut\ndi_\tmasc fem neut abl sg\n"],
  aLs_aris: ["073", "noun3", "a_s\tnom/voc sg\nar@decl3\n"],
  as_anis: ["074", "noun3", "as\tnom/voc sg\nan@decl3\n"],
};
const LATIN_RENUMBERED = ["as_anis 073 noun3", "as_anis 074 noun3"];
/**
 * Entries of the stem index that the tables would bring to life, with a word
 * that does not exist: `expors` is a misreading of `exsors, sortis`, and the
 * genitive of `merces` is `mercedis`, which another entry has.
 */
const LATIN_LEFT_OUT = ["\nexpor :expors:s_dis_adj\n", " :merces1:es_idis:fem"];
const LATIN_DECLENSIONS = { noun3: 0o10400, adj3: 0o4400 };
const LATIN_CASES = { ...CASES, abl: 32 };

/**
 * The records of a Latin ending table, as `buildend -L` writes them: the keys
 * of a line restrict those of the basic endings that it takes, and a basic
 * ending none of whose keys of a kind it allows is left out.
 */
function latinEndingRecords(name, files) {
  const records = [];
  for (const [head, ...line] of sourceLines(LATIN_CLASSES[name][2])) {
    const keys = line.filter((key) => key !== name);
    const at = head.indexOf("@");
    const endings = at === -1
      ? [[head, []]]
      : sourceLines(read(files, `endtables/basics/${head.slice(at + 1)}.end`))
        .map(([ending, ...basicKeys]) => [head.slice(0, at) + ending, basicKeys]);
    for (const [ending, basicKeys] of endings) {
      const fields = [NUMBERS, LATIN_CASES, GENDERS].map((table) => {
        const basic = matchesOf(basicKeys, table);
        const own = matchesOf(keys, table);
        return basic && own ? { value: basic & own, excluded: (basic & own) === 0 } : { value: basic | own, excluded: false };
      });
      if (fields.some(({ excluded }) => excluded)) continue;
      const [number, kase, gender] = fields.map(({ value }) => value);
      records.push({ ending, form: ((number << 14) | (kase << 17) | (gender << 25)) >>> 0, dialect: 0, flags: 0 });
    }
  }
  return records.sort((left, right) => compare(left.ending, right.ending));
}

function compileLatinTable(name, records) {
  const [number, declension] = LATIN_CLASSES[name];
  const width = Math.max(...records.map(({ ending }) => ending.length + 1));
  const header = Buffer.alloc(8);
  header.writeUInt32LE(TABLE_MAGIC, 0);
  header.writeUInt32LE(width, 4);
  return Buffer.concat([header, ...records.map(({ ending, form }) => {
    const record = Buffer.alloc(width + 18 + 12 + 21);
    record.write(ending, 0, "latin1");
    record.writeUInt32LE(form, width);
    record.writeUInt32LE(LATIN_DECLENSIONS[declension] | Number.parseInt(number, 8), width + 10);
    return record;
  })]);
}

/**
 * Gives the entries of the stem index whose lemma has an `as_anis` record the
 * class that the indexer replaced with `aLs_aris`.
 */
function giveBackRenumbered(text, stemSources) {
  const lemmas = new Set();
  for (const source of stemSources) {
    let lemma;
    for (const line of source.split("\n")) {
      if (line.startsWith(":le:")) lemma = line.slice(4).trim();
      else if (lemma !== undefined && /^:no:\S+\s+as_anis(?:\s|$)/.test(line)) lemmas.add(lemma);
    }
  }
  return text.split("\n").map((line) =>
    line.replace(/(?<=:)([^\s:]+):aLs_aris(?=[:\s]|$)/g, (entry, lemma) => (lemmas.has(lemma) ? `${lemma}:as_anis` : entry))
  ).join("\n");
}

function leaveOut(text) {
  return LATIN_LEFT_OUT.reduce((kept, entry) => {
    const parts = kept.split(entry);
    if (parts.length !== 2) throw new Error(`nomind does not have the entry ${entry.trim()} as expected`);
    return parts.join(entry.endsWith("\n") ? "\n" : "");
  }, text);
}

/**
 * The Latin files that the tables of the four classes change or add. `files`
 * holds the dataset, by path relative to the Latin stemlib; the rule reads
 * nothing beside it, and `sources` is empty.
 */
function completeLatinClasses(files) {
  const stemTypes = read(files, "rule_files/stemtypes.table");
  if (stemTypes.split(LATIN_RENUMBERED[0]).length !== 2) {
    throw new Error("stemtypes.table does not number as_anis as expected");
  }
  const tables = Object.keys(LATIN_CLASSES).map((name) => [name, latinEndingRecords(name, files)]);
  const stemSources = [...files.keys()]
    .filter((path) => /^stemsrc\/(?:nom[^/]*|ls\.nom)$/.test(path))
    .map((path) => read(files, path));
  const stems = leaveOut(giveBackRenumbered(read(files, "steminds/nomind"), stemSources));
  return new Map([
    ["rule_files/stemtypes.table", encode(stemTypes.replace(...LATIN_RENUMBERED))],
    ["endtables/indices/nendind", encode(indexEndings(read(files, "endtables/indices/nendind"), tables))],
    ["steminds/nomind", encode(stems)],
    ["steminds/nomind.lindex", indexLines(stems)],
    ...tables.map(([name, records]) => [`endtables/out/${name}.out`, compileLatinTable(name, records)]),
  ]);
}

/**
 * Latin records whose class the data do not know, by file, line and digest of
 * the line, with the class that they mean: a misspelling of a declared class
 * (`eLr_eLis`, `iregg_decl3`, `c_cis`) or a name that no table has for a
 * declared class of the same paradigm (`0_e` for the adjectives in -color, like
 * par, vigil; `er_i` for onager, onagri; `e_ae` for Greek names in -e, -es).
 * The indexer kept their entries and dropped the class, so that no ending joins
 * them. These are the type substitutions of the production graph's staging
 * corrections (`tools/stemlib-lexical-corrections.tsv`), but for those that give
 * forms that do not exist (progenri, Liberttatis, Thelyphrontis, Mosei) or a
 * paradigm that the lemma does not have (Androgeos, Nympho), and for two that
 * change no entry.
 */
const LATIN_RECORDS = [
  ["stemsrc/ls.nom", 6671, "a95c96cc03ea1e7e8d31c10cac01a8f732ac6a8791c9fcbe6c406fdd8533f4ef", "0_adj3"],
  ["stemsrc/ls.nom", 18964, "309ade118741e13442c5de9cef25078d5579e09f57412177eb6ca688aec51d5b", "0_adj3"],
  ["stemsrc/ls.nom", 19936, "ac9f1377079988bdc0fe9148db0895a367fb3aabad25ea143acf201eeb2d2cd5", "0_adj3"],
  ["stemsrc/ls.nom", 29743, "50733fb8a9eb78f7175d1006cfa09a51ea702450422c7c960c6f2ffd6cd304ae", "eLr_eLris"],
  ["stemsrc/ls.nom", 33222, "80a458dbae589dc0c3383c1f0e10a3b5f3da8c40661a4a46d46211511c492cc3", "eLr_eLris"],
  ["stemsrc/ls.nom", 33788, "510e831e3cbf59204c16fb887919be0f152684239d286e8130dd3a9b9fc7b023", "eLr_eLris"],
  ["stemsrc/ls.nom", 36256, "4f2be18c7d7222a76a3763c7d3ded969e8ef27357ff482ab0ad250882b18fc6c", "eLr_eLris"],
  ["stemsrc/ls.nom", 39817, "5122c8cc7d20b91b75f9c9384ca28c37f051d762f067c04178dc43a416f8cc50", "eLr_eLris"],
  ["stemsrc/ls.nom", 40049, "1298b4fba272ca127f39a23263f350c31db553b499f83c63a2266966247d2c45", "eLr_eLris"],
  ["stemsrc/ls.nom", 50223, "30e1efbda15cea052cea2efa623577cd03068b71e15649f45e28ad61112cd6f9", "eLr_eLris"],
  ["stemsrc/ls.nom", 61629, "889f9977fa01fee39db17b6cece55c62a7b9ce5b7586d57af388df7dd3d36ba0", "0_adj3"],
  ["stemsrc/ls.nom", 61630, "b2ce37b758a3f9e7be9f3d4718b9a01deeed1b28872fa06bcf346dc52a1ba810", "0_adj3"],
  ["stemsrc/ls.nom", 76693, "dcb4e6e57629bcbe852cca0964cbdc1a091fb10a9ff7e2e02d3045693f672db6", "0_adj3"],
  ["stemsrc/ls.nom", 84719, "711cae595e82fd32fc05f9eb3919f4a4c0b2693c1adbe70168ebb9d850cf9ceb", "eLr_eLris"],
  ["stemsrc/ls.nom", 84888, "e082457c0026d89452ad60ffd9edd12b0c0a78de058bf6548393e53d02216f83", "eLr_eLris"],
  ["stemsrc/ls.nom", 104650, "8b9842d742730b9b0bf6f42e254448e9776220ad4b08287067da842601274735", "0_adj3"],
  ["stemsrc/ls.nom", 108051, "aa556b0931a26d6749084ff8380dcc4f8a62766697ae5ca5cd8691719c24bafa", "0_adj3"],
  ["stemsrc/ls.nom", 110666, "51b23741be3b21b0fb67431c4d2e590009a94d10fb1b42261e03bd7f62b527c5", "er_ri"],
  ["stemsrc/ls.nom", 116359, "9382e115a3e2ac013af42fc2b905eb4f2b2386713fb5ba9a13dc2f4ddfaada7c", "eLr_eLris"],
  ["stemsrc/ls.nom", 123173, "b72c4b0baee7c83a8640ffab45ed99c8d00ff97285b6e3ea795082a49669af7d", "er_ri"],
  ["stemsrc/ls.nom", 126482, "2a81afd03e85240ce8a98834436439828e7856c930e8af53a78ebbde2746882e", "eLr_eLris"],
  ["stemsrc/ls.nom", 126487, "fcc2c88b2831dede21da7548814fcf7ce2ee86305336488d629cbb9d48ec4dfb", "eLr_eLris"],
  ["stemsrc/ls.nom", 128852, "56cb3404b5dc2cdd1f49081f9527f2dab26368e84603b8337b2738d3ca736e6c", "0_adj3"],
  ["stemsrc/ls.nom", 134017, "a6337425b71daa772907f734b660c802ca842d6adc8c80094b6dc938ceab5c5a", "0_adj3"],
  ["stemsrc/ls.nom", 134566, "620fe169cee95be52618ed6f27d02d0e07b97601ee31d32e0b1dfafff372921f", "0_adj3"],
  ["stemsrc/ls.nom", 140261, "dd36c20cc86033980bf2407741461eb52710aee134af1e09803af66c5aaca294", "0_adj3"],
  ["stemsrc/ls.nom", 140447, "8ebb97e21c209604243943d85e6bd262101275c8fc927c5f4c3328803993bc98", "er_ri"],
  ["stemsrc/ls.nom", 143109, "91aa2bbc26d462e4756e3e9094a528760590ef80ca10bc3d0a04e840ad4892b6", "0_adj3"],
  ["stemsrc/ls.nom", 145263, "de98991a62144d1cf11d067fde60be6b947b527a137179362665e8af49278079", "eLr_eLris"],
  ["stemsrc/ls.nom", 145700, "67120f0efe6a2b70be0c2fbdd024f9a37089c53bda16e9c61707c8d98a4e4f28", "eLr_eLris"],
  ["stemsrc/ls.nom", 154346, "fdc5f76c7978e9b5cd7d6f362b0a8f715b87fa2a9aa5ba29874690ebb17458b0", "er_ri"],
  ["stemsrc/ls.nom", 154347, "00b7d43957694aa69d77593cace4d72842f670f796f1b6df84f39924aafee180", "er_ri"],
  ["stemsrc/ls.nom", 156343, "8d2a1729f70e71a94e4139248a2bc7205682352da2fd2ca3012c420e28997550", "eLr_eLris"],
  ["stemsrc/ls.nom", 164490, "7c466bc2176334a59469b579b128f44b167decb68fb6972423f331626f853ecc", "eLr_eLris"],
  ["stemsrc/ls.nom", 168975, "8745469a8a54dcfe981035a10cae8499a39cd3016824856a3c0262c4e30f29af", "0_adj3"],
  ["stemsrc/ls.nom", 191248, "bb4166a70e819839db20f85c00ab15f2d50000a8f1316c1e4f972938117f3147", "eLr_eLris"],
  ["stemsrc/ls.nom", 191913, "e48421baaa7d362241f8e7bb45b9882593c8254e474e182427a47ef614ebb6bd", "eLr_eLris"],
  ["stemsrc/ls.nom", 192069, "34424c793ca7c03d72e5be805bdc71f8cbca040bbe06d5d0299196fc6cd177aa", "eLr_eLris"],
  ["stemsrc/ls.nom", 192079, "60a61c10ad3aa62c7b2d45037af577ae86a1eab7ec4540e1d2da79432b34885c", "eLr_eLris"],
  ["stemsrc/ls.nom", 193127, "8f3e6f0abc6559a44378dbfa5fec7a56a29c2c1a9ace4d4aa219ff41d0d390a1", "eLr_eLris"],
  ["stemsrc/ls.nom", 212910, "d4690b77520fded754a3eed3e1ef054494102d502504c41c2672738fc64b68f4", "0_adj3"],
  ["stemsrc/ls.nom", 221011, "132fd36d471fa7941bb332616454bf07351a2945221bc870ca46e4fde5fc23e0", "eLr_eLris"],
  ["stemsrc/ls.nom", 221016, "e97cfa5617e13a8aec32aa9a341c70f8fef72960b7bc9e1a432d0fcec66a74f7", "eLr_eLris"],
  ["stemsrc/nom.04", 162, "b0b004339d7bab7b045e94de667db5a4d953229501a5bf2e4af5361ef7b13277", "as_ae"],
  ["stemsrc/nom.04", 217, "793bd27ece3ac9ed04e11e89615f5d1fe36b3c67ed86cc5d569984c351ee098f", "as_ae"],
  ["stemsrc/nom.cic.pname", 949, "971bf74d81d21110d729242494653d213018a534b4c8c0e44ac31105b7122e30", "e_es"],
  ["stemsrc/nom.latin.bas", 669, "0b20720d627460028327c61edded99b409632510f199daac41aeb71df4e75398", "irreg_nom3"],
  ["stemsrc/nom.latin.bas", 670, "5a8caf0747556f4cc8186d342cc3874026e340a15ab60c9f31dd45447dfd2e24", "irreg_nom3"],
  ["stemsrc/nom.latin.bas", 671, "a23ab66bef9f05f87e08be6045dc01d38ee9a519e1be5491813756010cc0590e", "irreg_nom3"],
  ["stemsrc/nom.latin.bas", 672, "b666ebb1bafed00fa56237e03f3ad8e5825e9621bdecbfb39ad7546538c64c3d", "irreg_nom3"],
  ["stemsrc/nom.livy", 9, "475f1a55a65b6588a66b899c959f70cb6095f52cb9e6d054e487940c1d84b35a", "irreg_nom3"],
  ["stemsrc/nom.livy", 790, "4589967b0dd7dc629cd391d4b280b3bbdc868a46e5a2c5b35e618bb12f49ab58", "x_cis"],
  ["stemsrc/nom.livy", 1460, "6c500a0ab0a09d2dbca839a8488f921ad520d6577a32098dd0c3248274cf6d80", "e_es"],
];

/**
 * Gives each entry of the stem index of a record of `LATIN_RECORDS` the class
 * that the record means, after its lemma.
 */
function classBack(files, text) {
  const declared = new Set(read(files, "rule_files/stemtypes.table").split("\n").map((line) => words(line)[0]).filter(Boolean));
  const lines = text.split("\n");
  const where = new Map(lines.flatMap((line, number) => (line ? [[line.split(" ", 1)[0], number]] : [])));
  for (const [path, number, digest, name] of LATIN_RECORDS) {
    const source = read(files, path).split("\n");
    const record = source[number - 1];
    if (createHash("sha256").update(encode(record)).digest("hex") !== digest) {
      throw new Error(`${path}:${number} is not the expected record`);
    }
    const lemma = source.slice(0, number).reverse().find((line) => line.startsWith(":le:")).slice(4).trim();
    const [, kind, stem] = record.match(/^:(no|aj|wd):(\S+)/);
    const key = kind === "wd" ? `2${stem}` : stem.replace(/[_^-]/g, "");
    const written = kind === "wd" ? stem : stem.replace(/[\^-]/g, "");
    const head = `${written === key || kind === "wd" ? "" : written}:${lemma}`;
    const index = where.get(key);
    const entries = lines[index].split(" ");
    const found = entries.flatMap((entry, position) =>
      position > 0 && (entry === head || entry.startsWith(`${head}:`)) && !declared.has(entry.split(":")[2]) ? [position] : []
    );
    if (found.length !== 1) throw new Error(`the stem index has no single entry for ${path}:${number}`);
    const fields = entries[found[0]].split(":");
    entries[found[0]] = [...fields.slice(0, 2), name, ...fields.slice(2)].join(":");
    const trailing = entries.at(-1) === "" ? [""] : [];
    lines[index] = [entries[0], ...[...new Set(entries.slice(1).filter(Boolean))].sort(compare), ...trailing].join(" ");
  }
  return lines.join("\n");
}

/** The Latin stem index, with the classes of `LATIN_RECORDS` given back. */
function correctLatinClasses(files) {
  const stems = classBack(files, read(files, "steminds/nomind"));
  return new Map([
    ["steminds/nomind", encode(stems)],
    ["steminds/nomind.lindex", indexLines(stems)],
  ]);
}

/**
 * Entries of the Latin verb index marked `comp_only`, for compounds only, that
 * the simple verb has too: the impersonal passive of eo, itur, eatur, ibitur,
 * iretur, as ibatur, which has no such mark (sic itur ad astra). The index, the
 * key of the line, the entry, and what it should be.
 */
const LATIN_MISLABELED = [
  ["vbind", "1itur", "i_tur:eo#1:irreg_pp1:pres:ind:pass:3rd:sg:comp_only", "i_tur:eo#1:irreg_pp1:pres:ind:pass:3rd:sg"],
  ["vbind", "1eatur", ":eo#1:irreg_pp1:pres:subj:pass:3rd:sg:comp_only", ":eo#1:irreg_pp1:pres:subj:pass:3rd:sg"],
  ["vbind", "1ibitur", "i_bitur:eo#1:irreg_pp1:fut:ind:pass:3rd:sg:comp_only", "i_bitur:eo#1:irreg_pp1:fut:ind:pass:3rd:sg"],
  ["vbind", "1iretur", "i_retur:eo#1:irreg_pp1:imperf:subj:pass:3rd:sg:comp_only", "i_retur:eo#1:irreg_pp1:imperf:subj:pass:3rd:sg"],
];

/**
 * The record of ens, entis in `stemsrc/ls.nom`, by line and digest: its stem
 * is empty, so that the indexer gave it no entry. Its forms, as whole words:
 * the endings of `ens_entis.end` and of `decl3_i.end` that a neuter takes, with
 * the class of the other whole-word nouns of the index.
 */
const LATIN_EMPTY_STEM = ["stemsrc/ls.nom", 66734, "ceb5132e531e798336d69fa5f75e5750864a5ee13b73f253dbf1e1447b6506b2"];
const LATIN_WHOLE_WORDS = [
  ["2ens", ":ens:irreg_nom3:neut:nom/voc/acc:sg"],
  ["2entis", ":ens:irreg_nom3:neut:gen:sg"],
  ["2enti", "enti_:ens:irreg_nom3:neut:dat:sg"],
  ["2enti", "enti_:ens:irreg_nom3:neut:abl:sg"],
  ["2ente", ":ens:irreg_nom3:neut:abl:sg"],
  ["2entia", ":ens:irreg_nom3:neut:nom/voc/acc:pl"],
  ["2entium", ":ens:irreg_nom3:neut:gen:pl"],
  ["2entum", ":ens:irreg_nom3:neut:gen:pl"],
  ["2entibus", ":ens:irreg_nom3:neut:dat:pl"],
  ["2entibus", ":ens:irreg_nom3:neut:abl:pl"],
];

/** The Latin verb index without the marks of `LATIN_MISLABELED`. */
function correctLatinLabels(files) {
  const lines = read(files, "steminds/vbind").split("\n");
  const where = new Map(lines.flatMap((line, number) => (line ? [[line.split(" ", 1)[0], number]] : [])));
  for (const [, key, error, correct] of LATIN_MISLABELED) {
    const entries = lines[where.get(key)].split(" ").slice(1);
    if (entries.filter((entry) => entry === error).length !== 1) {
      throw new Error(`vbind does not have the entry ${error} as expected`);
    }
    lines[where.get(key)] = [key, ...entries.map((entry) => (entry === error ? correct : entry)).sort(compare)].join(" ");
  }
  const index = lines.join("\n");
  return new Map([
    ["steminds/vbind", encode(index)],
    ["steminds/vbind.lindex", indexLines(index)],
  ]);
}

/** The Latin stem index with the whole words of `LATIN_WHOLE_WORDS`. */
function indexEmptyStem(files) {
  const [path, number, digest] = LATIN_EMPTY_STEM;
  const record = read(files, path).split("\n")[number - 1];
  if (createHash("sha256").update(encode(record)).digest("hex") !== digest) {
    throw new Error(`${path}:${number} is not the expected record`);
  }
  const text = read(files, "steminds/nomind");
  const lines = new Map(text.split("\n").filter(Boolean).map((line) => [line.split(" ", 1)[0], line]));
  for (const [key, entry] of LATIN_WHOLE_WORDS) {
    const entries = (lines.get(key) ?? key).split(" ").slice(1);
    if (entries.includes(entry)) throw new Error(`nomind already has the entry ${entry}`);
    lines.set(key, [key, ...[...entries.filter(Boolean), entry].sort(compare)].join(" "));
  }
  const index = [...lines.keys()].sort(compare).map((key) => lines.get(key)).join("\n") +
    text.slice(text.replace(/\n+$/, "").length);
  return new Map([
    ["steminds/nomind", encode(index)],
    ["steminds/nomind.lindex", indexLines(index)],
  ]);
}

/**
 * Classes of the third, fourth and fifth declensions whose table has a
 * nominative without the vocative, which is the same in Latin. The Greek
 * declensions that have a vocative of their own are not here.
 */
const LATIN_VOCATIVES = new Set([
  "0_is", "e_is", "en_inis", "eps_ipis", "eps_ipitis", "es_eLdis", "es_eLi", "es_ei", "es_is", "es_itis", "ex_icis",
  "ex_icis_adj", "ex_igis", "is_eris", "is_idis", "is_is", "is_is_C", "ma_matis", "o_eLnis", "o_inis", "o_onis",
  "s_dis", "s_nis", "s_tis", "s_tis_adj", "tas_tatis", "us_us", "x_cis", "x_gis",
]);
/**
 * The other endings to leave out (`-`) and to add (`+`), by class, in the
 * notation of `endtables/source`.
 */
const LATIN_ENDINGS = {
  // The future imperative of the passive, which the tables do not have.
  conj1: ["+a_tor fut imperat pass 2nd sg", "+a_tor fut imperat pass 3rd sg", "+antor fut imperat pass 3rd pl"],
  conj2: ["+e_tor fut imperat pass 2nd sg", "+e_tor fut imperat pass 3rd sg", "+entor fut imperat pass 3rd pl"],
  conj3: [
    "+itor fut imperat pass 2nd sg", "+itor fut imperat pass 3rd sg", "+untor fut imperat pass 3rd pl",
    // tegiotote, tegitunto: the table has the right forms, tegitote and tegunto, too.
    "-io_to_te fut imperat act 2nd pl", "-itunto_ fut imperat act 3rd pl",
  ],
  conj3_io: ["+itor fut imperat pass 2nd sg", "+itor fut imperat pass 3rd sg", "+iuntor fut imperat pass 3rd pl"],
  conj4: [
    "+i_tor fut imperat pass 2nd sg", "+i_tor fut imperat pass 3rd sg", "+iuntor fut imperat pass 3rd pl",
    // audire, not audiere.
    "-iere pres ind pass 2nd sg", "+i_re pres ind pass 2nd sg",
    "-iere pres imperat pass 2nd sg", "+i_re pres imperat pass 2nd sg",
  ],
  // A misspelled tense (plub); the same endings are there as pluperfects.
  evperf: [
    "-e_ssem subj act 1st sg", "-e_sse_s subj act 2nd sg", "-e_sset subj act 3rd sg",
    "-e_sse_mus subj act 1st pl", "-e_sse_tis subj act 2nd pl", "-e_ssent subj act 3rd pl",
  ],
  // The supine is an accusative, and an ablative.
  pp4: [
    "-um supine neut nom sg", "+um supine neut acc sg", "-u_ supine neut dat sg", "+u_ supine neut abl sg",
  ],
  // The accusative of a neuter is its nominative: poema, cornu, rete.
  ma_matis: ["-ma nom/voc sg", "+ma nom/voc/acc sg"],
  is_is_C: ["-e neut nom/voc sg", "+e neut nom/voc/acc sg"],
  // manu, cornu are datives too.
  us_us: ["-u neut nom/voc sg", "+u neut nom/voc/acc sg", "+u_ dat sg"],
  // acris, celebris, not acis, celebis.
  er_ris_re: ["-is masc fem nom/voc sg", "+ris masc fem nom/voc sg"],
  // Adjectives of one ending: audaci, audacia, audacium, not audaca.
  ax_adj: ["-a_ca neut nom/voc/acc pl", "+a_cia neut nom/voc/acc pl", "+a_cium gen pl", "+a_ci_ abl sg", "+a_ci_s masc fem acc pl"],
  ix_adj: ["-i_ca neut nom/voc/acc pl", "+i_cia neut nom/voc/acc pl", "+i_cium gen pl", "+i_ci_ abl sg", "+i_ci_s masc fem acc pl"],
  ox_adj: ["-o_ca neut nom/voc/acc pl", "+o_cia neut nom/voc/acc pl", "+o_cium gen pl", "+o_ci_ abl sg", "+o_ci_s masc fem acc pl"],
  "0_adj3": ["+i_ masc fem neut abl sg"],
  // A misspelled case (able).
  ex_icis_adj: ["-ice masc fem neut sg", "+ice masc fem neut abl sg", "+ici_ masc fem neut abl sg", "+ex neut acc sg"],
};
const LATIN_VOICES = { act: 1, pass: 4 };
const LATIN_MOODS = { ind: 1, subj: 2, imperat: 4, supine: 8 };
const LATIN_TENSES = { pres: 1, fut: 3 };
const PERSONS = { "1st": 1, "2nd": 2, "3rd": 4 };
const VOCATIVE_SINGULAR = (1 << 14) | (16 << 17);
const CASE_MASK = 63 << 17;
const DEGREE_MASK = 3 << 23;
const SUPERLATIVE = 2 << 23;
const GENDER_MASK = 15 << 25;
const NEUTER = 4 << 25;
/** Where the stem type ends, in the fields that follow the form of a record. */
const STEM_TYPE_END = 10;

/** The morphology of an ending record, as `buildend -L` encodes it. */
const latinForm = (keys) =>
  matchesOf(keys, LATIN_VOICES) | (matchesOf(keys, LATIN_MOODS) << 3) | (matchesOf(keys, LATIN_TENSES) << 7) |
  (matchesOf(keys, PERSONS) << 11) | (matchesOf(keys, NUMBERS) << 14) | (matchesOf(keys, LATIN_CASES) << 17) |
  (matchesOf(keys, GENDERS) << 25);

/**
 * The width of an ending table, and its records: the ending, its form and the
 * other fields.
 */
function endingTable(content) {
  const table = Buffer.from(content);
  const width = table.readUInt32LE(4);
  const size = width + RECORD_SIZE;
  const records = [];
  for (let at = 8; at < table.length; at += size) {
    records.push([
      decode(table.subarray(at, table.indexOf(0, at))),
      table.readUInt32LE(at + width),
      table.subarray(at + width + 4, at + size),
    ]);
  }
  return [width, records];
}

/** The records of one ending table, corrected. */
function correctLatinTable(name, published, superlatives) {
  let records = published;
  if (name === "er_ris_re") {
    // acerrima was masculine and neuter, and acerrimus feminine: take the
    // endings of the regular superlative, levissimus, with their genders.
    const own = records[0][2].subarray(0, STEM_TYPE_END);
    records = [
      ...records.filter(([ending]) => !ending.startsWith("err")),
      ...superlatives
        .filter(([ending]) => /^iss[iu]m(?!e_)/.test(ending))
        .map(([ending, form, rest]) => [`err${ending.slice(3)}`, form, Buffer.concat([own, rest.subarray(STEM_TYPE_END)])]),
    ];
  }
  const corrected = [];
  for (const [ending, published, rest] of records) {
    let form = published;
    if ((form & (CASE_MASK | (7 << 14))) === VOCATIVE_SINGULAR && ending.endsWith("e")) {
      // The vocative in -e of the second declension is not of a neuter.
      if ((form & GENDER_MASK) === NEUTER) continue;
      if (!(form & GENDER_MASK)) {
        form |= 3 << 25;
        if (records.some((other) => other[0] === ending && other[1] === form && other[2].equals(rest))) continue;
      }
      form &= ~NEUTER;
    } else if ((form & DEGREE_MASK) === SUPERLATIVE) {
      // sanctissime, and not sanctissimus.
      if (ending.endsWith("imus")) form &= ~(16 << 17);
    } else if (LATIN_VOCATIVES.has(name) && (form & CASE_MASK) === 1 << 17) {
      form |= 16 << 17;
    }
    corrected.push([ending, form, rest]);
  }
  for (const edit of LATIN_ENDINGS[name] ?? []) {
    const [ending, ...keys] = edit.slice(1).split(" ");
    const form = latinForm(keys);
    if (edit.startsWith("+")) {
      corrected.push([ending, form, corrected.map((record) => record[2]).reduce((least, rest) => (Buffer.compare(rest, least) < 0 ? rest : least))]);
      continue;
    }
    const isWrong = (record) => record[0] === ending && record[1] === form;
    if (!corrected.some(isWrong)) throw new Error(`the table of ${name} does not have the ending ${edit.slice(1)}`);
    corrected.splice(0, corrected.length, ...corrected.filter((record) => !isWrong(record)));
  }
  return corrected;
}

/**
 * The index of the endings, with the classes that each one has in the corrected
 * tables. `changed` gives, by class, its endings before and after.
 */
function replaceEndings(text, changed) {
  const index = new Map(text.split("\n").map(words).filter((line) => line.length > 0).map(([ending, ...names]) => [ending, new Set(names)]));
  for (const [name, [before, after]] of changed) {
    for (const ending of before) if (!after.has(ending)) index.get(ending).delete(name);
    for (const ending of after) {
      if (before.has(ending)) continue;
      if (!index.has(ending)) index.set(ending, new Set());
      index.get(ending).add(name);
    }
  }
  return [...index.keys()].sort(compare).filter((ending) => index.get(ending).size > 0)
    .map((ending) => `${[ending, ...[...index.get(ending)].sort(compare)].join(" ")}\n`).join("");
}

/**
 * The Latin ending tables with the errors of their sources corrected, and the
 * indices of their endings.
 */
function correctLatinEndings(files) {
  const prefix = "endtables/out/";
  const [, superlatives] = endingTable(files.get(`${prefix}is_e.out`));
  const written = new Map();
  const changed = { nendind: [], vbendind: [] };
  for (const path of [...files.keys()].filter((path) => path.startsWith(prefix) && path.endsWith(".out")).sort(compare)) {
    const name = path.slice(prefix.length, -".out".length);
    const [published, records] = endingTable(files.get(path));
    const corrected = correctLatinTable(name, records, superlatives);
    if (
      corrected.length === records.length &&
      corrected.every(([ending, form, rest], at) => ending === records[at][0] && form === records[at][1] && rest.equals(records[at][2]))
    ) continue;
    corrected.sort((left, right) => compare(left[0], right[0]));
    const width = Math.max(published, ...corrected.map(([ending]) => ending.length + 1));
    const size = width + RECORD_SIZE;
    const table = Buffer.alloc(8 + size * corrected.length);
    table.writeUInt32LE(TABLE_MAGIC, 0);
    table.writeUInt32LE(width, 4);
    corrected.forEach(([ending, form, rest], at) => {
      const start = 8 + at * size;
      table.write(ending, start, "latin1");
      table.writeUInt32LE(form, start + width);
      rest.copy(table, start + width + 4);
    });
    written.set(path, table);
    const kind = /^(?:conj\w+|\wvperf|perfstem|pp4)$/.test(name) ? "vbendind" : "nendind";
    changed[kind].push([name, [records, corrected].map((side) => new Set(side.map(([ending]) => ending.replace(/[_^]/g, ""))))]);
  }
  for (const [kind, tables] of Object.entries(changed)) {
    const path = `endtables/indices/${kind}`;
    written.set(path, encode(replaceEndings(read(files, path), tables)));
  }
  return written;
}

/**
 * Labels of the Latin verb index to correct wherever they are: the entries that
 * have them, what is wrong, and what it should be.
 */
const LATIN_LABELS = [
  // ferrem is a subjunctive, like amarem, and fiebam and inquiebat are
  // imperfects, like amabam.
  [/:(?:fero|aufero|refero):irreg_pp1:imperf:(?:act|pass):/, ":imperf:", ":imperf:subj:"],
  [/:(?:fio|inquam):irreg_pp1:(?:ind|subj):act:/, ":irreg_pp1:", ":irreg_pp1:imperf:"],
];
/** Entries of the Latin stem indices that give forms that do not exist. */
const LATIN_FALSE_ENTRIES = {
  nomind: [
    /:nu_movable/, // quasin: the nu of Greek
    /^:dispergo:adverb$/, // a verb, whose article was misread
    /^:nascor:us_i:/, // natus is its participle
    /:tribunal:is_is:/, // replaced below
  ],
  vbind: [
    /:nu_movable/,
    /:(?:fero|aufero|refero):conj3:imperf:subj$/, // ferreretur
    /^re_tro:retroeo:ire_vb$/, // retroivi, not retrovi
    /\/ityp:/, // a mark of the dictionary in place of a stem
    /:(?:rapio|pello):perfstem:no_comp$/, // rapti, pepulsi: the perfects are rapui and pepuli
  ],
};
/**
 * Other entries of the Latin stem indices: the index, the key of the line, the
 * entry or null to add one, and what it should be.
 */
const LATIN_ENTRIES = [
  ["vbind", "1ite", "i_te:eo#1:irreg_pp1:pres:imperat:act:2nd:sg", "i_te:eo#1:irreg_pp1:pres:imperat:act:2nd:pl"],
  ["vbind", "1ferre", null, ":fero:irreg_pp1:pres:ind:pass:2nd:sg"],
  ["vbind", "1auferre", null, ":aufero:irreg_pp1:pres:ind:pass:2nd:sg"],
  ["vbind", "1referre", null, ":refero:irreg_pp1:pres:ind:pass:2nd:sg"],
  // Records whose class the data misspell, or whose tag is wrong.
  ["vbind", "enec", "e_nec:eneco:are_vb", null],
  ["vbind", "3enec", null, "e_nec:eneco:are_vb"],
  ["vbind", "explicu", null, ":explico:perfstem"],
  ["vbind", "necat", "neca_t:neco:no_comp", "neca_t:neco:pp4:no_comp"],
  ["vbind", "sil", ":salio#2:ire_vb:comp_only", null],
  ["vbind", "3sil", null, ":salio#2:ire_vb:comp_only"],
  ["vbind", "subrept", ":surripio", ":surripio:pp4"],
  ["vbind", "nat", null, "na_t:nascor:pp4"],
  ["vbind", "gnat", null, "gna_t:nascor:pp4"],
  // Words that only the list of compound verbs named (a-liquo, a-reno, pro-cero).
  ["nomind", "2aliquando", null, "aliquando_:aliquando:adverb"],
  ["nomind", "aren", null, "are_n:arena:a_ae:fem"],
  ["nomind", "concolor", null, ":concolor:0_adj3"],
  ["nomind", "discolor", null, ":discolor:0_adj3"],
  ["nomind", "2decies", null, "decie_s:decies:adverb"],
  ["nomind", "2deforis", null, "defori_s:deforis:adverb"],
  ["nomind", "2ador", null, ":ador:irreg_nom3:neut:nom/voc/acc:sg"],
  ["nomind", "alig", null, "a_lig:aliger:er_era_erum"],
  ["nomind", "astrig", null, ":astriger:er_era_erum"],
  ["nomind", "circuit", null, ":circuitor:or_oLris:masc"],
  ["nomind", "conflat", null, "confla_t:conflator:or_oLris:masc"],
  ["nomind", "devors", null, "de_vors:devorsor:or_oLris:masc"],
  ["nomind", "procer", null, ":proceres:0_is:masc:pl"],
  ["nomind", "coen", null, ":cena:a_ae:fem"],
  ["nomind", "2vi", null, "vi_:vis:irreg_nom3:fem:abl:sg"],
  ["nomind", "2vis", "vi_s:vis:irreg_nom3:fem:nom:sg", "vi_s:vis:irreg_nom3:fem:nom/voc:sg"],
  ["nomind", "2pedium", ":pes:irreg_nom3:masc:gen:pl", null],
  ["nomind", "2pedum", null, ":pes:irreg_nom3:masc:gen:pl"],
  ["nomind", "2pede", null, ":pes:irreg_nom3:masc:abl:sg"],
  ["nomind", "2os", "o_s:os#1:irreg_nom3:neut", "o_s:os#1:irreg_nom3:neut:nom/voc/acc:sg"],
  ["nomind", "2ossia", ":os#2:irreg_nom3:neut:nom/voc/acc:pl", null],
  ["nomind", "2ossa", null, ":os#2:irreg_nom3:neut:nom/voc/acc:pl"],
  ["nomind", "2osse", null, ":os#2:irreg_nom3:neut:abl:sg"],
  ["nomind", "2utrum", ":uter:irreg_adj1:neut:nom/voc:sg", ":uter:irreg_adj1:neut:nom/voc/acc:sg"],
  ["nomind", "2alterutrum", ":alteruter:irreg_adj1:neut:nom/voc:sg", ":alteruter:irreg_adj1:neut:nom/voc/acc:sg"],
  ["nomind", "2eidem", null, "ei_dem:idem:pron3:masc/fem/neut:dat:sg"],
  ["nomind", "2eodem", "eo_dem:idem:pron3:masc/fem/neut:dat:sg", null],
  ["nomind", "2iisdem", null, "ii_sdem:idem:pron3:masc/fem/neut:abl:pl"],
  ["nomind", "2isdem", null, "i_sdem:idem:pron3:masc/fem/neut:abl:pl"],
  // Names where an entity of the dictionary took the place of a letter.
  ["nomind", "Cu&sect;rt", ":Cu&sect;rtius:ius_i:masc:pers_name", null],
  ["nomind", "Curt", null, ":Curtius:ius_i:masc:pers_name"],
  ["nomind", "L&auml;niv", ":Lanuvium:ius_i:neut", null],
  ["nomind", "Laniv", null, "La_niv:Lanuvium:ius_i:neut"],
  ["nomind", "Philome&sect;l", ":Philome&sect;lus:us_i:masc:pers_name", null],
  ["nomind", "Philomu&sect;s", ":Philomu&sect;sus:us_i:masc:pers_name", null],
  ["nomind", "Philomus", null, ":Philomusus:us_i:masc:pers_name"],
];
/**
 * The compounds of eo that have the endings of audio in the index. Their forms
 * are those of eo, which the list of compounds gives them; only the imperfect
 * rediebam and the future rediam are those of audio, in late texts.
 */
const LATIN_EO = /^(\S*:(?:ante|inter|intro|prae|prod|red|retro|sub)eo:conj4)(?::ire_vb)?$/;
/** prodero, proderis... are forms of prosum, and not whole words. */
const LATIN_WHOLE_VERBS = /^(\S*:prosum):(fut:ind:act:)/;
/** Neuters in -al and -ar that do not decline as animal, animalia. */
const LATIN_SHORT_NEUTERS = new Set(["baccar", "hyphear", "laccar", "nectar"]);

/** The Latin stem indices with the wrong records of the lists above corrected. */
function correctLatinRecords(files) {
  const written = new Map();
  for (const name of ["nomind", "vbind"]) {
    const text = read(files, `steminds/${name}`);
    const index = new Map(text.split("\n").filter(Boolean).map((line) => {
      const [key, ...entries] = line.split(" ");
      return [key, entries];
    }));
    const add = (key, ...entries) => index.set(key, [...(index.get(key) ?? []), ...entries]);
    for (const key of [...index.keys()]) {
      const kept = [];
      for (const published of index.get(key)) {
        if (LATIN_FALSE_ENTRIES[name].some((pattern) => pattern.test(published))) continue;
        let entry = published;
        if (name === "vbind") {
          for (const [pattern, error, correct] of LATIN_LABELS) {
            if (pattern.test(entry)) entry = entry.replaceAll(error, correct);
          }
          if (LATIN_EO.test(entry)) {
            const late = entry.replace(LATIN_EO, "$1");
            kept.push(`${late}:imperf:ind:late`, `${late}:fut:ind:late`);
            continue;
          }
          if (key.startsWith("2") && LATIN_WHOLE_VERBS.test(entry)) {
            add(`1${key.slice(1)}`, entry.replace(LATIN_WHOLE_VERBS, "$1:irreg_pp1:$2"));
            continue;
          }
        } else if (/a[lr]$/.test(key) && !LATIN_SHORT_NEUTERS.has(key) && entry.endsWith(":0_is:neut")) {
          const [stem, lemma] = entry.split(":");
          const long = (stem || key).replace(/a([lr])$/, "a_$1");
          kept.push(`${entry}:nom/voc/acc:sg`, `${long}:${lemma}:e_is:neut:gen:abl/dat:sg`, `${long}:${lemma}:e_is:neut:pl`);
          continue;
        }
        kept.push(entry);
      }
      index.set(key, kept);
    }
    for (const [, key, error, correct] of LATIN_ENTRIES.filter((entry) => entry[0] === name)) {
      if (error !== null) {
        const entries = index.get(key) ?? [];
        if (entries.filter((entry) => entry === error).length !== 1) {
          throw new Error(`${name} does not have the entry ${error} as expected`);
        }
        index.set(key, entries.filter((entry) => entry !== error));
      }
      if (correct !== null) {
        if (index.get(key)?.includes(correct)) throw new Error(`${name} already has the entry ${correct}`);
        add(key, correct);
      }
    }
    const stems = [...index.keys()].sort(compare).filter((key) => index.get(key).length > 0)
      .map((key) => [key, ...[...new Set(index.get(key))].sort(compare)].join(" ")).join("\n") +
      text.slice(text.replace(/\n+$/, "").length);
    written.set(`steminds/${name}`, encode(stems));
    written.set(`steminds/${name}.lindex`, indexLines(stems));
  }
  return written;
}

/**
 * Preverbs of the list of compound verbs that analysis does not look for: it
 * takes red-, prod- and op- for re-, pro- and ob-.
 */
const LATIN_PREVERBS = { red: "re", prod: "pro", op: "ob" };
/**
 * Endings by which the dictionaries cite a verb (affero, affor, absum,
 * distaedet, depotitur, perodi, exrogare).
 */
const LATIN_CITED = /(?:o|or|m|t|tur|i|re)(?:#[0-9])?$/;
/** Names of the list with such an ending that are no verbs. */
const LATIN_NOT_VERBS = new Set([
  "ador", "aliquando", "autor", "circuitor", "concolor", "conflator", "devorsor", "discolor", "extremo", "immerito",
  "imparentem", "improviso", "incomitem", "intercisi", "intestato", "permulto", "semet", "supervacuo",
]);
/**
 * Verbs that the list names by a word of another kind, or by one of their forms, and keys
 * without the number that the index gives the simple verb: analysis looks for `ex-edo#1`.
 * The keys of adedo, obedo and subedo stay without it: their name would also go to adest,
 * obesse, subesse, which are forms of adsum, obsum, subsum.
 */
const LATIN_VERB_NAMES = {
  "amb-edo ambedo": "amb-edo#1 ambedo",
  "ex-edo exedo": "ex-edo#1 exedo",
  "inter-fundo interfundo": "inter-fundo#1 interfundo",
  "de-sponso desponsor": "de-sponso desponso",
  "per-opto peroptato": "per-opto peropto",
  "pro-cito#2 procitant": "pro-cito#2 procito",
  "trans-ito transitor": "trans-ito transito",
};
/**
 * Second names of a verb, of which the search would give one at random. `re-verto`
 * keeps both of its names, since both are in use: the search gives the first, reverto,
 * and generation knows revorto too.
 */
const LATIN_SECOND_NAMES = new Set([
  "ad-nasco adnascor", "ad-nasco annascor", "ad-nascor adnascor", "ex-edo exesto", "per-taedeo pertaedeo",
  "pro-cito#2 procitare", "se-pio sepio", "super-gradior supergradior",
]);

/**
 * The Latin list of compound verbs: in order, as the binary search of the engine
 * needs it, with the preverbs that the engine looks for, one name for each key,
 * and without the names that are no verbs (senator as `se-nato`).
 */
function correctLatinCompounds(files) {
  const plain = (name) => name.replace(/[_^-]/g, "");
  const [nouns, verbs] = ["nomind", "vbind"].map((name) =>
    new Set(read(files, `steminds/${name}`).split("\n").flatMap((line) =>
      line.split(" ").slice(1).filter((entry) => entry.includes(":")).map((entry) => plain(entry.split(":")[1]))
    ))
  );
  const path = "stemsrc/vbs.cmp.ml";
  // retroeo was in the index with the endings of audio, and comedo as con-edo: neither is in the list.
  const kept = new Set(["con-edo#1 comedo", "retro-eo#1 retroeo"]);
  for (const source of read(files, path).split("\n")) {
    if (source.trim() === "" || source.startsWith("#")) continue;
    const line = words(source).join(" ");
    const [key, lemma] = line.split(" ");
    if (Object.hasOwn(LATIN_VERB_NAMES, line)) {
      kept.add(LATIN_VERB_NAMES[line]);
      continue;
    }
    const name = plain(lemma);
    const isCited = !nouns.has(name) && !LATIN_NOT_VERBS.has(name) && LATIN_CITED.test(name);
    if (LATIN_SECOND_NAMES.has(line) || !(verbs.has(name) || isCited)) continue;
    const [, preverb, rest] = key.match(/^([^-]*)(.*)$/);
    kept.add(`${Object.hasOwn(LATIN_PREVERBS, preverb) ? LATIN_PREVERBS[preverb] : preverb}${rest} ${lemma}`);
  }
  const lines = `${[...kept].sort(compare).join("\n")}\n`;
  return new Map([[path, encode(lines)]]);
}

/**
 * Greek names in -as that the Latin source gives the Greek class `hs_ou`: they are
 * declined as Protagoras, in `as_ae`. The stem of each one, for men, then for the others.
 */
const LATIN_NAMES_IN_AS = {
  "masc:pers_name": [
    "Amelesagor", "Antagor", "Aristagor", "Chrysolor", "Crinagor", "Damagor", "Demagor", "Evagor", "Gor",
    "Gregor", "Harpocr", "Heragor", "Hippagor", "Isagor", "Ischagor", "Lagor", "Laogor", "Leogor", "Molpagor",
    "Nicagor", "Orthagor", "Pausir", "Peithagor", "Pter", "Saur", "Scir", "Stesagor", "Syadr", "Themistagor",
    "Timagor", "Zonar",
  ],
  masc: [
    "Athyr", "Babr", "Baphyr", "Buphr", "Carcor", "Chabor", "Chrysocer", "Dar", "Dyr", "Evor", "Locr", "Macar",
    "Magor", "Mysocar", "Ochr", "Oenobar", "Omir", "Ottorocorr", "Parachoatr", "Pr", "Pydar", "Saocor", "Scyr",
    "Tamyr", "Tarsur", "Tharr",
  ],
};
/**
 * Other Latin entries that analysis never finds, or finds under another headword: the
 * index, the key and the entry, or null to add one, then what they should be, or null.
 */
const LATIN_UNREAD = [
  ["nomind", "Adiator", ":Adiatorix:masc", "Adiatori", ":Adiatorix:x_gis:masc"],
  ["nomind", "Ilerg", ":Ilerges", "Ilerg", ":Ilerges:es_eLtis:masc/fem/neut"],
  ["nomind", "Libert", ":Libertas:fem", "Liber", "Li_ber:Libertas:tas_tatis:fem"],
  ["nomind", "progen", "pro_gen:progener:masc", "progener", "pro_gener:progener:0_i:masc"],
  ["nomind", "nostras", ":nostras:irreg_adj3:masc/fem:nom:sg", "2nostras", ":nostras:irreg_adj3:masc/fem:nom:sg"],
  ["nomind", "sii", ":sion#1:irreg_nom2:neut:gen:sg", "2sii", ":sion#1:irreg_nom2:neut:gen:sg"],
  ["nomind", "sio", ":sion#1:irreg_nom2:neut:abl/dat:sg", "2sio", ":sion#1:irreg_nom2:neut:abl/dat:sg"],
  ["nomind", "sion", ":sion#1:irreg_nom2:neut:nom/voc/acc:sg", "2sion", ":sion#1:irreg_nom2:neut:nom/voc/acc:sg"],
  ["vbind", "2licenter", ":licet:adverb", "2licenter", null],
  ["nomind", "2licenter", null, "2licenter", ":licet:adverb"],
  ["vbind", "2quia", ":quia:conj", "2quia", null],
  ["nomind", "Herbes", ":Hegeas:us_i:masc:geog_name", "Herbes", ":Herbesus:us_i:masc:geog_name"],
  ["nomind", "Herbess", ":Hegeas:us_i:masc:geog_name", "Herbess", ":Herbesus:us_i:masc:geog_name"],
  ["nomind", "Herbesus", ":Hegeas", "Herbesus", null],
  ["nomind", "Arista.ret", ":Arista.rete:e_es:fem:pers_name", "Aristaret", ":Aristarete:e_es:fem:pers_name"],
  ["nomind", "L.jun", ":L.junius:ius_i:masc:pers_name", "L.jun", null],
  ["nomind", "Sex.aurel", ":Sex.aurelius:ius_i:masc:pers_name", "Sex.aurel", null],
  ["vbind", "1faxo", ":facio:perfstem:perf:ind:act:1st:sg", "1faxo", ":facio:perfstem:futperf:ind:act:1st:sg"],
];
/** Latin entries that lack a label which their source gives them, as `LOST_LABELS`. */
const LATIN_LOST_LABELS = [
  ["nomind", "masc/fem/neut", [
    ["compo", ":compos:s_tis"], ["inson", ":insons:s_tis"], ["son", ":sons:s_tis"], ["tru", ":trux:x_cis"],
    ["perpe", ":perpes:s_tis"], ["inop", ":inops:s_is"], ["perno", ":pernox:x_ctis"], ["impar", ":impar:0_is"],
    ["inpar", ":impar:0_is"], ["div", "di_v:dives:es_itis"], ["Priverna", "Pri_verna_:Privernates:s_tis"],
    ["Priuerna", "Pri_uerna_:Privernates:s_tis"], ["anc", ":anceps:eps_ipitis"],
  ]],
  ["nomind", "masc", [
    ["canc", ":cancer:er_ri"], ["Hercul", ":Hercules:es_is:nom"],
  ]],
  ["nomind", "fem", [
    ["li", "li_:lis:s_tis"],
  ]],
  ["nomind", "fem:neut", [
    ["2quaquam", "qua_quam:quisquam:indef:abl:sg"],
  ]],
  ["nomind", "pers_name", [
    ["Euct", ":Euctus:us_i:masc"],
  ]],
  ["nomind", "poetic", [
    ["2divom", "di_vom:deus:irreg_nom2:masc:gen:pl"],
  ]],
  ["vbind", "syncope", [
    ["1isse", "i_sse:eo#1:irreg_pp2:perf:inf:act"],
    ["1deperisse", "de_peri_sse:depereo:irreg_pp2:perf:inf:act"],
    ["1disperisse", "disperi_sse:dispereo:irreg_pp2:perf:inf:act"],
  ]],
];

/**
 * Three nouns with the long vowel of their nominative in all their cases: abies, abietis,
 * whose e is short in the verse and in the dictionaries. As `LATIN_UNREAD`.
 */
const LATIN_SHORT_CASES = [
  ["nomind", "abie", "abie_:abies:s_tis:fem", "abie", "abie_:abies:s_tis:fem:nom/voc:sg"],
  ["nomind", "abie", null, "abie", ":abies:s_tis:fem:gen:acc:abl/dat:sg"],
  ["nomind", "abie", null, "abie", ":abies:s_tis:fem:pl"],
  // Its source has <gen>m.</gen>, and the nominative of its class has no quantity.
  ["nomind", "ari", ":aries:es_eLtis:fem", "arie", "arie_:aries:s_tis:masc:nom/voc:sg"],
  ["nomind", "arie", null, "arie", ":aries:s_tis:masc:gen:acc:abl/dat:sg"],
  ["nomind", "arie", null, "arie", ":aries:s_tis:masc:pl"],
  ["nomind", "parie", "parie_:paries:s_tis:masc", "parie", "parie_:paries:s_tis:masc:nom/voc:sg"],
  ["nomind", "parie", null, "parie", ":paries:s_tis:masc:gen:acc:abl/dat:sg"],
  ["nomind", "parie", null, "parie", ":paries:s_tis:masc:pl"],
];

/** The Latin indices with the entries that analysis did not find. */
function correctLatinUnread(files) {
  const names = Object.entries(LATIN_NAMES_IN_AS).flatMap(([keys, stems]) =>
    stems.map((stem) => ["nomind", stem, `:${stem}as:${keys}`, stem, `:${stem}as:as_ae:${keys}`])
  );
  return changeEntries(files, [...names, ...LATIN_UNREAD]);
}

/**
 * The rules by the name that the receipts give them. A dataset applies those
 * that it names, in order; each one reads the files as the others left them, by
 * path relative to the stemlib of the language, and gives those that it changes
 * or adds.
 */
export const RULES = {
  "undeclared-classes": declareMissingClasses,
  "compound-verbs": correctCompoundVerbs,
  "mislabeled-records": correctLabels,
  "unread-entries": correctUnreadEntries,
  "lost-labels": (files) => restoreLabels(files, LOST_LABELS),
  "wrong-headwords": (files) => changeEntries(files, WRONG_HEADWORDS),
  "future-perfect-participles": correctFuturePerfect,
  "latin-classes-without-endings": completeLatinClasses,
  "latin-unknown-classes": correctLatinClasses,
  "latin-mislabeled-records": correctLatinLabels,
  "latin-empty-stem": indexEmptyStem,
  "latin-ending-tables": correctLatinEndings,
  "latin-wrong-records": correctLatinRecords,
  "latin-compound-verbs": correctLatinCompounds,
  "latin-unread-entries": correctLatinUnread,
  "latin-lost-labels": (files) => restoreLabels(files, LATIN_LOST_LABELS),
  "latin-short-cases": (files) => changeEntries(files, LATIN_SHORT_CASES),
};
