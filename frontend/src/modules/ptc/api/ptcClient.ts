import createClient from "openapi-typesafe-fetch";
import { API_URL } from "~/env";
import { PtcPaths } from "~/types";

export const ptcClient = createClient<PtcPaths>({
  baseUrl: API_URL,
  fetch: (input: Request) =>
    fetch(input, {
      credentials: "include",
    }),
});
