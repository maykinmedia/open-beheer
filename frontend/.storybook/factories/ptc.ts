import { createFactory } from "@maykin-ui/client-common";

import {
  type ProductTypeDetail,
  type ProductTypeList,
  type Thema,
  type User,
} from "../../src/types";

export const userFactory = createFactory<User>({
  email: "gingerspice@example.com",
  firstName: "Geri",
  lastName: "Halliwell",
  pk: 1,
  username: "ginger",
});

export const themaFactory = createFactory<Thema>({
  uuid: "00000000-0000-0000-0000-000000000000",
  naam: "Thema naam",
});

export const productTypeDetailFactory = createFactory<ProductTypeDetail>({
  uuid: "00000000-0000-0000-0000-000000000000",
  naam: "Producttype naam",
  doelgroep: "burgers", // 🍔🍔
  themas: themaFactory.batch(3),
  code: "PT-01",
  samenvatting: "Voorbeeld producttype",
  aanmaakDatum: "2023-09-15T00:00:00+01:00",
  gepubliceerd: true,
});

export const productTypeListFactory = createFactory<ProductTypeList>({
  fields: [
    {
      name: "naam",
      type: "string",
      editable: false,
    },
    {
      name: "aanmaakDatum",
      type: "date",
      editable: false,
    },
    {
      name: "gepubliceerd",
      type: "boolean",
      editable: false,
    },
  ],
  pagination: {
    count: 101,
    next: "?page=2",
    page: 1,
    pageSize: 2,
    previous: null,
  },
  results: productTypeDetailFactory.batch(101),
});
