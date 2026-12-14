import { paths } from "~/types/api";

//
// Producten
//

export type ProductenPath = {
  [
    K in keyof paths as K extends `/api/v${string}/producten/${string}`
      ? K
      : never
  ]: paths[K];
};
