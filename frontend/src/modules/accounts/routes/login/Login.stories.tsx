import type { Meta, StoryObj } from "@storybook/react-vite";
import { DefaultBodyType, HttpResponse, PathParams, http } from "msw";
import {
  reactRouterParameters,
  withRouter,
} from "storybook-addon-remix-react-router";
import { expect, within } from "storybook/test";
import { API_BASE_URL } from "~/api/request";
import { User } from "~/types";

import { OidcInfoType } from "../../api/types";
import { FIXTURE_USER } from "../../fixtures/user";
import { LoginPage as LoginPageComponent } from "./Login";

const getRoute = async () => {
  const { getRoutes } = await import("~/routes");
  const result = (await getRoutes())[0];
  return result;
};
const meta: Meta<typeof LoginPageComponent> = {
  title: "Pages/Login",
  component: LoginPageComponent,
  decorators: [withRouter],
};

export default meta;
type Story = StoryObj<typeof meta>;

export const LoginPage: Story = {
  parameters: {
    msw: {
      handlers: [
        http.get<PathParams, DefaultBodyType, User>(
          `${API_BASE_URL}/auth/ensure-csrf-token/`,
          () => new HttpResponse(null, { status: 204 }),
        ),
        http.get<PathParams, DefaultBodyType, User>(
          `${API_BASE_URL}/whoami/`,
          () => HttpResponse.json(FIXTURE_USER),
        ),
        http.get<PathParams, DefaultBodyType, OidcInfoType>(
          `${API_BASE_URL}/oidc-info/`,
          () => HttpResponse.json({ enabled: false }),
        ),
      ],
    },
    reactRouter: reactRouterParameters({
      location: {
        path: "/login",
      },
      routing: await getRoute(),
    }),
  },
};

export const LoginPageWithOIDC: Story = {
  parameters: {
    msw: {
      handlers: [
        http.get<PathParams, DefaultBodyType, User>(
          `${API_BASE_URL}/auth/ensure-csrf-token/`,
          () => new HttpResponse(null, { status: 204 }),
        ),
        http.get<PathParams, DefaultBodyType, User>(
          `${API_BASE_URL}/whoami/`,
          () => HttpResponse.json(FIXTURE_USER),
        ),
        http.get<PathParams, DefaultBodyType, OidcInfoType>(
          `${API_BASE_URL}/oidc-info/`,
          () =>
            HttpResponse.json({
              enabled: true,
              loginUrl: "http://backend.nl/oidc/authenticate",
            }),
        ),
      ],
    },
    reactRouter: reactRouterParameters({
      location: {
        path: "/login",
      },
      routing: await getRoute(),
    }),
  },
  play: async (context) => {
    const canvas = within(context.canvasElement);
    const oidcButton: HTMLBaseElement = await canvas.findByRole("link", {
      name: "Organisatie login",
    });
    const redirectUrl = new URL(oidcButton.href);
    const nextUrl = redirectUrl.searchParams.get("next");
    expect(nextUrl).not.toBeNull();
    expect(new URL(nextUrl as string).pathname).toEqual("/");
  },
};
