import { Outlet, RouteObject } from "react-router";
import { SERVICE_PARAM } from "~/App.tsx";

import { serviceLoader } from "./service";

export * from "./service";

/**
 * Retrieves an array of route objects for a given module.
 * Each route object should contain the configuration for a single route,
 * including path, component, and other options as necessary.
 *
 * @param children - Child routes
 * @returns RouteObject[] An array of route objects representing the routes for the current module.
 */
export function getModuleRoutes(children: RouteObject[] = []): RouteObject[] {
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
