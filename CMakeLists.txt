# SPDX-License-Identifier: AGPL-3.0-or-later

cmake_minimum_required(VERSION 3.25)

project(
  libmorpheus
  VERSION 0.11.0
  DESCRIPTION "Modernization of the Morpheus morphological analyzer"
  LANGUAGES C
)

set(MORPHEUS_ABI_VERSION 2)
set(MORPHEUS_SOVERSION 1)

include(CTest)
include(GNUInstallDirs)
include(CMakePackageConfigHelpers)
find_package(Threads REQUIRED)

if(BUILD_TESTING)
  add_test(
    NAME historical_utility_scope
    COMMAND
      "${CMAKE_COMMAND}"
      "-DMORPHEUS_SOURCE_DIR=${PROJECT_SOURCE_DIR}"
      -P "${PROJECT_SOURCE_DIR}/test/historical-utility-scope.cmake"
  )
  add_test(
    NAME public_api_documentation
    COMMAND
      "${CMAKE_COMMAND}"
      "-DMORPHEUS_SOURCE_DIR=${PROJECT_SOURCE_DIR}"
      -P "${PROJECT_SOURCE_DIR}/test/public-api-documentation.cmake"
  )
  add_test(
    NAME release_metadata
    COMMAND
      "${CMAKE_COMMAND}"
      "-DMORPHEUS_SOURCE_DIR=${PROJECT_SOURCE_DIR}"
      "-DMORPHEUS_PROJECT_VERSION=${PROJECT_VERSION}"
      "-DMORPHEUS_ABI_VERSION=${MORPHEUS_ABI_VERSION}"
      "-DMORPHEUS_SOVERSION=${MORPHEUS_SOVERSION}"
      -P "${PROJECT_SOURCE_DIR}/test/release-metadata.cmake"
  )
  add_test(
    NAME release_notes
    COMMAND
      "${CMAKE_COMMAND}"
      "-DMORPHEUS_SOURCE_DIR=${PROJECT_SOURCE_DIR}"
      "-DMORPHEUS_PROJECT_VERSION=${PROJECT_VERSION}"
      -P "${PROJECT_SOURCE_DIR}/test/release-notes.cmake"
  )
  add_test(
    NAME license_boundary
    COMMAND
      "${CMAKE_COMMAND}"
      "-DMORPHEUS_SOURCE_DIR=${PROJECT_SOURCE_DIR}"
      -P "${PROJECT_SOURCE_DIR}/test/license-boundary.cmake"
  )
  add_test(
    NAME stemlib_redistribution_policy
    COMMAND
      "${CMAKE_COMMAND}"
      "-DMORPHEUS_SOURCE_DIR=${PROJECT_SOURCE_DIR}"
      -P "${PROJECT_SOURCE_DIR}/test/stemlib-redistribution-policy.cmake"
  )
  add_test(
    NAME node_package_metadata
    COMMAND
      "${CMAKE_COMMAND}"
      "-DMORPHEUS_SOURCE_DIR=${PROJECT_SOURCE_DIR}"
      -P "${PROJECT_SOURCE_DIR}/test/node-package-metadata.cmake"
  )
  add_test(
    NAME data_package_metadata
    COMMAND
      "${CMAKE_COMMAND}"
      "-DMORPHEUS_SOURCE_DIR=${PROJECT_SOURCE_DIR}"
      -P "${PROJECT_SOURCE_DIR}/test/data-package-metadata.cmake"
  )
  add_test(
    NAME python_package_metadata
    COMMAND
      "${CMAKE_COMMAND}"
      "-DMORPHEUS_SOURCE_DIR=${PROJECT_SOURCE_DIR}"
      -P "${PROJECT_SOURCE_DIR}/test/python-package-metadata.cmake"
  )
  add_test(
    NAME wasm_package_metadata
    COMMAND
      "${CMAKE_COMMAND}"
      "-DMORPHEUS_SOURCE_DIR=${PROJECT_SOURCE_DIR}"
      "-DMORPHEUS_PROJECT_VERSION=${PROJECT_VERSION}"
      "-DMORPHEUS_ABI_VERSION=${MORPHEUS_ABI_VERSION}"
      -P "${PROJECT_SOURCE_DIR}/test/wasm-package-metadata.cmake"
  )
endif()

option(MORPHEUS_BUILD_CRUNCHER "Build the legacy-compatible cruncher CLI" ON)
option(
  MORPHEUS_BUILD_SCANDO
  "Build the scando CLI, which scans verse"
  ${MORPHEUS_BUILD_CRUNCHER}
)
option(
  MORPHEUS_BUILD_NODE_BINDING
  "Build the experimental Node-API binding addon"
  OFF
)
option(
  MORPHEUS_BUILD_STEMLIB_TOOLS
  "Build internal stemlib-production tools by default"
  OFF
)
if(EMSCRIPTEN)
  set(MORPHEUS_BUILD_WASM_DEFAULT ON)
else()
  set(MORPHEUS_BUILD_WASM_DEFAULT OFF)
endif()
option(
  MORPHEUS_BUILD_WASM
  "Build the WebAssembly distribution module (requires Emscripten)"
  ${MORPHEUS_BUILD_WASM_DEFAULT}
)
if(MORPHEUS_BUILD_WASM AND NOT EMSCRIPTEN)
  message(FATAL_ERROR "MORPHEUS_BUILD_WASM requires the Emscripten toolchain")
endif()
if(EMSCRIPTEN)
  # Emscripten links a single WebAssembly module; the runtime archive feeds
  # that link instead of being installed as a shared object.
  set(MORPHEUS_LIBRARY_TYPE STATIC)
  if(BUILD_TESTING)
    include(cmake/EmscriptenTesting.cmake)
  endif()
else()
  set(MORPHEUS_LIBRARY_TYPE SHARED)
endif()
set(
  MORPHEUS_STEMLIB_QUALIFICATION_PROFILE
  "portable"
  CACHE STRING
  "Toolchain policy used to qualify reproducible stemlib production"
)
set_property(
  CACHE MORPHEUS_STEMLIB_QUALIFICATION_PROFILE PROPERTY STRINGS
  portable github-ubuntu-24.04-gcc-14-python-3.12
)
option(
  MORPHEUS_ENABLE_SANITIZERS
  "Build the runtime with AddressSanitizer and UndefinedBehaviorSanitizer"
  OFF
)
option(
  MORPHEUS_ENABLE_THREAD_SANITIZER
  "Build the runtime with ThreadSanitizer"
  OFF
)

if(MORPHEUS_ENABLE_SANITIZERS AND MORPHEUS_ENABLE_THREAD_SANITIZER)
  message(FATAL_ERROR "AddressSanitizer and ThreadSanitizer cannot be combined")
endif()

set(
  MORPHEUS_STEMLIB_DIR
  "${PROJECT_SOURCE_DIR}/vendor/alpheios-morpheus/dist/stemlib"
  CACHE PATH
  "Path containing the precompiled Greek stemlib"
)

# Build the runtime against the ISO C17 language surface. POSIX interfaces used
# by the compatibility layer are requested explicitly at their call sites.
set(CMAKE_C_STANDARD 17)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)
set(CMAKE_C_VISIBILITY_PRESET hidden)

add_library(morpheus_build_options INTERFACE)
target_include_directories(
  morpheus_build_options
  INTERFACE
    "${PROJECT_SOURCE_DIR}/src/includes"
)
target_compile_options(
  morpheus_build_options
  INTERFACE
    # GCC 10 made this the default; keeping it explicit prevents a regression
    # to the historical common-symbol behaviour on older toolchains.
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-fno-common>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Wformat=2>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=format>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Wpedantic>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=pedantic>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=strict-prototypes>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=old-style-definition>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=char-subscripts>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=comment>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=parentheses>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=conversion>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=sign-conversion>
    $<$<COMPILE_LANG_AND_ID:C,GNU>:-Werror=overflow>
    $<$<COMPILE_LANG_AND_ID:C,Clang,AppleClang>:-Werror=constant-conversion>
    $<$<COMPILE_LANG_AND_ID:C,GNU>:-Werror=format-overflow>
    $<$<COMPILE_LANG_AND_ID:C,GNU>:-Werror=format-truncation>
)

if(MORPHEUS_ENABLE_SANITIZERS)
  if(CMAKE_C_COMPILER_ID MATCHES "GNU|Clang")
    target_compile_options(
      morpheus_build_options
      INTERFACE
        -fsanitize=address,undefined
        -fno-omit-frame-pointer
        -fno-sanitize-recover=all
    )
    target_link_options(
      morpheus_build_options
      INTERFACE
        -fsanitize=address,undefined
        -fno-sanitize-recover=all
    )
  else()
    message(
      FATAL_ERROR
      "MORPHEUS_ENABLE_SANITIZERS requires GCC, Clang, or AppleClang"
    )
  endif()
endif()

if(MORPHEUS_ENABLE_THREAD_SANITIZER)
  if(CMAKE_C_COMPILER_ID MATCHES "GNU|Clang")
    target_compile_options(
      morpheus_build_options
      INTERFACE
        -fsanitize=thread
        -fno-omit-frame-pointer
        -fno-sanitize-recover=all
    )
    target_link_options(
      morpheus_build_options
      INTERFACE
        -fsanitize=thread
        -fno-sanitize-recover=all
    )
  else()
    message(
      FATAL_ERROR
      "MORPHEUS_ENABLE_THREAD_SANITIZER requires GCC or Clang"
    )
  endif()
endif()

add_library(morpheus_greeklib STATIC
  src/greeklib/Fclose.c
  src/greeklib/addaccent.c
  src/greeklib/addbreath.c
  src/greeklib/aspirate.c
  src/greeklib/beta_tolower.c
  src/greeklib/binlook.c
  src/greeklib/checkaccent.c
  src/greeklib/cinsert.c
  src/greeklib/do_dissim.c
  src/greeklib/endsinstr.c
  src/greeklib/getaccent.c
  src/greeklib/getaccp.c
  src/greeklib/getbreath.c
  src/greeklib/getquantity.c
  src/greeklib/getsyll.c
  src/greeklib/gkstrlen.c
  src/greeklib/hasaccent.c
  src/greeklib/hasdiaer.c
  src/greeklib/hasquant.c
  src/greeklib/isblank.c
  src/greeklib/isdiphth.c
  src/greeklib/issubstring.c
  src/greeklib/keyio.c
  src/greeklib/longbyposition.c
  src/greeklib/naccents.c
  src/greeklib/normucase.c
  src/greeklib/nsylls.c
  src/greeklib/quantprim.c
  src/greeklib/shortanalog.c
  src/greeklib/sprntGkflags.c
  src/greeklib/standalpha.c
  src/greeklib/standword.c
  src/greeklib/stripacc.c
  src/greeklib/stripacute.c
  src/greeklib/stripbreath.c
  src/greeklib/stripchar.c
  src/greeklib/stripdiaer.c
  src/greeklib/stripmeta.c
  src/greeklib/stripquant.c
  src/greeklib/stripstemsep.c
  src/greeklib/stripzeroend.c
  src/greeklib/strsqz.c
  src/greeklib/subchar.c
  src/greeklib/vaxwords.c
  src/greeklib/xstrings.c
  src/greeklib/zap2ndbreath.c
)
target_link_libraries(morpheus_greeklib PUBLIC morpheus_build_options)
target_compile_options(
  morpheus_greeklib
  PRIVATE
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-function-declaration>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-int>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=incompatible-pointer-types>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=return-type>
)

if(BUILD_TESTING)
  add_executable(morpheus_stemlib_abi_test test/stemlib-abi.c)
  target_link_libraries(
    morpheus_stemlib_abi_test PRIVATE morpheus_build_options
  )
  add_test(NAME stemlib_abi COMMAND morpheus_stemlib_abi_test)
endif()

add_library(morpheus_morphlib STATIC
  src/morphlib/adddomain.c
  src/morphlib/addninfix.c
  src/morphlib/antepenform.c
  src/morphlib/augment.c
  src/morphlib/beta2rtf.c
  src/morphlib/beta2smarta.c
  src/morphlib/cmpend.c
  src/morphlib/conjstem.c
  src/morphlib/endio.c
  src/morphlib/errormess.c
  src/morphlib/fixacc.c
  src/morphlib/gkstring.c
  src/morphlib/gktoasc.c
  src/morphlib/indkeys.c
  src/morphlib/is_thirdmono.c
  src/morphlib/loadeuph.c
  src/morphlib/markstem.c
  src/morphlib/morphflags.c
  src/morphlib/morphkeys.c
  src/morphlib/morphpath.c
  src/morphlib/morphstrcmp.c
  src/morphlib/new_val.c
  src/morphlib/nextkey.c
  src/morphlib/numovable.c
  src/morphlib/penultform.c
  src/morphlib/pres_redup.c
  src/morphlib/preverb.c
  src/morphlib/preverb2.c
  src/morphlib/preverb3.c
  src/morphlib/retrentry.c
  src/morphlib/setlang.c
  src/morphlib/smk2beta.c
  src/morphlib/sprntGkflags.c
  src/morphlib/standphon.c
  src/morphlib/trimwhite.c
  src/morphlib/ultform.c
  src/morphlib/ulttakescirc.c
)
target_link_libraries(
  morpheus_morphlib
  PUBLIC morpheus_build_options
  PRIVATE morpheus_greeklib
)
target_compile_options(
  morpheus_morphlib
  PRIVATE
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-function-declaration>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-int>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=incompatible-pointer-types>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=return-type>
)

