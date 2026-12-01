import React, { ReactElement } from "react";
import { UIMatch, useMatches } from "react-router";

/**
 * Function that returns the Sidebar element from the last matching route.
 * If no matching route with a Sidebar component is found, it returns `null`.
 */
export function useSidebar(): ReactElement | null {
  const matches = [...useMatches()].reverse();
  const match = matches.find(
    (m) => m.handle && typeof m.handle === "object" && "Sidebar" in m.handle,
  ) as UIMatch<unknown, { Sidebar: React.FC }>;

  if (!match) {
    return null;
  }

  const Sidebar = match.handle.Sidebar;

  return <Sidebar />;
}
