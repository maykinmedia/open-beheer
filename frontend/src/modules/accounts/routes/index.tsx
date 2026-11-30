import { Navigate, RouteObject } from "react-router";

import { LoginPage, loginAction, loginLoader } from "./login";
import { logoutLoader } from "./logout";

export * from "./login";
export * from "./logout";

/**
 * Returns an array of RouteObject objects.
 * @returns RouteObject[]
 */
export async function getRoutes(): Promise<RouteObject[]> {
  return [
    {
      id: "login",
      path: "/login",
      element: <LoginPage />,
      loader: loginLoader,
      action: loginAction,
      handle: {
        hideUi: true,
      },
    },
    {
      id: "logout",
      path: "/logout",
      element: <Navigate to="/login" />,
      loader: logoutLoader,
      handle: {
        hideUi: true,
      },
    },
  ];
}
