# SPDX-License-Identifier: AGPL-3.0-or-later

foreach(required_variable IN ITEMS
        MORPHEUS_SOURCE_DIR
        MORPHEUS_PROJECT_VERSION
        MORPHEUS_ABI_VERSION
        MORPHEUS_SOVERSION)
  if(NOT DEFINED ${required_variable})
    message(FATAL_ERROR "${required_variable} is required")
  endif()
endforeach()

file(READ "${MORPHEUS_SOURCE_DIR}/include/morpheus/morpheus.h" c_header)
string(REGEX MATCH
  "#define[ \t]+MORPHEUS_ABI_VERSION[ \t]+([0-9]+)u"
  c_abi_definition "${c_header}"
)
if(NOT "${CMAKE_MATCH_1}" STREQUAL "${MORPHEUS_ABI_VERSION}")
  message(FATAL_ERROR
    "C header ABI ${CMAKE_MATCH_1} differs from CMake ABI ${MORPHEUS_ABI_VERSION}"
  )
endif()



file(READ "${MORPHEUS_SOURCE_DIR}/docs/public-api.md" api_documentation)
set(expected_api_versions
    "The current project version is ${MORPHEUS_PROJECT_VERSION}, the SONAME major is ${MORPHEUS_SOVERSION}, and")
string(FIND "${api_documentation}" "${expected_api_versions}"
            api_versions_at)
if(api_versions_at EQUAL -1)
  message(FATAL_ERROR
    "public-api.md does not document project ${MORPHEUS_PROJECT_VERSION} and SONAME ${MORPHEUS_SOVERSION}"
  )
endif()

file(READ "${MORPHEUS_SOURCE_DIR}/CHANGELOG.md" changelog)
foreach(expected_changelog_value IN ITEMS
        "Target project version: **${MORPHEUS_PROJECT_VERSION}**"
        "C ABI: **${MORPHEUS_ABI_VERSION}**"
        "Shared-library SONAME: **${MORPHEUS_SOVERSION}**")
  string(FIND "${changelog}" "${expected_changelog_value}"
              changelog_value_at)
  if(changelog_value_at EQUAL -1)
    message(FATAL_ERROR
      "CHANGELOG.md is missing: ${expected_changelog_value}"
    )
  endif()
endforeach()

set(release_decision_path
    "${MORPHEUS_SOURCE_DIR}/docs/release-${MORPHEUS_PROJECT_VERSION}.md")
if(NOT EXISTS "${release_decision_path}")
  message(FATAL_ERROR
    "release decision is missing: docs/release-${MORPHEUS_PROJECT_VERSION}.md"
  )
endif()
file(READ "${release_decision_path}" release_decision)
foreach(expected_release_value IN ITEMS
        "Project version: **${MORPHEUS_PROJECT_VERSION}**"
        "C ABI: **${MORPHEUS_ABI_VERSION}**"
        "SONAME major: **${MORPHEUS_SOVERSION}**")
  string(FIND "${release_decision}" "${expected_release_value}"
              release_value_at)
  if(release_value_at EQUAL -1)
    message(FATAL_ERROR
      "release-${MORPHEUS_PROJECT_VERSION}.md is missing: "
      "${expected_release_value}"
    )
  endif()
endforeach()

file(READ "${MORPHEUS_SOURCE_DIR}/docs/releasing.md" releasing_guide)
string(FIND "${releasing_guide}"
  "release-${MORPHEUS_PROJECT_VERSION}.md" current_release_at)
if(current_release_at EQUAL -1)
  message(FATAL_ERROR
    "releasing.md does not identify release-${MORPHEUS_PROJECT_VERSION}.md")
endif()

file(READ "${MORPHEUS_SOURCE_DIR}/.github/workflows/platform.yml"
     platform_workflow)
foreach(expected_workflow_value IN ITEMS
        "publish-release:"
        "actions/download-artifact@"
        "contents: write"
        "bench/release-evidence/benchmark-"
        "workflow_id: 'test.yml'"
        "Linux-x86_64-glibc.tar.gz")
  string(FIND "${platform_workflow}" "${expected_workflow_value}"
              workflow_value_at)
  if(workflow_value_at EQUAL -1)
    message(FATAL_ERROR
      "platform workflow is missing: ${expected_workflow_value}")
  endif()
endforeach()

# A tag of an action can be moved to other code; a commit cannot.
file(GLOB workflows
  "${MORPHEUS_SOURCE_DIR}/.github/workflows/*.yml"
  "${MORPHEUS_SOURCE_DIR}/.github/workflows/*.yaml")
foreach(workflow IN LISTS workflows)
  file(STRINGS "${workflow}" used_actions REGEX "^[^#]*[ {\"']uses[\"']? *:")
  foreach(used_action IN LISTS used_actions)
    string(REGEX MATCH "@([0-9a-f]+) # v[0-9.]+$" _ "${used_action}")
    string(LENGTH "${CMAKE_MATCH_1}" commit_length)
    if(NOT commit_length EQUAL 40)
      message(FATAL_ERROR
        "${workflow} uses an action without its commit and version: "
        "${used_action}")
    endif()
  endforeach()
