import { Navigate, RouteObject } from "react-router";
import { PtcSidebar } from "~/modules/ptc/components/sidebar";

import { ProducttypenPage, producttypenLoader } from "./producttypen";

/**
 * Returns an array of RouteObject objects.
 * @returns RouteObject[]
 */
export async function getRoutes(): Promise<RouteObject[]> {
  return [
    {
      index: true,
      element: <Navigate to="producttypen" replace />,
      handle: {
        Sidebar: PtcSidebar,
      },
    },
    {
      path: "producttypen",
      Component: ProducttypenPage,
      loader: producttypenLoader,
      handle: {
        breadCrumbName: "Producttypen",
        Sidebar: PtcSidebar,
      },
    },
  ];
}