if(BUILD_TESTING)
  add_executable(morpheus_runtime_context_test test/runtime-context.c)
  target_link_libraries(
    morpheus_runtime_context_test
    PRIVATE morpheus_morphlib morpheus_build_options
  )
  add_test(NAME runtime_context COMMAND morpheus_runtime_context_test)
  add_executable(morpheus_byte_conversion_test test/byte-conversion.c)
  target_link_libraries(
    morpheus_byte_conversion_test
    PRIVATE morpheus_morphlib morpheus_build_options
  )
  add_test(NAME byte_conversion COMMAND morpheus_byte_conversion_test)
  add_executable(morpheus_byte_collation_test test/byte-collation.c)
  target_link_libraries(
    morpheus_byte_collation_test
    PRIVATE morpheus_morphlib morpheus_build_options
  )
  add_test(NAME byte_collation COMMAND morpheus_byte_collation_test)
  add_executable(morpheus_morphflag_bounds_test test/morphflag-bounds.c)
  target_link_libraries(
    morpheus_morphflag_bounds_test
    PRIVATE morpheus_morphlib morpheus_build_options
  )
  add_test(NAME morphflag_bounds COMMAND morpheus_morphflag_bounds_test)
  add_executable(morpheus_stemlib_io_test test/stemlib-io.c)
  target_link_libraries(
    morpheus_stemlib_io_test
    PRIVATE morpheus_morphlib morpheus_build_options
  )
  add_test(
    NAME stemlib_io
    COMMAND
      morpheus_stemlib_io_test
      "${CMAKE_CURRENT_BINARY_DIR}/stemlib-io-test.bin"
  )
  add_executable(
    morpheus_stemlib_binary_equivalence_test
    test/stemlib-binary-equivalence.c
  )
  target_link_libraries(
    morpheus_stemlib_binary_equivalence_test
    PRIVATE morpheus_morphlib morpheus_build_options
  )
  add_executable(
    morpheus_gkstring_helper_context_test
    test/gkstring-helper-context.c
  )
  target_link_libraries(
    morpheus_gkstring_helper_context_test
    PRIVATE morpheus_morphlib morpheus_build_options
  )
  add_test(
    NAME gkstring_helper_context
    COMMAND morpheus_gkstring_helper_context_test
  )
  add_executable(morpheus_binlook_test test/binlook.c)
  target_link_libraries(
    morpheus_binlook_test
    PRIVATE morpheus_greeklib morpheus_build_options
  )
  add_test(NAME binlook COMMAND morpheus_binlook_test)
  add_executable(morpheus_longbyposition_test test/longbyposition.c)
  target_link_libraries(
    morpheus_longbyposition_test
    PRIVATE morpheus_greeklib morpheus_build_options
  )
  add_test(NAME longbyposition COMMAND morpheus_longbyposition_test)
  set_tests_properties(
    runtime_context gkstring_helper_context binlook
    PROPERTIES ENVIRONMENT "MORPHLIB=${PROJECT_SOURCE_DIR}/stemlib"
  )
  if(MORPHEUS_ENABLE_SANITIZERS)
    set_property(
      TEST runtime_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
    set_property(
      TEST gkstring_helper_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
    set_property(
      TEST binlook APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
  endif()
endif()

add_library(morpheus_gkends STATIC
  src/gkends/acccompos.c
  src/gkends/checkforbreath.c
  src/gkends/contract.c
  src/gkends/countendtables.c
  src/gkends/endindex.c
  src/gkends/euphend.c
  src/gkends/expendtable.c
  src/gkends/fixeta.c
  src/gkends/getcurrend.c
  src/gkends/indexendtables.c
  src/gkends/lcontr.c
  src/gkends/merge.c
  src/gkends/mkend.c
  src/gkends/nextsufftab.c
  src/gkends/retrends.c
  src/gkends/stor.c
)
target_link_libraries(
  morpheus_gkends
  PUBLIC morpheus_build_options
  PRIVATE morpheus_morphlib morpheus_greeklib
)
target_compile_options(
  morpheus_gkends
  PRIVATE
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-function-declaration>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-int>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=incompatible-pointer-types>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=return-type>
)

set(morpheus_stemlib_tool_exclusion EXCLUDE_FROM_ALL)
if(MORPHEUS_BUILD_STEMLIB_TOOLS)
  set(morpheus_stemlib_tool_exclusion)
endif()

add_executable(
  morpheus_stemlib_buildword
  ${morpheus_stemlib_tool_exclusion}
  src/gkends/expwordmain.c
)
add_executable(
  morpheus_stemlib_buildend
  ${morpheus_stemlib_tool_exclusion}
  src/gkends/expendmain.c
)
add_executable(
  morpheus_stemlib_indendtables
  ${morpheus_stemlib_tool_exclusion}
  src/gkends/imain.c
)
add_executable(
  morpheus_stemlib_buildderiv
  ${morpheus_stemlib_tool_exclusion}
  src/gkends/expsuffmain.c
)
add_executable(
  morpheus_stemlib_indderivtables
  ${morpheus_stemlib_tool_exclusion}
  src/gkends/smain.c
)

set(morpheus_stemlib_ending_tools
  morpheus_stemlib_buildword
  morpheus_stemlib_buildend
  morpheus_stemlib_indendtables
  morpheus_stemlib_buildderiv
  morpheus_stemlib_indderivtables
)
foreach(stemlib_tool IN LISTS morpheus_stemlib_ending_tools)
  target_link_libraries(
    ${stemlib_tool}
    PRIVATE
      morpheus_gkends
      morpheus_morphlib
      morpheus_greeklib
      morpheus_build_options
  )
  target_compile_options(
    ${stemlib_tool}
    PRIVATE
      $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-function-declaration>
      $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-int>
      $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=incompatible-pointer-types>
      $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=return-type>
  )
endforeach()
set_target_properties(
  morpheus_stemlib_buildword PROPERTIES OUTPUT_NAME buildword
)
set_target_properties(
  morpheus_stemlib_buildend PROPERTIES OUTPUT_NAME buildend
)
set_target_properties(
  morpheus_stemlib_indendtables PROPERTIES OUTPUT_NAME indendtables
)
set_target_properties(
  morpheus_stemlib_buildderiv PROPERTIES OUTPUT_NAME buildderiv
)
set_target_properties(
  morpheus_stemlib_indderivtables PROPERTIES OUTPUT_NAME indderivtables
)
if(MORPHEUS_BUILD_STEMLIB_TOOLS)
  add_custom_target(
    morpheus_stemlib_ending_tools ALL
    DEPENDS ${morpheus_stemlib_ending_tools}
  )
else()
  add_custom_target(
    morpheus_stemlib_ending_tools
    DEPENDS ${morpheus_stemlib_ending_tools}
  )
endif()

add_executable(
  morpheus_stemlib_indexnoms
  ${morpheus_stemlib_tool_exclusion}
  src/gkdict/indexnoms.main.c
  src/gkdict/indexstems.c
)
add_executable(
  morpheus_stemlib_indexvbs
  ${morpheus_stemlib_tool_exclusion}
  src/gkdict/indexvbs.main.c
  src/gkdict/indexstems.c
)
add_executable(morpheus_stemlib_do_conj ${morpheus_stemlib_tool_exclusion}
  src/gener/conjmain.c src/gener/conjsys.c src/gener/combconj.c
  src/gener/ppasstype.c)
set_target_properties(morpheus_stemlib_do_conj PROPERTIES OUTPUT_NAME do_conj)
target_link_libraries(morpheus_stemlib_do_conj PRIVATE morpheus_gkends)
set(morpheus_stemlib_lexical_tools
  morpheus_stemlib_do_conj
  morpheus_stemlib_indexnoms
  morpheus_stemlib_indexvbs
)
foreach(stemlib_tool IN LISTS morpheus_stemlib_lexical_tools)
  target_link_libraries(
    ${stemlib_tool}
    PRIVATE morpheus_morphlib morpheus_greeklib morpheus_build_options
  )
  target_compile_options(
    ${stemlib_tool}
    PRIVATE
      $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-function-declaration>
      $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-int>
      $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=incompatible-pointer-types>
      $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=return-type>
  )
endforeach()
set_target_properties(
  morpheus_stemlib_indexnoms PROPERTIES OUTPUT_NAME indexnoms
)
set_target_properties(
  morpheus_stemlib_indexvbs PROPERTIES OUTPUT_NAME indexvbs
)
if(MORPHEUS_BUILD_STEMLIB_TOOLS)
  add_custom_target(
    morpheus_stemlib_lexical_tools ALL
    DEPENDS ${morpheus_stemlib_lexical_tools}
  )
else()
  add_custom_target(
    morpheus_stemlib_lexical_tools
    DEPENDS ${morpheus_stemlib_lexical_tools}
  )
endif()

if(MORPHEUS_BUILD_STEMLIB_TOOLS)
  find_package(Python3 REQUIRED COMPONENTS Interpreter)
  if(MORPHEUS_STEMLIB_QUALIFICATION_PROFILE STREQUAL
     "github-ubuntu-24.04-gcc-14-python-3.12")
    if(NOT CMAKE_SYSTEM_NAME STREQUAL "Linux" OR
       NOT CMAKE_SYSTEM_PROCESSOR MATCHES "^(x86_64|amd64|AMD64)$" OR
       NOT CMAKE_C_COMPILER_ID STREQUAL "GNU" OR
       NOT CMAKE_C_COMPILER_VERSION MATCHES "^14[.]" OR
       NOT Python3_VERSION MATCHES "^3[.]12([.]|$)")
      message(FATAL_ERROR
        "stemlib qualification profile mismatch: "
        "system=${CMAKE_SYSTEM_NAME}/${CMAKE_SYSTEM_PROCESSOR}, "
        "compiler=${CMAKE_C_COMPILER_ID}/${CMAKE_C_COMPILER_VERSION}, "
        "python=${Python3_VERSION}")
    endif()
  elseif(NOT MORPHEUS_STEMLIB_QUALIFICATION_PROFILE STREQUAL "portable")
    message(FATAL_ERROR
      "unknown stemlib qualification profile: "
      "${MORPHEUS_STEMLIB_QUALIFICATION_PROFILE}")
  endif()
  set(morpheus_source_revision unavailable)
  find_package(Git QUIET)
  if(GIT_FOUND)
    execute_process(
      COMMAND "${GIT_EXECUTABLE}" rev-parse --verify HEAD
      WORKING_DIRECTORY "${PROJECT_SOURCE_DIR}"
      RESULT_VARIABLE morpheus_revision_result
      OUTPUT_VARIABLE morpheus_revision_output
      OUTPUT_STRIP_TRAILING_WHITESPACE
      ERROR_QUIET
    )
    string(LENGTH "${morpheus_revision_output}" morpheus_revision_length)
    if(morpheus_revision_result EQUAL 0 AND
       morpheus_revision_output MATCHES "^[0-9a-f]+$" AND
       morpheus_revision_length EQUAL 40)
      set(morpheus_source_revision "${morpheus_revision_output}")
      execute_process(
        COMMAND "${GIT_EXECUTABLE}" status --porcelain --untracked-files=no
        WORKING_DIRECTORY "${PROJECT_SOURCE_DIR}"
        RESULT_VARIABLE morpheus_dirty_result
        OUTPUT_VARIABLE morpheus_dirty_output
        ERROR_QUIET
      )
      if(morpheus_dirty_result EQUAL 0 AND morpheus_dirty_output)
        string(APPEND morpheus_source_revision "+dirty")
      endif()
    endif()
  endif()

  function(add_stemlib_production_target target_name language stage_name)
    set(stage "${PROJECT_BINARY_DIR}/stemlib-production/${stage_name}")
    add_custom_target(
      ${target_name}
      COMMAND "${CMAKE_COMMAND}" -E remove_directory "${stage}"
      COMMAND
        "${CMAKE_COMMAND}"
        "-DMORPHEUS_STEMLIB_ROOT=${PROJECT_SOURCE_DIR}/stemlib"
        "-DMORPHEUS_STEMLIB_MANIFEST=${PROJECT_SOURCE_DIR}/tools/stemlib-source-manifest.tsv"
        "-DMORPHEUS_STEMLIB_MANIFEST_VALIDATOR=${PROJECT_SOURCE_DIR}/test/stemlib-source-manifest.cmake"
        "-DMORPHEUS_STEMLIB_STAGER=${PROJECT_SOURCE_DIR}/tools/stage-stemlib-sources.cmake"
        "-DMORPHEUS_STEMLIB_BUILDER=${PROJECT_SOURCE_DIR}/tools/build-stemlib-tables.cmake"
        "-DMORPHEUS_STEMLIB_LEXICAL_BUILDER=${PROJECT_SOURCE_DIR}/tools/build-stemlib-lexical.py"
        "-DMORPHEUS_STEMLIB_LEXICAL_MANIFEST=${PROJECT_SOURCE_DIR}/tools/stemlib-lexical-manifest.tsv"
        "-DMORPHEUS_STEMLIB_LEXICAL_CORRECTIONS=${PROJECT_SOURCE_DIR}/tools/stemlib-lexical-corrections.tsv"
        "-DMORPHEUS_STEMLIB_LANGUAGE=${language}"
        "-DMORPHEUS_STEMLIB_STAGE=${stage}"
        "-DMORPHEUS_BUILDEND=$<TARGET_FILE:morpheus_stemlib_buildend>"
        "-DMORPHEUS_BUILDDERIV=$<TARGET_FILE:morpheus_stemlib_buildderiv>"
        "-DMORPHEUS_INDENDTABLES=$<TARGET_FILE:morpheus_stemlib_indendtables>"
        "-DMORPHEUS_INDDERIVTABLES=$<TARGET_FILE:morpheus_stemlib_indderivtables>"
        "-DMORPHEUS_STEMLIB_TOOLS_DIR=$<TARGET_FILE_DIR:morpheus_stemlib_buildword>"
        "-DMORPHEUS_SOURCE_REVISION=${morpheus_source_revision}"
        "-DMORPHEUS_C_COMPILER=${CMAKE_C_COMPILER}"
        "-DMORPHEUS_C_COMPILER_ID=${CMAKE_C_COMPILER_ID}"
        "-DMORPHEUS_C_COMPILER_VERSION=${CMAKE_C_COMPILER_VERSION}"
        "-DMORPHEUS_SYSTEM_NAME=${CMAKE_SYSTEM_NAME}"
        "-DMORPHEUS_SYSTEM_PROCESSOR=${CMAKE_SYSTEM_PROCESSOR}"
        "-DMORPHEUS_QUALIFICATION_PROFILE=${MORPHEUS_STEMLIB_QUALIFICATION_PROFILE}"
        "-DMORPHEUS_PYTHON=${Python3_EXECUTABLE}"
        -P "${PROJECT_SOURCE_DIR}/tools/build-stemlib-distribution.cmake"
      DEPENDS ${morpheus_stemlib_ending_tools} ${morpheus_stemlib_lexical_tools}
      VERBATIM
    )
  endfunction()

  add_stemlib_production_target(
    morpheus_stemlib_production_greek Greek greek
  )
  add_stemlib_production_target(
    morpheus_stemlib_production_latin Latin latin
  )
  add_custom_target(
    morpheus_stemlib_production
    DEPENDS morpheus_stemlib_production_greek morpheus_stemlib_production_latin
  )
  set(morpheus_stemlib_runtime_artifact_dir
      "${PROJECT_BINARY_DIR}/stemlib-runtime-artifacts")
  function(add_stemlib_runtime_artifact_target target_name language stage_name
           production_target)
    set(archive
        "${morpheus_stemlib_runtime_artifact_dir}/morpheus-stemlib-${stage_name}.tar.gz")
    add_custom_target(
      ${target_name}
      COMMAND "${CMAKE_COMMAND}" -E rm -f "${archive}" "${archive}.sha256"
              "${archive}.receipt.json"
      COMMAND "${Python3_EXECUTABLE}"
              "${PROJECT_SOURCE_DIR}/tools/package-stemlib-runtime.py"
              --stage "${PROJECT_BINARY_DIR}/stemlib-production/${stage_name}"
              --language "${language}"
              --output "${archive}"
      DEPENDS ${production_target}
      VERBATIM
    )
  endfunction()
  add_stemlib_runtime_artifact_target(
    morpheus_stemlib_runtime_artifact_greek Greek greek
    morpheus_stemlib_production_greek)
  add_stemlib_runtime_artifact_target(
    morpheus_stemlib_runtime_artifact_latin Latin latin
    morpheus_stemlib_production_latin)
  add_custom_target(
    morpheus_stemlib_runtime_artifacts
    DEPENDS morpheus_stemlib_runtime_artifact_greek
            morpheus_stemlib_runtime_artifact_latin
  )
endif()

if(BUILD_TESTING AND MORPHEUS_BUILD_STEMLIB_TOOLS)
  add_test(
    NAME stemlib_ending_tools_fail_closed
    COMMAND
      ${CMAKE_COMMAND}
      -DMORPHEUS_BUILDEND=$<TARGET_FILE:morpheus_stemlib_buildend>
      -DMORPHEUS_BUILDDERIV=$<TARGET_FILE:morpheus_stemlib_buildderiv>
      -DMORPHEUS_INDENDTABLES=$<TARGET_FILE:morpheus_stemlib_indendtables>
      -DMORPHEUS_INDDERIVTABLES=$<TARGET_FILE:morpheus_stemlib_indderivtables>
      -DMORPHEUS_STEMLIB_ROOT=${PROJECT_SOURCE_DIR}/stemlib
      -DMORPHEUS_WORK_DIR=${PROJECT_BINARY_DIR}/test-stemlib-ending-tools
      -P ${PROJECT_SOURCE_DIR}/test/stemlib-ending-tools.cmake
  )
  add_test(
    NAME stemlib_lexical_tools_fail_closed
    COMMAND
      ${CMAKE_COMMAND}
      -DMORPHEUS_INDEXNOMS=$<TARGET_FILE:morpheus_stemlib_indexnoms>
      -DMORPHEUS_INDEXVBS=$<TARGET_FILE:morpheus_stemlib_indexvbs>
      -DMORPHEUS_WORK_DIR=${PROJECT_BINARY_DIR}/test-stemlib-lexical-tools
      -P ${PROJECT_SOURCE_DIR}/test/stemlib-lexical-tools.cmake
  )
  add_test(
    NAME stemlib_table_build
    COMMAND
      ${CMAKE_COMMAND}
      -DMORPHEUS_STEMLIB_ROOT=${PROJECT_SOURCE_DIR}/stemlib
      -DMORPHEUS_STEMLIB_MANIFEST=${PROJECT_SOURCE_DIR}/tools/stemlib-source-manifest.tsv
      -DMORPHEUS_STEMLIB_BINARY_EXCEPTIONS=${PROJECT_SOURCE_DIR}/test/stemlib-binary-baseline-exceptions.tsv
      -DMORPHEUS_STEMLIB_MANIFEST_VALIDATOR=${PROJECT_SOURCE_DIR}/test/stemlib-source-manifest.cmake
      -DMORPHEUS_STEMLIB_STAGER=${PROJECT_SOURCE_DIR}/tools/stage-stemlib-sources.cmake
      -DMORPHEUS_STEMLIB_BUILDER=${PROJECT_SOURCE_DIR}/tools/build-stemlib-tables.cmake
      -DMORPHEUS_PRODUCTION_RECIPE=${PROJECT_SOURCE_DIR}/tools/build-stemlib-distribution.cmake
      -DMORPHEUS_BUILDEND=$<TARGET_FILE:morpheus_stemlib_buildend>
      -DMORPHEUS_BUILDDERIV=$<TARGET_FILE:morpheus_stemlib_buildderiv>
      -DMORPHEUS_INDENDTABLES=$<TARGET_FILE:morpheus_stemlib_indendtables>
      -DMORPHEUS_INDDERIVTABLES=$<TARGET_FILE:morpheus_stemlib_indderivtables>
      -DMORPHEUS_SOURCE_REVISION=${morpheus_source_revision}
      -DMORPHEUS_C_COMPILER=${CMAKE_C_COMPILER}
      -DMORPHEUS_C_COMPILER_ID=${CMAKE_C_COMPILER_ID}
      -DMORPHEUS_C_COMPILER_VERSION=${CMAKE_C_COMPILER_VERSION}
      -DMORPHEUS_SYSTEM_NAME=${CMAKE_SYSTEM_NAME}
      -DMORPHEUS_SYSTEM_PROCESSOR=${CMAKE_SYSTEM_PROCESSOR}
      -DMORPHEUS_QUALIFICATION_PROFILE=${MORPHEUS_STEMLIB_QUALIFICATION_PROFILE}
      -DMORPHEUS_WORK_DIR=${PROJECT_BINARY_DIR}/test-stemlib-table-build
      -P ${PROJECT_SOURCE_DIR}/test/stemlib-table-build.cmake
  )
  set_tests_properties(stemlib_table_build PROPERTIES TIMEOUT 600)
  add_test(NAME stemlib_lexical_build
    COMMAND ${Python3_EXECUTABLE}
      ${PROJECT_SOURCE_DIR}/test/stemlib-lexical-build.py
      ${PROJECT_SOURCE_DIR} ${PROJECT_BINARY_DIR})
  add_test(NAME stemlib_qualification_junit
    COMMAND ${Python3_EXECUTABLE}
      ${PROJECT_SOURCE_DIR}/test/stemlib-qualification-junit.py
      ${PROJECT_SOURCE_DIR}
      ${PROJECT_BINARY_DIR}/test-stemlib-qualification-junit)
  add_test(NAME compare_stemlib_revisions
    COMMAND ${Python3_EXECUTABLE}
      ${PROJECT_SOURCE_DIR}/test/compare-stemlib-revisions.py)
  add_test(NAME check_stemlib_data
    COMMAND ${Python3_EXECUTABLE}
      ${PROJECT_SOURCE_DIR}/test/check-stemlib-data.py)
  add_test(NAME measure_scansion
    COMMAND ${Python3_EXECUTABLE}
      ${PROJECT_SOURCE_DIR}/test/measure-scansion.py)
  add_test(NAME compare_scansion
    COMMAND ${Python3_EXECUTABLE}
      ${PROJECT_SOURCE_DIR}/test/compare-scansion.py)
  add_test(NAME measure_corpus_coverage
    COMMAND ${Python3_EXECUTABLE}
      ${PROJECT_SOURCE_DIR}/test/measure-corpus-coverage.py)
  add_test(NAME compare_releases
    COMMAND ${Python3_EXECUTABLE}
      ${PROJECT_SOURCE_DIR}/test/compare-releases.py)
  add_test(NAME compare_bindings
    COMMAND ${Python3_EXECUTABLE}
      ${PROJECT_SOURCE_DIR}/test/compare-bindings.py)
  add_test(NAME diagnose_latin_coverage_gaps
    COMMAND ${Python3_EXECUTABLE}
      ${PROJECT_SOURCE_DIR}/test/diagnose-latin-coverage-gaps.py)
  add_test(NAME stemlib_runtime_artifact
    COMMAND ${Python3_EXECUTABLE}
      ${PROJECT_SOURCE_DIR}/test/stemlib-runtime-artifact.py
      ${PROJECT_SOURCE_DIR}
      ${PROJECT_BINARY_DIR}/test-stemlib-runtime-artifact)
  add_test(
    NAME stemlib_binary_equivalence
    COMMAND
      morpheus_stemlib_binary_equivalence_test
      ${PROJECT_SOURCE_DIR}/test/stemlib-binary-baseline-exceptions.tsv
      ${PROJECT_SOURCE_DIR}/test/stemlib-binary-semantic-exceptions.tsv
      ${PROJECT_SOURCE_DIR}/stemlib
      ${PROJECT_BINARY_DIR}/test-stemlib-table-build/Greek-first
      ${PROJECT_BINARY_DIR}/test-stemlib-table-build/Latin-first
      ${PROJECT_BINARY_DIR}/test-stemlib-table-build/binary-semantic-comparison.tsv
  )
  set_tests_properties(stemlib_table_build PROPERTIES FIXTURES_SETUP stemlib_tables)
  set_tests_properties(stemlib_lexical_build stemlib_binary_equivalence PROPERTIES
    FIXTURES_REQUIRED stemlib_tables TIMEOUT 120)

endif()

if(BUILD_TESTING)
  add_test(
    NAME stemlib_source_manifest
    COMMAND
      ${CMAKE_COMMAND}
      -DMORPHEUS_STEMLIB_ROOT=${PROJECT_SOURCE_DIR}/stemlib
      -DMORPHEUS_STEMLIB_MANIFEST=${PROJECT_SOURCE_DIR}/tools/stemlib-source-manifest.tsv
      -P ${PROJECT_SOURCE_DIR}/test/stemlib-source-manifest.cmake
  )
  add_test(
    NAME stemlib_source_staging
    COMMAND
      ${CMAKE_COMMAND}
      -DMORPHEUS_STEMLIB_ROOT=${PROJECT_SOURCE_DIR}/stemlib
      -DMORPHEUS_STEMLIB_MANIFEST=${PROJECT_SOURCE_DIR}/tools/stemlib-source-manifest.tsv
      -DMORPHEUS_STEMLIB_MANIFEST_VALIDATOR=${PROJECT_SOURCE_DIR}/test/stemlib-source-manifest.cmake
      -DMORPHEUS_STEMLIB_STAGER=${PROJECT_SOURCE_DIR}/tools/stage-stemlib-sources.cmake
      -DMORPHEUS_WORK_DIR=${PROJECT_BINARY_DIR}/test-stemlib-source-staging
      -P ${PROJECT_SOURCE_DIR}/test/stemlib-source-staging.cmake
  )
  add_executable(
    morpheus_contraction_context_test
    test/contraction-context.c
  )
  target_link_libraries(
    morpheus_contraction_context_test
    PRIVATE morpheus_gkends morpheus_morphlib morpheus_build_options
  )
  add_test(
    NAME contraction_context
    COMMAND morpheus_contraction_context_test
  )
  add_executable(
    morpheus_ending_cache_context_test
    test/ending-cache-context.c
  )
  target_link_libraries(
    morpheus_ending_cache_context_test
    PRIVATE morpheus_gkends morpheus_morphlib morpheus_build_options
  )
  add_test(
    NAME ending_cache_context
    COMMAND morpheus_ending_cache_context_test
  )
  set_tests_properties(
    contraction_context ending_cache_context
    PROPERTIES ENVIRONMENT "MORPHLIB=${PROJECT_SOURCE_DIR}/stemlib"
  )
  if(MORPHEUS_ENABLE_SANITIZERS)
    set_property(
      TEST contraction_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
    set_property(
      TEST ending_cache_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
  endif()
endif()

add_library(morpheus_gkdict STATIC
  src/gkdict/compnoun.c
  src/gkdict/derivio.c
  src/gkdict/dictio.c
)
target_link_libraries(
  morpheus_gkdict
  PUBLIC morpheus_build_options
  PRIVATE morpheus_gkends morpheus_morphlib morpheus_greeklib
)
target_compile_options(
  morpheus_gkdict
  PRIVATE
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-function-declaration>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-int>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=incompatible-pointer-types>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=return-type>
)

if(BUILD_TESTING)
  add_executable(
    morpheus_dictionary_context_test
    test/dictionary-context.c
  )
  target_link_libraries(
    morpheus_dictionary_context_test
    PRIVATE morpheus_gkdict morpheus_morphlib morpheus_build_options
  )
  add_test(
    NAME dictionary_context
    COMMAND morpheus_dictionary_context_test
  )
  add_executable(
    morpheus_derivation_context_test
    test/derivation-context.c
  )
  target_link_libraries(
    morpheus_derivation_context_test
    PRIVATE morpheus_gkdict morpheus_morphlib morpheus_build_options
  )
  add_test(
    NAME derivation_context
    COMMAND morpheus_derivation_context_test
  )
  add_executable(
    morpheus_compound_head_context_test
    test/compound-head-context.c
  )
  target_link_libraries(
    morpheus_compound_head_context_test
    PRIVATE morpheus_gkdict morpheus_morphlib morpheus_build_options
  )
  add_test(
    NAME compound_head_context
    COMMAND morpheus_compound_head_context_test
  )
  add_executable(
    morpheus_hq_dictionary_context_test
    test/hq-dictionary-context.c
  )
  target_link_libraries(
    morpheus_hq_dictionary_context_test
    PRIVATE morpheus_gkdict morpheus_morphlib morpheus_build_options
  )
  add_test(
    NAME hq_dictionary_context
    COMMAND morpheus_hq_dictionary_context_test
  )
  set_tests_properties(
    dictionary_context derivation_context compound_head_context
    hq_dictionary_context
    PROPERTIES ENVIRONMENT "MORPHLIB=${PROJECT_SOURCE_DIR}/stemlib"
  )
  if(MORPHEUS_ENABLE_SANITIZERS)
    set_property(
      TEST dictionary_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
    set_property(
      TEST derivation_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
    set_property(
      TEST compound_head_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
    set_property(
      TEST hq_dictionary_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
  endif()
endif()

add_executable(
  morpheus_gener_index_builder
  tools/gener-index-builder.c
)
target_link_libraries(
  morpheus_gener_index_builder
  PRIVATE morpheus_build_options
)
target_compile_options(
  morpheus_gener_index_builder
  PRIVATE
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-function-declaration>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-int>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=incompatible-pointer-types>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=return-type>
)

add_library(
  morpheus_gener_index STATIC
  src/api/gener_index.c
)
target_link_libraries(
  morpheus_gener_index
  PUBLIC morpheus_build_options
)

add_library(
  morpheus_gener_derivation STATIC
  src/gener/derivation.c
)
target_link_libraries(
  morpheus_gener_derivation
  PUBLIC morpheus_build_options
  PRIVATE morpheus_gkends morpheus_morphlib morpheus_greeklib
)
target_compile_options(
  morpheus_gener_derivation
  PRIVATE
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-function-declaration>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-int>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=incompatible-pointer-types>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=return-type>
)

add_executable(
  morpheus_gener_source_preparer
  tools/gener-source-preparer.c
)
target_link_libraries(
  morpheus_gener_source_preparer
  PRIVATE morpheus_gener_derivation morpheus_build_options
)
target_compile_options(
  morpheus_gener_source_preparer
  PRIVATE
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-function-declaration>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-int>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=incompatible-pointer-types>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=return-type>
)

option(
  MORPHEUS_BUILD_JS_GENER_PREPARER
  "Build the internal generation source preparer as an Emscripten module for @libmorpheus/data"
  OFF
)
if(MORPHEUS_BUILD_JS_GENER_PREPARER)
  if(NOT EMSCRIPTEN)
    message(FATAL_ERROR
      "MORPHEUS_BUILD_JS_GENER_PREPARER requires Emscripten")
  endif()
  set_target_properties(
    morpheus_gener_source_preparer
    PROPERTIES OUTPUT_NAME gener_preparer SUFFIX ".mjs"
  )
  target_link_options(
    morpheus_gener_source_preparer
    PRIVATE
      "-O2"
      "-sMODULARIZE=1"
      "-sEXPORT_ES6=1"
      "-sEXPORT_NAME=createGenerPreparer"
      "-sENVIRONMENT=node"
      "-sALLOW_MEMORY_GROWTH=1"
      "-sEXIT_RUNTIME=0"
      "-sSINGLE_FILE=1"
      "-sEXPORTED_RUNTIME_METHODS=['FS','callMain']"
  )
  target_compile_options(
    morpheus_build_options INTERFACE "-Wno-error=sign-conversion"
  )
  # The preparer reads the pinned stem sources, never a request: it does not
  # need the room that greek.h leaves for one. At its former size the module
  # that @libmorpheus/data ships does not change.
  target_compile_definitions(
    morpheus_build_options INTERFACE MAXWORDSIZE=60
  )
  add_custom_command(
    TARGET morpheus_gener_source_preparer POST_BUILD
    COMMAND
      "${CMAKE_COMMAND}"
      "-DMORPHEUS_GENER_PREPARER=$<TARGET_FILE:morpheus_gener_source_preparer>"
      -P "${PROJECT_SOURCE_DIR}/cmake/stamp-gener-preparer.cmake"
  )
endif()

if(BUILD_TESTING)
  add_executable(
    morpheus_gener_index_reader_test
    test/gener-index-reader.c
  )
  target_link_libraries(
    morpheus_gener_index_reader_test
    PRIVATE morpheus_gener_index morpheus_build_options
  )
  add_test(
    NAME gener_index_reader
    COMMAND
      "${CMAKE_COMMAND}"
      -DMORPHEUS_GENER_INDEX_BUILDER=$<TARGET_FILE:morpheus_gener_index_builder>
      -DMORPHEUS_GENER_INDEX_READER_TEST=$<TARGET_FILE:morpheus_gener_index_reader_test>
      -DMORPHEUS_GENER_INDEX_SOURCE=${PROJECT_SOURCE_DIR}/test/gener-index-source.txt
      -DMORPHEUS_GENER_INDEX_READER_WORK_DIR=${CMAKE_CURRENT_BINARY_DIR}/test-gener-index-reader
      "-DMORPHEUS_TEST_LAUNCHER=${CMAKE_CROSSCOMPILING_EMULATOR}"
      -P "${PROJECT_SOURCE_DIR}/test/gener-index-reader.cmake"
  )
  if(MORPHEUS_ENABLE_SANITIZERS)
    set_property(
      TEST gener_index_reader APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
  endif()
  add_executable(
    morpheus_gener_index_inspector_test
    test/gener-index.c
  )
  target_link_libraries(
    morpheus_gener_index_inspector_test
    PRIVATE morpheus_build_options
  )
  add_test(
    NAME gener_index
    COMMAND
      "${CMAKE_COMMAND}"
      -DMORPHEUS_GENER_INDEX_BUILDER=$<TARGET_FILE:morpheus_gener_index_builder>
      -DMORPHEUS_GENER_INDEX_INSPECTOR=$<TARGET_FILE:morpheus_gener_index_inspector_test>
      -DMORPHEUS_GENER_INDEX_SOURCE=${PROJECT_SOURCE_DIR}/test/gener-index-source.txt
      -DMORPHEUS_GENER_INDEX_UNEXPANDED_SOURCE=${PROJECT_SOURCE_DIR}/test/gener-index-unexpanded.txt
      -DMORPHEUS_GENER_INDEX_WORK_DIR=${CMAKE_CURRENT_BINARY_DIR}/test-gener-index
      "-DMORPHEUS_TEST_LAUNCHER=${CMAKE_CROSSCOMPILING_EMULATOR}"
      -P "${PROJECT_SOURCE_DIR}/test/gener-index.cmake"
  )
  add_test(
    NAME gener_source_preparer
    COMMAND
      "${CMAKE_COMMAND}"
      -DMORPHEUS_GENER_SOURCE_PREPARER=$<TARGET_FILE:morpheus_gener_source_preparer>
      -DMORPHEUS_GENER_INDEX_BUILDER=$<TARGET_FILE:morpheus_gener_index_builder>
      -DMORPHEUS_GENER_SOURCE_INPUT=${PROJECT_SOURCE_DIR}/test/gener-source-continuations.txt
      -DMORPHEUS_GENER_SOURCE_EXPECTED=${PROJECT_SOURCE_DIR}/test/gener-source-continuations.expected
      -DMORPHEUS_GENER_SOURCE_ORPHAN=${PROJECT_SOURCE_DIR}/test/gener-source-orphan-continuation.txt
      -DMORPHEUS_GENER_DERIVATION_SOURCE=${PROJECT_SOURCE_DIR}/test/gener-derivation-source.txt
      -DMORPHEUS_GENER_DERIVATION_EXPECTED=${PROJECT_SOURCE_DIR}/test/gener-derivation-oracle.expected
      -DMORPHEUS_GENER_DERIVATION_DEFAULTS=${PROJECT_SOURCE_DIR}/test/gener-derivation-defaults.txt
      -DMORPHEUS_GENER_DERIVATION_DEFAULTS_EXPECTED=${PROJECT_SOURCE_DIR}/test/gener-derivation-defaults.expected
      -DMORPHEUS_GENER_DERIVATION_INVALID=${PROJECT_SOURCE_DIR}/test/gener-derivation-invalid.txt
      -DMORPHEUS_GENER_SOURCE_WORK_DIR=${CMAKE_CURRENT_BINARY_DIR}/test-gener-source-preparer
      "-DMORPHEUS_TEST_LAUNCHER=${CMAKE_CROSSCOMPILING_EMULATOR}"
      -P "${PROJECT_SOURCE_DIR}/test/gener-source-preparer.cmake"
  )
  set_tests_properties(
    gener_source_preparer
    PROPERTIES ENVIRONMENT "MORPHLIB=${PROJECT_SOURCE_DIR}/stemlib"
  )
  add_executable(morpheus_gener_derivation_request_test test/gener-derivation-request.c)
  target_link_libraries(morpheus_gener_derivation_request_test PRIVATE morpheus_gener_derivation)
  add_test(NAME gener_derivation_request
    COMMAND morpheus_gener_derivation_request_test
      "${CMAKE_CURRENT_BINARY_DIR}/test-gener-derivation-request.out")
  set_tests_properties(gener_derivation_request PROPERTIES
    ENVIRONMENT "MORPHLIB=${PROJECT_SOURCE_DIR}/stemlib")
  add_test(
    NAME gener_corpus_manifest
    COMMAND
      "${CMAKE_COMMAND}"
      -DMORPHEUS_GENER_CORPUS_ROOT=${MORPHEUS_STEMLIB_DIR}/Greek
      -DMORPHEUS_GENER_CORPUS_MANIFEST=${PROJECT_SOURCE_DIR}/tools/gener-corpus-manifest.tsv
      -DMORPHEUS_GENER_CORPUS_EXCEPTIONS=${PROJECT_SOURCE_DIR}/tools/gener-corpus-exceptions.tsv
      -DMORPHEUS_GENER_CORPUS_PATCHES=${PROJECT_SOURCE_DIR}/tools/gener-corpus-patches.tsv
      -DMORPHEUS_GENER_DATA_MANIFEST=${PROJECT_SOURCE_DIR}/bindings/js/data/internal/gener-manifest.js
      -P "${PROJECT_SOURCE_DIR}/test/gener-corpus-manifest.cmake"
  )
  add_test(
    NAME gener_corpus
    COMMAND
      "${CMAKE_COMMAND}"
      -DMORPHEUS_GENER_SOURCE_PREPARER=$<TARGET_FILE:morpheus_gener_source_preparer>
      -DMORPHEUS_GENER_INDEX_BUILDER=$<TARGET_FILE:morpheus_gener_index_builder>
      -DMORPHEUS_GENER_INDEX_READER_TEST=$<TARGET_FILE:morpheus_gener_index_reader_test>
      -DMORPHEUS_GENER_CORPUS_ROOT=${MORPHEUS_STEMLIB_DIR}/Greek
      -DMORPHEUS_GENER_CORPUS_MANIFEST=${PROJECT_SOURCE_DIR}/tools/gener-corpus-manifest.tsv
      -DMORPHEUS_GENER_CORPUS_EXCEPTIONS=${PROJECT_SOURCE_DIR}/tools/gener-corpus-exceptions.tsv
      -DMORPHEUS_GENER_CORPUS_PATCHES=${PROJECT_SOURCE_DIR}/tools/gener-corpus-patches.tsv
      -DMORPHEUS_GENER_CORPUS_WORK_DIR=${CMAKE_CURRENT_BINARY_DIR}/test-gener-corpus
      "-DMORPHEUS_TEST_LAUNCHER=${CMAKE_CROSSCOMPILING_EMULATOR}"
      -P "${PROJECT_SOURCE_DIR}/test/gener-corpus.cmake"
  )
  set_tests_properties(
    gener_corpus
    PROPERTIES ENVIRONMENT "MORPHLIB=${PROJECT_SOURCE_DIR}/stemlib"
  )
  # The Latin corpus, on the sources as Perseids publishes them.
  set(MORPHEUS_GENER_LATIN_PUBLISHED_ROOT
      "${CMAKE_CURRENT_BINARY_DIR}/test-gener-latin-published")
  add_test(
    NAME gener_latin_published_sources
    COMMAND
      "${CMAKE_COMMAND}"
      -DMORPHEUS_GENER_LATIN_SOURCE_ROOT=${PROJECT_SOURCE_DIR}/stemlib/Latin
      -DMORPHEUS_GENER_CORPUS_MANIFEST=${PROJECT_SOURCE_DIR}/tools/gener-latin-corpus-manifest.tsv
      -DMORPHEUS_GENER_LATIN_PUBLISHED_ROOT=${MORPHEUS_GENER_LATIN_PUBLISHED_ROOT}
      -P "${PROJECT_SOURCE_DIR}/test/gener-latin-published-sources.cmake"
  )
  add_test(
    NAME gener_latin_corpus_manifest
    COMMAND
      "${CMAKE_COMMAND}"
      -DMORPHEUS_GENER_CORPUS_LANGUAGE=latin
      -DMORPHEUS_GENER_CORPUS_ROOT=${MORPHEUS_GENER_LATIN_PUBLISHED_ROOT}
      -DMORPHEUS_GENER_CORPUS_MANIFEST=${PROJECT_SOURCE_DIR}/tools/gener-latin-corpus-manifest.tsv
      -DMORPHEUS_GENER_CORPUS_EXCEPTIONS=${PROJECT_SOURCE_DIR}/tools/gener-latin-corpus-exceptions.tsv
      -DMORPHEUS_GENER_CORPUS_PATCHES=${PROJECT_SOURCE_DIR}/tools/gener-latin-corpus-patches.tsv
      -DMORPHEUS_GENER_DATA_MANIFEST=${PROJECT_SOURCE_DIR}/bindings/js/data/internal/gener-latin-manifest.js
      -P "${PROJECT_SOURCE_DIR}/test/gener-corpus-manifest.cmake"
  )
  add_test(
    NAME gener_latin_corpus
    COMMAND
      "${CMAKE_COMMAND}"
      -DMORPHEUS_GENER_SOURCE_PREPARER=$<TARGET_FILE:morpheus_gener_source_preparer>
      -DMORPHEUS_GENER_INDEX_BUILDER=$<TARGET_FILE:morpheus_gener_index_builder>
      -DMORPHEUS_GENER_INDEX_READER_TEST=$<TARGET_FILE:morpheus_gener_index_reader_test>
      -DMORPHEUS_GENER_CORPUS_ROOT=${MORPHEUS_GENER_LATIN_PUBLISHED_ROOT}
      -DMORPHEUS_GENER_CORPUS_MANIFEST=${PROJECT_SOURCE_DIR}/tools/gener-latin-corpus-manifest.tsv
      -DMORPHEUS_GENER_CORPUS_EXCEPTIONS=${PROJECT_SOURCE_DIR}/tools/gener-latin-corpus-exceptions.tsv
      -DMORPHEUS_GENER_CORPUS_PATCHES=${PROJECT_SOURCE_DIR}/tools/gener-latin-corpus-patches.tsv
      -DMORPHEUS_GENER_CORPUS_WORK_DIR=${CMAKE_CURRENT_BINARY_DIR}/test-gener-latin-corpus
      "-DMORPHEUS_TEST_LAUNCHER=${CMAKE_CROSSCOMPILING_EMULATOR}"
      -P "${PROJECT_SOURCE_DIR}/test/gener-latin-corpus.cmake"
  )
  set_tests_properties(
    gener_latin_corpus
    PROPERTIES ENVIRONMENT "MORPHLIB=${PROJECT_SOURCE_DIR}/stemlib"
  )
  set_tests_properties(
    gener_latin_published_sources
    PROPERTIES FIXTURES_SETUP latin_published_sources
  )
  set_tests_properties(
    gener_latin_corpus_manifest gener_latin_corpus
    PROPERTIES FIXTURES_REQUIRED latin_published_sources
  )
  set_tests_properties(
    gener_latin_corpus PROPERTIES FIXTURES_SETUP latin_generation_index
  )
  # The engine, through the Python binding, on the data as the packages correct
  # them. A sanitized library cannot be loaded into an ordinary interpreter.
  if(NOT MORPHEUS_ENABLE_SANITIZERS AND
     NOT MORPHEUS_ENABLE_THREAD_SANITIZER AND
     NOT CMAKE_CROSSCOMPILING AND
     EXISTS "${MORPHEUS_STEMLIB_DIR}/Greek/steminds/nomind")
    find_package(Python3 3.11 COMPONENTS Interpreter)
    if(Python3_Interpreter_FOUND)
      add_test(
        NAME analysis_data_corrections
        COMMAND
          "${Python3_EXECUTABLE}"
          "${PROJECT_SOURCE_DIR}/test/analysis-data-corrections.py"
          "$<TARGET_FILE:morpheus>"
          "${PROJECT_SOURCE_DIR}"
          "${CMAKE_CURRENT_BINARY_DIR}/test-gener-corpus/first.mgi"
          "${CMAKE_CURRENT_BINARY_DIR}/test-analysis-data-corrections"
      )
      set_tests_properties(
        gener_corpus PROPERTIES FIXTURES_SETUP generation_index
      )
      set_tests_properties(
        analysis_data_corrections PROPERTIES
        FIXTURES_REQUIRED generation_index
        FIXTURES_SETUP corrected_greek_data
      )
      add_test(
        NAME greek_generation_round_trip
        COMMAND
          "${Python3_EXECUTABLE}"
          "${PROJECT_SOURCE_DIR}/test/greek-generation-round-trip.py"
          "$<TARGET_FILE:morpheus>"
          "${PROJECT_SOURCE_DIR}"
          "${CMAKE_CURRENT_BINARY_DIR}/test-analysis-data-corrections/corrected"
      )
      set_tests_properties(
        greek_generation_round_trip PROPERTIES
        FIXTURES_REQUIRED corrected_greek_data
      )
    endif()
  endif()
  # The same for the Latin data of Perseids, which this repository holds.
  if(NOT MORPHEUS_ENABLE_SANITIZERS AND
     NOT MORPHEUS_ENABLE_THREAD_SANITIZER AND
     NOT CMAKE_CROSSCOMPILING AND
     EXISTS "${PROJECT_SOURCE_DIR}/stemlib/Latin/steminds/nomind")
    find_package(Python3 3.11 COMPONENTS Interpreter)
    if(Python3_Interpreter_FOUND)
      add_test(
        NAME latin_analysis_data_corrections
        COMMAND
          "${Python3_EXECUTABLE}"
          "${PROJECT_SOURCE_DIR}/test/latin-analysis-data-corrections.py"
          "$<TARGET_FILE:morpheus>"
          "${PROJECT_SOURCE_DIR}"
          "${CMAKE_CURRENT_BINARY_DIR}/test-gener-latin-corpus/first.mgi"
          "${CMAKE_CURRENT_BINARY_DIR}/test-latin-analysis-data-corrections"
      )
      set_tests_properties(
        latin_analysis_data_corrections PROPERTIES
        FIXTURES_REQUIRED latin_generation_index
      )
    endif()
  endif()
  find_package(Python3 3.10 COMPONENTS Interpreter)
  if(Python3_Interpreter_FOUND)
    add_test(
      NAME gener_derivation_rules
      COMMAND
        "${Python3_EXECUTABLE}"
        "${PROJECT_SOURCE_DIR}/test/gener-derivation-rules.py"
        "${PROJECT_SOURCE_DIR}"
    )
  endif()
  add_test(
    NAME gener_derivation_manifest
    COMMAND
      "${CMAKE_COMMAND}"
      -DMORPHEUS_GENER_DERIVATION_ROOT=${PROJECT_SOURCE_DIR}/vendor/alpheios-morpheus/stemlib/Greek
      -DMORPHEUS_GENER_DERIVATION_MANIFEST=${PROJECT_SOURCE_DIR}/tools/gener-derivation-manifest.tsv
      -DMORPHEUS_GENER_CORPUS_MANIFEST=${PROJECT_SOURCE_DIR}/tools/gener-corpus-manifest.tsv
      -DMORPHEUS_GENER_DERIVATION_SOURCE=${PROJECT_SOURCE_DIR}/test/gener-derivation-source.txt
      -DMORPHEUS_GENER_DERIVATION_ORACLE=${PROJECT_SOURCE_DIR}/test/gener-derivation-oracle.expected
      -P "${PROJECT_SOURCE_DIR}/test/gener-derivation-manifest.cmake"
  )
endif()

add_library(morpheus_gener STATIC src/gener/genwd.c)
target_link_libraries(
  morpheus_gener
  PUBLIC morpheus_build_options
  PRIVATE morpheus_gkends morpheus_morphlib morpheus_greeklib
)
target_compile_options(
  morpheus_gener
  PRIVATE
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-function-declaration>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-int>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=incompatible-pointer-types>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=return-type>
)

add_library(
  morpheus_generation_service STATIC
  src/gener/generation_compounds.c
  src/gener/generation_service.c
)
target_link_libraries(
  morpheus_generation_service
  PUBLIC morpheus_build_options
  PRIVATE morpheus_gener_index morpheus_gener morpheus_gkends morpheus_morphlib
)
target_compile_options(
  morpheus_generation_service
  PRIVATE
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-function-declaration>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-int>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=incompatible-pointer-types>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=return-type>
)

add_library(
  morpheus_generation_normalizer STATIC
  src/bridge/generation_normalizer.c
  src/bridge/legacy_values.c
)
target_include_directories(
  morpheus_generation_normalizer
  PRIVATE "${PROJECT_SOURCE_DIR}/include"
)
target_link_libraries(
  morpheus_generation_normalizer
  PUBLIC morpheus_build_options
  PRIVATE morpheus_generation_service morpheus_morphlib
)

if(BUILD_TESTING)
  add_executable(
    morpheus_dictionary_entry_workspace_test
    test/dictionary-entry-workspace.c
  )
  target_link_libraries(
    morpheus_dictionary_entry_workspace_test
    PRIVATE
      morpheus_gener
      morpheus_gkends
      morpheus_morphlib
      morpheus_greeklib
      morpheus_build_options
  )
  add_test(
    NAME dictionary_entry_workspace
    COMMAND morpheus_dictionary_entry_workspace_test
  )
  add_executable(
    morpheus_gener_core_fixtures_test
    test/gener-core-fixtures.c
  )
  target_link_libraries(
    morpheus_gener_core_fixtures_test
    PRIVATE
      morpheus_gener
      morpheus_gkends
      morpheus_morphlib
      morpheus_greeklib
      morpheus_build_options
  )
  add_test(
    NAME gener_core_fixtures
    COMMAND morpheus_gener_core_fixtures_test
            "${PROJECT_SOURCE_DIR}/test/gener-fixture.tsv"
  )
  add_executable(
    morpheus_generation_service_test
    test/generation-service.c
  )
  target_include_directories(
    morpheus_generation_service_test
    PRIVATE "${PROJECT_SOURCE_DIR}/include"
  )
  target_link_libraries(
    morpheus_generation_service_test
    PRIVATE
      morpheus_generation_service
      morpheus_generation_normalizer
      morpheus_gener_index
      morpheus_gener
      morpheus_gkends
      morpheus_morphlib
      morpheus_greeklib
      morpheus_build_options
      Threads::Threads
  )
  foreach(service_mode IN ITEMS differential isolation failure normalization)
    set(service_source "${PROJECT_SOURCE_DIR}/test/generation-service-source.txt")
    if(service_mode STREQUAL "failure")
      set(service_source
          "${PROJECT_SOURCE_DIR}/test/generation-service-invalid-source.txt")
    endif()
    add_test(
      NAME gener_service_${service_mode}
      COMMAND
        "${CMAKE_COMMAND}"
        -DMORPHEUS_GENER_INDEX_BUILDER=$<TARGET_FILE:morpheus_gener_index_builder>
        -DMORPHEUS_GENERATION_SERVICE_TEST=$<TARGET_FILE:morpheus_generation_service_test>
        -DMORPHEUS_GENERATION_SERVICE_SOURCE=${service_source}
        -DMORPHEUS_GENERATION_SERVICE_WORK_DIR=${CMAKE_CURRENT_BINARY_DIR}/test-gener-service-${service_mode}
        -DMORPHEUS_GENERATION_SERVICE_MODE=${service_mode}
        -DMORPHEUS_GENERATION_FIXTURES=${PROJECT_SOURCE_DIR}/test/gener-fixture.tsv
        "-DMORPHEUS_TEST_LAUNCHER=${CMAKE_CROSSCOMPILING_EMULATOR}"
        -P "${PROJECT_SOURCE_DIR}/test/generation-service.cmake"
    )
  endforeach()
  set_tests_properties(
    dictionary_entry_workspace
    PROPERTIES ENVIRONMENT "MORPHLIB=${PROJECT_SOURCE_DIR}/stemlib"
  )
  set_tests_properties(
    gener_core_fixtures
    PROPERTIES ENVIRONMENT "MORPHLIB=${MORPHEUS_STEMLIB_DIR}"
  )
  set_tests_properties(
    gener_service_differential gener_service_isolation gener_service_failure
    gener_service_normalization
    PROPERTIES ENVIRONMENT "MORPHLIB=${MORPHEUS_STEMLIB_DIR}"
  )
  if(EMSCRIPTEN)
    # The isolation mode exercises pthreads, which the single-threaded
    # WebAssembly build does not provide (see public_parallel_contexts).
    set_tests_properties(gener_service_isolation PROPERTIES DISABLED TRUE)
  endif()
  if(MORPHEUS_ENABLE_SANITIZERS)
    set_property(
      TEST dictionary_entry_workspace APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
    set_property(
      TEST gener_core_fixtures APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
    foreach(service_test IN ITEMS
            gener_service_differential gener_service_isolation
            gener_service_failure gener_service_normalization)
      set_property(
        TEST ${service_test} APPEND PROPERTY ENVIRONMENT
          "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
          "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
      )
    endforeach()
  endif()
endif()

add_library(morpheus_anal STATIC
  src/anal/checkcrasis.c
  src/anal/checkdict.c
  src/anal/checkgenwds.c
  src/anal/checkhalf1.c
  src/anal/checkindecl.c
  src/anal/checkirreg.c
  src/anal/checknom.c
  src/anal/checkpreverb.c
  src/anal/checkstem.c
  src/anal/checkstring.c
  src/anal/checkverb.c
  src/anal/checkword.c
  src/anal/dictstems.c
  src/anal/prntanal.c
  src/anal/prvb.c
)
target_link_libraries(
  morpheus_anal
  PUBLIC morpheus_build_options
  PRIVATE
    morpheus_gener
    morpheus_gkends
    morpheus_gkdict
    morpheus_morphlib
    morpheus_greeklib
)
target_compile_options(
  morpheus_anal
  PRIVATE
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-function-declaration>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-int>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=incompatible-pointer-types>
    $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=return-type>
)

if(BUILD_TESTING)
  add_executable(morpheus_latin_spelling_test test/latin-spelling.c)
  target_link_libraries(morpheus_latin_spelling_test PRIVATE morpheus_build_options)
  add_test(NAME latin_spelling COMMAND morpheus_latin_spelling_test)
  add_executable(morpheus_stem_fields_test test/stem-fields.c)
  target_link_libraries(
    morpheus_stem_fields_test
    PRIVATE
      morpheus_anal
      morpheus_gener
      morpheus_gkends
      morpheus_gkdict
      morpheus_morphlib
      morpheus_greeklib
      morpheus_build_options
  )
  add_test(NAME stem_fields COMMAND morpheus_stem_fields_test)
  add_executable(
    morpheus_analysis_output_context_test
    test/analysis-output-context.c
  )
  target_link_libraries(
    morpheus_analysis_output_context_test
    PRIVATE
      morpheus_anal
      morpheus_gener
      morpheus_gkends
      morpheus_gkdict
      morpheus_morphlib
      morpheus_greeklib
      morpheus_build_options
  )
  add_test(
    NAME analysis_output_context
    COMMAND morpheus_analysis_output_context_test
  )
  add_executable(
    morpheus_stem_buffer_context_test
    test/stem-buffer-context.c
  )
  target_link_libraries(
    morpheus_stem_buffer_context_test
    PRIVATE
      morpheus_anal
      morpheus_gener
      morpheus_gkends
      morpheus_gkdict
      morpheus_morphlib
      morpheus_greeklib
      morpheus_build_options
  )
  add_test(
    NAME stem_buffer_context
    COMMAND morpheus_stem_buffer_context_test
  )
  add_executable(
    morpheus_irregular_buffer_context_test
    test/irregular-buffer-context.c
  )
  target_link_libraries(
    morpheus_irregular_buffer_context_test
    PRIVATE
      morpheus_anal
      morpheus_gener
      morpheus_gkends
      morpheus_gkdict
      morpheus_morphlib
      morpheus_greeklib
      morpheus_build_options
  )
  add_test(
    NAME irregular_buffer_context
    COMMAND morpheus_irregular_buffer_context_test
  )
  add_executable(
    morpheus_crasis_option_context_test
    test/crasis-option-context.c
  )
  target_link_libraries(
    morpheus_crasis_option_context_test
    PRIVATE
      morpheus_anal
      morpheus_gener
      morpheus_gkends
      morpheus_gkdict
      morpheus_morphlib
      morpheus_greeklib
      morpheus_build_options
  )
  add_test(
    NAME crasis_option_context
    COMMAND morpheus_crasis_option_context_test
  )
  add_executable(
    morpheus_quick_option_context_test
    test/quick-option-context.c
  )
  target_link_libraries(
    morpheus_quick_option_context_test
    PRIVATE
      morpheus_anal
      morpheus_gener
      morpheus_gkends
      morpheus_gkdict
      morpheus_morphlib
      morpheus_greeklib
      morpheus_build_options
  )
  add_test(
    NAME quick_option_context
    COMMAND morpheus_quick_option_context_test
  )
  add_executable(
    morpheus_ending_match_context_test
    test/ending-match-context.c
  )
  target_link_libraries(
    morpheus_ending_match_context_test
    PRIVATE
      morpheus_gkends
      morpheus_morphlib
      morpheus_greeklib
      morpheus_build_options
  )
  add_test(
    NAME ending_match_context
    COMMAND morpheus_ending_match_context_test
  )
  add_executable(
    morpheus_suffix_stream_context_test
    test/suffix-stream-context.c
  )
  target_link_libraries(
    morpheus_suffix_stream_context_test
    PRIVATE
      morpheus_gkends
      morpheus_morphlib
      morpheus_greeklib
      morpheus_build_options
  )
  add_test(
    NAME suffix_stream_context
    COMMAND morpheus_suffix_stream_context_test
  )
  add_executable(
    morpheus_ending_store_context_test
    test/ending-store-context.c
  )
  target_link_libraries(
    morpheus_ending_store_context_test
    PRIVATE
      morpheus_gkends
      morpheus_morphlib
      morpheus_greeklib
      morpheus_build_options
  )
  add_test(
    NAME ending_store_context
    COMMAND morpheus_ending_store_context_test
  )
  add_executable(
    morpheus_end_index_context_test
    test/end-index-context.c
  )
  target_link_libraries(
    morpheus_end_index_context_test
    PRIVATE
      morpheus_gkends
      morpheus_morphlib
      morpheus_greeklib
      morpheus_build_options
  )
  add_test(
    NAME end_index_context
    COMMAND morpheus_end_index_context_test
  )
  add_executable(
    morpheus_analysis_stats_context_test
    test/analysis-stats-context.c
  )
  target_link_libraries(
    morpheus_analysis_stats_context_test
    PRIVATE
      morpheus_anal
      morpheus_gener
      morpheus_gkends
      morpheus_gkdict
      morpheus_morphlib
      morpheus_greeklib
      morpheus_build_options
  )
  add_test(
    NAME analysis_stats_context
    COMMAND morpheus_analysis_stats_context_test
  )
  add_executable(
    morpheus_analysis_merge_order_test
    test/analysis-merge-order.c
  )
  target_link_libraries(
    morpheus_analysis_merge_order_test
    PRIVATE
      morpheus_anal
      morpheus_gener
      morpheus_gkends
      morpheus_gkdict
      morpheus_morphlib
      morpheus_greeklib
      morpheus_build_options
  )
  add_test(
    NAME analysis_merge_order
    COMMAND morpheus_analysis_merge_order_test
  )
  add_executable(
    morpheus_ending_workspace_context_test
    test/ending-workspace-context.c
  )
  target_link_libraries(
    morpheus_ending_workspace_context_test
    PRIVATE
      morpheus_gkends
      morpheus_morphlib
      morpheus_greeklib
      morpheus_build_options
  )
  add_test(
    NAME ending_workspace_context
    COMMAND morpheus_ending_workspace_context_test
  )
  add_executable(
    morpheus_dialect_option_context_test
    test/dialect-option-context.c
  )
  target_link_libraries(
    morpheus_dialect_option_context_test
    PRIVATE
      morpheus_anal
      morpheus_gener
      morpheus_gkends
      morpheus_gkdict
      morpheus_morphlib
      morpheus_greeklib
      morpheus_build_options
  )
  add_test(
    NAME dialect_option_context
    COMMAND morpheus_dialect_option_context_test
  )
  set_tests_properties(
    analysis_output_context stem_buffer_context irregular_buffer_context
    crasis_option_context quick_option_context ending_match_context suffix_stream_context
    ending_store_context end_index_context analysis_stats_context
    analysis_merge_order
    ending_workspace_context dialect_option_context
    PROPERTIES ENVIRONMENT "MORPHLIB=${PROJECT_SOURCE_DIR}/stemlib"
  )
  if(MORPHEUS_ENABLE_SANITIZERS)
    set_property(
      TEST analysis_output_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
    set_property(
      TEST stem_buffer_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
    set_property(
      TEST irregular_buffer_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
    set_property(
      TEST crasis_option_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
    set_property(
      TEST quick_option_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
    set_property(
      TEST ending_match_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
    set_property(
      TEST suffix_stream_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
    set_property(
      TEST ending_store_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
    set_property(
      TEST end_index_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
    set_property(
      TEST analysis_stats_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
    set_property(
      TEST ending_workspace_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
    set_property(
      TEST dialect_option_context APPEND PROPERTY ENVIRONMENT
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1"
        "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
    )
  endif()
endif()

add_library(
  morpheus ${MORPHEUS_LIBRARY_TYPE}
  src/api/context.c
  src/api/result.c
  src/api/analyze.c
  src/api/generation.c
  src/api/scan.c
  src/scan/prosody.c
  src/scan/meter.c
  src/scan/verse.c
  src/bridge/legacy_values.c
  src/compat/compat.c
)
add_library(Morpheus::morpheus ALIAS morpheus)
target_compile_definitions(morpheus PRIVATE MORPHEUS_BUILDING_LIBRARY)
target_include_directories(
  morpheus
  PUBLIC
    $<BUILD_INTERFACE:${PROJECT_SOURCE_DIR}/include>
    $<INSTALL_INTERFACE:${CMAKE_INSTALL_INCLUDEDIR}>
  PRIVATE "${PROJECT_SOURCE_DIR}/src/includes"
)
target_link_libraries(
  morpheus
  PRIVATE
    morpheus_anal
    morpheus_generation_normalizer
    morpheus_generation_service
    morpheus_gener_index
    morpheus_gener
    morpheus_gkends
    morpheus_gkdict
    morpheus_morphlib
    morpheus_greeklib
    morpheus_build_options
)
set_target_properties(
  morpheus
  PROPERTIES
    VERSION ${PROJECT_VERSION}
    SOVERSION ${MORPHEUS_SOVERSION}
    EXPORT_NAME morpheus
)

if(MORPHEUS_BUILD_WASM)
  # WebAssembly distribution module: the complete public C API (morpheus.h and
  # compat.h) linked into one ES module plus a side .wasm file. The module
  # carries no linguistic data; callers supply a stemlib through the
  # Emscripten file system (MEMFS in browsers, NODEFS under Node.js).
  set(
    MORPHEUS_WASM_OUTPUT_DIRECTORY
    "${PROJECT_BINARY_DIR}/wasm"
    CACHE PATH
    "Directory receiving morpheus.mjs and morpheus.wasm"
  )
  set(morpheus_wasm_exported_functions
    _malloc
    _free
    _morpheus_abi_version
    _morpheus_analysis_size
    _morpheus_analyze
    _morpheus_close
    _morpheus_compat_analyze
    _morpheus_compat_output_analysis_count
    _morpheus_compat_output_data
    _morpheus_compat_output_free
    _morpheus_compat_output_lemma_count
    _morpheus_compat_output_length
    _morpheus_generate
    _morpheus_generation_result_copy
    _morpheus_generation_result_count
    _morpheus_generation_result_free
    _morpheus_generation_result_get
    _morpheus_generation_result_skipped_records
    _morpheus_generation_result_truncated_fields
    _morpheus_generation_size
    _morpheus_open
    _morpheus_open_path
    _morpheus_result_copy
    _morpheus_result_count
    _morpheus_result_free
    _morpheus_result_get
    _morpheus_result_truncated_fields
    _morpheus_scan
    _morpheus_scansion_result_copy
    _morpheus_scansion_result_copy_syllable
    _morpheus_scansion_result_count
    _morpheus_scansion_result_free
    _morpheus_scansion_result_get
    _morpheus_scansion_result_syllable
    _morpheus_scansion_size
    _morpheus_status_message
    _morpheus_syllable_size
    _morpheus_wasm_module_version
  )
  set(morpheus_wasm_runtime_methods
    FS
    HEAPU8
    UTF8ToString
    stringToUTF8
    lengthBytesUTF8
    getValue
    setValue
  )
  list(JOIN morpheus_wasm_exported_functions "," morpheus_wasm_exported_functions)
  list(JOIN morpheus_wasm_runtime_methods "," morpheus_wasm_runtime_methods)
  add_executable(morpheus_wasm src/wasm/module.c)
  target_include_directories(
    morpheus_wasm PRIVATE "${PROJECT_SOURCE_DIR}/include"
  )
  target_compile_definitions(
    morpheus_wasm
    PRIVATE
      MORPHEUS_BUILDING_LIBRARY
      "MORPHEUS_WASM_VERSION=${PROJECT_VERSION}"
  )
  target_link_libraries(
    morpheus_wasm PRIVATE morpheus morpheus_build_options
  )
  set_target_properties(
    morpheus_wasm
    PROPERTIES
      OUTPUT_NAME morpheus
      SUFFIX ".mjs"
      RUNTIME_OUTPUT_DIRECTORY "${MORPHEUS_WASM_OUTPUT_DIRECTORY}"
      # Replace the directory-wide NODERAWFS test policy inherited from
      # cmake/EmscriptenTesting.cmake with the portable module policy.
      LINK_OPTIONS ""
  )
  target_link_options(
    morpheus_wasm
    PRIVATE
      "-O2"
      "--no-entry"
      "-sMODULARIZE=1"
      "-sEXPORT_ES6=1"
      "-sEXPORT_NAME=createMorpheusModule"
      "-sENVIRONMENT=web,worker,node"
      "-sALLOW_MEMORY_GROWTH=1"
      "-sSTACK_SIZE=4194304"
      "-sEXIT_RUNTIME=0"
      "-sFORCE_FILESYSTEM=1"
      "-sWASM_BIGINT=1"
      "-lnodefs.js"
      "-sEXPORTED_FUNCTIONS=${morpheus_wasm_exported_functions}"
      "-sEXPORTED_RUNTIME_METHODS=${morpheus_wasm_runtime_methods}"
  )
  add_custom_command(
    TARGET morpheus_wasm POST_BUILD
    COMMAND
      "${CMAKE_COMMAND}"
      "-DMORPHEUS_WASM_MODULE=$<TARGET_FILE:morpheus_wasm>"
      "-DMORPHEUS_WASM_VERSION=${PROJECT_VERSION}"
      "-DMORPHEUS_WASM_ABI_VERSION=${MORPHEUS_ABI_VERSION}"
      "-DMORPHEUS_WASM_EMSCRIPTEN_VERSION=${EMSCRIPTEN_VERSION}"
      -P "${PROJECT_SOURCE_DIR}/cmake/stamp-wasm-module.cmake"
    COMMENT "Stamping morpheus.mjs with its SPDX and provenance header"
  )
endif()
if(NOT MORPHEUS_BUILD_JS_GENER_PREPARER AND NOT EMSCRIPTEN)
  install(
    TARGETS morpheus
    EXPORT MorpheusTargets
    LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
    ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR}
    RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
  )
endif()
install(
  FILES include/morpheus/morpheus.h include/morpheus/compat.h
  DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}/morpheus
)
install(
  FILES
    LICENSES/MPL-2.0.txt
    LICENSES/AGPL-3.0-or-later.txt
    docs/licensing.md
    docs/provenance.md
    docs/license-inventory.md
  DESTINATION ${CMAKE_INSTALL_DATADIR}/doc/libmorpheus
)
configure_package_config_file(
  cmake/MorpheusConfig.cmake.in
  "${CMAKE_CURRENT_BINARY_DIR}/MorpheusConfig.cmake"
  INSTALL_DESTINATION "${CMAKE_INSTALL_LIBDIR}/cmake/Morpheus"
)
write_basic_package_version_file(
  "${CMAKE_CURRENT_BINARY_DIR}/MorpheusConfigVersion.cmake"
  VERSION ${PROJECT_VERSION}
  COMPATIBILITY SameMajorVersion
)
if(NOT MORPHEUS_BUILD_JS_GENER_PREPARER AND NOT EMSCRIPTEN)
  install(
    EXPORT MorpheusTargets
    NAMESPACE Morpheus::
    DESTINATION "${CMAKE_INSTALL_LIBDIR}/cmake/Morpheus"
  )
endif()
install(
  FILES
    "${CMAKE_CURRENT_BINARY_DIR}/MorpheusConfig.cmake"
    "${CMAKE_CURRENT_BINARY_DIR}/MorpheusConfigVersion.cmake"
  DESTINATION "${CMAKE_INSTALL_LIBDIR}/cmake/Morpheus"
)
set(MORPHEUS_PKGCONFIG_INSTALL_DIR "${CMAKE_INSTALL_LIBDIR}/pkgconfig")
if(IS_ABSOLUTE "${MORPHEUS_PKGCONFIG_INSTALL_DIR}")
  set(MORPHEUS_PC_PREFIX "${CMAKE_INSTALL_PREFIX}")
else()
  file(
    RELATIVE_PATH MORPHEUS_PC_PREFIX_FROM_PCFILEDIR
    "/${MORPHEUS_PKGCONFIG_INSTALL_DIR}" "/"
  )
  set(
    MORPHEUS_PC_PREFIX
    "\${pcfiledir}/${MORPHEUS_PC_PREFIX_FROM_PCFILEDIR}"
  )
endif()
if(IS_ABSOLUTE "${CMAKE_INSTALL_LIBDIR}")
  set(MORPHEUS_PC_LIBDIR "${CMAKE_INSTALL_LIBDIR}")
else()
  set(MORPHEUS_PC_LIBDIR "\${prefix}/${CMAKE_INSTALL_LIBDIR}")
endif()
if(IS_ABSOLUTE "${CMAKE_INSTALL_INCLUDEDIR}")
  set(MORPHEUS_PC_INCLUDEDIR "${CMAKE_INSTALL_INCLUDEDIR}")
else()
  set(MORPHEUS_PC_INCLUDEDIR "\${prefix}/${CMAKE_INSTALL_INCLUDEDIR}")
endif()
configure_file(
  cmake/libmorpheus.pc.in
  "${CMAKE_CURRENT_BINARY_DIR}/libmorpheus.pc"
  @ONLY
)
install(
  FILES "${CMAKE_CURRENT_BINARY_DIR}/libmorpheus.pc"
  DESTINATION "${MORPHEUS_PKGCONFIG_INSTALL_DIR}"
)
if(BUILD_TESTING)
  add_executable(morpheus_public_context_test test/public-context.c)
  target_link_libraries(
    morpheus_public_context_test PRIVATE morpheus morpheus_build_options
  )
  target_compile_definitions(
    morpheus_public_context_test
    PRIVATE MORPHEUS_TEST_STEMLIB="${PROJECT_SOURCE_DIR}/stemlib"
  )
  add_test(NAME public_context COMMAND morpheus_public_context_test)
  add_executable(morpheus_public_result_test test/public-result.c)
  target_link_libraries(
    morpheus_public_result_test PRIVATE morpheus morpheus_build_options
  )
  add_test(NAME public_result COMMAND morpheus_public_result_test)
  add_executable(morpheus_public_scan_test test/public-scan.c)
  target_compile_definitions(
    morpheus_public_scan_test
    PRIVATE
      MORPHEUS_TEST_STEMLIB="${PROJECT_SOURCE_DIR}/stemlib"
      MORPHEUS_TEST_VERSES="${PROJECT_SOURCE_DIR}/test/scan-verses.tsv"
  )
  target_link_libraries(
    morpheus_public_scan_test PRIVATE morpheus morpheus_build_options
  )
  add_test(NAME public_scan COMMAND morpheus_public_scan_test)
  add_executable(
    morpheus_scan_search_test
    test/scan-search.c
    src/scan/meter.c
    src/scan/prosody.c
    src/scan/verse.c
  )
  target_link_libraries(
    morpheus_scan_search_test PRIVATE morpheus_build_options
  )
  add_test(NAME scan_search COMMAND morpheus_scan_search_test)
  add_executable(
    morpheus_public_generation_test
    test/public-generation.c
  )
  target_link_libraries(
    morpheus_public_generation_test PRIVATE morpheus morpheus_build_options
  )
  add_test(
    NAME public_generation
    COMMAND
      "${CMAKE_COMMAND}"
      -DMORPHEUS_GENER_INDEX_BUILDER=$<TARGET_FILE:morpheus_gener_index_builder>
      -DMORPHEUS_PUBLIC_GENERATION_TEST=$<TARGET_FILE:morpheus_public_generation_test>
      -DMORPHEUS_GENERATION_SOURCE=${PROJECT_SOURCE_DIR}/test/generation-service-source.txt
      -DMORPHEUS_STEMLIB=${PROJECT_SOURCE_DIR}/stemlib
      -DMORPHEUS_PUBLIC_GENERATION_WORK_DIR=${PROJECT_BINARY_DIR}/test-public-generation
      "-DMORPHEUS_TEST_LAUNCHER=${CMAKE_CROSSCOMPILING_EMULATOR}"
      -P "${PROJECT_SOURCE_DIR}/test/public-generation.cmake"
  )
  add_executable(
    morpheus_latin_generation_test
    test/latin-generation.c
  )
  target_link_libraries(
    morpheus_latin_generation_test PRIVATE morpheus morpheus_build_options
  )
  # The analysis data as the packages correct them, by the Python package.
  find_package(Python3 3.10 COMPONENTS Interpreter)
  if(Python3_Interpreter_FOUND)
    add_test(
      NAME latin_corrected_data
      COMMAND
        "${Python3_EXECUTABLE}"
        "${PROJECT_SOURCE_DIR}/test/correct-latin-data.py"
        "${PROJECT_SOURCE_DIR}"
        "${PROJECT_BINARY_DIR}/test-latin-corrected-data"
    )
    set_tests_properties(
      latin_corrected_data PROPERTIES FIXTURES_SETUP latin_corrected_data
    )
    add_test(
      NAME latin_generation
      COMMAND
        "${CMAKE_COMMAND}"
        -DMORPHEUS_LATIN_GENERATION_TEST=$<TARGET_FILE:morpheus_latin_generation_test>
        -DMORPHEUS_GENER_INDEX_BUILDER=$<TARGET_FILE:morpheus_gener_index_builder>
        -DMORPHEUS_GENERATION_SOURCE=${PROJECT_SOURCE_DIR}/test/generation-service-source.txt
        -DMORPHEUS_GENER_LATIN_INDEX=${PROJECT_BINARY_DIR}/test-gener-latin-corpus/first.mgi
        -DMORPHEUS_STEMLIB=${PROJECT_SOURCE_DIR}/stemlib
        -DMORPHEUS_LATIN_PARADIGMS=${PROJECT_SOURCE_DIR}/test/latin-generation-paradigms.tsv
        -DMORPHEUS_LATIN_CORRECTED=${PROJECT_BINARY_DIR}/test-latin-corrected-data
        -DMORPHEUS_LATIN_GENERATION_WORK_DIR=${PROJECT_BINARY_DIR}/test-latin-generation
        "-DMORPHEUS_TEST_LAUNCHER=${CMAKE_CROSSCOMPILING_EMULATOR}"
        -P "${PROJECT_SOURCE_DIR}/test/latin-generation.cmake"
    )
    set_tests_properties(
      latin_generation
      PROPERTIES FIXTURES_REQUIRED "latin_generation_index;latin_corrected_data"
    )
  endif()
  # The Emscripten tests run on files of the host, with its directories.
  if(NOT EMSCRIPTEN)
    add_executable(
      morpheus_public_stemlib_path_test
      test/public-stemlib-path.c
    )
    target_link_libraries(
      morpheus_public_stemlib_path_test
      PRIVATE morpheus morpheus_build_options
    )
    add_test(
      NAME public_stemlib_path
      COMMAND
        "${CMAKE_COMMAND}"
        -DMORPHEUS_PUBLIC_STEMLIB_PATH_TEST=$<TARGET_FILE:morpheus_public_stemlib_path_test>
        -DMORPHEUS_STEMLIB=${PROJECT_SOURCE_DIR}/stemlib
        -DMORPHEUS_PUBLIC_STEMLIB_PATH_WORK_DIR=${PROJECT_BINARY_DIR}/test-public-stemlib-path
        -P "${PROJECT_SOURCE_DIR}/test/public-stemlib-path.cmake"
    )
  endif()
  add_executable(
    morpheus_public_preverb_table_test
    test/public-preverb-table.c
  )
  target_link_libraries(
    morpheus_public_preverb_table_test PRIVATE morpheus morpheus_build_options
  )
  add_test(
    NAME public_preverb_table
    COMMAND
      "${CMAKE_COMMAND}"
      -DMORPHEUS_PUBLIC_PREVERB_TABLE_TEST=$<TARGET_FILE:morpheus_public_preverb_table_test>
      -DMORPHEUS_STEMLIB=${PROJECT_SOURCE_DIR}/stemlib
      -DMORPHEUS_PUBLIC_PREVERB_TABLE_WORK_DIR=${PROJECT_BINARY_DIR}/test-public-preverb-table
      "-DMORPHEUS_TEST_LAUNCHER=${CMAKE_CROSSCOMPILING_EMULATOR}"
      -P "${PROJECT_SOURCE_DIR}/test/public-preverb-table.cmake"
  )
  # The <ctype.h> of Emscripten is ASCII in every locale.
  if(NOT EMSCRIPTEN)
    add_executable(morpheus_public_locale_test test/public-locale.c)
    target_link_libraries(
      morpheus_public_locale_test PRIVATE morpheus morpheus_build_options
    )
    add_test(
      NAME public_locale
      COMMAND
        "${CMAKE_COMMAND}"
        -DMORPHEUS_PUBLIC_LOCALE_TEST=$<TARGET_FILE:morpheus_public_locale_test>
        -DMORPHEUS_STEMLIB=${PROJECT_SOURCE_DIR}/stemlib
        -DMORPHEUS_PUBLIC_LOCALE_WORK_DIR=${PROJECT_BINARY_DIR}/test-public-locale
        -P "${PROJECT_SOURCE_DIR}/test/public-locale.cmake"
    )
    set_tests_properties(
      public_locale PROPERTIES SKIP_REGULAR_EXPRESSION "SKIPPED: "
    )
  endif()
  add_executable(morpheus_runtime_error_test test/runtime-error.c)
  target_include_directories(
    morpheus_runtime_error_test
    PRIVATE
      "${PROJECT_SOURCE_DIR}/include"
      "${PROJECT_SOURCE_DIR}/src/includes"
  )
  target_link_libraries(
    morpheus_runtime_error_test
    PRIVATE morpheus_morphlib morpheus_build_options
  )
  add_test(NAME runtime_error COMMAND morpheus_runtime_error_test)
  if(CMAKE_NM AND UNIX AND NOT EMSCRIPTEN)
    add_test(
      NAME public_symbols
      COMMAND
        "${CMAKE_COMMAND}"
        "-DMORPHEUS_LIBRARY=$<TARGET_FILE:morpheus>"
        "-DMORPHEUS_NM=${CMAKE_NM}"
        "-DMORPHEUS_APPLE=${APPLE}"
        "-DMORPHEUS_SOURCE_DIR=${PROJECT_SOURCE_DIR}"
        -P "${PROJECT_SOURCE_DIR}/test/public-symbols.cmake"
    )
  endif()
  add_executable(morpheus_public_values_test test/public-values.c)
  target_include_directories(
    morpheus_public_values_test PRIVATE "${PROJECT_SOURCE_DIR}/src/includes"
  )
  target_link_libraries(
    morpheus_public_values_test PRIVATE morpheus morpheus_build_options
  )
  add_test(NAME public_values COMMAND morpheus_public_values_test)
  add_executable(
    morpheus_public_bridge_values_test
    test/public-bridge-values.c
    src/bridge/legacy_values.c
  )
  target_include_directories(
    morpheus_public_bridge_values_test
    PRIVATE
      "${PROJECT_SOURCE_DIR}/include"
      "${PROJECT_SOURCE_DIR}/src/includes"
  )
  target_link_libraries(
    morpheus_public_bridge_values_test
    PRIVATE morpheus_morphlib morpheus_build_options
  )
  add_test(
    NAME public_bridge_values COMMAND morpheus_public_bridge_values_test
  )
  add_executable(
    morpheus_result_truncation_test
    test/result-truncation.c
    src/api/result.c
  )
  target_compile_definitions(
    morpheus_result_truncation_test PRIVATE MORPHEUS_BUILDING_LIBRARY
  )
  target_include_directories(
    morpheus_result_truncation_test PRIVATE "${PROJECT_SOURCE_DIR}/include"
  )
  target_link_libraries(
    morpheus_result_truncation_test PRIVATE morpheus_build_options
  )
  add_test(NAME result_truncation COMMAND morpheus_result_truncation_test)
  add_executable(morpheus_public_compat_test test/public-compat.c)
  target_compile_definitions(
    morpheus_public_compat_test
    PRIVATE MORPHEUS_TEST_STEMLIB="${PROJECT_SOURCE_DIR}/stemlib"
  )
  target_link_libraries(
    morpheus_public_compat_test PRIVATE morpheus morpheus_build_options
  )
  add_test(NAME public_compat COMMAND morpheus_public_compat_test)
  add_executable(morpheus_public_analysis_test test/public-analysis.c)
  target_compile_definitions(
    morpheus_public_analysis_test
    PRIVATE MORPHEUS_TEST_STEMLIB="${PROJECT_SOURCE_DIR}/stemlib"
  )
  target_link_libraries(
    morpheus_public_analysis_test PRIVATE morpheus morpheus_build_options
  )
  add_test(NAME public_analysis COMMAND morpheus_public_analysis_test)
  add_executable(
    morpheus_latin_spelling_search_test test/latin-spelling-search.c
  )
  target_compile_definitions(
    morpheus_latin_spelling_search_test
    PRIVATE MORPHEUS_TEST_STEMLIB="${PROJECT_SOURCE_DIR}/stemlib"
  )
  target_link_libraries(
    morpheus_latin_spelling_search_test
    PRIVATE morpheus morpheus_build_options
  )
  add_test(
    NAME latin_spelling_search COMMAND morpheus_latin_spelling_search_test
  )
  # Seconds under the sanitizers; without a limit to the search, hours.
  set_tests_properties(latin_spelling_search PROPERTIES TIMEOUT 300)
  if(EXISTS "${MORPHEUS_STEMLIB_DIR}/Greek")
    add_executable(morpheus_high_ambiguity_analysis_test
      test/high-ambiguity-analysis.c)
    target_compile_definitions(morpheus_high_ambiguity_analysis_test
      PRIVATE MORPHEUS_TEST_STEMLIB="${MORPHEUS_STEMLIB_DIR}")
    target_link_libraries(morpheus_high_ambiguity_analysis_test
      PRIVATE morpheus morpheus_build_options)
    add_test(NAME high_ambiguity_analysis
      COMMAND morpheus_high_ambiguity_analysis_test)
    add_executable(morpheus_analysis_order_test test/analysis-order.c)
    target_compile_definitions(morpheus_analysis_order_test PRIVATE
      MORPHEUS_TEST_STEMLIB="${PROJECT_SOURCE_DIR}/stemlib"
      MORPHEUS_TEST_GREEK_STEMLIB="${MORPHEUS_STEMLIB_DIR}")
    target_link_libraries(morpheus_analysis_order_test
      PRIVATE morpheus morpheus_build_options)
    add_test(NAME analysis_order COMMAND morpheus_analysis_order_test)
    add_executable(morpheus_unaspirated_preverb_test
      test/unaspirated-preverb.c)
    target_compile_definitions(morpheus_unaspirated_preverb_test
      PRIVATE MORPHEUS_TEST_STEMLIB="${MORPHEUS_STEMLIB_DIR}")
    target_link_libraries(morpheus_unaspirated_preverb_test
      PRIVATE morpheus morpheus_build_options)
    add_test(NAME unaspirated_preverb
      COMMAND morpheus_unaspirated_preverb_test)
    if(EXISTS "${MORPHEUS_STEMLIB_DIR}/Greek/stemsrc/lemlist")
      add_executable(morpheus_greek_lemma_sweep_test
        test/greek-lemma-sweep.c)
      target_compile_definitions(morpheus_greek_lemma_sweep_test PRIVATE
        MORPHEUS_TEST_STEMLIB="${MORPHEUS_STEMLIB_DIR}"
        MORPHEUS_TEST_LEMMA_LIST="${MORPHEUS_STEMLIB_DIR}/Greek/stemsrc/lemlist")
      target_link_libraries(morpheus_greek_lemma_sweep_test
        PRIVATE morpheus morpheus_build_options)
      add_test(NAME greek_lemma_sweep
        COMMAND morpheus_greek_lemma_sweep_test)
    endif()
  endif()
  add_executable(morpheus_public_morph_flags_test test/public-morph-flags.c)
  target_compile_definitions(
    morpheus_public_morph_flags_test
    PRIVATE MORPHEUS_TEST_STEMLIB="${PROJECT_SOURCE_DIR}/stemlib"
  )
  target_link_libraries(
    morpheus_public_morph_flags_test PRIVATE morpheus morpheus_build_options
  )
  add_test(NAME public_morph_flags COMMAND morpheus_public_morph_flags_test)
  add_executable(
    morpheus_public_request_options_test
    test/public-request-options.c
  )
  target_compile_definitions(
    morpheus_public_request_options_test
    PRIVATE MORPHEUS_TEST_STEMLIB="${PROJECT_SOURCE_DIR}/stemlib"
  )
  target_include_directories(
    morpheus_public_request_options_test
    PRIVATE "${PROJECT_SOURCE_DIR}/src/includes"
  )
  target_link_libraries(
    morpheus_public_request_options_test PRIVATE morpheus morpheus_build_options
  )
  add_test(
    NAME public_request_options
    COMMAND morpheus_public_request_options_test
  )
  add_executable(
    morpheus_public_context_isolation_test
    test/public-context-isolation.c
  )
  target_compile_definitions(
    morpheus_public_context_isolation_test
    PRIVATE MORPHEUS_TEST_STEMLIB="${PROJECT_SOURCE_DIR}/stemlib"
  )
  target_link_libraries(
    morpheus_public_context_isolation_test
    PRIVATE morpheus morpheus_build_options
  )
  add_test(
    NAME public_context_isolation
    COMMAND morpheus_public_context_isolation_test
  )
  add_executable(morpheus_public_fixture_test test/public-fixtures.c)
  target_compile_definitions(
    morpheus_public_fixture_test
    PRIVATE MORPHEUS_TEST_STEMLIB="${PROJECT_SOURCE_DIR}/stemlib"
  )
  target_link_libraries(
    morpheus_public_fixture_test PRIVATE morpheus morpheus_build_options
  )
  add_test(NAME public_fixtures COMMAND morpheus_public_fixture_test)
  if(NOT EMSCRIPTEN)
    add_executable(morpheus_public_fork_test test/public-fork.c)
    target_compile_definitions(
      morpheus_public_fork_test
      PRIVATE MORPHEUS_TEST_STEMLIB="${PROJECT_SOURCE_DIR}/stemlib"
    )
    target_link_libraries(
      morpheus_public_fork_test PRIVATE morpheus morpheus_build_options
    )
    add_test(NAME public_fork COMMAND morpheus_public_fork_test)
  endif()
  add_executable(
    morpheus_public_parallel_context_test
    test/public-parallel-contexts.c
  )
  target_compile_definitions(
    morpheus_public_parallel_context_test
    PRIVATE MORPHEUS_TEST_STEMLIB="${PROJECT_SOURCE_DIR}/stemlib"
  )
  target_link_libraries(
    morpheus_public_parallel_context_test
    PRIVATE morpheus morpheus_build_options Threads::Threads
  )
  add_test(
    NAME public_parallel_contexts
    COMMAND morpheus_public_parallel_context_test
  )
  if(EMSCRIPTEN)
    # The WebAssembly module is single-threaded; pthread_create() fails
    # without -pthread and shared memory. Contexts stay independent, so
    # concurrent use means one module instance per worker.
    set_tests_properties(public_parallel_contexts PROPERTIES DISABLED TRUE)
  endif()
  if(NOT MORPHEUS_ENABLE_SANITIZERS AND
     NOT MORPHEUS_ENABLE_THREAD_SANITIZER AND
     NOT EMSCRIPTEN)
    add_test(
      NAME installed_package_consumer
      COMMAND
        "${CMAKE_COMMAND}"
        "-DMORPHEUS_BUILD_DIR=${PROJECT_BINARY_DIR}"
        "-DMORPHEUS_SOURCE_DIR=${PROJECT_SOURCE_DIR}"
        "-DMORPHEUS_GENERATOR=${CMAKE_GENERATOR}"
        -P "${PROJECT_SOURCE_DIR}/test/test-installed-package.cmake"
    )
    add_test(
      NAME installed_surface
      COMMAND
        "${CMAKE_COMMAND}"
        "-DMORPHEUS_BUILD_DIR=${PROJECT_BINARY_DIR}"
        "-DMORPHEUS_INSTALL_BINDIR=${CMAKE_INSTALL_BINDIR}"
        "-DMORPHEUS_INSTALL_INCLUDEDIR=${CMAKE_INSTALL_INCLUDEDIR}"
        "-DMORPHEUS_INSTALL_LIBDIR=${CMAKE_INSTALL_LIBDIR}"
        "-DMORPHEUS_LIBRARY_FILE_NAME=$<TARGET_FILE_NAME:morpheus>"
        "-DMORPHEUS_CRUNCHER_FILE_NAME=cruncher${CMAKE_EXECUTABLE_SUFFIX}"
        "-DMORPHEUS_EXPECT_CRUNCHER=${MORPHEUS_BUILD_CRUNCHER}"
        "-DMORPHEUS_SCANDO_FILE_NAME=scando${CMAKE_EXECUTABLE_SUFFIX}"
        "-DMORPHEUS_EXPECT_SCANDO=${MORPHEUS_BUILD_SCANDO}"
        -P "${PROJECT_SOURCE_DIR}/test/test-installed-surface.cmake"
    )
    find_program(MORPHEUS_PKG_CONFIG_EXECUTABLE pkg-config)
    if(MORPHEUS_PKG_CONFIG_EXECUTABLE)
      add_test(
        NAME installed_pkg_config
        COMMAND
          "${CMAKE_COMMAND}"
          "-DMORPHEUS_BUILD_DIR=${PROJECT_BINARY_DIR}"
          "-DMORPHEUS_SOURCE_DIR=${PROJECT_SOURCE_DIR}"
          "-DMORPHEUS_INSTALL_LIBDIR=${CMAKE_INSTALL_LIBDIR}"
          "-DMORPHEUS_PKG_CONFIG=${MORPHEUS_PKG_CONFIG_EXECUTABLE}"
          "-DMORPHEUS_VERSION=${PROJECT_VERSION}"
          "-DMORPHEUS_C_COMPILER=${CMAKE_C_COMPILER}"
          "-DMORPHEUS_EXECUTABLE_SUFFIX=${CMAKE_EXECUTABLE_SUFFIX}"
          -P "${PROJECT_SOURCE_DIR}/test/test-installed-pkgconfig.cmake"
      )
      add_test(
        NAME pkg_config_nested_libdir
        COMMAND
          "${CMAKE_COMMAND}"
          "-DMORPHEUS_SOURCE_DIR=${PROJECT_SOURCE_DIR}"
          "-DMORPHEUS_BUILD_DIR=${PROJECT_BINARY_DIR}"
          "-DMORPHEUS_GENERATOR=${CMAKE_GENERATOR}"
          "-DMORPHEUS_PKG_CONFIG=${MORPHEUS_PKG_CONFIG_EXECUTABLE}"
          -P "${PROJECT_SOURCE_DIR}/test/test-pkgconfig-layout.cmake"
      )
    endif()
  endif()
endif()

# An installed program finds the library from its own place, so that an archive
# works wherever it is unpacked.
if(IS_ABSOLUTE "${CMAKE_INSTALL_LIBDIR}")
  set(morpheus_program_rpath "${CMAKE_INSTALL_LIBDIR}")
else()
  file(
    RELATIVE_PATH morpheus_program_rpath
    "${CMAKE_INSTALL_FULL_BINDIR}"
    "${CMAKE_INSTALL_FULL_LIBDIR}"
  )
  if(APPLE)
    string(PREPEND morpheus_program_rpath "@loader_path/")
  else()
    string(PREPEND morpheus_program_rpath "$ORIGIN/")
  endif()
endif()
# An empty entry would stand for the current directory.
if(CMAKE_INSTALL_RPATH)
  list(APPEND morpheus_program_rpath ${CMAKE_INSTALL_RPATH})
endif()

function(morpheus_add_program name source)
  add_executable(${name} ${source})
  target_compile_options(
    ${name}
    PRIVATE
      $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-Werror=implicit-function-declaration>
  )
  target_link_libraries(
    ${name}
    PRIVATE
      morpheus
      morpheus_build_options
  )
  set_target_properties(
    ${name}
    PROPERTIES
      INSTALL_RPATH "${morpheus_program_rpath}"
  )
endfunction()

if(MORPHEUS_BUILD_SCANDO)
  morpheus_add_program(scando src/scan/scando.c)
  install(TARGETS scando RUNTIME DESTINATION "${CMAKE_INSTALL_BINDIR}")
  if(BUILD_TESTING)
    add_test(
      NAME scando
      COMMAND
        "${CMAKE_COMMAND}"
        "-DMORPHEUS_SCANDO=$<TARGET_FILE:scando>"
        "-DMORPHEUS_STEMLIB=${PROJECT_SOURCE_DIR}/stemlib"
        "-DMORPHEUS_WORK_DIR=${PROJECT_BINARY_DIR}/scando-test"
        -P "${PROJECT_SOURCE_DIR}/test/scando.cmake"
    )
  endif()
endif()

if(MORPHEUS_BUILD_CRUNCHER)
  morpheus_add_program(cruncher src/anal/stdiomorph.c)
  install(TARGETS cruncher RUNTIME DESTINATION "${CMAKE_INSTALL_BINDIR}")

  if(BUILD_TESTING)
    add_test(
      NAME legacy_fixtures
      COMMAND
        "${CMAKE_COMMAND}"
        "-DMORPHEUS_FIXTURES=${PROJECT_SOURCE_DIR}/test/fixture.json"
        "-DMORPHEUS_CRUNCHER=$<TARGET_FILE:cruncher>"
        "-DMORPHEUS_STEMLIB=${PROJECT_SOURCE_DIR}/stemlib"
        "-DMORPHEUS_WORK_DIR=${PROJECT_BINARY_DIR}/fixture-test/legacy"
        -P "${PROJECT_SOURCE_DIR}/test/test-fixtures.cmake"
    )
    add_test(
      NAME cruncher
      COMMAND
        "${CMAKE_COMMAND}"
        "-DMORPHEUS_CRUNCHER=$<TARGET_FILE:cruncher>"
        "-DMORPHEUS_STEMLIB=${PROJECT_SOURCE_DIR}/stemlib"
        "-DMORPHEUS_WORK_DIR=${PROJECT_BINARY_DIR}/cruncher-test"
        -P "${PROJECT_SOURCE_DIR}/test/cruncher.cmake"
    )

    if(EXISTS "${MORPHEUS_STEMLIB_DIR}/Greek/steminds/nomind")
      add_test(
        NAME alpheios_greek_fixtures
        COMMAND
          "${CMAKE_COMMAND}"
          "-DMORPHEUS_FIXTURES=${PROJECT_SOURCE_DIR}/test/alpheios-fixture.json"
          "-DMORPHEUS_CRUNCHER=$<TARGET_FILE:cruncher>"
          "-DMORPHEUS_STEMLIB=${MORPHEUS_STEMLIB_DIR}"
          "-DMORPHEUS_WORK_DIR=${PROJECT_BINARY_DIR}/fixture-test/alpheios"
          -P "${PROJECT_SOURCE_DIR}/test/test-fixtures.cmake"
      )
    else()
      message(
        WARNING
        "The Alpheios stemlib was not found at ${MORPHEUS_STEMLIB_DIR}; "
        "the Alpheios Greek fixture test will be skipped."
      )
    endif()
  endif()
endif()

if(MORPHEUS_BUILD_NODE_BINDING)
  add_subdirectory(bindings/js/node)
endif()

# Test programs use assertions as their executable checks.  Keep them enabled
# when the library itself is built with an optimized configuration defining
# NDEBUG (Release, RelWithDebInfo, or MinSizeRel).
if(BUILD_TESTING)
  get_property(
    morpheus_directory_targets
    DIRECTORY
    PROPERTY BUILDSYSTEM_TARGETS
  )
  foreach(morpheus_directory_target IN LISTS morpheus_directory_targets)
    if(morpheus_directory_target MATCHES "^morpheus_.*_test$")
      target_compile_options(
        "${morpheus_directory_target}"
        PRIVATE
          $<$<COMPILE_LANG_AND_ID:C,GNU,Clang,AppleClang>:-UNDEBUG>
          $<$<COMPILE_LANG_AND_ID:C,MSVC>:/UNDEBUG>
      )
    endif()
    if(EMSCRIPTEN AND NOT morpheus_directory_target STREQUAL "morpheus_wasm")
      get_target_property(
        morpheus_directory_target_type "${morpheus_directory_target}" TYPE
      )
      if(morpheus_directory_target_type STREQUAL "EXECUTABLE")
        # The pre-js is linked into every test program; relink when it changes.
        set_property(
          TARGET "${morpheus_directory_target}" APPEND PROPERTY
          LINK_DEPENDS "${MORPHEUS_EMSCRIPTEN_TEST_PRE_JS}"
        )
      endif()
    endif()
  endforeach()
endif()

set(CPACK_PACKAGE_NAME "libmorpheus")
set(CPACK_PACKAGE_VENDOR "libmorpheus contributors")
set(CPACK_PACKAGE_VERSION "${PROJECT_VERSION}")
set(
  MORPHEUS_PACKAGE_PLATFORM
  "${CMAKE_SYSTEM_NAME}-${CMAKE_SYSTEM_PROCESSOR}"
  CACHE STRING
  "Explicit operating-system, architecture, and libc package label"
)
set(
  CPACK_PACKAGE_FILE_NAME
  "libmorpheus-${PROJECT_VERSION}-${MORPHEUS_PACKAGE_PLATFORM}"
)
set(CPACK_PACKAGE_CHECKSUM SHA256)
set(CPACK_GENERATOR TGZ)
set(CPACK_MONOLITHIC_INSTALL ON)
set(CPACK_RESOURCE_FILE_LICENSE "${PROJECT_SOURCE_DIR}/docs/licensing.md")
set(CPACK_VERBATIM_VARIABLES ON)
string(
  CONCAT morpheus_package_layout
  "set(MORPHEUS_PACKAGE_BASENAME \"${CPACK_PACKAGE_FILE_NAME}\")\n"
  "set(MORPHEUS_PACKAGE_BINDIR \"${CMAKE_INSTALL_BINDIR}\")\n"
  "set(MORPHEUS_PACKAGE_INCLUDEDIR \"${CMAKE_INSTALL_INCLUDEDIR}\")\n"
  "set(MORPHEUS_PACKAGE_LIBDIR \"${CMAKE_INSTALL_LIBDIR}\")\n"
  "set(MORPHEUS_PACKAGE_DATADIR \"${CMAKE_INSTALL_DATADIR}\")\n"
  "set(MORPHEUS_PACKAGE_LIBRARY_FILE \"$<TARGET_FILE_NAME:morpheus>\")\n"
  "set(MORPHEUS_PACKAGE_CRUNCHER \"${MORPHEUS_BUILD_CRUNCHER}\")\n"
  "set(MORPHEUS_PACKAGE_CRUNCHER_FILE \"cruncher${CMAKE_EXECUTABLE_SUFFIX}\")\n"
  "set(MORPHEUS_PACKAGE_SCANDO \"${MORPHEUS_BUILD_SCANDO}\")\n"
  "set(MORPHEUS_PACKAGE_SCANDO_FILE \"scando${CMAKE_EXECUTABLE_SUFFIX}\")\n"
  "set(MORPHEUS_PACKAGE_VERSION \"${PROJECT_VERSION}\")\n"
  "set(MORPHEUS_PACKAGE_GENERATOR \"${CMAKE_GENERATOR}\")\n"
  "set(MORPHEUS_PACKAGE_C_COMPILER \"${CMAKE_C_COMPILER}\")\n"
  "set(MORPHEUS_PACKAGE_EXECUTABLE_SUFFIX \"${CMAKE_EXECUTABLE_SUFFIX}\")\n"
)
file(
  GENERATE
  OUTPUT "${PROJECT_BINARY_DIR}/MorpheusPackageLayout.cmake"
  CONTENT "${morpheus_package_layout}"
)
include(CPack)