endforeach()

string(FIND "${platform_workflow}" "publish-jsr:" coupled_jsr_at)
if(NOT coupled_jsr_at EQUAL -1)
  message(FATAL_ERROR "native platform workflow still publishes JSR")
endif()

# Every retained benchmark report, whatever its schema, must match the
# SHA-256 sidecar published next to it with its release; the sidecar names
# the report as the release assets do.
file(GLOB retained_benchmark_sidecars
     "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-*.json.sha256")
if(NOT retained_benchmark_sidecars)
  message(FATAL_ERROR "no retained benchmark evidence under bench/release-evidence")
endif()
foreach(retained_sidecar IN LISTS retained_benchmark_sidecars)
  string(REGEX REPLACE "\\.sha256$" "" retained_report "${retained_sidecar}")
  get_filename_component(retained_report_name "${retained_report}" NAME)
  if(NOT EXISTS "${retained_report}")
    message(FATAL_ERROR
      "retained benchmark sidecar without its report: ${retained_report_name}")
  endif()
  file(SHA256 "${retained_report}" retained_report_checksum)
  file(READ "${retained_sidecar}" retained_sidecar_content)
  if(NOT retained_sidecar_content MATCHES
       "^${retained_report_checksum}  ${retained_report_name}\n$")
    message(FATAL_ERROR
      "retained benchmark digest differs: ${retained_report_name}")
  endif()
endforeach()

# The Alpine image remains a qualification target for the native runtime and
# the prepared Alpheios data; the Deno image and binding are withdrawn.
file(READ "${MORPHEUS_SOURCE_DIR}/Dockerfile" dockerfile)
foreach(expected_container_value IN ITEMS
        "tools/prepare-runtime-data.sh /opt/morpheus-runtime-data"
        "/opt/morpheus-runtime-data"
        "daaeecf5eddb7dd09812db54d0e740c1ddd639ebed75fa8a8f72e2933edca18d")
  string(FIND "${dockerfile}${platform_workflow}"
              "${expected_container_value}" container_value_at)
  if(container_value_at EQUAL -1)
    message(FATAL_ERROR
      "Container qualification is missing: ${expected_container_value}")
  endif()
endforeach()
foreach(withdrawn IN ITEMS "deno-runtime" "DENO_IMAGE" "denoland/")
  string(FIND "${dockerfile}${platform_workflow}" "${withdrawn}" withdrawn_at)
  if(NOT withdrawn_at EQUAL -1)
    message(FATAL_ERROR "The withdrawn Deno image reappears: ${withdrawn}")
  endif()
endforeach()

