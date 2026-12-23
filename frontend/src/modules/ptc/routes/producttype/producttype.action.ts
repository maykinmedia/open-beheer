import { invariant, notImplemented } from "@maykin-ui/client-common/assert";
import { ActionFunctionArgs, redirect } from "react-router";
import { TypedAction } from "~/hooks/useSubmitAction.tsx";

import { EditableProducttype } from "./producttype.page.tsx";

export type ProducttypeAction =
  | TypedAction<"SAVE", EditableProducttype>
  | TypedAction<"ADD_CONTENT_ELEMENT", AddContentElementPayload>
  | TypedAction<"DELETE_CONTENT_ELEMENT", DeleteContentElementPayload>
  | TypedAction<"SORT_CONTENT_ELEMENT", SortContentElementPayload>;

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
      return await addContentElementAction(action, actionFunctionArgs);
    case "DELETE_CONTENT_ELEMENT":
      return await deleteContentElementAction(action, actionFunctionArgs);
    case "SORT_CONTENT_ELEMENT":
      return await sortContentElementAction(action, actionFunctionArgs);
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
 * Payload for `addContentElementAction`
 */
export type AddContentElementPayload = void;

/**
 * Add content element.
 */
export async function addContentElementAction(
  { type }: TypedAction<"ADD_CONTENT_ELEMENT", AddContentElementPayload>,
  { request }: ActionFunctionArgs,
) {
  console.log(type);
  notImplemented(type);
  return redirect(request.url);
}

/**
 * Payload for `deleteContentElementAction`
 */
export type DeleteContentElementPayload = { uuid: string };

/**
 * Deletes content element.
 */
export async function deleteContentElementAction(
  {
    type,
    payload,
  }: TypedAction<"DELETE_CONTENT_ELEMENT", DeleteContentElementPayload>,
  { request }: ActionFunctionArgs,
) {
  console.log(type, payload);
  notImplemented(type);
  return redirect(request.url);
}

/**
 * Payload for `sortContentElementAction`
 */
export type SortContentElementPayload = { uuid: string; index: number };

/**
 * Sorts content element.
 */
export async function sortContentElementAction(
  {
    type,
    payload,
  }: TypedAction<"SORT_CONTENT_ELEMENT", SortContentElementPayload>,
  { request }: ActionFunctionArgs,
) {
  console.log(type, payload);
  notImplemented(type);
  return redirect(request.url);
}
