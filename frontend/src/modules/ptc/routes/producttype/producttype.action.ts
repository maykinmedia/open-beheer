import { invariant } from "@maykin-ui/client-common/assert";
import { ActionFunctionArgs, redirect } from "react-router";
import { TypedAction } from "~/hooks/useSubmitAction.tsx";

import { EditableProducttype } from "./producttype.page.tsx";

export type ProducttypeAction = TypedAction<"SAVE", EditableProducttype>;

/**
 * Producttype action.
 * Action data can be obtained using `useActionData()` in ZaaktypePage.
 */
export async function producttypeAction(
  actionFunctionArgs: ActionFunctionArgs,
) {
  const request = actionFunctionArgs.request.clone();
  const data = await request.json();

  invariant(data, "data is empty!");
  invariant(typeof data == "object", "data is not an object!");
  invariant("type" in data, "type is missing from data!");
  invariant("payload" in data, "payload is missing from data!");

  const action: ProducttypeAction = data;
  return await performAction(action, actionFunctionArgs);
}

export async function performAction(
  action: ProducttypeAction,
  actionFunctionArgs: ActionFunctionArgs,
): Promise<unknown> {
  switch (action.type) {
    case "SAVE":
      return await producttypeSaveAction(action, actionFunctionArgs);
    default:
      throw new Error("INVALID ACTION TYPE SPECIFIED!");
  }
}

/**
 * Payload for `producttypeSaveAction`
 */
export type ProducttypeSavePayload = EditableProducttype;

/**
 * Savees producttype.
 */
export async function producttypeSaveAction(
  { payload }: TypedAction<"SAVE", ProducttypeSavePayload>,
  { request }: ActionFunctionArgs,
) {
  console.log(payload);
  return redirect(request.url);
}
