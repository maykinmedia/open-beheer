import { BodyBaseTemplate, H2 } from "@maykin-ui/admin-ui";
import { useLoaderData } from "react-router";
import { useBreadcrumbItems } from "~/hooks/useBreadcrumbItems.ts";

import { producttypeLoader } from "./";

/**
 * Zaaktypen page
 */
export function ProducttypePage() {
  const { result } = useLoaderData<typeof producttypeLoader>();
  const breadcrumbItems = useBreadcrumbItems();

  return (
    <BodyBaseTemplate breadcrumbItems={breadcrumbItems}>
      <H2>{result.naam}</H2>
    </BodyBaseTemplate>
  );
}
