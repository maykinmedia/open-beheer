/**
 * This file overrides auto-generated api.d.ts, fixing issues in created type.
 */
import { components as generatedComponents, paths } from "~/types/api";

//
// ZGW
//

type ExpandableZaakType = Omit<
  generatedComponents["schemas"]["ExpandableZaakType"],
  "url"
> & {
  url: string;
};

type DetailResponse_ExpandableZaakType_ = Omit<
  generatedComponents["schemas"]["DetailResponse_ExpandableZaakType_"],
  "result"
> & {
  result: ExpandableZaakType;
};

export type components = Omit<generatedComponents, "schemas"> & {
  schemas: Omit<generatedComponents["schemas"], "ZaakType"> & {
    ExpandableZaakType: ExpandableZaakType;
    DetailResponse_ExpandableZaakType_: DetailResponse_ExpandableZaakType_;
  };
};

//
// PTC
//

export type PtcPaths = {
  [
    K in keyof paths as K extends `/api/v${string}/producten/${string}`
      ? K
      : never
  ]: paths[K];
};

export type ProductTypeList = components["schemas"]["ProductTypeList"];
export type ProductTypeListItem = ProductTypeList["results"][number];

export type ProductTypeDetailResponse =
  components["schemas"]["ProductTypeDetailResponse"];
export type ProductTypeDetail = components["schemas"]["ProductTypeDetail"];
export type ContentElement = components["schemas"]["Content"];

export type Thema = components["schemas"]["Thema"];
