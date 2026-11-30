import { Button, Outline } from "@maykin-ui/admin-ui";
import { useCallback, useState } from "react";
import { NavLink, useLoaderData, useLocation } from "react-router";
import { useCombinedSearchParams } from "~/hooks/useCombinedSearchParams";
import { getUUIDFromObject } from "~/lib/format";
import { ListView } from "~/views/ListView";

import {
  ZaaktypeFilter,
  ZaaktypeFilterValues,
  ZaaktypeStatusEnum,
} from "../../components/zaaktypefilter";
import type { ZaaktypenLoaderData } from "./zaaktypen.loader";

/**
 * Zaaktypen page
 */
export function ZaaktypenPage() {
  const loaderData = useLoaderData<ZaaktypenLoaderData>();
  const { pathname } = useLocation();
  const [searchParams, setCombinedSearchParams] = useCombinedSearchParams(0);
  const [filterState, setFilterState] = useState<Record<string, string | null>>(
    Object.fromEntries(searchParams),
  );

  /**
   * Splits `obj.url` into parts, using the last part as UUID.
   * @param obj - An object which implements a `url` key.
   */
  const getAbsolutePath = useCallback(
    (obj: { url: string }) => `${pathname}/${getUUIDFromObject(obj)}`,
    [pathname],
  );

  /**
   * Updates the query string with the filter values.
   * @param data - The filter values.
   */
  const handleSubmit = (data: ZaaktypeFilterValues) => {
    setFilterState(data);
    setCombinedSearchParams(data as URLSearchParams);
  };

  return (
    <ListView
      {...loaderData}
      getHref={getAbsolutePath}
      toolbarItems={[
        <ZaaktypeFilter
          key="zaaktypefilter"
          status={
            (filterState.status || "").toLowerCase() as ZaaktypeStatusEnum
          }
          search={filterState.search}
          onSubmit={handleSubmit}
        />,
        <NavLink key="create-zaaktype" to="create">
          <Button variant="primary">
            <Outline.PlusIcon /> Nieuw zaaktype
          </Button>
        </NavLink>,
      ]}
    />
  );
}
