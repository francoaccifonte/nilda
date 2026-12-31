function csrfToken(): string {
  return document.cookie.match(/(?:^|; )csrftoken=([^;]*)/)?.[1] ?? "";
}

export async function apiFetch(
  path: string,
  {
    method = "GET",
    body,
  }: {
    method?: "GET" | "POST" | "PUT" | "PATCH" | "DELETE";
    body?: object;
  } = {},
): Promise<{ status: number; data: unknown }> {
  const headers: Record<string, string> = {};
  if (body) headers["Content-Type"] = "application/json";
  // Read on every call: login rotates the token.
  if (method !== "GET") headers["X-CSRFToken"] = csrfToken();

  const response = await fetch(`/api/v1${path}`, {
    method,
    headers,
    body: body && JSON.stringify(body),
  });
  // Ninja labels its empty 204 responses as JSON.
  const json =
    response.status !== 204 &&
    response.headers.get("Content-Type")?.includes("json");
  return {
    status: response.status,
    data: json ? await response.json() : null,
  };
}
