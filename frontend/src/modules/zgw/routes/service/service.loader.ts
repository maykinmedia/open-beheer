import { strip } from "@maykin-ui/client-common";
import { LoaderFunctionArgs, replace } from "react-router";
import { loginRequired } from "~/modules/accounts/loaders/loginRequired.loader";

import { getServiceChoices } from "../../api/service";

export class NoServiceError extends Error {
  message = "No service was found in either parameters or API response.";
  code = "NO_SERVICE";
}

export type ServiceLoaderData = object;

/**
 * Service loader.
 * Loader data can be obtained using `useLoaderData()` in ServicePage.
 */
export const serviceLoader = loginRequired(
  async ({
    request,
    pattern,
  }: LoaderFunctionArgs): Promise<ServiceLoaderData> => {
    // No service specified, naively resolve the first available service.
    const serviceChoices = await getServiceChoices();
    const serviceChoice = serviceChoices?.[0];

    // No servie available, throw.
    if (!serviceChoice) {
      throw new NoServiceError();
    }

    // Redirect to resolved service.
    const namespace = strip(pattern, "/").split("/")[0];

    const url = new URL(request.url);
    const path = url.pathname.replace(namespace, "").replace(/\/+/, "/");

    const redirectTo = `/${namespace}/${serviceChoice.value}${path}`;
    return replace(redirectTo);
  },
);
