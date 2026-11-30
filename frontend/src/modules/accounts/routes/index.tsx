import { Navigate, RouteObject } from "react-router";

import { LoginPage, loginAction, loginLoader } from "./login";
import { logoutLoader } from "./logout";

export * from "./login";
export * from "./logout";

/**
 * Retrieves an array of route objects for a given module.
 * Each route object should contain the configuration for a single route,
 * including path, component, and other options as necessary.
 *
 * @returns RouteObject[] An array of route objects representing the routes for the current module.
 */
export function getModuleRoutes(): RouteObject[] {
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
