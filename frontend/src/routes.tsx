import { Navigate, RouteObject } from "react-router";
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

  const pPtcRoutes = import("~/modules/ptc/routes").then(({ getRoutes }) =>
    getRoutes(),
  );

  const [authRoutes, zgwRoutes, ptcRoutes] = await Promise.all([
    pAuthRoutes,
    pZgwRoutes,
    pPtcRoutes,
  ]);

  return [
    {
      id: "root",
      path: "/",
      element: <App />,
      children: [
        ...authRoutes,
        { path: "", element: <Navigate to="zgw" replace={true} /> },
        {
          path: "zgw",
          children: [...zgwRoutes],
          handle: { breadCrumbName: "ZGW (Zaaktypen)" },
        },
        {
          path: "ptc",
          children: [...ptcRoutes],
          handle: { breadCrumbName: "PTC (Producttypen)" },
        },
      ],
    },
  ];
}
