#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later

# Checks that the Linux x86-64 binaries run on every x86-64 processor.
#
# A distribution may set the default target of its compiler above the x86-64
# baseline: the releases 0.4.4 to 0.9.0 were so built for x86-64-v3, and stopped
# with an illegal instruction where AVX2 is missing.
#
# Usage: x86-64-baseline.sh scan FILE...
#          refuses a file that holds an instruction of AVX, BMI, or later, or
#          that is marked as needing them
#        x86-64-baseline.sh run PREFIX STEMLIB VERSES
#          runs cruncher and scando of an extracted archive under qemu-user,
#          on a processor that has the baseline alone, and compares what they
#          print with what they print on this one

set -euo pipefail

usage() {
  sed -n '11,18s/^# \{0,1\}//p' "$0" >&2
  exit 2
}

scan() {
  local file listing found failed=0
  test "$#" -gt 0 || usage
  for file in "$@"; do
    listing="$(objdump -d --no-show-raw-insn "$file")"
    # Without this, an unreadable file would pass
    if ! grep -qE '\s(call|ret)' <<< "$listing"; then
      echo "$file: no x86 code to check" >&2
      exit 1
    fi
    # The instructions of AVX and later begin with v; verr, verw, and those
    # of virtual machines, which do too, are not for programs. tzcnt is left
    # out: compilers write it for bsf, which older processors read instead.
    found="$(grep -cE \
      $'\t(v[a-z0-9]+|andn|bextr|bls(i|r|msk)|bzhi|mulx|pdep|pext|rorx|sarx|shlx|shrx|lzcnt|movbe)[lqw]?( |$)' \
      <<< "$listing" || true)"
    echo "$file: $found instructions above the x86-64 baseline"
    test "$found" -eq 0 || failed=1
    # A program marked so does not even start on another processor
    if readelf -n "$file" | grep -E 'ISA needed:.*x86-64-v[2-9]'; then
      failed=1
    fi
  done
  return "$failed"
}

run() {
  test "$#" -eq 3 || usage
  local prefix="$1" stemlib="$2" verses="$3" work language option
  # Without SSE3, AVX, or BMI: the first x86-64 processors
  local -a baseline=(qemu-x86_64 -cpu qemu64,-sse3,-cx16)
  work="$(mktemp -d)"
  trap 'rm -rf "$work"' RETURN
  export MORPHLIB="$stemlib"
  for language in greek latin; do
    option=()
    test "$language" = greek || option=(-L)
    grep -v '^#' "$verses" | awk -F '\t' -v language="$language" \
      '$1 == language && $2 == "hexameter" { print $5 }' > "$work/verses"
    tr -s ' ' '\n' < "$work/verses" | tr -d ',.;:' | sort -u > "$work/words"
    test -s "$work/words"
    "$prefix/bin/cruncher" "${option[@]}" -S \
      < "$work/words" > "$work/cruncher.here" 2> /dev/null
    "${baseline[@]}" "$prefix/bin/cruncher" "${option[@]}" -S \
      < "$work/words" > "$work/cruncher.baseline" 2> "$work/log" ||
      { cat "$work/log" >&2; return 1; }
    "$prefix/bin/scando" "${option[@]}" -m hexameter \
      < "$work/verses" > "$work/scando.here"
    "${baseline[@]}" "$prefix/bin/scando" "${option[@]}" -m hexameter \
      < "$work/verses" > "$work/scando.baseline" 2> "$work/log" ||
      { cat "$work/log" >&2; return 1; }
    test -s "$work/cruncher.here"
    test -s "$work/scando.here"
    cmp "$work/cruncher.here" "$work/cruncher.baseline"
    cmp "$work/scando.here" "$work/scando.baseline"
    echo "$language: $(wc -l < "$work/words") words and" \
      "$(wc -l < "$work/verses") verses, the same on the baseline"
  done
}

command="${1:-}"
shift || usage
case "$command" in
  scan) scan "$@" ;;
  run) run "$@" ;;
  *) usage ;;
esac
