import { invariant } from "@maykin-ui/client-common/assert";
import { ActionFunctionArgs } from "react-router";
import { TypedAction } from "~/hooks/useSubmitAction.tsx";

export type ProducttypeAction = TypedAction;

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
  // @ts-expect-error - placeholder
  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  actionFunctionArgs: ActionFunctionArgs,
): Promise<unknown> {
  switch (action.type) {
    default:
      throw new Error("INVALID ACTION TYPE SPECIFIED!");
  }
}
