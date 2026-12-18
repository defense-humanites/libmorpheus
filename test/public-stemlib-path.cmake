# SPDX-License-Identifier: AGPL-3.0-or-later

foreach(required IN ITEMS
    MORPHEUS_PUBLIC_STEMLIB_PATH_TEST
    MORPHEUS_STEMLIB
    MORPHEUS_PUBLIC_STEMLIB_PATH_WORK_DIR)
  if(NOT DEFINED ${required})
    message(FATAL_ERROR "${required} is required")
  endif()
endforeach()

set(colon "${MORPHEUS_PUBLIC_STEMLIB_PATH_WORK_DIR}/with:colon")
file(REMOVE_RECURSE "${MORPHEUS_PUBLIC_STEMLIB_PATH_WORK_DIR}")
file(MAKE_DIRECTORY "${colon}/stemlib")
file(COPY "${MORPHEUS_STEMLIB}/Latin" DESTINATION "${colon}/stemlib")
get_filename_component(source_dir "${MORPHEUS_STEMLIB}" DIRECTORY)
get_filename_component(source_name "${MORPHEUS_STEMLIB}" NAME)

foreach(arguments IN ITEMS "${source_dir}|${source_name}" "${colon}|stemlib|private")
  string(REPLACE "|" ";" arguments "${arguments}")
  execute_process(
    COMMAND "${MORPHEUS_PUBLIC_STEMLIB_PATH_TEST}" ${arguments}
    RESULT_VARIABLE status
    OUTPUT_VARIABLE output
    ERROR_VARIABLE output
  )
  if(NOT status EQUAL 0)
    message(FATAL_ERROR
      "public stemlib-path test failed for ${arguments} (${status}):\n"
      "${output}")
  endif()
endforeach()
