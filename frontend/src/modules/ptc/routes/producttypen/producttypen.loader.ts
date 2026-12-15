import { invariant } from "@maykin-ui/client-common/assert";
import { LoaderFunctionArgs } from "react-router";
import { type ProductTypeList } from "~/types";

import { ptcClient } from "../../api/ptcClient";

export async function producttypenLoader({
  request,
}: LoaderFunctionArgs): Promise<ProductTypeList> {
  const urlSearchParams = new URL(request.url).searchParams;
  const search = urlSearchParams.get("search");
  const query = search ? { naam__icontains: search } : undefined;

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
