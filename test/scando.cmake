# SPDX-License-Identifier: AGPL-3.0-or-later

# The output of scando, which scripts may read.

foreach(required IN ITEMS MORPHEUS_SCANDO MORPHEUS_STEMLIB MORPHEUS_WORK_DIR)
  if(NOT DEFINED ${required})
    message(FATAL_ERROR "${required} is required")
  endif()
endforeach()

function(check_scando expected_result text expected)
  set(input "${MORPHEUS_WORK_DIR}/input.txt")
  file(WRITE "${input}" "${text}")
  execute_process(
    COMMAND "${CMAKE_COMMAND}" -E env "MORPHLIB=${MORPHEUS_STEMLIB}"
            "${MORPHEUS_SCANDO}" ${ARGN}
    INPUT_FILE "${input}"
    RESULT_VARIABLE result
    OUTPUT_VARIABLE output
    ERROR_VARIABLE error
  )
  if(NOT result EQUAL expected_result OR NOT output STREQUAL expected)
    message(FATAL_ERROR
      "scando ${ARGN} (${result}):\n[${output}]\nexpected "
      "(${expected_result}):\n[${expected}]\n${error}")
  endif()
endfunction()

# Comments pass, empty lines do not.
check_scando(0 "# Aeneid\n\nArma virumque cano, Troiae qui primus ab oris\n"
  "# Aeneid\nArma virumque cano, Troiae qui primus ab oris\nscansion:  -uu|-uu|--|--|-uu|-x  60\n"
  -L -m hexameter)
# A couplet, and quantities that the text gives.
check_scando(0
  "ta_ ta_ ta_ ta_ ta_ ta_ ta_ ta_ ta_ta^ta^ ta_ ta_\nta_ ta_ ta_ ta_ ta_ ta_ta^ta^ta_ta^ta^ta_\n"
  "ta_ ta_ ta_ ta_ ta_ ta_ ta_ ta_ ta_ta^ta^ ta_ ta_\nscansion:  --|--|--|--|-uu|-x  0\nta_ ta_ ta_ ta_ ta_ ta_ta^ta^ta_ta^ta^ta_\nscansion:  --|--|-|-uu|-uu|x  0\n"
  -L -s -m elegiac)
# Without a meter, the words.
check_scando(0 "ta_ta^ xyz\n"
  "ta_ta^ xyz\nscansion:  -? -\n" -L -s)
# Prose is refused.
check_scando(0 "ta^ta^ta^ta^\n" "ta^ta^ta^ta^\nscansion:  none\n"
  -L -s -m hexameter)
# One bad line does not stop the others.
string(ASCII 1 control)
check_scando(1 "arca ta_\n${control}\nta_\n"
  "arca ta_\nscansion:  -u -\n${control}\nta_\nscansion:  -\n" -L -s)
check_scando(1 "" "" -m limerick)
