# SPDX-License-Identifier: AGPL-3.0-or-later
# MORPHEUS_TEST_LAUNCHER is empty for native builds; cross builds (Emscripten)
# pass the emulator that runs the compiled programs.

foreach(required IN ITEMS
    MORPHEUS_PUBLIC_PREVERB_TABLE_TEST
    MORPHEUS_STEMLIB
    MORPHEUS_PUBLIC_PREVERB_TABLE_WORK_DIR)
  if(NOT DEFINED ${required})
    message(FATAL_ERROR "${required} is required")
  endif()
endforeach()

set(table "Latin/rule_files/raw_preverbs.table")
file(STRINGS "${MORPHEUS_STEMLIB}/${table}" lines REGEX "^[^#]")
list(LENGTH lines count)
if(count LESS 50)
  message(FATAL_ERROR "unexpected ${table}: ${count} lines")
endif()
set(repeated ${lines} ${lines})
set(reversed ${lines})
list(REVERSE reversed)

file(REMOVE_RECURSE "${MORPHEUS_PUBLIC_PREVERB_TABLE_WORK_DIR}")
set(roots)
foreach(name IN ITEMS repeated reversed)
  set(root "${MORPHEUS_PUBLIC_PREVERB_TABLE_WORK_DIR}/${name}")
  file(MAKE_DIRECTORY "${root}")
  file(COPY "${MORPHEUS_STEMLIB}/Latin" DESTINATION "${root}")
  list(JOIN ${name} "\n" content)
  file(WRITE "${root}/${table}" "${content}\n")
  list(APPEND roots "${root}")
endforeach()

# In the Greek table, two preverbs of one letter before para/: it is then read
# as par and a, which give para/ again. And two that can part a word made of
# the same letter in very many ways.
set(table "Greek/rule_files/raw_preverbs.table")
file(READ "${MORPHEUS_STEMLIB}/${table}" content)
set(greek "${MORPHEUS_PUBLIC_PREVERB_TABLE_WORK_DIR}/greek")
file(MAKE_DIRECTORY "${greek}")
file(COPY "${MORPHEUS_STEMLIB}/Greek" DESTINATION "${greek}")
file(WRITE "${greek}/${table}" "par para/\na a)na/\nn k\nnn r\n${content}")

execute_process(
  COMMAND ${MORPHEUS_TEST_LAUNCHER} "${MORPHEUS_PUBLIC_PREVERB_TABLE_TEST}"
          "${MORPHEUS_STEMLIB}" "${greek}" ${roots}
  TIMEOUT 60
  RESULT_VARIABLE test_result
  OUTPUT_VARIABLE test_output
  ERROR_VARIABLE test_error
)
if(NOT test_result EQUAL 0)
  message(FATAL_ERROR
    "public preverb-table test failed (${test_result}):\n"
    "${test_output}${test_error}")
endif()
