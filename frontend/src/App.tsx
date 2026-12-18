import WeatherCard from "./components/WeatherCard";
import { useCities } from "./hooks/useCities";

function App() {
  const { cities, loading, error } = useCities();

  return (
    <main className="min-h-screen bg-gray-100 w-full py-8 px-4">
      <div className="mx-auto max-w-7xl">
        <header className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">
            Weather Dashboard
          </h1>
        </header>

        {loading ? (
          <p role="status" className="text-gray-700">
            Loading cities...
          </p>
        ) : error ? (
          <div
            role="alert"
            className="bg-white border border-red-200 text-red-700 rounded-lg p-4"
          >
            {error}
          </div>
        ) : cities.length === 0 ? (
          <p className="text-gray-700">No cities found.</p>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-x-4 gap-y-6">
            {cities.map((city) => (
              <WeatherCard
                key={city.id}
                city={city.name}
                initialWeather={city.weather}
              />
            ))}
          </div>
        )}
      </div>
    </main>
  );
}

export default App;
