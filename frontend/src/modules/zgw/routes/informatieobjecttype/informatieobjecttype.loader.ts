import { LoaderFunctionArgs } from "react-router";
import { request } from "~/api/request";
import { loginRequired } from "~/modules/accounts/loaders/loginRequired.loader";
import type { components } from "~/types";

export type InformatieObjectTypeLoaderData =
  components["schemas"]["DetailResponseWithoutVersions_InformatieObjectType_"];

/**
 * Zaaktype loader.
 * Loader data can be obtained using `useLoaderData()` in ZaaktypePage.
 */
export const informatieobjecttypeLoader = loginRequired(
  async (
    loaderFunctionArgs: LoaderFunctionArgs,
  ): Promise<InformatieObjectTypeLoaderData> => {
    const { params } = loaderFunctionArgs;
    return await request<
      components["schemas"]["DetailResponseWithoutVersions_InformatieObjectType_"]
    >(
      "GET",
      `/zgw/service/${params.serviceSlug}/informatieobjecttypen/${params.informatieobjecttypeUUID}/`,
    );
  },
);