if(MORPHEUS_PROJECT_VERSION STREQUAL "0.3.0")
  string(FIND "${release_decision}"
    "@humanities/libmorpheus" jsr_package_at)
  if(jsr_package_at EQUAL -1)
    message(FATAL_ERROR
      "release-0.3.0.md does not identify the reserved JSR package")
  endif()
  string(FIND "${release_decision}"
    "generation surface and Deno `generate()`/`generateRaw()` methods are\nexperimental"
    experimental_at)
  if(experimental_at EQUAL -1)
    message(FATAL_ERROR
      "release-0.3.0.md does not retain experimental generation status")
  endif()
  set(benchmark_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.3.0.json")
  set(benchmark_checksum
      "82875bed7e33312a1315819dc8c73fb53aa79a05c8aef0407b5768c2baf2a290")
  if(NOT EXISTS "${benchmark_path}" OR
     NOT EXISTS "${benchmark_path}.sha256")
    message(FATAL_ERROR "Accepted 0.3.0 benchmark evidence is missing")
  endif()
  file(SHA256 "${benchmark_path}" actual_benchmark_checksum)
  file(READ "${benchmark_path}.sha256" recorded_benchmark_checksum)
  if(NOT actual_benchmark_checksum STREQUAL benchmark_checksum OR
     NOT recorded_benchmark_checksum MATCHES
       "^${benchmark_checksum}  benchmark-0.3.0.json")
    message(FATAL_ERROR "Accepted 0.3.0 benchmark digest differs")
  endif()
endif()

if(MORPHEUS_PROJECT_VERSION STREQUAL "0.3.1")
  foreach(expected_patch_release_value IN ITEMS
          "@humanities/libmorpheus@0.3.1"
          "Benchmark evidence: **accepted**"
          "generation surface and Deno `generate()`/`generateRaw()` methods remain\nexperimental"
          "Tag that qualified commit as `v0.3.1` only after explicit authorization")
    string(FIND "${release_decision}" "${expected_patch_release_value}"
                patch_release_value_at)
    if(patch_release_value_at EQUAL -1)
      message(FATAL_ERROR
        "release-0.3.1.md is missing: ${expected_patch_release_value}")
    endif()
  endforeach()
  set(benchmark_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.3.1.json")
  set(benchmark_checksum
      "336db599db9f87ba06cedb7c2e0435125fc9918a62215ddc6988b5612c94ca78")
  if(NOT EXISTS "${benchmark_path}" OR
     NOT EXISTS "${benchmark_path}.sha256")
    message(FATAL_ERROR "Accepted 0.3.1 benchmark evidence is missing")
  endif()
  file(SHA256 "${benchmark_path}" actual_benchmark_checksum)
  file(READ "${benchmark_path}.sha256" recorded_benchmark_checksum)
  if(NOT actual_benchmark_checksum STREQUAL benchmark_checksum OR
     NOT recorded_benchmark_checksum MATCHES
       "^${benchmark_checksum}  benchmark-0.3.1.json")
    message(FATAL_ERROR "Accepted 0.3.1 benchmark digest differs")
  endif()
endif()

if(MORPHEUS_PROJECT_VERSION STREQUAL "0.3.2")
  foreach(expected_patch_release_value IN ITEMS
          "@humanities/libmorpheus@0.3.2"
          "Benchmark evidence: **accepted**"
          "generation surface and Deno `generate()`/`generateRaw()` methods remain\nexperimental"
          "path-scoped `--allow-read` and `--allow-write`"
          "Tag that qualified commit as `v0.3.2` only after explicit authorization")
    string(FIND "${release_decision}" "${expected_patch_release_value}"
                patch_release_value_at)
    if(patch_release_value_at EQUAL -1)
      message(FATAL_ERROR
        "release-0.3.2.md is missing: ${expected_patch_release_value}")
    endif()
  endforeach()
  set(benchmark_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.3.2.json")
  set(benchmark_checksum
      "5b20eb33ac4f1731bc3b1f1a417afd381d6f9573ad7bcb73b6ae91914b0c83d6")
  if(NOT EXISTS "${benchmark_path}" OR
     NOT EXISTS "${benchmark_path}.sha256")
    message(FATAL_ERROR "Accepted 0.3.2 benchmark evidence is missing")
  endif()
  file(SHA256 "${benchmark_path}" actual_benchmark_checksum)
  file(READ "${benchmark_path}.sha256" recorded_benchmark_checksum)
  if(NOT actual_benchmark_checksum STREQUAL benchmark_checksum OR
     NOT recorded_benchmark_checksum MATCHES
       "^${benchmark_checksum}  benchmark-0.3.2.json")
    message(FATAL_ERROR "Accepted 0.3.2 benchmark digest differs")
  endif()
endif()

if(MORPHEUS_PROJECT_VERSION STREQUAL "0.4.0")
  foreach(expected_minor_release_value IN ITEMS
          "Previous release tag: `v0.3.2`"
          "Benchmark evidence: **accepted**"
          "public C declarations and symbol set remain identical to 0.3.2"
          "`morpheus_stemlib_production`"
          "3048fdad64b30f5ba35423bacb5197f5a347e228"
          "1ad54b590a1a30be3ffb9c79d52f4c58944d12edcb1d92c527d0fb845a4e3793"
          "Tag that qualified commit as `v0.4.0` only after explicit authorization")
    string(FIND "${release_decision}" "${expected_minor_release_value}"
                minor_release_value_at)
    if(minor_release_value_at EQUAL -1)
      message(FATAL_ERROR
        "release-0.4.0.md is missing: ${expected_minor_release_value}")
    endif()
  endforeach()
  set(benchmark_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.4.0.json")
  set(benchmark_checksum
      "1ad54b590a1a30be3ffb9c79d52f4c58944d12edcb1d92c527d0fb845a4e3793")
  if(NOT EXISTS "${benchmark_path}" OR
     NOT EXISTS "${benchmark_path}.sha256")
    message(FATAL_ERROR "Accepted 0.4.0 benchmark evidence is missing")
  endif()
  file(SHA256 "${benchmark_path}" actual_benchmark_checksum)
  file(READ "${benchmark_path}.sha256" recorded_benchmark_checksum)
  if(NOT actual_benchmark_checksum STREQUAL benchmark_checksum OR
     NOT recorded_benchmark_checksum MATCHES
       "^${benchmark_checksum}  benchmark-0.4.0.json")
    message(FATAL_ERROR "Accepted 0.4.0 benchmark digest differs")
  endif()
endif()

if(MORPHEUS_PROJECT_VERSION STREQUAL "0.4.1")
  foreach(expected_patch_release_value IN ITEMS
          "Previous release tag: `v0.4.0`"
          "Benchmark evidence: **accepted**"
          "C ABI 2 and SONAME 1 therefore remain correct"
          "64e09a95c56db782b32c3fdff80c9e972192620b"
          "58b9f7e7d4a20833ab53b177914bbef98a7a8362a026458907713c4dfb750afa"
          "Tag the qualified commit as `v0.4.1`")
    string(FIND "${release_decision}" "${expected_patch_release_value}"
                patch_release_value_at)
    if(patch_release_value_at EQUAL -1)
      message(FATAL_ERROR
        "release-0.4.1.md is missing: ${expected_patch_release_value}")
    endif()
  endforeach()
  set(benchmark_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.4.1.json")
  set(benchmark_checksum
      "58b9f7e7d4a20833ab53b177914bbef98a7a8362a026458907713c4dfb750afa")
  if(NOT EXISTS "${benchmark_path}" OR
     NOT EXISTS "${benchmark_path}.sha256")
    message(FATAL_ERROR "Accepted 0.4.1 benchmark evidence is missing")
  endif()
  file(SHA256 "${benchmark_path}" actual_benchmark_checksum)
  file(READ "${benchmark_path}.sha256" recorded_benchmark_checksum)
  if(NOT actual_benchmark_checksum STREQUAL benchmark_checksum OR
     NOT recorded_benchmark_checksum MATCHES
       "^${benchmark_checksum}  benchmark-0.4.1.json")
    message(FATAL_ERROR "Accepted 0.4.1 benchmark digest differs")
  endif()
endif()

if(MORPHEUS_PROJECT_VERSION STREQUAL "0.4.2")
  foreach(expected_patch_release_value IN ITEMS
          "Previous release tag: `v0.4.1`"
          "Benchmark evidence: **accepted**"
          "5185bc8a94f2fea20afe249b4cd6e812610b4050"
          "0cc89021dbc973db5293a0a7d4c42d3ed17ac3a57fc29b247e2e28514ad90c46"
          "This native release fixes a process crash introduced in 0.4.1.")
    string(FIND "${release_decision}" "${expected_patch_release_value}"
                patch_release_value_at)
    if(patch_release_value_at EQUAL -1)
      message(FATAL_ERROR
        "release-0.4.2.md is missing: ${expected_patch_release_value}")
    endif()
  endforeach()
  set(benchmark_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.4.2.json")
  set(benchmark_checksum
      "0cc89021dbc973db5293a0a7d4c42d3ed17ac3a57fc29b247e2e28514ad90c46")
  if(NOT EXISTS "${benchmark_path}" OR
     NOT EXISTS "${benchmark_path}.sha256")
    message(FATAL_ERROR "Accepted 0.4.2 benchmark evidence is missing")
  endif()
  file(SHA256 "${benchmark_path}" actual_benchmark_checksum)
  file(READ "${benchmark_path}.sha256" recorded_benchmark_checksum)
  if(NOT actual_benchmark_checksum STREQUAL benchmark_checksum OR
     NOT recorded_benchmark_checksum MATCHES
       "^${benchmark_checksum}  benchmark-0.4.2.json")
    message(FATAL_ERROR "Accepted 0.4.2 benchmark digest differs")
  endif()
endif()

if(MORPHEUS_PROJECT_VERSION STREQUAL "0.4.3")
  foreach(expected_patch_release_value IN ITEMS
          "Previous release tag: `v0.4.2`"
          "Benchmark evidence: **accepted**"
          "7892e7f14805348c2629154ef2bfe033adead256"
          "39ff48435c8574d84f39dc20833754db015063192d5bfdc6d87a750f299ac96d"
          "This native release changes no analysis or generation result.")
    string(FIND "${release_decision}" "${expected_patch_release_value}"
                patch_release_value_at)
    if(patch_release_value_at EQUAL -1)
      message(FATAL_ERROR
        "release-0.4.3.md is missing: ${expected_patch_release_value}")
    endif()
  endforeach()
  set(benchmark_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.4.3.json")
  set(benchmark_checksum
      "39ff48435c8574d84f39dc20833754db015063192d5bfdc6d87a750f299ac96d")
  if(NOT EXISTS "${benchmark_path}" OR
     NOT EXISTS "${benchmark_path}.sha256")
    message(FATAL_ERROR "Accepted 0.4.3 benchmark evidence is missing")
  endif()
  file(SHA256 "${benchmark_path}" actual_benchmark_checksum)
  file(READ "${benchmark_path}.sha256" recorded_benchmark_checksum)
  if(NOT actual_benchmark_checksum STREQUAL benchmark_checksum OR
     NOT recorded_benchmark_checksum MATCHES
       "^${benchmark_checksum}  benchmark-0.4.3.json")
    message(FATAL_ERROR "Accepted 0.4.3 benchmark digest differs")
  endif()
endif()

if(MORPHEUS_PROJECT_VERSION STREQUAL "0.4.4")
  foreach(expected_patch_release_value IN ITEMS
          "Previous release tag: `v0.4.3`"
          "Benchmark evidence: **accepted**"
          "3df935c0de348440c5e86ab95e3ec069da261341"
          "4dd2b7bd68961766f0f85059b990e99586e1d9ab2b5722114fd5b4460834be18"
          "This native release changes no analysis or generation result.")
    string(FIND "${release_decision}" "${expected_patch_release_value}"
                patch_release_value_at)
    if(patch_release_value_at EQUAL -1)
      message(FATAL_ERROR
        "release-0.4.4.md is missing: ${expected_patch_release_value}")
    endif()
  endforeach()
  set(benchmark_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.4.4.json")
  set(benchmark_checksum
      "4dd2b7bd68961766f0f85059b990e99586e1d9ab2b5722114fd5b4460834be18")
  if(NOT EXISTS "${benchmark_path}" OR
     NOT EXISTS "${benchmark_path}.sha256")
    message(FATAL_ERROR "Accepted 0.4.4 benchmark evidence is missing")
  endif()
  file(SHA256 "${benchmark_path}" actual_benchmark_checksum)
  file(READ "${benchmark_path}.sha256" recorded_benchmark_checksum)
  if(NOT actual_benchmark_checksum STREQUAL benchmark_checksum OR
     NOT recorded_benchmark_checksum MATCHES
       "^${benchmark_checksum}  benchmark-0.4.4.json")
    message(FATAL_ERROR "Accepted 0.4.4 benchmark digest differs")
  endif()
endif()

if(MORPHEUS_PROJECT_VERSION STREQUAL "0.4.5")
  foreach(expected_patch_release_value IN ITEMS
          "Previous release tag: `v0.4.4`"
          "Benchmark evidence: **accepted**"
          "5ba9dc037510f51dc8c13440a8d61a76f6d04739"
          "f10dbc854337e440cd3b07e274e81ae7fbafe7386a95b5a8e99739ff566ca590"
          "This native release changes Latin results in one respect and fixes the\nWebAssembly build's Latin results outright (issue #37).")
    string(FIND "${release_decision}" "${expected_patch_release_value}"
                patch_release_value_at)
    if(patch_release_value_at EQUAL -1)
      message(FATAL_ERROR
        "release-0.4.5.md is missing: ${expected_patch_release_value}")
    endif()
  endforeach()
  # The Node.js harness baseline measured on the unchanged 0.4.5 sources.
  set(node_baseline_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.4.5-node.json")
  set(node_baseline_checksum
      "a3095c98c8be95000aeef79fb86e6a4158757320f8d34da54147f9d4e9d9975f")
  if(NOT EXISTS "${node_baseline_path}" OR
     NOT EXISTS "${node_baseline_path}.sha256")
    message(FATAL_ERROR "0.4.5 Node.js harness baseline is missing")
  endif()
  file(SHA256 "${node_baseline_path}" actual_node_baseline_checksum)
  string(FIND "${release_decision}" "${node_baseline_checksum}"
              node_baseline_checksum_at)
  if(NOT actual_node_baseline_checksum STREQUAL node_baseline_checksum OR
     node_baseline_checksum_at EQUAL -1)
    message(FATAL_ERROR "0.4.5 Node.js harness baseline digest differs")
  endif()
  # The report after the binding's packed result encoding (#48), which
  # supersedes the first one as the next release's baseline.
  set(node_packed_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.4.5-node-packed.json")
  set(node_packed_checksum
      "6877146bfdddcd2fe63507c4e3db061cfbd364656926b473356b53008fde9c11")
  if(NOT EXISTS "${node_packed_path}" OR NOT EXISTS "${node_packed_path}.sha256")
    message(FATAL_ERROR "0.4.5 packed-encoding baseline is missing")
  endif()
  file(SHA256 "${node_packed_path}" actual_node_packed_checksum)
  string(FIND "${release_decision}" "${node_packed_checksum}"
              node_packed_checksum_at)
  if(NOT actual_node_packed_checksum STREQUAL node_packed_checksum OR
     node_packed_checksum_at EQUAL -1)
    message(FATAL_ERROR "0.4.5 packed-encoding baseline digest differs")
  endif()
  set(benchmark_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.4.5.json")
  set(benchmark_checksum
      "f10dbc854337e440cd3b07e274e81ae7fbafe7386a95b5a8e99739ff566ca590")
  if(NOT EXISTS "${benchmark_path}" OR
     NOT EXISTS "${benchmark_path}.sha256")
    message(FATAL_ERROR "Accepted 0.4.5 benchmark evidence is missing")
  endif()
  file(SHA256 "${benchmark_path}" actual_benchmark_checksum)
  file(READ "${benchmark_path}.sha256" recorded_benchmark_checksum)
  if(NOT actual_benchmark_checksum STREQUAL benchmark_checksum OR
     NOT recorded_benchmark_checksum MATCHES
       "^${benchmark_checksum}  benchmark-0.4.5.json")
    message(FATAL_ERROR "Accepted 0.4.5 benchmark digest differs")
  endif()
endif()

if(MORPHEUS_PROJECT_VERSION STREQUAL "0.4.6")
  foreach(expected_patch_release_value IN ITEMS
          "Previous release tag: `v0.4.5`"
          "Benchmark evidence: **accepted**"
          "f1bfad784df8af7cea1e0a05c5fcb506c0c22161"
          "1ada96f98cf069ced13384198f3defa4e3f9de228d68d9960d44f3dd0241f448"
          "This native release makes analysis faster without changing any result")
    string(FIND "${release_decision}" "${expected_patch_release_value}"
                patch_release_value_at)
    if(patch_release_value_at EQUAL -1)
      message(FATAL_ERROR
        "release-0.4.6.md is missing: ${expected_patch_release_value}")
    endif()
  endforeach()
  # The schema 3 report measured through the Node.js binding on the release
  # candidate; it is the baseline of the next native release.
  set(benchmark_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.4.6.json")
  set(benchmark_checksum
      "1ada96f98cf069ced13384198f3defa4e3f9de228d68d9960d44f3dd0241f448")
  if(NOT EXISTS "${benchmark_path}" OR
     NOT EXISTS "${benchmark_path}.sha256")
    message(FATAL_ERROR "Accepted 0.4.6 benchmark evidence is missing")
  endif()
  file(SHA256 "${benchmark_path}" actual_benchmark_checksum)
  file(READ "${benchmark_path}.sha256" recorded_benchmark_checksum)
  if(NOT actual_benchmark_checksum STREQUAL benchmark_checksum OR
     NOT recorded_benchmark_checksum MATCHES
       "^${benchmark_checksum}  benchmark-0.4.6.json")
    message(FATAL_ERROR "Accepted 0.4.6 benchmark digest differs")
  endif()
endif()

if(MORPHEUS_PROJECT_VERSION STREQUAL "0.5.0")
  foreach(expected_minor_release_value IN ITEMS
          "Previous release tag: `v0.4.6`"
          "Benchmark evidence: **accepted**"
          "fa7f0a6ad7adae09e17cefa46df0119d1d080399"
          "0319d6a02e9fe549a2368da7e501dc2c348ee499c3af97aeddce5d005cc9611d"
          "This native release changes experimental generation")
    string(FIND "${release_decision}" "${expected_minor_release_value}"
                minor_release_value_at)
    if(minor_release_value_at EQUAL -1)
      message(FATAL_ERROR
        "release-0.5.0.md is missing: ${expected_minor_release_value}")
    endif()
  endforeach()
  # The schema 3 report measured through the Node.js binding on the release
  # candidate; it is the baseline of the next native release.
  set(benchmark_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.5.0.json")
  set(benchmark_checksum
      "0319d6a02e9fe549a2368da7e501dc2c348ee499c3af97aeddce5d005cc9611d")
  if(NOT EXISTS "${benchmark_path}" OR
     NOT EXISTS "${benchmark_path}.sha256")
    message(FATAL_ERROR "Accepted 0.5.0 benchmark evidence is missing")
  endif()
  file(SHA256 "${benchmark_path}" actual_benchmark_checksum)
  file(READ "${benchmark_path}.sha256" recorded_benchmark_checksum)
  if(NOT actual_benchmark_checksum STREQUAL benchmark_checksum OR
     NOT recorded_benchmark_checksum MATCHES
       "^${benchmark_checksum}  benchmark-0.5.0.json")
    message(FATAL_ERROR "Accepted 0.5.0 benchmark digest differs")
  endif()
endif()

if(MORPHEUS_PROJECT_VERSION STREQUAL "0.6.0")
  foreach(expected_minor_release_value IN ITEMS
          "Previous release tag: `v0.5.0`"
          "Benchmark evidence: **accepted**"
          "b00ee435eb1ec96b425df74a8aa40a9dc6c4271d"
          "998060d582bb22340ce5b497f186ddc0dea2f34c6ba0c41bc26ef0f29a7aa05e"
          "This native release brings experimental generation")
    string(FIND "${release_decision}" "${expected_minor_release_value}"
                minor_release_value_at)
    if(minor_release_value_at EQUAL -1)
      message(FATAL_ERROR
        "release-0.6.0.md is missing: ${expected_minor_release_value}")
    endif()
  endforeach()
  # The schema 3 report measured through the Node.js binding on the release
  # candidate; it is the baseline of the next native release.
  set(benchmark_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.6.0.json")
  set(benchmark_checksum
      "998060d582bb22340ce5b497f186ddc0dea2f34c6ba0c41bc26ef0f29a7aa05e")
  if(NOT EXISTS "${benchmark_path}" OR
     NOT EXISTS "${benchmark_path}.sha256")
    message(FATAL_ERROR "Accepted 0.6.0 benchmark evidence is missing")
  endif()
  file(SHA256 "${benchmark_path}" actual_benchmark_checksum)
  file(READ "${benchmark_path}.sha256" recorded_benchmark_checksum)
  if(NOT actual_benchmark_checksum STREQUAL benchmark_checksum OR
     NOT recorded_benchmark_checksum MATCHES
       "^${benchmark_checksum}  benchmark-0.6.0.json")
    message(FATAL_ERROR "Accepted 0.6.0 benchmark digest differs")
  endif()
endif()

if(MORPHEUS_PROJECT_VERSION STREQUAL "0.7.0")
  foreach(expected_minor_release_value IN ITEMS
          "Previous release tag: `v0.6.0`"
          "Benchmark evidence: **accepted**"
          "dad19fb9ec6575e3cd7ccb93e09c7665fe828784"
          "ea296b3059ec404abf0749b010c93a72ab26dada89789d5712a08658cb446698"
          "This native release corrects the analyses of common words")
    string(FIND "${release_decision}" "${expected_minor_release_value}"
                minor_release_value_at)
    if(minor_release_value_at EQUAL -1)
      message(FATAL_ERROR
        "release-0.7.0.md is missing: ${expected_minor_release_value}")
    endif()
  endforeach()
  # The schema 3 report measured through the Node.js binding on the release
  # candidate; it is the baseline of the next native release.
  set(benchmark_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.7.0.json")
  set(benchmark_checksum
      "ea296b3059ec404abf0749b010c93a72ab26dada89789d5712a08658cb446698")
  if(NOT EXISTS "${benchmark_path}" OR
     NOT EXISTS "${benchmark_path}.sha256")
    message(FATAL_ERROR "Accepted 0.7.0 benchmark evidence is missing")
  endif()
  file(SHA256 "${benchmark_path}" actual_benchmark_checksum)
  file(READ "${benchmark_path}.sha256" recorded_benchmark_checksum)
  if(NOT actual_benchmark_checksum STREQUAL benchmark_checksum OR
     NOT recorded_benchmark_checksum MATCHES
       "^${benchmark_checksum}  benchmark-0.7.0.json")
    message(FATAL_ERROR "Accepted 0.7.0 benchmark digest differs")
  endif()
endif()

if(MORPHEUS_PROJECT_VERSION STREQUAL "0.8.0")
  foreach(expected_minor_release_value IN ITEMS
          "Previous release tag: `v0.7.0`"
          "Benchmark evidence: **accepted**"
          "41de2586b5871535b48e16ba74d9bc8ee2f6466d"
          "2ff4b67904bb7ceb50fd7f7379b39b05c0113d4b29505380383a4499956b3e7c"
          "This native release finds words that earlier ones missed")
    string(FIND "${release_decision}" "${expected_minor_release_value}"
                minor_release_value_at)
    if(minor_release_value_at EQUAL -1)
      message(FATAL_ERROR
        "release-0.8.0.md is missing: ${expected_minor_release_value}")
    endif()
  endforeach()
  # The schema 3 report measured through the Node.js binding on the release
  # candidate; it is the baseline of the next native release.
  set(benchmark_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.8.0.json")
  set(benchmark_checksum
      "2ff4b67904bb7ceb50fd7f7379b39b05c0113d4b29505380383a4499956b3e7c")
  if(NOT EXISTS "${benchmark_path}" OR
     NOT EXISTS "${benchmark_path}.sha256")
    message(FATAL_ERROR "Accepted 0.8.0 benchmark evidence is missing")
  endif()
  file(SHA256 "${benchmark_path}" actual_benchmark_checksum)
  file(READ "${benchmark_path}.sha256" recorded_benchmark_checksum)
  if(NOT actual_benchmark_checksum STREQUAL benchmark_checksum OR
     NOT recorded_benchmark_checksum MATCHES
       "^${benchmark_checksum}  benchmark-0.8.0.json")
    message(FATAL_ERROR "Accepted 0.8.0 benchmark digest differs")
  endif()
endif()

if(MORPHEUS_PROJECT_VERSION STREQUAL "0.9.0")
  foreach(expected_minor_release_value IN ITEMS
          "Previous release tag: `v0.8.0`"
          "Benchmark evidence: **accepted**"
          "7cdb169211dfab02ac24d4aa5dd1ffb45ddb6c48"
          "eeddda77e4c3002231fc3b604598d58c2f81dd11e5cdb70c770c5b93db546933"
          "This native release scans Greek and Latin verse, and generates")
    string(FIND "${release_decision}" "${expected_minor_release_value}"
                minor_release_value_at)
    if(minor_release_value_at EQUAL -1)
      message(FATAL_ERROR
        "release-0.9.0.md is missing: ${expected_minor_release_value}")
    endif()
  endforeach()
  # The schema 3 report measured through the Node.js binding on the release
  # candidate; it is the baseline of the next native release.
  set(benchmark_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.9.0.json")
  set(benchmark_checksum
      "eeddda77e4c3002231fc3b604598d58c2f81dd11e5cdb70c770c5b93db546933")
  if(NOT EXISTS "${benchmark_path}" OR
     NOT EXISTS "${benchmark_path}.sha256")
    message(FATAL_ERROR "Accepted 0.9.0 benchmark evidence is missing")
  endif()
  file(SHA256 "${benchmark_path}" actual_benchmark_checksum)
  file(READ "${benchmark_path}.sha256" recorded_benchmark_checksum)
  if(NOT actual_benchmark_checksum STREQUAL benchmark_checksum OR
     NOT recorded_benchmark_checksum MATCHES
       "^${benchmark_checksum}  benchmark-0.9.0.json")
    message(FATAL_ERROR "Accepted 0.9.0 benchmark digest differs")
  endif()
endif()

if(MORPHEUS_PROJECT_VERSION STREQUAL "0.9.1")
  foreach(expected_minor_release_value IN ITEMS
          "Previous release tag: `v0.9.0`"
          "Benchmark evidence: **accepted**"
          "4247fc1d5221b6fc32dfb7a68a8e0faf410aaaa8"
          "f69dbfd374d1a7fbdda747c8a355cd0a288d2bf343d94d8b5d0fe82cc3b59419"
          "This native release corrects 0.9.0.")
    string(FIND "${release_decision}" "${expected_minor_release_value}"
                minor_release_value_at)
    if(minor_release_value_at EQUAL -1)
      message(FATAL_ERROR
        "release-0.9.1.md is missing: ${expected_minor_release_value}")
    endif()
  endforeach()
  # The schema 3 report measured through the Node.js binding on the release
  # candidate; it is the baseline of the next native release.
  set(benchmark_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.9.1.json")
  set(benchmark_checksum
      "f69dbfd374d1a7fbdda747c8a355cd0a288d2bf343d94d8b5d0fe82cc3b59419")
  if(NOT EXISTS "${benchmark_path}" OR
     NOT EXISTS "${benchmark_path}.sha256")
    message(FATAL_ERROR "Accepted 0.9.1 benchmark evidence is missing")
  endif()
  file(SHA256 "${benchmark_path}" actual_benchmark_checksum)
  file(READ "${benchmark_path}.sha256" recorded_benchmark_checksum)
  if(NOT actual_benchmark_checksum STREQUAL benchmark_checksum OR
     NOT recorded_benchmark_checksum MATCHES
       "^${benchmark_checksum}  benchmark-0.9.1.json")
    message(FATAL_ERROR "Accepted 0.9.1 benchmark digest differs")
  endif()
endif()

if(MORPHEUS_PROJECT_VERSION STREQUAL "0.10.0")
  foreach(expected_minor_release_value IN ITEMS
          "Previous release tag: `v0.9.1`"
          "Benchmark evidence: **accepted**"
          "924bbee874461c24498aa2fb26e54c66f6e4f0c1"
          "9a3452e52e17cd6337d1a3db50c9a53d39c4967d5a52b4d9919f1854649b4553"
          "This native release is faster, and corrects labels of dialect.")
    string(FIND "${release_decision}" "${expected_minor_release_value}"
                minor_release_value_at)
    if(minor_release_value_at EQUAL -1)
      message(FATAL_ERROR
        "release-0.10.0.md is missing: ${expected_minor_release_value}")
    endif()
  endforeach()
  # The schema 3 report measured through the Node.js binding on the release
  # candidate; it is the baseline of the next native release.
  set(benchmark_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.10.0.json")
  set(benchmark_checksum
      "9a3452e52e17cd6337d1a3db50c9a53d39c4967d5a52b4d9919f1854649b4553")
  if(NOT EXISTS "${benchmark_path}" OR
     NOT EXISTS "${benchmark_path}.sha256")
    message(FATAL_ERROR "Accepted 0.10.0 benchmark evidence is missing")
  endif()
  file(SHA256 "${benchmark_path}" actual_benchmark_checksum)
  file(READ "${benchmark_path}.sha256" recorded_benchmark_checksum)
  if(NOT actual_benchmark_checksum STREQUAL benchmark_checksum OR
     NOT recorded_benchmark_checksum MATCHES
       "^${benchmark_checksum}  benchmark-0.10.0.json")
    message(FATAL_ERROR "Accepted 0.10.0 benchmark digest differs")
  endif()
endif()

if(MORPHEUS_PROJECT_VERSION STREQUAL "0.11.0")
  foreach(expected_minor_release_value IN ITEMS
          "Previous release tag: `v0.10.0`"
          "Benchmark evidence: **accepted**"
          "80920a69462b105f3018b96c2bf8f1caa3999f49"
          "8d19ce0f99969b13d2e65335b1478ea4dace2c2770a8937e150700b8ced48c58"
          "This native release reads more words, and generates forms closer to what analysis reads.")
    string(FIND "${release_decision}" "${expected_minor_release_value}"
                minor_release_value_at)
    if(minor_release_value_at EQUAL -1)
      message(FATAL_ERROR
        "release-0.11.0.md is missing: ${expected_minor_release_value}")
    endif()
  endforeach()
  # The schema 3 report measured through the Node.js binding on the release
  # candidate; it is the baseline of the next native release.
  set(benchmark_path
      "${MORPHEUS_SOURCE_DIR}/bench/release-evidence/benchmark-0.11.0.json")
  set(benchmark_checksum
      "8d19ce0f99969b13d2e65335b1478ea4dace2c2770a8937e150700b8ced48c58")
  if(NOT EXISTS "${benchmark_path}" OR
     NOT EXISTS "${benchmark_path}.sha256")
    message(FATAL_ERROR "Accepted 0.11.0 benchmark evidence is missing")
  endif()
  file(SHA256 "${benchmark_path}" actual_benchmark_checksum)
  file(READ "${benchmark_path}.sha256" recorded_benchmark_checksum)
  if(NOT actual_benchmark_checksum STREQUAL benchmark_checksum OR
     NOT recorded_benchmark_checksum MATCHES
       "^${benchmark_checksum}  benchmark-0.11.0.json")
    message(FATAL_ERROR "Accepted 0.11.0 benchmark digest differs")
  endif()
endif()
