import { redirect } from "react-router";
import { vi } from "vitest";
import { loginRequired } from "~/modules/accounts/loaders/loginRequired.loader";

vi.mock("react-router", () => ({
  redirect: vi.fn((url: string) => url),
}));

describe("loginRequired", () => {
  it("add a 403 handler to loader wrapped in `loginRequired`", async () => {
    const loader = () => {
      throw { status: 403 };
    };

    await expect(
      loginRequired(loader)({
        request: {
          url: "http://zaken.nl",
        } as unknown as Request,
        params: {},
        context: {
          get: function <T>(): T {
            return {} as T;
          },
          set: function (): void {},
        },
        url: new URL("http://www.example.com/"),
        pattern: "",
      }),
    ).rejects.toBe("/login?next=%2F");
    expect(redirect).toHaveBeenCalledWith("/login?next=%2F");
  });

  it("should add the `next` query parameter", async () => {
    const loader = () => {
      throw { status: 403 };
    };

    await expect(
      loginRequired(loader)({
        request: {
          url: "http://zaken.nl/destruction-lists/",
        } as unknown as Request,
        params: {},
        context: {
          get: function <T>(): T {
            return {} as T;
          },
          set: function (): void {},
        },
        url: new URL("http://www.example.com/"),
        pattern: "",
      }),
    ).rejects.toBe("/login?next=%2Fdestruction-lists%2F");
    expect(redirect).toHaveBeenCalledWith(
      "/login?next=%2Fdestruction-lists%2F",
    );
  });

  it("should remove the `next` query parameter if set to prevent loops", async () => {
    const loader = () => {
      throw { status: 403 };
    };

    await expect(
      loginRequired(loader)({
        request: {
          url: "http://zaken.nl/?next=destruction-lists/",
        } as unknown as Request,
        params: {},
        context: {
          get: function <T>(): T {
            return {} as T;
          },
          set: function (): void {},
        },
        url: new URL("http://www.example.com/"),
        pattern: "",
      }),
    ).rejects.toBe("/login?next=%2F");
    expect(redirect).toHaveBeenCalledWith("/login?next=%2F");
  });
});
