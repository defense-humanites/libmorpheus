// SPDX-License-Identifier: AGPL-3.0-or-later

export const MORPHEUS_NATIVE_VERSION = "0.10.0";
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
    sha256: "56a572e94c0488d65e2fb5f23230f90a3debe74928834683b3ca4f698b8e340e",
    archiveRoot: `libmorpheus-${MORPHEUS_NATIVE_VERSION}-Linux-x86_64-glibc/`,
    libraryPath: "lib/libmorpheus.so",
  },
  {
    platform: "linux", arch: "arm64", name: "linux-aarch64-glibc",
    asset: `libmorpheus-${MORPHEUS_NATIVE_VERSION}-Linux-aarch64-glibc.tar.gz`,
    sha256: "3ec44085d91a9c5cb2a7846083941367728548fc4311534c3019dd6f11cc0e0b",
    archiveRoot: `libmorpheus-${MORPHEUS_NATIVE_VERSION}-Linux-aarch64-glibc/`,
    libraryPath: "lib/libmorpheus.so",
  },
  {
    platform: "darwin", arch: "arm64", name: "macos-arm64",
    asset: `libmorpheus-${MORPHEUS_NATIVE_VERSION}-macOS-arm64.tar.gz`,
    sha256: "60307a2f9cd7141a7b7a7b5bd8bd06772bb3768a532b434b02ea8b9e5601d457",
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
