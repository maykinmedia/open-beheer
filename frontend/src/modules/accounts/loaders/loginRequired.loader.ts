import { LoaderFunctionArgs, redirect } from "react-router";

/**
 * Wraps an existing loader with authentication protection handling. Redirects
 * to the sign-in page if the request fails with a 403 status code.
 *
 * NOTE: This does not perform any actual authentication checks.
 *
 * @param wrappedLoader - Loader function to wrap.
 * @returns A loader with the same signature and return type as `wrappedLoader`.
 */
export function loginRequired<A extends LoaderFunctionArgs, R>(
  wrappedLoader: (args: A, handlerCtx?: unknown) => R | Promise<R>,
): (args: A, handlerCtx?: unknown) => Promise<R> {
  return async (loaderFunctionArgs, handlerCtx) => {
    try {
      return await wrappedLoader(loaderFunctionArgs, handlerCtx);
    } catch (e: unknown) {
      if ((e as Response)?.status === 403) {
        const url = new URL(window.location.toString());
        const next = url.searchParams.get("next")
          ? "/"
          : new URL(loaderFunctionArgs.request.url).pathname;
        throw redirect(`/login?next=${encodeURIComponent(next)}`);
      }
      throw e;
    }
  };
}
