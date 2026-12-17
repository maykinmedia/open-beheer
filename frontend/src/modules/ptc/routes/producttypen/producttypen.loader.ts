import { invariant } from "@maykin-ui/client-common/assert";
import { LoaderFunctionArgs } from "react-router";
import { type ProductTypeList } from "~/types";

import { ptcClient } from "../../api/ptcClient";

// TODO: Replace with client-common as soon as it's available.
// // https://github.com/maykinmedia/client-common/pull/33
function filterObject(obj: object) {
  return Object.fromEntries(Object.entries(obj).filter(([, v]) => Boolean(v)));
}

export async function producttypenLoader({
  request,
}: LoaderFunctionArgs): Promise<ProductTypeList> {
  const urlSearchParams = new URL(request.url).searchParams;
  const query = filterObject({
    naam__icontains: urlSearchParams.get("search"),
    page: urlSearchParams.get("page"),
  });

  const data = (
    await ptcClient.GET("/api/v2/producten/producttypen/", {
      params: {
        query: query,
      },
    })
  ).data;

  invariant(data, "Unable to load producttypen!");
  return data;
}
