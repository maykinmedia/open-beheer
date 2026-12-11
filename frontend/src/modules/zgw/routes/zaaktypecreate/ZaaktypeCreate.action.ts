import { strip } from "@maykin-ui/client-common";
import { ActionFunctionArgs, redirect } from "react-router";
import { request } from "~/api/request";
import { TypedAction } from "~/hooks/useSubmitAction.tsx";
import { getUUIDFromObject, getUUIDFromString } from "~/lib/format";
import type { PartialDeep } from "~/lib/utils";
import { components } from "~/types";

import type { ZaaktypeCreateLoaderData } from "./ZaaktypeCreate.loader";

export type ZaakTypeCreateAction = TypedAction<
  "ZAAKTYPE_CREATE",
  ZaaktypeCreateActionPayload
>;
export type ZaaktypeCreateActionPayload = {
  zaaktype: PartialDeep<ZaaktypeCreateLoaderData["results"][0]>;
  serviceSlug: string;
  catalogus: string;
};

/**
 * Zaaktypecreate action.
 * Action data can be obtained using `useActionData()` in ZaaktypeCreatePage.
 */
export async function zaaktypeCreateAction(
  actionFunctionArgs: ActionFunctionArgs,
): Promise<ZaaktypeCreateActionPayload["zaaktype"] | Response> {
  const data = await actionFunctionArgs.request.clone().json();
  const action = data as ZaakTypeCreateAction;

  switch (action.type) {
    case "ZAAKTYPE_CREATE":
      return await createZaaktypeAction(actionFunctionArgs);
    default:
      throw new Error("INVALID ACTION TYPE SPECIFIED!");
  }
}

async function createZaaktypeAction(
  actionFunctionArgs: ActionFunctionArgs,
): Promise<ZaaktypeCreateActionPayload["zaaktype"] | Response> {
  const namespace = strip(actionFunctionArgs.pattern, "/").split("/")[0];

  const data = await actionFunctionArgs.request.json();
  const payload = data.payload as ZaaktypeCreateActionPayload;

  try {
    const data = (await request(
      "POST",
      `/zgw/service/${payload.serviceSlug}/zaaktypen/`,
      {},
      { ...payload.zaaktype, catalogus: payload.catalogus },
    )) as components["schemas"]["ExpandableZaakType"];
    const uuid = getUUIDFromObject({ url: data.url });
    const nextPath = `/${namespace}/${payload.serviceSlug}/${getUUIDFromString(payload.catalogus)}/zaaktypen/${uuid}`;
    return redirect(nextPath);
  } catch (e: unknown) {
    if (e instanceof Response) {
      return await e.json();
    }
    throw e;
  }
}
