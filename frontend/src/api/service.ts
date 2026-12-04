import { cacheMemo } from "@maykin-ui/client-common";
import { zgwRequest } from "~/api/zgw";
import { components } from "~/types";

/**
 * API call for retrieving service choices.
 */
export async function getServiceChoices(signal?: AbortSignal) {
  return cacheMemo(
    "getServiceChoices",
    zgwRequest<components["schemas"]["OBOption_str_"][]>,
    ["GET", "/service/choices/", undefined, undefined, undefined, signal],
  );
}
