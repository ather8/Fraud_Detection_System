import { isAxiosError } from "axios";

/** Pull the FastAPI `detail` message out of an error, or fall back to a default. */
export function getErrorDetail(err: unknown, fallback: string): string {
  if (isAxiosError<{ detail?: unknown }>(err)) {
    const detail = err.response?.data?.detail;
    if (typeof detail === "string" && detail) return detail;
  }
  return fallback;
}
