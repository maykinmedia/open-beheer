import { TypedField } from "@maykin-ui/admin-ui";
import { invariant } from "@maykin-ui/client-common/assert";
import { useLoaderData } from "react-router";
import { ProductTypeSummary } from "~/types";
import { ListView } from "~/views/ListView";

import { producttypenLoader } from ".";

const ALLOWED_FIELD_NAMES: (keyof ProductTypeSummary)[] = [
  "uuid",
  "naam",
  "doelgroep",
  "themas",
  "code",
  "aanmaakDatum",
  "gepubliceerd",
];

/**
 * Zaaktypen page
 */
export function ProducttypenPage() {
  const loaderData =
    useLoaderData<Awaited<ReturnType<typeof producttypenLoader>>>();
  invariant(loaderData, "producttypenLoader returned nothing!");

  const { fields: _fields, pagination, results } = loaderData;

  const fields = _fields.filter((f) =>
    ALLOWED_FIELD_NAMES.includes(f.name as keyof ProductTypeSummary),
  ) as TypedField<ProductTypeSummary>[]; // FIXME: OAS types name as string instead of literal union.

  return (
    <ListView<ProductTypeSummary>
      fields={fields}
      pagination={pagination}
      results={results}
    />
  );
}
