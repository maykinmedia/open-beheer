import { Outlet, RouteObject } from "react-router";

import { serviceLoader } from "./service";

/** Parameter name for the catalogus id in the URL. */
export const SERVICE_PARAM = "serviceSlug";

/**
 * Returns an array of RouteObject objects.
 * @returns RouteObject[]
 */
export async function getRoutes(): Promise<RouteObject[]> {
  const zgwRoutes = await import("~/modules/zgw/routes").then(({ getRoutes }) =>
    getRoutes(),
  );

  return [
    {
      index: true,
      loader: serviceLoader,
    },
    {
      id: "service",
      path: `:${SERVICE_PARAM}`,
      element: <Outlet />,
      children: [...zgwRoutes],
    },
  ];
}
