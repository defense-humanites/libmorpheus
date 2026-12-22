// SPDX-License-Identifier: AGPL-3.0-or-later

export const MORPHEUS_NATIVE_VERSION = "0.9.0";
export const MORPHEUS_NATIVE_ABI_VERSION = 2;
export const MORPHEUS_NATIVE_SCHEMA_VERSION = 2;
export const MORPHEUS_NATIVE_REPOSITORY =
  "https://github.com/defense-humanites/libmorpheus";

// The SHA-256 of each archive of the release, which this package carries: the
// checksum published beside an archive would be replaced along with it.
// tools/pin-native-archives.py writes them here and in the Python binding.
const targets = [
  {
    platform: "linux", arch: "x64", name: "linux-x86_64-glibc",
    asset: `libmorpheus-${MORPHEUS_NATIVE_VERSION}-Linux-x86_64-glibc.tar.gz`,
    sha256: "73a8b700da5e066013d2dec8c5a486f2a3f305219597d1435224c478f4e3b5f8",
    archiveRoot: `libmorpheus-${MORPHEUS_NATIVE_VERSION}-Linux-x86_64-glibc/`,
    libraryPath: "lib/libmorpheus.so",
  },
  {
    platform: "linux", arch: "arm64", name: "linux-aarch64-glibc",
    asset: `libmorpheus-${MORPHEUS_NATIVE_VERSION}-Linux-aarch64-glibc.tar.gz`,
    sha256: "5defce08433f9b787979f54f85943c8984f0dd0f7c6a87b56fcd96131f192af8",
    archiveRoot: `libmorpheus-${MORPHEUS_NATIVE_VERSION}-Linux-aarch64-glibc/`,
    libraryPath: "lib/libmorpheus.so",
  },
  {
    platform: "darwin", arch: "arm64", name: "macos-arm64",
    asset: `libmorpheus-${MORPHEUS_NATIVE_VERSION}-macOS-arm64.tar.gz`,
    sha256: "ec7965ad1833efc2bbfcbfaa26f301db97cbbdb4dbba416f627d7cb809469bc0",
    archiveRoot: `libmorpheus-${MORPHEUS_NATIVE_VERSION}-macOS-arm64/`,
    libraryPath: "lib/libmorpheus.dylib",
  },
];

export function selectMorpheusNativeTarget(platform, arch, glibcVersion) {
  if (platform === "linux" && glibcVersion === undefined) {
    throw new TypeError("the libmorpheus native runtime requires glibc on Linux");
  }
  const target = targets.find((candidate) =>
    candidate.platform === platform && candidate.arch === arch
  );
  if (target === undefined) {
    throw new TypeError(`unsupported native platform: ${platform}/${arch}`);
  }
  return target;
}
