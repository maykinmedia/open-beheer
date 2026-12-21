import { Meta, StoryObj } from "@storybook/react-vite";
import { HttpResponse, http } from "msw";
import {
  reactRouterParameters,
  withRouter,
} from "storybook-addon-remix-react-router";
import {
  productTypeDetailResponseFactory,
  userFactory,
} from "~/../.storybook/factories";
import { API_BASE_URL } from "~/env.ts";

import { ProducttypePage as ProducttypeComponent } from "./Producttype.page.tsx";

const getRoute = async () => {
  const { getRoutes } = await import("~/routes");
  const result = (await getRoutes())[0];
  return result;
};

const meta: Meta<typeof ProducttypeComponent> = {
  title: "Pages/Producttype",
  component: ProducttypeComponent,
  decorators: [withRouter],
};

export default meta;
type Story = StoryObj<typeof meta>;

const PRODUCT_TYPE_REPONSE = productTypeDetailResponseFactory();

export const ProducttypePage: Story = {
  parameters: {
    msw: {
      handlers: [
        http.get(`${API_BASE_URL}/whoami/`, () =>
          HttpResponse.json(userFactory()),
        ),
        http.get(
          `${API_BASE_URL}/producten/producttype/${PRODUCT_TYPE_REPONSE.result.uuid}`,
          () => HttpResponse.json(PRODUCT_TYPE_REPONSE),
        ),
      ],
    },
    reactRouter: reactRouterParameters({
      location: {
        path: `/ptc/producttype/${PRODUCT_TYPE_REPONSE.result.uuid}`,
      },
      routing: await getRoute(),
    }),
  },
};
