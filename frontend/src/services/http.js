export const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export async function request(path, options, defaultMessage) {
  let response;
  try {
    response = await fetch(`${API_URL}${path}`, options);
  } catch {
    throw new Error("Não foi possível conectar à API.");
  }

  if (!response.ok) {
    const body = await response.json().catch(() => null);
    const detail = body?.detail;
    throw new Error(typeof detail === "string" ? detail : defaultMessage);
  }

  if (response.status === 204) {
    return null;
  }
  return response.json();
}

export function sendJson(method, data) {
  return {
    method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  };
}
