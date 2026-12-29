const JSON_HEADERS = {
  Accept: "application/json",
  "Content-Type": "application/json"
};

export class ApiError extends Error {
  constructor(message, options = {}) {
    super(message);
    this.name = "ApiError";
    this.status = options.status ?? 0;
  }
}

function assertRelativeApiPath(path) {
  if (typeof path !== "string" || !path.startsWith("/api/")) {
    throw new ApiError("Invalid API request path.");
  }
}

async function parseJson(response) {
  const contentType = response.headers.get("content-type") ?? "";
  if (!contentType.includes("application/json")) {
    return null;
  }
  return response.json();
}

export async function apiRequest(path, options = {}) {
  assertRelativeApiPath(path);

  const response = await fetch(path, {
    ...options,
    headers: {
      ...JSON_HEADERS,
      ...options.headers
    }
  });

  const payload = await parseJson(response);

  if (!response.ok) {
    throw new ApiError("Service request failed.", {
      status: response.status
    });
  }

  return payload;
}

export function getHealth() {
  return apiRequest("/api/health", {
    method: "GET"
  });
}

export function getSession() {
  return apiRequest("/api/v1/session", {
    method: "GET"
  });
}

export function acceptInvitation(id, token) {
  return apiRequest(`/api/v1/invitations/${encodeURIComponent(id)}/accept`, {
    method: "POST",
    body: JSON.stringify({ token })
  });
}
