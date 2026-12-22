<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`@libmorpheus/node` 0.7.1 — Node-API binding; acquires native libmorpheus 0.9.1 (C ABI 2) and depends on `@libmorpheus/data` 0.5.0. The analyses of real words and the generated forms are those of 0.7.0.

- **A short made-up Latin word no longer keeps a thread busy for minutes.** Upgrade if you analyze Latin words from anyone, and still limit the length of the texts that you scan.
- **The Linux x86-64 packages run on every x86-64 processor again**, also without AVX2.
- The package carries the SHA-256 of the native archives that it installs, and no longer trusts the checksum published beside them.
- The types accept several values of a filter that is a mask, such as `MorpheusGender.Masculine | MorpheusGender.Neuter`.
- `createContext()` throws a `TypeError` for a language that is not one, such as `NaN`.

Install: `npm install @libmorpheus/node@0.7.1`, then acquire the native library again, in a new directory: `npx libmorpheus-setup --dataset alpheios --with-gener`. Data already prepared for 0.7.0 stay valid.

Assets: the four npm tarballs (`@libmorpheus/node` and its three platform addon packages) and `SHA256SUMS`.

Release decision: [release-node-0.7.1.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-node-0.7.1.md)
