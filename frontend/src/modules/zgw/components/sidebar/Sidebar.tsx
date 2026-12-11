import {
  H2,
  Hr,
  Select,
  Sidebar,
  Toolbar,
  ToolbarItem,
} from "@maykin-ui/admin-ui";
import { string2Title, strip } from "@maykin-ui/client-common";
import { invariant } from "@maykin-ui/client-common/assert";
import { useEffect, useMemo, useState } from "react";
import { RouteObject, useMatches, useNavigate, useParams } from "react-router";
import { useChildRoutes } from "~/hooks/useChildRoutes.ts";
import { useCurrentMatch } from "~/hooks/useCurrentMatch.ts";
import { getUUIDFromString, isAbortError } from "~/lib/format";
import { whoAmI } from "~/modules/accounts/api/auth.ts";
import { User } from "~/types";

import { useCatalogi } from "../../hooks/useCatalogi.tsx";
import { useService } from "../../hooks/useService.ts";
import { SERVICE_PARAM, SIDEBAR_INDEX } from "../../routes";

export function ZgwSidebar() {
  const [user, setUser] = useState<User | null>(null);
  const navigate = useNavigate();
  const params = useParams();
  const matches = useMatches();
  const childRoutes = useChildRoutes(SIDEBAR_INDEX);
  const { service } = useService(user);
  const { catalogiChoices, handleCatalogusChange, selectedCatalogusId } =
    useCatalogi(service);

  const currentMatch = useCurrentMatch();
  const namespace = strip(currentMatch.pathname, "/").split("/")[0];
  invariant(typeof namespace === "string");

  const serviceSlug = params[SERVICE_PARAM];

  // Can't use ObContext.user here as we're outside the context provider.
  useEffect(() => {
    const controller = new AbortController();

    const fetchUser = async () => {
      try {
        const currentUser = await whoAmI(controller.signal);
        setUser(currentUser);
      } catch (error) {
        if (isAbortError(error)) return;

        // Nog logged in.
        if (error instanceof Response && error.status === 403) {
          return navigate("/login");
        }
        console.error("Failed to fetch user:", error);
      }
    };

    void fetchUser();

    return () => {
      controller.abort();
      setUser(null);
    };
  }, []);

  /**
   * The sidebar navigation items.
   */
  const sidebarItems = useMemo(() => {
    // Page with no child routes should not show sidebar.
    if (!childRoutes.length) {
      return [];
    }

    const items = childRoutes
      .filter((route) => route.path)
      .map(({ path, id }: RouteObject): ToolbarItem => {
        return {
          componentType: "button",

          active: Boolean(id && matches.map((m) => m.id).includes(id)),
          align: "start",
          children: string2Title(path?.split("/").pop()?.trim() || ""),
          disabled: !selectedCatalogusId,
          onClick: () => {
            navigate(
              `/${namespace}/${serviceSlug}/${selectedCatalogusId}/${path}`,
            );
          },
        };
      });
    return [
      <H2 key="product-name">Open Beheer</H2>,
      <Hr key="hr" margin="xs" />,
      <Select
        key="catalogi-select"
        disabled={catalogiChoices.length === 0}
        options={catalogiChoices.map((c) => ({
          label: c.label,
          value: getUUIDFromString(c.value) || "",
        }))}
        placeholder="Selecteer catalogus"
        value={selectedCatalogusId}
        variant="secondary"
        onChange={({ target }) => handleCatalogusChange(target.value)}
      />,
      ...items,
    ];
  }, [
    childRoutes,
    matches,
    string2Title,
    selectedCatalogusId,
    navigate,
    serviceSlug,
    catalogiChoices,
    getUUIDFromString,
    handleCatalogusChange,
  ]);

  return (
    <Sidebar expandable={true}>
      <Toolbar
        align="space-between"
        direction="vertical"
        pad={true}
        items={sidebarItems}
        variant="transparent"
      />
    </Sidebar>
  );
}
