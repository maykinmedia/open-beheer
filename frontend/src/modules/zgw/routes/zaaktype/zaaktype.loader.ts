import { LoaderFunctionArgs } from "react-router";
import { request } from "~/api/request";
import { loginRequired } from "~/modules/accounts/loaders/loginRequired.loader";
import { components } from "~/types";

export type ZaaktypeLoaderData =
  components["schemas"]["DetailResponse_ExpandableZaakType_"];

/**
 * Zaaktype loader.
 * Loader data can be obtained using `useLoaderData()` in ZaaktypePage.
 */
export const zaaktypeLoader = loginRequired(
  async (
    loaderFunctionArgs: LoaderFunctionArgs,
  ): Promise<ZaaktypeLoaderData> => {
    const { params } = loaderFunctionArgs;
    return await request<
      components["schemas"]["DetailResponse_ExpandableZaakType_"]
    >(
      "GET",
      `/zgw/service/${params.serviceSlug}/zaaktypen/${params.zaaktypeUUID}/`,
    );
  },
);
