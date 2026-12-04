import type { Meta, StoryObj } from "@storybook/react-vite";
import { DefaultBodyType, HttpResponse, PathParams, http } from "msw";
import {
  reactRouterParameters,
  withRouter,
} from "storybook-addon-remix-react-router";
import { API_BASE_URL } from "~/api/request";
import { ListResponse } from "~/api/types";
import { FIXTURE_USER } from "~/modules/accounts/fixtures/user.ts";
import { User, components } from "~/types";

import FIXTURE_ZAAKTYPEN, {
  FIXTURE_ZAAKTYPEN_FIELDS,
} from "../../fixtures/zaaktype";
import { ZaaktypenPage as ZaaktypenPageComponent } from "./Zaaktypen";

const getRoute = async () => {
  const { getRoutes } = await import("~/routes");
  const result = (await getRoutes())[0];
  return result;
};

const meta: Meta<typeof ZaaktypenPageComponent> = {
  title: "Pages/Zaaktypen",
  component: ZaaktypenPageComponent,
  decorators: [withRouter],
};

export default meta;
type Story = StoryObj<typeof meta>;

export const ZaaktypenPage: Story = {
  parameters: {
    msw: {
      handlers: [
        http.get<PathParams, DefaultBodyType, User>(
          `${API_BASE_URL}/whoami/`,
          () => HttpResponse.json(FIXTURE_USER),
        ),
        http.get<
          PathParams,
          DefaultBodyType,
          ListResponse<components["schemas"]["ZaakTypeSummary"]>
        >(`${API_BASE_URL}/zgw/service/open-zaak-catalogi-api/zaaktypen/`, () =>
          HttpResponse.json({
            fields: FIXTURE_ZAAKTYPEN_FIELDS,
            pagination: {
              count: 3,
              page: 1,
              pageSize: 100,
            },
            results: FIXTURE_ZAAKTYPEN,
          }),
        ),
      ],
    },
    reactRouter: reactRouterParameters({
      location: {
        path: `/open-zaak-catalogi-api/85028f4f-3d70-4ce9-8dbe-16a6b8613a54/zaaktypen/`,
      },
      routing: await getRoute(),
    }),
  },
};
