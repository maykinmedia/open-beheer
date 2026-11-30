import { RouteObject } from "react-router";
import App from "~/App.tsx";

/**
 * Returns an array of RouteObject objects.
 * @returns RouteObject[]
 */
export async function getRoutes(): Promise<RouteObject[]> {
  const authRoutes = await import("~/modules/accounts/routes").then(
    ({ getRoutes }) => getRoutes(),
  );
  const zgwRoutes = await import("~/modules/zgw/routes").then(({ getRoutes }) =>
    getRoutes(),
  );
  const serviceRoutes = await import("~/modules/services/routes").then(
    ({ getRoutes }) => getRoutes(zgwRoutes),
  );

  return [
    {
      id: "root",
      path: "/",
      element: <App />,
      children: [...serviceRoutes, ...authRoutes],
    },
  ];
}
