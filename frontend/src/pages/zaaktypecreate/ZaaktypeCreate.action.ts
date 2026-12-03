import { ActionFunctionArgs, redirect } from "react-router";
import { zgwRequest } from "~/api/zgw";
import { TypedAction } from "~/hooks/useSubmitAction.tsx";
import { PartialDeep, getZaaktypeUUID } from "~/lib";
import { getUUIDFromString } from "~/lib/format/string.ts";
import { ZaaktypeCreateLoaderData } from "~/pages";
import { components } from "~/types";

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
export async function zaaktypeCreateAction({
  request,
}: ActionFunctionArgs): Promise<
  ZaaktypeCreateActionPayload["zaaktype"] | Response
> {
  const data = await request.clone().json();
  const action = data as ZaakTypeCreateAction;

  switch (action.type) {
    case "ZAAKTYPE_CREATE":
      return await createZaaktypeAction({
        request,
      });
    default:
      throw new Error("INVALID ACTION TYPE SPECIFIED!");
  }
}

async function createZaaktypeAction(actionFunctionArgs: {
  request: ActionFunctionArgs["request"];
}): Promise<ZaaktypeCreateActionPayload["zaaktype"] | Response> {
  const data = await actionFunctionArgs.request.json();
  const payload = data.payload as ZaaktypeCreateActionPayload;

  try {
    const data = (await zgwRequest(
      "POST",
      `/service/${payload.serviceSlug}/zaaktypen/`,
      {},
      { ...payload.zaaktype, catalogus: payload.catalogus },
    )) as components["schemas"]["ExpandableZaakType"];
    const uuid = getZaaktypeUUID({ url: data.url });
    const nextPath = `/${payload.serviceSlug}/${getUUIDFromString(payload.catalogus)}/zaaktypen/${uuid}`;
    return redirect(nextPath);
  } catch (e: unknown) {
    if (e instanceof Response) {
      return await e.json();
    }
    throw e;
  }
}
