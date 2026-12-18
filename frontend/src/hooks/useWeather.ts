import { useEffect, useState } from "react";
import { fetchWeather } from "../api/weatherApi";
import type { Units, WeatherData } from "../types/weather";

interface UseWeatherResult {
  data: WeatherData | null;
  loading: boolean;
  error: string | null;
}

export function useWeather(
  city: string,
  units: Units = "metric",
  initialData: WeatherData | null = null
): UseWeatherResult {
  const hasMatchingInitial =
    initialData !== null && initialData.units === units;

  const [data, setData] = useState<WeatherData | null>(
    hasMatchingInitial ? initialData : null
  );
  const [loading, setLoading] = useState(!hasMatchingInitial);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (initialData !== null && initialData.units === units) {
      setData(initialData);
      setLoading(false);
      setError(null);
      return;
    }

    const controller = new AbortController();
    setLoading(true);
    setError(null);

    fetchWeather(city, units, controller.signal)
      .then((weather) => {
        setData(weather);
        setLoading(false);
      })
      .catch((err: unknown) => {
        if (err instanceof DOMException && err.name === "AbortError") {
          return;
        }
        setError(
          err instanceof Error ? err.message : "Failed to load weather data"
        );
        setLoading(false);
      });

    return () => controller.abort();
  }, [city, units, initialData]);

  return { data, loading, error };
}
