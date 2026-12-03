import { request } from "~/api/request";

export function zgwRequest<T>(
  method: "DELETE" | "GET" | "PATCH" | "POST" | "PUT",
  endpoint: string,
  params?: URLSearchParams | Record<string, string | number | undefined>,
  data?: Record<string, unknown>,
  headers?: Record<string, string>,
  signal?: AbortSignal,
): Promise<T> {
  return request<T>(method, `/zgw${endpoint}`, params, data, headers, signal);
}
