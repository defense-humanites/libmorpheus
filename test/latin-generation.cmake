# SPDX-License-Identifier: AGPL-3.0-or-later
# MORPHEUS_TEST_LAUNCHER is empty for native builds; cross builds (Emscripten)
# pass the emulator that runs the compiled programs.

foreach(required IN ITEMS
    MORPHEUS_LATIN_GENERATION_TEST
    MORPHEUS_GENER_INDEX_BUILDER
    MORPHEUS_GENERATION_SOURCE
    MORPHEUS_GENER_LATIN_INDEX
    MORPHEUS_STEMLIB
    MORPHEUS_LATIN_PARADIGMS
    MORPHEUS_LATIN_CORRECTED
    MORPHEUS_LATIN_GENERATION_WORK_DIR)
  if(NOT DEFINED ${required})
    message(FATAL_ERROR "${required} is required")
  endif()
endforeach()

set(work "${MORPHEUS_LATIN_GENERATION_WORK_DIR}")
file(REMOVE_RECURSE "${work}")
foreach(root IN ITEMS published no-index greek-index no-compounds italian-data)
  file(MAKE_DIRECTORY "${work}/${root}")
  file(COPY "${MORPHEUS_STEMLIB}/Latin" DESTINATION "${work}/${root}"
       PATTERN "ls.nom" EXCLUDE PATTERN "camena" EXCLUDE)
endforeach()
file(MAKE_DIRECTORY "${work}/stemlib")
file(COPY "${MORPHEUS_LATIN_CORRECTED}/Latin" DESTINATION "${work}/stemlib"
     PATTERN "ls.nom" EXCLUDE PATTERN "camena" EXCLUDE)
foreach(root IN ITEMS stemlib published no-compounds)
  configure_file("${MORPHEUS_GENER_LATIN_INDEX}"
                 "${work}/${root}/Latin/gener.index" COPYONLY)
endforeach()
# Italian has no generation, whatever the data.
file(MAKE_DIRECTORY "${work}/italian")
file(RENAME "${work}/italian-data/Latin" "${work}/italian/Italian")
file(REMOVE "${work}/no-compounds/Latin/stemsrc/vbs.cmp.ml")
# The Latin index is not read at the place of the Greek one.
configure_file("${MORPHEUS_GENER_LATIN_INDEX}"
               "${work}/no-index/gener.index" COPYONLY)
execute_process(
  COMMAND ${MORPHEUS_TEST_LAUNCHER} "${MORPHEUS_GENER_INDEX_BUILDER}"
          "${work}/greek-index/Latin/gener.index"
          "${MORPHEUS_GENERATION_SOURCE}"
  RESULT_VARIABLE result OUTPUT_VARIABLE output ERROR_VARIABLE error
)
if(NOT result EQUAL 0)
  message(FATAL_ERROR "Greek index build failed (${result}):\n${output}${error}")
endif()

execute_process(
  COMMAND ${MORPHEUS_TEST_LAUNCHER} "${MORPHEUS_LATIN_GENERATION_TEST}"
          "${work}/stemlib" "${MORPHEUS_LATIN_PARADIGMS}"
          "${work}/published" "${work}/no-index" "${work}/greek-index"
          "${work}/no-compounds" "${work}/italian"
  RESULT_VARIABLE result OUTPUT_VARIABLE output ERROR_VARIABLE error
)
if(NOT result EQUAL 0)
  message(FATAL_ERROR
    "Latin generation test failed (${result}):\n${output}${error}")
endif()
if(NOT output STREQUAL "" OR NOT error STREQUAL "")
  message(FATAL_ERROR
    "Latin generation wrote to standard output or error:\n${output}${error}")
endif()
