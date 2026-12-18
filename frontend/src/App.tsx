import { useState } from "react";
import { PlusIcon } from "lucide-react";
import AddCityModal from "./components/AddCityModal";
import WeatherCard from "./components/WeatherCard";
import { useCities } from "./hooks/useCities";

function App() {
  const { cities, loading, error, addCity } = useCities();
  const [isAddModalOpen, setIsAddModalOpen] = useState(false);

  return (
    <main className="min-h-screen bg-gray-100 w-full py-8 px-4">
      <div className="mx-auto max-w-7xl">
        <header className="mb-8 flex items-center justify-between gap-4">
          <h1 className="text-3xl font-bold text-gray-900">
            Weather Dashboard
          </h1>
          <button
            type="button"
            onClick={() => setIsAddModalOpen(true)}
            className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white shadow-sm hover:bg-blue-700 transition-colors cursor-pointer"
          >
            <PlusIcon className="h-4 w-4" />
            <span>Add city</span>
          </button>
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

      <AddCityModal
        isOpen={isAddModalOpen}
        onClose={() => setIsAddModalOpen(false)}
        onAddCity={addCity}
      />
    </main>
  );
}

export default App;
