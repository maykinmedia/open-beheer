import { invariant } from "@maykin-ui/client-common/assert";
import { LoaderFunction } from "react-router";
import { loginRequired } from "~/modules/accounts/loaders/loginRequired.loader.ts";
import { type ProductTypeList } from "~/types";

import { ptcClient } from "../../api/ptcClient";

// TODO: Replace with client-common as soon as it's available.
// // https://github.com/maykinmedia/client-common/pull/33s
function filterObject(obj: object) {
  return Object.fromEntries(Object.entries(obj).filter(([, v]) => Boolean(v)));
}

export const producttypenLoader: LoaderFunction = loginRequired(
  async ({ request }): Promise<ProductTypeList> => {
    const urlSearchParams = new URL(request.url).searchParams;
    const query = filterObject({
      naam__icontains: urlSearchParams.get("search"),
      page: urlSearchParams.get("page"),
    });

    const { data, response, error } = await ptcClient.GET(
      "/api/v2/producten/producttypen/",
      {
        params: {
          query: query,
        },
      },
    );

    if (!response.ok) {
      throw error;
    }

    invariant(data, "Unable to load producttypen!");
    return data;
  },
);
