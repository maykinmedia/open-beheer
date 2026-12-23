import { invariant, notImplemented } from "@maykin-ui/client-common/assert";
import { ActionFunctionArgs, redirect } from "react-router";
import { TypedAction } from "~/hooks/useSubmitAction.tsx";

import { EditableProducttype } from "./producttype.page.tsx";

export type ProducttypeAction =
  | TypedAction<"SAVE", EditableProducttype>
  | TypedAction<"ADD_CONTENT_ELEMENT", ProducttypeAddContentElementPayload>;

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
    case "ADD_CONTENT_ELEMENT":
      return await producttypeAddContentElementAction(
        action,
        actionFunctionArgs,
      );
    default:
      throw new Error("INVALID ACTION TYPE SPECIFIED!");
  }
}

/**
 * Payload for `producttypeSaveAction`
 */
export type ProducttypeSavePayload = EditableProducttype;

/**
 * Saves producttype.
 */
export async function producttypeSaveAction(
  { type, payload }: TypedAction<"SAVE", ProducttypeSavePayload>,
  { request }: ActionFunctionArgs,
) {
  console.log(type, payload);
  notImplemented(type);
  return redirect(request.url);
}

/**
 * Payload for `producttypeAddContentElementAction`
 */
export type ProducttypeAddContentElementPayload = void;

/**
 * Saves producttype.
 */
export async function producttypeAddContentElementAction(
  {
    type,
    payload,
  }: TypedAction<"ADD_CONTENT_ELEMENT", ProducttypeAddContentElementPayload>,
  { request }: ActionFunctionArgs,
) {
  console.log(type, payload);
  notImplemented(type);
  return redirect(request.url);
}
