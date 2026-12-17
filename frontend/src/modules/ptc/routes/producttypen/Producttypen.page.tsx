import { Outline, TypedField } from "@maykin-ui/admin-ui";
import { debounce } from "@maykin-ui/client-common";
import { type ChangeEventHandler, useMemo, useRef } from "react";
import { useLoaderData } from "react-router";
import { useSubmitAction } from "~/hooks/useSubmitAction.tsx";
import { type ProductTypeDetail } from "~/types";
import { ListView } from "~/views/ListView";

import { ProductTypenAction, producttypenLoader } from "./";

const ALLOWED_FIELD_NAMES: (keyof ProductTypeDetail)[] = [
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
  const submitAction = useSubmitAction<ProductTypenAction>();
  const debouncedSubmitAction = useRef(debounce(submitAction)).current;

  /**
   * Memoized fields, subset of `_fields` listed in `ALLOWED_FIELD_NAMES`.
   */
  // @ts-expect-error -- TypedField does not yet support boolean filter values.
  const fields: TypedField<ProductTypeDetail>[] = useMemo(
    () =>
      _fields.filter((f) =>
        ALLOWED_FIELD_NAMES.includes(f.name as keyof ProductTypeDetail),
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
    <ListView<ProductTypeDetail>
      fields={fields}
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
