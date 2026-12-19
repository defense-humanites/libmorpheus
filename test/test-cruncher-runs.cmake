# SPDX-License-Identifier: AGPL-3.0-or-later

# Run an installed or packaged cruncher from its own place: it has to find
# the library beside it without any help from the environment.
function(morpheus_check_cruncher_runs cruncher work_dir)
  get_filename_component(
    source_dir "${CMAKE_CURRENT_FUNCTION_LIST_DIR}/.." ABSOLUTE
  )
  set(input "${work_dir}/cruncher-input.txt")
  file(WRITE "${input}" "rosarum\n")
  execute_process(
    COMMAND
      "${CMAKE_COMMAND}" -E env
      --unset=LD_LIBRARY_PATH
      --unset=DYLD_LIBRARY_PATH
      --unset=DYLD_FALLBACK_LIBRARY_PATH
      "MORPHLIB=${source_dir}/stemlib"
      "${cruncher}" -L -S
    INPUT_FILE "${input}"
    WORKING_DIRECTORY "${work_dir}"
    RESULT_VARIABLE run_result
    OUTPUT_VARIABLE run_output
    ERROR_VARIABLE run_error
  )
  if(NOT run_result EQUAL 0 OR NOT run_output MATCHES "rosa")
    message(FATAL_ERROR
      "cruncher does not run from ${cruncher} (${run_result}):\n"
      "${run_output}\n${run_error}"
    )
  endif()
endfunction()

# The same for scando, whose input needs no stem library but its path.
function(morpheus_check_scando_runs scando work_dir)
  get_filename_component(
    source_dir "${CMAKE_CURRENT_FUNCTION_LIST_DIR}/.." ABSOLUTE
  )
  set(input "${work_dir}/scando-input.txt")
  file(WRITE "${input}" "Arma virumque cano, Troiae qui primus ab oris\n")
  execute_process(
    COMMAND
      "${CMAKE_COMMAND}" -E env
      --unset=LD_LIBRARY_PATH
      --unset=DYLD_LIBRARY_PATH
      --unset=DYLD_FALLBACK_LIBRARY_PATH
      "MORPHLIB=${source_dir}/stemlib"
      "${scando}" -L -m hexameter
    INPUT_FILE "${input}"
    WORKING_DIRECTORY "${work_dir}"
    RESULT_VARIABLE run_result
    OUTPUT_VARIABLE run_output
    ERROR_VARIABLE run_error
  )
  string(FIND "${run_output}" "-uu|-uu|--|--|-uu|-x" scansion_at)
  if(NOT run_result EQUAL 0 OR scansion_at EQUAL -1)
    message(FATAL_ERROR
      "scando does not run from ${scando} (${run_result}):\n"
      "${run_output}\n${run_error}"
    )
  endif()
endfunction()
