# SPDX-License-Identifier: AGPL-3.0-or-later
# Runs the test under a Turkish locale, made for it where localedef can. The
# system's own is tried too. Without any, the test is skipped.

foreach(required IN ITEMS
    MORPHEUS_PUBLIC_LOCALE_TEST
    MORPHEUS_STEMLIB
    MORPHEUS_PUBLIC_LOCALE_WORK_DIR)
  if(NOT DEFINED ${required})
    message(FATAL_ERROR "${required} is required")
  endif()
endforeach()

file(REMOVE_RECURSE "${MORPHEUS_PUBLIC_LOCALE_WORK_DIR}")
file(MAKE_DIRECTORY "${MORPHEUS_PUBLIC_LOCALE_WORK_DIR}")
set(made "${MORPHEUS_PUBLIC_LOCALE_WORK_DIR}/tr_TR.UTF-8")
find_program(LOCALEDEF localedef)
if(LOCALEDEF)
  # -c: localedef may warn and still write the locale.
  execute_process(
    COMMAND "${LOCALEDEF}" -c -i tr_TR -f UTF-8 "${made}"
    OUTPUT_QUIET
    ERROR_QUIET
  )
endif()

set(status 77)
if(EXISTS "${made}/LC_CTYPE")
  execute_process(
    COMMAND "${CMAKE_COMMAND}" -E env
            "LOCPATH=${MORPHEUS_PUBLIC_LOCALE_WORK_DIR}"
            "${MORPHEUS_PUBLIC_LOCALE_TEST}" "${MORPHEUS_STEMLIB}" tr_TR.UTF-8
    RESULT_VARIABLE status
    OUTPUT_VARIABLE output
    ERROR_VARIABLE output
  )
endif()
if(status EQUAL 77)
  execute_process(
    COMMAND "${MORPHEUS_PUBLIC_LOCALE_TEST}" "${MORPHEUS_STEMLIB}"
            tr_TR.UTF-8 tr_TR.utf8 tr_TR.ISO8859-9 tr_TR az_AZ.UTF-8
    RESULT_VARIABLE status
    OUTPUT_VARIABLE output
    ERROR_VARIABLE output
  )
endif()
if(status EQUAL 77)
  message(STATUS "SKIPPED: no locale where tolower('I') is not 'i'")
elseif(NOT status EQUAL 0)
  message(FATAL_ERROR "public locale test failed (${status}):\n${output}")
else()
  message(STATUS "${output}")
endif()
