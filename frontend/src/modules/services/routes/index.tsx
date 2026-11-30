import { Outlet, RouteObject } from "react-router";
import { SERVICE_PARAM } from "~/App.tsx";

import { serviceLoader } from "./service";

export * from "./service";

/**
 * Returns an array of RouteObject objects.
 * @param children - Child routes
 * @returns RouteObject[]
 */
export async function getRoutes(
  children: RouteObject[] = [],
): Promise<RouteObject[]> {
  return [
    {
      index: true,
      loader: serviceLoader,
    },
    {
      id: "service",
      path: `:${SERVICE_PARAM}`,
      element: <Outlet />,
      children: children,
    },
  ];
}
