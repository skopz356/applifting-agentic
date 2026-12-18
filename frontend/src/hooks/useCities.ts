import { useCallback, useEffect, useState } from "react";
import { createCity, fetchCities } from "../api/weatherApi";
import type { CityItem } from "../types/weather";

interface UseCitiesResult {
  cities: CityItem[];
  loading: boolean;
  error: string | null;
  addCity: (name: string) => Promise<void>;
}

export function useCities(search = ""): UseCitiesResult {
  const [cities, setCities] = useState<CityItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);
    setError(null);

    fetchCities(search, controller.signal)
      .then((items) => {
        setCities(items);
        setLoading(false);
      })
      .catch((err: unknown) => {
        if (err instanceof DOMException && err.name === "AbortError") {
          return;
        }
        setError(err instanceof Error ? err.message : "Failed to load cities");
        setLoading(false);
      });

    return () => controller.abort();
  }, [search]);

  const addCity = useCallback(async (name: string) => {
    const created = await createCity(name);
    setCities((prev) =>
      prev.some((item) => item.id === created.id) ? prev : [...prev, created]
    );
  }, []);

  return { cities, loading, error, addCity };
}
