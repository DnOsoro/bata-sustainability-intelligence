const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ??
  (process.env.NODE_ENV === "production" ? "" : "http://127.0.0.1:8000");

export async function fetchApi<T>(endpoint: string): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    cache: "no-store",
    headers: {
      Accept: "application/json",
    },
  });

  if (!response.ok) {
    throw new Error(
      `API request failed: ${response.status} ${response.statusText}`,
    );
  }

  return response.json() as Promise<T>;
}


export async function postApi<T>(
  endpoint: string,
  body: unknown,
): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    method: "POST",
    cache: "no-store",
    headers: {
      Accept: "application/json",
      "Content-Type": "application/json",
    },
    body: JSON.stringify(body),
  });

  if (!response.ok) {
    let detail = `API request failed: ${response.status}`;

    try {
      const error = await response.json();
      detail = error.detail || detail;
    } catch {
      // Keep the original HTTP error.
    }

    throw new Error(detail);
  }

  return response.json() as Promise<T>;
}


export async function postFileApi<T>(
  endpoint: string,
  formData: FormData,
): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    method: "POST",
    cache: "no-store",
    headers: {
      Accept: "application/json",
    },
    body: formData,
  });

  if (!response.ok) {
    let detail = `API request failed: ${response.status}`;

    try {
      const error = await response.json();
      detail = error.detail || detail;
    } catch {
      // Keep the original HTTP error.
    }

    throw new Error(detail);
  }

  return response.json() as Promise<T>;
}

export async function postAudioApi(
  endpoint: string,
  body: unknown,
): Promise<Blob> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    method: "POST",
    cache: "no-store",
    headers: {
      Accept: "audio/wav",
      "Content-Type": "application/json",
    },
    body: JSON.stringify(body),
  });

  if (!response.ok) {
    let detail = `Audio request failed: ${response.status}`;

    try {
      const error = await response.json();
      detail = error.detail || detail;
    } catch {
      // Keep the original HTTP error.
    }

    throw new Error(detail);
  }

  return response.blob();
}


export async function postPcmStreamApi(
  endpoint: string,
  body: unknown,
  signal: AbortSignal,
): Promise<Response> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    method: "POST",
    cache: "no-store",
    signal,
    headers: {
      Accept: "audio/pcm",
      "Content-Type": "application/json",
    },
    body: JSON.stringify(body),
  });

  if (!response.ok) {
    let detail = `Audio streaming failed: ${response.status}`;

    try {
      const error = await response.json();
      detail = error.detail || detail;
    } catch {
      // Keep the original HTTP error.
    }

    throw new Error(detail);
  }

  if (!response.body) {
    throw new Error("The speech service returned no audio stream.");
  }

  return response;
}
