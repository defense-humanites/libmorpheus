// SPDX-License-Identifier: AGPL-3.0-or-later

export const MORPHEUS_NATIVE_VERSION = "0.9.1";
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
    sha256: "80dea579f26f3513b13131a679090267c53f795f35e84fd11de10c355f777a0b",
    archiveRoot: `libmorpheus-${MORPHEUS_NATIVE_VERSION}-Linux-x86_64-glibc/`,
    libraryPath: "lib/libmorpheus.so",
  },
  {
    platform: "linux", arch: "arm64", name: "linux-aarch64-glibc",
    asset: `libmorpheus-${MORPHEUS_NATIVE_VERSION}-Linux-aarch64-glibc.tar.gz`,
    sha256: "25babfd5a1380f9c44529e1e0906911155168be45b28796181cf2a0286f743ec",
    archiveRoot: `libmorpheus-${MORPHEUS_NATIVE_VERSION}-Linux-aarch64-glibc/`,
    libraryPath: "lib/libmorpheus.so",
  },
  {
    platform: "darwin", arch: "arm64", name: "macos-arm64",
    asset: `libmorpheus-${MORPHEUS_NATIVE_VERSION}-macOS-arm64.tar.gz`,
    sha256: "4ff79a4185cfd38b2d3bc403d84b91fa921be7f69d2720f9923fd58a112e27a3",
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
