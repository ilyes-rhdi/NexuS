const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8080";

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

export async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
    cache: "no-store",
  });

  if (!response.ok) {
    const fallbackMessage = `Request failed with status ${response.status}`;

    try {
      const body = (await response.json()) as { error?: { message?: string } };
      throw new ApiError(body.error?.message ?? fallbackMessage, response.status);
    } catch {
      throw new ApiError(fallbackMessage, response.status);
    }
  }

  if (response.status === 204) {
    return {} as T;
  }

  return (await response.json()) as T;
}

export { API_BASE_URL };

