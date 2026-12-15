import { Meta, StoryObj } from "@storybook/react-vite";
import { HttpResponse, http } from "msw";
import {
  reactRouterParameters,
  withRouter,
} from "storybook-addon-remix-react-router";
import { productTypeListFactory, userFactory } from "~/../.storybook/factories";
import { API_BASE_URL } from "~/env.ts";

import { ProducttypenPage as ProducttypenComponent } from "./Producttypen.page.tsx";

const getRoute = async () => {
  const { getRoutes } = await import("~/routes");
  const result = (await getRoutes())[0];
  return result;
};

const meta: Meta<typeof ProducttypenComponent> = {
  title: "Pages/Producttypen",
  component: ProducttypenComponent,
  decorators: [withRouter],
};

export default meta;
type Story = StoryObj<typeof meta>;

export const ProducttypenPage: Story = {
  parameters: {
    msw: {
      handlers: [
        http.get(`${API_BASE_URL}/whoami/`, () =>
          HttpResponse.json(userFactory()),
        ),
        http.get(`${API_BASE_URL}/producten/producttypen/`, () =>
          HttpResponse.json(productTypeListFactory()),
        ),
      ],
    },
    reactRouter: reactRouterParameters({
      location: {
        path: `/ptc/producttypen`,
      },
      routing: await getRoute(),
    }),
  },
};
