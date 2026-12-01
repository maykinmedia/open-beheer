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

  const pServiceRoutes = import("~/modules/services/routes").then(
    ({ getRoutes }) => getRoutes(),
  );

  const [authRoutes, ServiceRoutes] = await Promise.all([
    pAuthRoutes,
    pServiceRoutes,
  ]);

  return [
    {
      id: "root",
      path: "/",
      element: <App />,
      children: [...authRoutes, ...ServiceRoutes],
    },
  ];
}
