# SPDX-License-Identifier: AGPL-3.0-or-later
#
# Writes the Latin stem sources as Perseids publishes them. The Latin
# generation corpus is pinned on those bytes, which @libmorpheus/data
# downloads; two of the files of this repository have since been corrected.
# This undoes the corrections; gener_latin_corpus_manifest checks the digest of
# each file.

foreach(required IN ITEMS MORPHEUS_GENER_LATIN_SOURCE_ROOT
                          MORPHEUS_GENER_CORPUS_MANIFEST
                          MORPHEUS_GENER_LATIN_PUBLISHED_ROOT)
  if(NOT DEFINED ${required})
    message(FATAL_ERROR "${required} is required")
  endif()
endforeach()

file(REMOVE_RECURSE "${MORPHEUS_GENER_LATIN_PUBLISHED_ROOT}")
file(MAKE_DIRECTORY "${MORPHEUS_GENER_LATIN_PUBLISHED_ROOT}/stemsrc")
file(STRINGS "${MORPHEUS_GENER_CORPUS_MANIFEST}" manifest_lines)
foreach(line IN LISTS manifest_lines)
  if(line STREQUAL "" OR line MATCHES "^#")
    continue()
  endif()
  string(REGEX REPLACE "^.*\t" "" path "${line}")
  configure_file("${MORPHEUS_GENER_LATIN_SOURCE_ROOT}/${path}"
                 "${MORPHEUS_GENER_LATIN_PUBLISHED_ROOT}/${path}" COPYONLY)
endforeach()

# Replaces one line of `path`, which must be there once.
function(undo path corrected published)
  set(file "${MORPHEUS_GENER_LATIN_PUBLISHED_ROOT}/stemsrc/${path}")
  file(READ "${file}" content)
  string(FIND "${content}" "\n${corrected}\n" first)
  string(FIND "${content}" "\n${corrected}\n" last REVERSE)
  if(first EQUAL -1 OR NOT first EQUAL last)
    message(FATAL_ERROR "${path}: expected one line [${corrected}]")
  endif()
  string(REPLACE "\n${corrected}\n" "\n${published}\n" content "${content}")
  file(WRITE "${file}" "${content}")
endfunction()

undo(vbs.latin.bas ":de:e_ne^c\tare_vb" ":vs:e_ne^c\tare_vb")
undo(vbs.latin.bas ":vs:explicu\tperfstem" ":de:explicu\tperfstem")
undo(vbs.latin.bas ":vs:neca_t\tpp4 no_comp" ":vs:neca_t\tppf4 no_comp")
undo(vbs.latin.bas ":de:si^l\tire_vb comp_only" ":vs:si^l\tire_vb comp_only")
undo(vbs.latin.bas ":vs:subrept\tpp4 orth" ":vs:subrept\tppf orth")
foreach(form IN ITEMS "dero_   |1st sg" "deris   |2nd sg" "derit   |3rd sg"
                      "derimus   |1st pl" "deritis   |2nd pl"
                      "derunt   |3rd pl")
  string(REPLACE "|" ";" form "${form}")
  list(GET form 0 ending)
  list(GET form 1 person)
  undo(vbs.irreg ":vb:pro_${ending}irreg_pp1 fut ind act ${person}"
                 ":wd:pro_${ending}fut ind act ${person}")
endforeach()
undo(vbs.irreg ":vb:auferri_ irreg_pp1 pres inf pass"
               ":vb:auferri_ irreg_pp1 pres inf pass\n:vs:")
