import { Outline, TypedField } from "@maykin-ui/admin-ui";
import { debounce } from "@maykin-ui/client-common";
import { type ChangeEventHandler, useCallback, useMemo, useRef } from "react";
import { useLoaderData, useLocation } from "react-router";
import { useSubmitAction } from "~/hooks/useSubmitAction.tsx";
import { getUUIDFromObject } from "~/lib/format";
import { type ProductTypeListItem } from "~/types";
import { ListView } from "~/views/ListView";

import { ProductTypenAction, producttypenLoader } from "./";

const ALLOWED_FIELD_NAMES: (keyof ProductTypeListItem)[] = [
  "naam",
  // TODO: "leverancier"
  "aanmaakDatum",
  "gepubliceerd",
];

/**
 * Zaaktypen page
 */
export function ProducttypenPage() {
  const {
    fields: _fields,
    pagination,
    results,
  } = useLoaderData<typeof producttypenLoader>();
  const { pathname } = useLocation();
  const submitAction = useSubmitAction<ProductTypenAction>();
  const debouncedSubmitAction = useRef(debounce(submitAction)).current;

  /**
   * Splits `obj.url` into parts, using the last part as UUID.
   * @param obj - An object which implements a `url` key.
   */
  const getAbsolutePath = useCallback(
    (obj: { uuid: string }) => `${pathname}/${getUUIDFromObject(obj)}`,
    [pathname],
  );

  /**
   * Memoized fields, subset of `_fields` listed in `ALLOWED_FIELD_NAMES`.
   */
  // @ts-expect-error -- TypedField does not yet support boolean filter values.
  const fields: TypedField<ProductTypeListItem>[] = useMemo(
    () =>
      _fields.filter((f) =>
        ALLOWED_FIELD_NAMES.includes(f.name as keyof ProductTypeListItem),
      ),
    [_fields, ALLOWED_FIELD_NAMES],
  );

  /**
   * Handles change to search field.
   * Triggers (debounce) SEARCH action.
   */
  const handleChange: ChangeEventHandler<HTMLInputElement> = ({ target }) => {
    debouncedSubmitAction({
      type: "SEARCH",
      payload: { q: target.value },
    });
  };

  return (
    <ListView<ProductTypeListItem>
      fields={fields}
      getHref={getAbsolutePath}
      pagination={pagination}
      results={results}
      toolbarItems={[
        {
          componentType: "formControl",
          "aria-label": "Zoeken",
          name: "q",
          placeholder: "Zoeken",
          size: "s",
          suffix: <Outline.MagnifyingGlassIcon />,
          type: "search",
          onChange: handleChange,
        },
      ]}
    />
  );
}
