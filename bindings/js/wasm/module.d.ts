// SPDX-License-Identifier: AGPL-3.0-or-later

import type { CreateMorpheusOptions } from "./index.d.ts";

/**
 * The factory of the Emscripten module, to pass to `createMorpheus()` as
 * `factory` where the loader cannot be imported at run time.
 */
declare const createMorpheusModule: NonNullable<CreateMorpheusOptions["factory"]>;
export default createMorpheusModule;
