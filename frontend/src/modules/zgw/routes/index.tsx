import { Navigate, Outlet, RouteObject } from "react-router";
import { CATALOGUS_PARAM, SIDEBAR_INDEX } from "~/App.tsx";
import {
  InformatieObjectTypePage,
  informatieobjecttypeLoader,
} from "~/modules/zgw/routes/informatieobjecttype";
import { informatieobjecttypeAction } from "~/modules/zgw/routes/informatieobjecttype/informatieobjecttype.action.ts";
import { zaaktypeAction } from "~/modules/zgw/routes/zaaktype/zaaktype.action.ts";

import {
  InformatieObjectTypeCreatePage,
  informatieobjecttypeCreateAction,
} from "./informatieobjecttypecreate";
import {
  InformatieObjectTypenPage,
  informatieobjecttypenLoader,
} from "./informatieobjecttypen";
import { ZaaktypePage, zaaktypeLoader } from "./zaaktype";
import {
  ZaaktypeCreatePage,
  zaaktypeCreateAction,
  zaaktypeCreateLoader,
} from "./zaaktypecreate";
import { ZaaktypenPage, zaaktypenLoader } from "./zaaktypen";

export * from "./zaaktype";
export * from "./zaaktypecreate";
export * from "./zaaktypen";
export * from "./informatieobjecttypen";
export * from "./informatieobjecttypecreate";

/**
 * Returns an array of RouteObject objects.
 * @returns RouteObject[]
 */
export async function getRoutes(): Promise<RouteObject[]> {
  return [
    {
      id: SIDEBAR_INDEX,
      path: `:${CATALOGUS_PARAM}`,
      element: <Outlet />,
      children: [
        {
          index: true,
          element: <Navigate to="zaaktypen" replace={true} />,
        },
        {
          id: "zaaktypen",
          path: "zaaktypen",
          element: <Outlet />,
          children: [
            {
              index: true,
              element: <ZaaktypenPage />,
              loader: zaaktypenLoader,
            },
            {
              id: "create-zaaktype",
              path: "create",
              element: <ZaaktypeCreatePage />,
              loader: zaaktypeCreateLoader,
              action: zaaktypeCreateAction,
            },
            {
              id: "zaaktype",
              path: ":zaaktypeUUID",
              element: <ZaaktypePage />,
              action: zaaktypeAction,
              loader: zaaktypeLoader,
              shouldRevalidate: ({ currentUrl, nextUrl }) => {
                const baseCurrent =
                  currentUrl.origin + currentUrl.pathname + currentUrl.search;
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
          id: "informatieobjecttypen",
          path: "informatieobjecttypen",
          element: <Outlet />,
          children: [
            {
              index: true,
              element: <InformatieObjectTypenPage />,
              loader: informatieobjecttypenLoader,
            },
            {
              id: "create-informatieobjecttype",
              path: "create",
              element: <InformatieObjectTypeCreatePage />,
              action: informatieobjecttypeCreateAction,
            },
            {
              id: "informatieobjecttype",
              path: ":informatieobjecttypeUUID",
              element: <InformatieObjectTypePage />,
              action: informatieobjecttypeAction,
              loader: informatieobjecttypeLoader,
            },
          ],
        },
      ],
    },
  ];
}
