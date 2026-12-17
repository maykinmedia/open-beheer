import { Navigate, Outlet, RouteObject } from "react-router";

import Module from "../Module";
import { ZgwSidebar } from "../components/sidebar";
import {
  InformatieObjectTypePage,
  informatieobjecttypeLoader,
} from "./informatieobjecttype";
import { informatieobjecttypeAction } from "./informatieobjecttype/informatieobjecttype.action.ts";
import {
  InformatieObjectTypeCreatePage,
  informatieobjecttypeCreateAction,
} from "./informatieobjecttypecreate";
import {
  InformatieObjectTypenPage,
  informatieobjecttypenLoader,
} from "./informatieobjecttypen";
import { serviceLoader } from "./service/service.loader.ts";
import { ZaaktypePage, zaaktypeLoader } from "./zaaktype";
import { zaaktypeAction } from "./zaaktype/zaaktype.action.ts";
import {
  ZaaktypeCreatePage,
  zaaktypeCreateAction,
  zaaktypeCreateLoader,
} from "./zaaktypecreate";
import { ZaaktypenPage, zaaktypenLoader } from "./zaaktypen";

/** Route id to show children for in the sidebar. */
export const SIDEBAR_INDEX = "catalogus";

/** Parameter name for the catalogus id in the URL. */
export const SERVICE_PARAM = "serviceSlug";

/** Parameter name for the catalogus id in the URL. */
export const CATALOGUS_PARAM = "catalogusId";

/**
 * Returns an array of RouteObject objects.
 * @returns RouteObject[]
 */
export async function getRoutes(): Promise<RouteObject[]> {
  return [
    {
      index: true,
      loader: serviceLoader,
    },
    {
      path: `:${SERVICE_PARAM}`,
      element: <Module />,
      handle: {
        breadCrumbName: "Service",
      },
      children: [
        {
          index: true,
          element: <Outlet />,
          handle: {
            Sidebar: ZgwSidebar,
          },
        },
        {
          id: SIDEBAR_INDEX,
          path: `:${CATALOGUS_PARAM}`,
          element: <Outlet />,
          handle: {
            breadCrumbName: "Catalogus",
            Sidebar: ZgwSidebar,
          },
          children: [
            {
              index: true,
              element: <Navigate to="zaaktypen" replace={true} />,
            },
            {
              path: "zaaktypen",
              element: <Outlet />,
              handle: {
                breadCrumbName: "Zaaktypen",
              },
              children: [
                {
                  index: true,
                  element: <ZaaktypenPage />,
                  loader: zaaktypenLoader,
                },
                {
                  path: "create",
                  element: <ZaaktypeCreatePage />,
                  loader: zaaktypeCreateLoader,
                  action: zaaktypeCreateAction,
                  handle: {
                    breadCrumbName: "Nieuw zaaktype",
                  },
                },
                {
                  path: ":zaaktypeUUID",
                  element: <ZaaktypePage />,
                  action: zaaktypeAction,
                  loader: zaaktypeLoader,
                  handle: {
                    breadCrumbName: "Zaaktype",
                  },
                  shouldRevalidate: ({ currentUrl, nextUrl }) => {
                    const baseCurrent =
                      currentUrl.origin +
                      currentUrl.pathname +
                      currentUrl.search;
                    const baseNext =
                      nextUrl.origin + nextUrl.pathname + nextUrl.search;

                    // If base is the same but hash differs, do NOT revalidate
                    if (
                      baseCurrent === baseNext &&
                      currentUrl.hash !== nextUrl.hash
                    ) {
                      return false;
                    }

                    // Otherwise, revalidate
                    return true;
                  },
                },
              ],
            },
            {
              path: "informatieobjecttypen",
              element: <Outlet />,
              children: [
                {
                  index: true,
                  element: <InformatieObjectTypenPage />,
                  loader: informatieobjecttypenLoader,
                  handle: {
                    breadCrumbName: "Informatieobjecttypen",
                  },
                },
                {
                  path: "create",
                  element: <InformatieObjectTypeCreatePage />,
                  action: informatieobjecttypeCreateAction,
                  handle: {
                    breadCrumbName: "Nieuw informatieobjecttype",
                  },
                },
                {
                  path: ":informatieobjecttypeUUID",
                  element: <InformatieObjectTypePage />,
                  action: informatieobjecttypeAction,
                  loader: informatieobjecttypeLoader,
                  handle: {
                    breadCrumbName: "Informatieobjecttype",
                  },
                },
              ],
            },
          ],
        },
      ],
    },
  ];
}
