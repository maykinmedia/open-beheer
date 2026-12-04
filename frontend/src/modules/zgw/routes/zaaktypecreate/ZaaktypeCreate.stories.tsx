import type { Meta, StoryObj } from "@storybook/react-vite";
import { HttpResponse, http } from "msw";
import {
  reactRouterParameters,
  withRouter,
} from "storybook-addon-remix-react-router";
import { API_BASE_URL } from "~/api/request";
import { getUUIDFromString } from "~/lib/format";
import { FIXTURE_USER } from "~/modules/accounts/fixtures/user";

import {
  FIXTURE_CATALOGI_CHOICE,
  FIXTURE_CATALOGI_CHOICES,
} from "../../fixtures/catalogi";
import {
  FIXTURE_SERVICE_CHOICE,
  FIXTURE_SERVICE_CHOICES,
} from "../../fixtures/service";
import { FIXTURE_TEMPLATES } from "../../fixtures/template";
import FIXTURE_ZAAKTYPEN from "../../fixtures/zaaktype";
import { ZaaktypeCreatePage as ZaaktypeCreatePageComponent } from "./";

const getRoute = async () => {
  const { getRoutes } = await import("~/routes");
  const result = (await getRoutes())[0];
  return result;
};

const meta: Meta<typeof ZaaktypeCreatePageComponent> = {
  title: "Pages/ZaaktypeCreate",
  component: ZaaktypeCreatePageComponent,
  decorators: [withRouter],
};

export default meta;
type Story = StoryObj<typeof meta>;

export const ZaaktypeCreatePage: Story = {
  parameters: {
    msw: {
      handlers: [
        http.get(`${API_BASE_URL}/whoami/`, () =>
          HttpResponse.json(FIXTURE_USER),
        ),
        http.get(`${API_BASE_URL}/zgw/service/choices`, () =>
          HttpResponse.json(FIXTURE_SERVICE_CHOICES),
        ),
        http.get(
          `${API_BASE_URL}/zgw/service/${FIXTURE_SERVICE_CHOICE.value}/catalogi/choices`,
          () => HttpResponse.json(FIXTURE_CATALOGI_CHOICES),
        ),
        http.get(
          `${API_BASE_URL}/zgw/service/${FIXTURE_SERVICE_CHOICE.value}/zaaktypen`,
          () =>
            HttpResponse.json({
              results: FIXTURE_ZAAKTYPEN,
            }),
        ),
        http.get(`${API_BASE_URL}/zgw/template/zaaktype`, () =>
          HttpResponse.json({
            results: FIXTURE_TEMPLATES,
          }),
        ),
      ],
    },
    reactRouter: reactRouterParameters({
      location: {
        path: `/${FIXTURE_SERVICE_CHOICE.value}/$${getUUIDFromString(FIXTURE_CATALOGI_CHOICE.value)}/zaaktypen/create`,
      },
      routing: await getRoute(),
    }),
  },
};
