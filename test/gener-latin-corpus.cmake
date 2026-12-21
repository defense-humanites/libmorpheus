# SPDX-License-Identifier: AGPL-3.0-or-later
# MORPHEUS_TEST_LAUNCHER is empty for native builds; cross builds (Emscripten)
# pass the emulator that runs the compiled programs.

foreach(required IN ITEMS MORPHEUS_GENER_SOURCE_PREPARER
                          MORPHEUS_GENER_INDEX_BUILDER
                          MORPHEUS_GENER_INDEX_READER_TEST
                          MORPHEUS_GENER_CORPUS_ROOT
                          MORPHEUS_GENER_CORPUS_MANIFEST
                          MORPHEUS_GENER_CORPUS_EXCEPTIONS
                          MORPHEUS_GENER_CORPUS_PATCHES
                          MORPHEUS_GENER_CORPUS_WORK_DIR)
  if(NOT DEFINED ${required})
    message(FATAL_ERROR "${required} is required")
  endif()
endforeach()

file(STRINGS "${MORPHEUS_GENER_CORPUS_MANIFEST}" manifest_lines)
set(inputs)
foreach(line IN LISTS manifest_lines)
  if(line STREQUAL "" OR line MATCHES "^#")
    continue()
  endif()
  string(REPLACE "\t" ";" fields "${line}")
  list(GET fields 2 relative_path)
  list(APPEND inputs "${MORPHEUS_GENER_CORPUS_ROOT}/${relative_path}")
endforeach()

set(work "${MORPHEUS_GENER_CORPUS_WORK_DIR}")
file(REMOVE_RECURSE "${work}")
file(MAKE_DIRECTORY "${work}")

foreach(run IN ITEMS first second)
  execute_process(
    COMMAND ${MORPHEUS_TEST_LAUNCHER} "${MORPHEUS_GENER_SOURCE_PREPARER}"
            --language latin
            --exceptions "${MORPHEUS_GENER_CORPUS_EXCEPTIONS}"
            --patches "${MORPHEUS_GENER_CORPUS_PATCHES}"
            "${work}/${run}.txt" ${inputs}
    RESULT_VARIABLE result OUTPUT_VARIABLE output ERROR_VARIABLE error
  )
  if(NOT result EQUAL 0)
    message(FATAL_ERROR
      "Latin generation-corpus preparation failed (${result}):\n"
      "${output}${error}")
  endif()
  execute_process(
    COMMAND ${MORPHEUS_TEST_LAUNCHER} "${MORPHEUS_GENER_INDEX_BUILDER}"
            --language latin "${work}/${run}.mgi" "${work}/${run}.txt"
    RESULT_VARIABLE result OUTPUT_VARIABLE output ERROR_VARIABLE error
  )
  if(NOT result EQUAL 0)
    message(FATAL_ERROR
      "Latin generation-index build failed (${result}):\n${output}${error}")
  endif()
endforeach()

foreach(suffix IN ITEMS txt mgi)
  file(SHA256 "${work}/first.${suffix}" first)
  file(SHA256 "${work}/second.${suffix}" second)
  if(NOT first STREQUAL second)
    message(FATAL_ERROR "the Latin generation corpus is not reproducible")
  endif()
  set(sha256_${suffix} "${first}")
endforeach()
if(NOT sha256_txt STREQUAL
   "275908e6af99677217808edc3413f4621a224e5d68a548ef5af400461008bed6")
  message(FATAL_ERROR "Latin prepared corpus changed: ${sha256_txt}")
endif()
if(NOT sha256_mgi STREQUAL
   "092e52adb8aba5d626abe7e2d9ec3da3f486d4c68bfc624e3b38b2a1c6765aad")
  message(FATAL_ERROR "Latin generation index changed: ${sha256_mgi}")
endif()

execute_process(
  COMMAND ${MORPHEUS_TEST_LAUNCHER} "${MORPHEUS_GENER_INDEX_READER_TEST}"
          "${work}/first.mgi" 58529 60020 77068 stella
  RESULT_VARIABLE result OUTPUT_VARIABLE output ERROR_VARIABLE error
)
if(NOT result EQUAL 0)
  message(FATAL_ERROR
    "Latin generation-index reader failed (${result}):\n${output}${error}")
endif()

file(READ "${work}/first.txt" prepared)
# One record for each rule of the preparation: the perfect in v as the makefile
# of the Latin stemlib rewrites it, a derivation and the parts that its request
# does not name, a class given back, a compound-only stem under its reserved
# name, and the words that had no stem.
foreach(expected IN ITEMS
        ":vs:pe^t\tivperf\n"
        ":le:amo\n:vs:a^m  conj1 are_vb\n:vs:a^m  avperf are_vb\n:vs:a^ma_t  pp4 are_vb\n"
        ":vs:mun  ivperf ire_vb\n:vs:muni_  perfstem ire_vb\n"
        ":le:crater\n:no:cra_t eLr_eLris masc\n"
        ":le:-rego\n:vs:ri^g\tconj3 comp_only\n"
        ":le:ens\n:no:- ens_entis neut\n")
  string(FIND "${prepared}" "${expected}" at)
  if(at EQUAL -1)
    message(FATAL_ERROR "the Latin prepared corpus lacks [${expected}]")
  endif()
endforeach()
foreach(unexpected IN ITEMS ":vs:pe^ti_v\t" ":vs:a^ma_v\t"
                            "/ityp" "noanalysis-stem" ":le:expors\n:aj")
  string(FIND "${prepared}" "${unexpected}" at)
  if(NOT at EQUAL -1)
    message(FATAL_ERROR "the Latin prepared corpus has [${unexpected}]")
  endif()
endforeach()

# No Latin index was ever built by do_conj's "full" mode.
execute_process(
  COMMAND ${MORPHEUS_TEST_LAUNCHER} "${MORPHEUS_GENER_SOURCE_PREPARER}"
          --language latin --historical "${work}/refused.txt" ${inputs}
  RESULT_VARIABLE result OUTPUT_QUIET ERROR_QUIET
)
if(result EQUAL 0 OR EXISTS "${work}/refused.txt")
  message(FATAL_ERROR "--historical was accepted for the Latin sources")
endif()
foreach(tool IN ITEMS SOURCE_PREPARER INDEX_BUILDER)
  execute_process(
    COMMAND ${MORPHEUS_TEST_LAUNCHER} "${MORPHEUS_GENER_${tool}}"
            --language italian "${work}/refused.txt" ${inputs}
    RESULT_VARIABLE result OUTPUT_QUIET ERROR_QUIET
  )
  if(result EQUAL 0 OR EXISTS "${work}/refused.txt")
    message(FATAL_ERROR "${tool} accepted an unknown language")
  endif()
endforeach()
