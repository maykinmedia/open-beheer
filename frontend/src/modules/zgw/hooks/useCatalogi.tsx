import { Errors, useAlert } from "@maykin-ui/admin-ui";
import { cacheGet, cacheSet, strip } from "@maykin-ui/client-common";
import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router";
import { useCurrentMatch } from "~/hooks/useCurrentMatch.ts";
import { getUUIDFromString, isAbortError } from "~/lib/format";
import { components } from "~/types";

import { getCatalogiChoices } from "../api/catalogi";

/**
 * Hook to manage the catalogi choices and selected catalogi in the application.
 */
export function useCatalogi(
  service: components["schemas"]["OBOption_str_"] | null,
) {
  const navigate = useNavigate();
  const { catalogusId: selectedCatalogusId } = useParams();

  const currentMatch = useCurrentMatch();
  const namespace = strip(currentMatch.pathname, "/").split("/")[0];

  const cacheKey = `selectedCatalogusId:${service?.value ?? "unknown"}`;

  const [catalogiChoices, setCatalogiChoices] = useState<
    components["schemas"]["OBOption_str_"][]
  >([]);
  const alert = useAlert();

  const handleCatalogusChange = (newCatalogusId: string) => {
    if (newCatalogusId) {
      void cacheSet(cacheKey, newCatalogusId);
      navigate(
        `/${namespace}/${service?.value}/${getUUIDFromString(newCatalogusId)}`,
      );
    } else {
      navigate(`/${namespace}/${service?.value}`);
    }
  };

  useEffect(() => {
    const controller = new AbortController();

    const fetchCatalogiChoices = async () => {
      if (!service) {
        setCatalogiChoices([]);
        return;
      }

      try {
        const choices = await getCatalogiChoices(
          service.value,
          controller.signal,
        );
        setCatalogiChoices(choices);

        // Auto-navigate logic
        if (!selectedCatalogusId) {
          const cachedId = await cacheGet<string>(cacheKey);

          if (cachedId && choices.some((c) => c.value === cachedId)) {
            handleCatalogusChange(cachedId);
            return;
          }

          if (choices.length === 1) {
            handleCatalogusChange(choices[0].value);
            return;
          }
        }
      } catch (error) {
        if (isAbortError(error)) return;
        const messages: string[] = ["Failed to fetch catalogi choices."];
        if (error instanceof Response) {
          messages.push(`Status: ${error.status}, ${error.statusText}`);
        }
        alert(
          "Foutmelding",
          (<Errors errors={messages} />) as unknown as string, // TODO: Fix in admin-ui
          "Ok",
        );
      }
    };

    void fetchCatalogiChoices();

    return () => {
      controller.abort();
    };
  }, [service]);

  return {
    catalogiChoices,
    handleCatalogusChange,
    selectedCatalogusId,
  };
}
