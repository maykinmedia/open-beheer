import type { Meta, StoryObj } from "@storybook/react-vite";
import { DefaultBodyType, HttpResponse, PathParams, http } from "msw";
import {
  reactRouterParameters,
  withRouter,
} from "storybook-addon-remix-react-router";
import { API_BASE_URL } from "~/api/request";
import { FIXTURE_USER } from "~/modules/accounts/fixtures/user.ts";
import { FIXTURE_CATALOGI_CHOICES } from "~/modules/zgw/fixtures/catalogi.ts";
import { FIXTURE_SERVICE_CHOICES } from "~/modules/zgw/fixtures/service.ts";
import { Options, User, components } from "~/types";

import {
  FIXTURE_ZAAKTYPE,
  FIXTURE_ZAAKTYPE_FIELDS,
  FIXTURE_ZAAKTYPE_FIELDSETS,
} from "../../fixtures/zaaktype";
import { ZaaktypePage as ZaaktypePageComponent } from "./Zaaktype";

const getRoute = async () => {
  const { getRoutes } = await import("~/routes");
  const result = (await getRoutes())[0];
  return result;
};

const meta: Meta<typeof ZaaktypePageComponent> = {
  title: "Pages/Zaaktype",
  component: ZaaktypePageComponent,
  decorators: [withRouter],
};

export default meta;
type Story = StoryObj<typeof meta>;

const zaaktypeUUID = FIXTURE_ZAAKTYPE.url.split("/").pop();

export const ZaaktypePage: Story = {
  parameters: {
    msw: {
      handlers: [
        http.get<PathParams, DefaultBodyType, User>(
          `${API_BASE_URL}/whoami/`,
          () => HttpResponse.json(FIXTURE_USER),
        ),
        http.get<PathParams, DefaultBodyType, Options>(
          `${API_BASE_URL}/zgw/service/choices/`,
          () => HttpResponse.json(FIXTURE_SERVICE_CHOICES),
        ),
        http.get<PathParams, DefaultBodyType, Options>(
          `${API_BASE_URL}/zgw/service/${FIXTURE_SERVICE_CHOICES[0].value}/catalogi/choices`,
          () => HttpResponse.json(FIXTURE_CATALOGI_CHOICES),
        ),
        http.get<
          PathParams,
          DefaultBodyType,
          components["schemas"]["DetailResponse_ExpandableZaakType_"]
        >(
          `${API_BASE_URL}/zgw/service/open-zaak-catalogi-api/zaaktypen/${zaaktypeUUID}`,
          () =>
            HttpResponse.json({
              fields: FIXTURE_ZAAKTYPE_FIELDS,
              fieldsets: FIXTURE_ZAAKTYPE_FIELDSETS,
              result: FIXTURE_ZAAKTYPE,
            } as components["schemas"]["DetailResponse_ExpandableZaakType_"]),
        ),
      ],
    },
    reactRouter: reactRouterParameters({
      location: {
        path: `/open-zaak-catalogi-api/85028f4f-3d70-4ce9-8dbe-16a6b8613a54/zaaktypen/${zaaktypeUUID}`,
      },
      routing: await getRoute(),
    }),
  },
};
