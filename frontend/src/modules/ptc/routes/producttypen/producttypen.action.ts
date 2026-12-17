import { invariant } from "@maykin-ui/client-common/assert";
import { ActionFunctionArgs, redirect } from "react-router";
import { TypedAction } from "~/hooks/useSubmitAction.tsx";

export type ProductTypenAction = TypedAction<
  "SEARCH",
  ProductTypenSearchPayload
>;

/**
 * Producttypen action.
 * Action data can be obtained using `useActionData()` in ZaaktypePage.
 */
export async function productTypenAction(
  actionFunctionArgs: ActionFunctionArgs,
) {
  const request = actionFunctionArgs.request.clone();
  const data = await request.json();

  invariant(data, "data is empty!");
  invariant(typeof data == "object", "data is not an object!");
  invariant("type" in data, "type is missing from data!");
  invariant("payload" in data, "payload is missing from data!");

  const action: ProductTypenAction = data;
  return await performAction(action, actionFunctionArgs);
}

export async function performAction(
  action: ProductTypenAction,
  actionFunctionArgs: ActionFunctionArgs,
): Promise<unknown> {
  switch (action.type) {
    case "SEARCH":
      return await productTypenSearchAction(action, actionFunctionArgs);
    default:
      throw new Error("INVALID ACTION TYPE SPECIFIED!");
  }
}

/**
 * Payload for `productTypenSearchAction`
 */
export type ProductTypenSearchPayload = {
  q: string;
};

/**
 * Searches producttypen.
 */
export async function productTypenSearchAction(
  { payload }: TypedAction<"SEARCH", ProductTypenSearchPayload>,
  { request }: ActionFunctionArgs,
) {
  const url = new URL(request.url);
  url.searchParams.delete("page");

  if (payload.q) {
    url.searchParams.set("search", payload.q);
  } else {
    url.searchParams.delete("search");
  }

  return redirect(url.href);
}
