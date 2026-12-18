export type Units = "metric" | "imperial";

export interface WeatherData {
  id: number;
  name: string;
  country: string;
  description: string;
  icon: string;
  temp: number;
  feelsLike: number;
  tempMin: number;
  tempMax: number;
  pressure: number;
  humidity: number;
  windSpeed: number;
  windDeg: number | null;
  visibility: number | null;
  sunrise: number | null;
  sunset: number | null;
  units: Units;
}

export interface CityItem {
  id: number;
  name: string;
  searches: number;
  weather: WeatherData | null;
}
