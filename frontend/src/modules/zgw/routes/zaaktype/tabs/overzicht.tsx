import type { FieldSet } from "@maykin-ui/admin-ui";

import type { TabConfig, TargetType } from "./types";

export const FIELDSETS_OVERVIEW: FieldSet<TargetType>[] = [
  [
    "",
    {
      fields: ["identificatie", "omschrijving"],
      span: 12,
      colSpan: 6,
    },
  ],

  [
    "",
    {
      fields: ["doel"],
      span: 12,
    },
  ],

  [
    "",
    {
      fields: [
        "statustypen",
        "informatieobjecttypen",
        "resultaattypen",
        "eigenschappen",
        "zaakobjecttypen",
        "selectielijstProcestype",
      ],
      span: 12,
      colSpan: 6,
    },
  ],
];

export const TAB_CONFIG_OVERVIEW: TabConfig<TargetType> = {
  key: "overview",
  label: "Overzicht",
  view: "AttributeGrid",
  sections: [
    {
      expandFields: ["naam", "omschrijving", "objecttype"],
      label: "Overzicht",
      fieldsets: FIELDSETS_OVERVIEW,
    },
  ],
};
