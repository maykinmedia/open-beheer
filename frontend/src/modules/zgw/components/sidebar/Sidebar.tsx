import {
  H2,
  Hr,
  Select,
  Sidebar,
  Toolbar,
  ToolbarItem,
} from "@maykin-ui/admin-ui";
import { string2Title } from "@maykin-ui/client-common";
import { useEffect, useMemo, useState } from "react";
import { RouteObject, useMatches, useNavigate, useParams } from "react-router";
import { useChildRoutes } from "~/hooks/useChildRoutes.ts";
import { useCurrentMatch } from "~/hooks/useCurrentMatch.ts";
import { getUUIDFromString, isAbortError } from "~/lib/format";
import { whoAmI } from "~/modules/accounts/api/auth.ts";
import { SERVICE_PARAM } from "~/modules/services/routes";
import { User } from "~/types";

import { useService } from "../../../services/hooks/useService.ts";
import { useCatalogi } from "../../hooks/useCatalogi.tsx";
import { SIDEBAR_INDEX } from "../../routes";

export function ZgwSidebar() {
  const [user, setUser] = useState<User | null>(null);
  const navigate = useNavigate();
  const params = useParams();
  const matches = useMatches();
  const currentMatch = useCurrentMatch();
  const childRoutes = useChildRoutes(SIDEBAR_INDEX);
  const { service } = useService(user);
  const { catalogiChoices, handleCatalogusChange, selectedCatalogusId } =
    useCatalogi(service);

  const serviceSlug = params[SERVICE_PARAM];

  // Determine whether we should render the base UI.
  const currentMatchHandle = currentMatch.handle as
    Record<string, unknown> | undefined;
  const hideUi = currentMatchHandle?.hideUi;

  useEffect(() => {
    if (hideUi) return;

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
  }, [hideUi]);

  /**
   * The sidebar navigation items.
   */
  const sidebarItems = useMemo(() => {
    // Page with no child routes should not show sidebar.
    if (hideUi || !childRoutes.length) {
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
            navigate(`${serviceSlug}/${selectedCatalogusId}/${path}`);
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
    hideUi,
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
