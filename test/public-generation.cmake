# SPDX-License-Identifier: AGPL-3.0-or-later
# MORPHEUS_TEST_LAUNCHER is empty for native builds; cross builds (Emscripten)
# pass the emulator that runs the compiled programs.

foreach(required IN ITEMS
    MORPHEUS_GENER_INDEX_BUILDER
    MORPHEUS_PUBLIC_GENERATION_TEST
    MORPHEUS_GENERATION_SOURCE
    MORPHEUS_STEMLIB
    MORPHEUS_PUBLIC_GENERATION_WORK_DIR)
  if(NOT DEFINED ${required})
    message(FATAL_ERROR "${required} is required")
  endif()
endforeach()

set(root "${MORPHEUS_PUBLIC_GENERATION_WORK_DIR}/stemlib")
file(REMOVE_RECURSE "${MORPHEUS_PUBLIC_GENERATION_WORK_DIR}")
file(MAKE_DIRECTORY "${root}")
file(COPY "${MORPHEUS_STEMLIB}/Greek" DESTINATION "${root}")

execute_process(
  COMMAND ${MORPHEUS_TEST_LAUNCHER} "${MORPHEUS_GENER_INDEX_BUILDER}"
          "${root}/gener.index" "${MORPHEUS_GENERATION_SOURCE}"
  RESULT_VARIABLE build_result
  OUTPUT_VARIABLE build_output
  ERROR_VARIABLE build_error
)
if(NOT build_result EQUAL 0)
  message(FATAL_ERROR
    "public generation-index build failed (${build_result}):\n"
    "${build_output}${build_error}")
endif()

# The same data without the list of compound verbs.
set(incomplete "${MORPHEUS_PUBLIC_GENERATION_WORK_DIR}/incomplete")
file(MAKE_DIRECTORY "${incomplete}")
file(COPY "${root}/" DESTINATION "${incomplete}")
file(REMOVE "${incomplete}/Greek/stemsrc/vbs.cmp.ml")
# The same data with an ending table that opens and cannot be read.
set(damaged "${MORPHEUS_PUBLIC_GENERATION_WORK_DIR}/damaged")
file(MAKE_DIRECTORY "${damaged}")
file(COPY "${root}/" DESTINATION "${damaged}")
file(WRITE "${damaged}/Greek/endtables/out/os_ou.out" "")

execute_process(
  COMMAND ${MORPHEUS_TEST_LAUNCHER} "${MORPHEUS_PUBLIC_GENERATION_TEST}" "${root}" "${MORPHEUS_STEMLIB}" "${incomplete}" "${damaged}"
  RESULT_VARIABLE test_result
  OUTPUT_VARIABLE test_output
  ERROR_VARIABLE test_error
)
if(NOT test_result EQUAL 0)
  message(FATAL_ERROR
    "public generation test failed (${test_result}):\n"
    "${test_output}${test_error}")
endif()
# Public contexts report failures by status only: the skipped record above
# must not print the inherited engine's diagnostics.
if(NOT test_output STREQUAL "" OR NOT test_error STREQUAL "")
  message(FATAL_ERROR
    "public generation wrote to standard output or error:\n"
    "${test_output}${test_error}")
endif()
