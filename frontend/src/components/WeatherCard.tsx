import type { ReactNode } from "react";
import {
  DropletsIcon,
  EyeIcon,
  GaugeIcon,
  SunriseIcon,
  SunsetIcon,
  ThermometerIcon,
  WindIcon,
} from "lucide-react";
import { useWeather } from "../hooks/useWeather";
import type { Units, WeatherData } from "../types/weather";
import { formatTime, formatVisibility } from "../utils/format";

interface WeatherCardProps {
  city: string;
  units?: Units;
  initialWeather?: WeatherData | null;
}

interface MetricTileProps {
  icon: ReactNode;
  label: string;
  value: string;
  subValue?: string;
}

function MetricTile({ icon, label, value, subValue }: MetricTileProps) {
  return (
    <div className="bg-gray-50 p-3 rounded-lg border border-gray-200">
      <div className="flex items-center gap-2 text-sm font-medium text-gray-700 mb-1">
        {icon}
        <span>{label}</span>
      </div>
      <div className="text-lg font-semibold text-gray-900">{value}</div>
      {subValue ? (
        <div className="text-xs text-gray-600">{subValue}</div>
      ) : null}
    </div>
  );
}

const WeatherCard = ({
  city,
  units = "metric",
  initialWeather = null,
}: WeatherCardProps) => {
  const { data, loading, error } = useWeather(city, units, initialWeather);

  if (loading) {
    return (
      <article
        aria-busy="true"
        aria-label={`Loading weather for ${city}`}
        className="max-w-md mx-auto bg-white rounded-xl shadow-lg p-6 w-full animate-pulse"
      >
        <div className="h-6 bg-gray-200 rounded w-1/2 mb-3" />
        <div className="h-4 bg-gray-200 rounded w-1/3 mb-6" />
        <div className="h-24 bg-gray-100 rounded mb-4" />
        <div className="grid grid-cols-2 gap-4">
          <div className="h-16 bg-gray-100 rounded" />
          <div className="h-16 bg-gray-100 rounded" />
        </div>
      </article>
    );
  }

  if (error || !data) {
    return (
      <article
        role="alert"
        className="max-w-md mx-auto bg-white rounded-xl shadow-lg p-6 w-full border border-red-200"
      >
        <h2 className="text-xl font-bold text-gray-900 mb-1">{city}</h2>
        <p className="text-sm text-red-700">
          {error ?? "Weather data is currently unavailable."}
        </p>
      </article>
    );
  }

  const tempUnit = data.units === "imperial" ? "°F" : "°C";
  const windUnit = data.units === "imperial" ? "mph" : "m/s";

  return (
    <article className="max-w-md mx-auto bg-white rounded-xl shadow-lg overflow-hidden w-full">
      <div className="bg-gradient-to-r from-blue-600 to-blue-700 px-6 py-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold text-white">{data.name}</h2>
            <p className="text-blue-100 capitalize">{data.description}</p>
          </div>
          {data.icon ? (
            <img
              src={`https://openweathermap.org/img/wn/${data.icon}@4x.png`}
              alt={data.description || `${data.name} weather icon`}
              className="w-16 h-16"
            />
          ) : null}
        </div>
      </div>

      <div className="p-6 space-y-4">
        <div className="bg-gradient-to-r from-orange-50 to-red-50 p-4 rounded-lg border border-orange-100">
          <div className="flex items-center gap-2 text-lg font-semibold text-orange-900 mb-3">
            <ThermometerIcon className="w-5 h-5" aria-hidden="true" />
            <span>Temperature</span>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <div className="text-2xl font-bold text-orange-950">
                {data.temp}
                {tempUnit}
              </div>
              <div className="text-sm text-orange-800">Current</div>
            </div>
            <div>
              <div className="text-lg font-semibold text-orange-900">
                Feels like {data.feelsLike}
                {tempUnit}
              </div>
              <div className="text-sm text-orange-800">
                {data.tempMin}
                {tempUnit} - {data.tempMax}
                {tempUnit}
              </div>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <MetricTile
            icon={<GaugeIcon className="min-w-4 w-4" aria-hidden="true" />}
            label="Pressure"
            value={`${data.pressure} hPa`}
          />
          <MetricTile
            icon={<DropletsIcon className="min-w-4 w-4" aria-hidden="true" />}
            label="Humidity"
            value={`${data.humidity}%`}
          />
          <MetricTile
            icon={<WindIcon className="min-w-4 w-4" aria-hidden="true" />}
            label="Wind"
            value={`${data.windSpeed} ${windUnit}`}
            subValue={data.windDeg !== null ? `${data.windDeg}°` : undefined}
          />
          <MetricTile
            icon={<EyeIcon className="min-w-4 w-4" aria-hidden="true" />}
            label="Visibility"
            value={formatVisibility(data.visibility)}
          />
        </div>

        <div className="bg-gradient-to-r from-yellow-50 to-orange-50 p-4 rounded-lg border border-yellow-100">
          <div className="grid grid-cols-2 gap-4">
            <div className="flex items-center gap-2">
              <SunriseIcon className="min-w-4 w-4" aria-hidden="true" />
              <div>
                <div className="text-sm font-medium text-yellow-900">
                  Sunrise
                </div>
                <div className="text-lg font-semibold text-yellow-950">
                  {formatTime(data.sunrise)}
                </div>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <SunsetIcon className="min-w-4 w-4" aria-hidden="true" />
              <div>
                <div className="text-sm font-medium text-orange-900">
                  Sunset
                </div>
                <div className="text-lg font-semibold text-orange-950">
                  {formatTime(data.sunset)}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </article>
  );
};

export default WeatherCard;
