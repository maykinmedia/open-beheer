/** The base origin for all API requests. */
export const API_URL = import.meta.env.MYKN_API_URL || window.location.origin;

/** The base path for all API requests. */
export const API_PATH = import.meta.env.MYKN_API_PATH || "/api/v2";

/** The base url for all API requests. */
export const API_BASE_URL = `${API_URL}${API_PATH}`;
