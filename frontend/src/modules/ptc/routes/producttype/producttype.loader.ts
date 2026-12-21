import { invariant } from "@maykin-ui/client-common/assert";
import { loginRequired } from "~/modules/accounts/loaders/loginRequired.loader.ts";

import { ptcClient } from "../../api/ptcClient";

export const producttypeLoader = loginRequired(async ({ params }) => {
  const { uuid } = params;
  invariant(uuid, "uuid missing from params!");

  const { data, response, error } = await ptcClient.GET(
    "/api/v2/producten/producttypen/{uuid}/",
    {
      params: {
        path: { uuid },
      },
    },
  );

  if (!response.ok) {
    throw error;
  }

  invariant(data, "Unable to load producttype!");
  return data;
});
