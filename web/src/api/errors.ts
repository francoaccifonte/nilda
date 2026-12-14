// Error messages are English only, by design.
export const GENERIC_ERROR = "Something went wrong. Try again.";

export function errorDetail(data: unknown): string {
  const detail = (data as { detail?: unknown } | null)?.detail;
  return typeof detail === "string" ? detail : GENERIC_ERROR;
}
