# SPDX-License-Identifier: AGPL-3.0-or-later

# What cruncher prints with an index of endings, and what it returns.

foreach(required IN ITEMS MORPHEUS_CRUNCHER MORPHEUS_STEMLIB MORPHEUS_WORK_DIR)
  if(NOT DEFINED ${required})
    message(FATAL_ERROR "${required} is required")
  endif()
endforeach()

set(input "${MORPHEUS_WORK_DIR}/input.txt")

function(run_cruncher words)
  file(WRITE "${input}" "${words}")
  execute_process(
    COMMAND "${CMAKE_COMMAND}" -E env "MORPHLIB=${MORPHEUS_STEMLIB}"
            "${MORPHEUS_CRUNCHER}" -T ${ARGN}
    INPUT_FILE "${input}"
    WORKING_DIRECTORY "${MORPHEUS_WORK_DIR}"
    RESULT_VARIABLE result
    OUTPUT_VARIABLE output
    ERROR_VARIABLE error
  )
  set(result "${result}" PARENT_SCOPE)
  set(output "${output}" PARENT_SCOPE)
  set(error "${error}" PARENT_SCOPE)
endfunction()

# An adverb has no number, gender or case: not those of the word before it.
run_cruncher("lo/gos\nkekmhko/tws\n" -P -e)
set(expected "os_ou os sg.masc.nom lo/gos 1\nadverb   kekmhko/tws 1\n")
if(NOT result EQUAL 0 OR NOT output STREQUAL expected)
  message(FATAL_ERROR
    "cruncher -P -e (${result}):\n[${output}]\nexpected:\n[${expected}]\n${error}")
endif()

# A word without analysis is no failure.
run_cruncher("xxx\n")
if(NOT result EQUAL 0 OR NOT error MATCHES "xxx")
  message(FATAL_ERROR "cruncher on an unknown word (${result}): ${error}")
endif()

# The three files of the option o.
run_cruncher("lo/gos\nxxx\n" -o "${MORPHEUS_WORK_DIR}/out")
file(READ "${MORPHEUS_WORK_DIR}/out" analyses)
file(READ "${MORPHEUS_WORK_DIR}/out.failed" failed)
if(NOT result EQUAL 0 OR NOT analyses MATCHES "lo/gos" OR
   NOT failed STREQUAL "xxx\n")
  message(FATAL_ERROR
    "cruncher -o (${result}): [${analyses}] [${failed}]\n${error}")
endif()

# A full disk is one, for few words as for more than a buffer holds.
if(EXISTS "/dev/full")
  string(REPEAT "lo/gos\n" 2000 many)
  foreach(words IN ITEMS "lo/gos\n" "${many}")
    file(WRITE "${input}" "${words}")
    execute_process(
      COMMAND "${CMAKE_COMMAND}" -E env "MORPHLIB=${MORPHEUS_STEMLIB}"
              "${MORPHEUS_CRUNCHER}" -T
      INPUT_FILE "${input}"
      OUTPUT_FILE "/dev/full"
      RESULT_VARIABLE result
      ERROR_VARIABLE error
    )
    if(NOT result EQUAL 1 OR NOT error MATCHES "cannot write the output")
      message(FATAL_ERROR "cruncher on a full disk (${result}): ${error}")
    endif()
  endforeach()
endif()
