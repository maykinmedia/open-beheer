import { RouteObject } from "react-router";
import App from "~/App.tsx";
import { getModuleRoutes as getAuthRoutes } from "~/modules/accounts";
import { getModuleRoutes as getServiceRoutes } from "~/modules/services";
import { getModuleRoutes as getZgwRoutes } from "~/modules/zgw";

const AUTH_ROUTES = getAuthRoutes();
const ZGW_ROUTES = getZgwRoutes();
const SERVICE_ROUTES = getServiceRoutes(ZGW_ROUTES);

/**
 * Available routes.
 */
export const routes: RouteObject[] = [
  {
    id: "root",
    path: "/",
    element: <App />,
    children: [...SERVICE_ROUTES, ...AUTH_ROUTES],
  },
];
