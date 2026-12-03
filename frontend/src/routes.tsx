import { RouteObject } from "react-router";
import App from "~/App.tsx";

/**
 * Returns an array of RouteObject objects.
 * @returns RouteObject[]
 */
export async function getRoutes(): Promise<RouteObject[]> {
  const pAuthRoutes = import("~/modules/accounts/routes").then(
    ({ getRoutes }) => getRoutes(),
  );

  const pZgwRoutes = import("~/modules/zgw/routes").then(({ getRoutes }) =>
    getRoutes(),
  );

  const [authRoutes, ZgwRoutes] = await Promise.all([pAuthRoutes, pZgwRoutes]);

  return [
    {
      id: "root",
      path: "/",
      element: <App />,
      children: [...authRoutes, ...ZgwRoutes],
    },
  ];
}
