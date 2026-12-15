import { UIMatch, useMatches } from "react-router";

type BreadCrumbItem = {
  label: string;
  href: string;
};

type BreadCrumbHandle = {
  breadCrumbName: string;
};

/**
 * useBreadcrumbItems - Fetches and returns an array of BreadCrumbItem objects based on UI matches.
 *
 * This function filters the `matches` array to include only those matches that have a `breadCrumbName` property in their corresponding handle object.
 * It then maps each filtered match to a new BreadCrumbItem object, using the `breadCrumbName` as the label and the pathname as the href.
 *
 * @returns An array of BreadCrumbItem objects with label and href properties.
 */
export function useBreadcrumbItems(): BreadCrumbItem[] {
  const matches = useMatches();

  const breadCrumbMatches = matches.filter(
    (
      m: UIMatch<unknown, unknown> | UIMatch<unknown, BreadCrumbHandle>,
    ): m is UIMatch<unknown, BreadCrumbHandle> =>
      Boolean(
        m.handle &&
        typeof m.handle === "object" &&
        "breadCrumbName" in m.handle,
      ),
  );

  return breadCrumbMatches.map((bi) => ({
    label: bi.handle.breadCrumbName,
    href: bi.pathname,
  }));
}
