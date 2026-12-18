import { API_BASE_URL } from "../constants";
import type { CityItem, Units, WeatherData } from "../types/weather";

async function fetchJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init);
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const body = (await res.json()) as { detail?: unknown };
      if (typeof body?.detail === "string" && body.detail) {
        message = body.detail;
      }
    } catch {
      // Ignore non-JSON error bodies
    }
    throw new Error(message);
  }
  return (await res.json()) as T;
}

export async function fetchCities(
  search = "",
  signal?: AbortSignal
): Promise<CityItem[]> {
  const query = search.trim()
    ? `?search=${encodeURIComponent(search.trim())}`
    : "";
  return fetchJson<CityItem[]>(`${API_BASE_URL}/cities${query}`, { signal });
}

export async function createCity(name: string): Promise<CityItem> {
  return fetchJson<CityItem>(`${API_BASE_URL}/cities`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name }),
  });
}

export async function fetchWeather(
  city: string,
  units: Units = "metric",
  signal?: AbortSignal
): Promise<WeatherData> {
  const params = new URLSearchParams({ city, units });
  return fetchJson<WeatherData>(`${API_BASE_URL}/weather?${params}`, {
    signal,
  });
}
