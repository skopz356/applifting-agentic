# Plán implementace: Přidání města přes tlačítko v pravém horním rohu

## Současný stav v repozitáři

- **Backend**: Endpoint `POST /api/cities` (`backend/src/weather_api/routers/cities.py`) už existuje, ale neověřuje duplicitu ani existenci města v OpenWeatherMap, nemá limit délky vstupu a vrací pouze `{"id", "name"}` bez dat o počasí. Stávající testy v `backend/tests/test_main.py` jsou zastaralé (volají endpointy bez `/api` prefixu a nemockují `get_weather`).
- **Frontend**: `frontend/src/App.tsx` vykresluje pouze nadpis `Weather Dashboard` a mřížku karet z hooku `useCities` (`frontend/src/hooks/useCities.ts`). Knihovna `lucide-react` je už v projektu nainstalovaná.

---

## 1. Backend – validace, kanonizace a návratový kontrakt (`POST /api/cities`)

- **Validace vstupu**:
  - Kromě kontroly neprázdného řetězce přidat limit délky (např. `len(name) > 100` -> `400 Bad Request`).
- **Kontrola duplicit a kanonizace názvu** (`backend/src/weather_api/repositories/city_repository.py`, `cities.py`):
  - Přidat parametrizovaný SQL helper pro vyhledání města bez ohledu na velikost písmen (`LOWER(name) = LOWER(?)`).
  - **Dvoufázová kontrola duplicit**:
    1. Před voláním `get_weather` zkontrolovat oříznutý vstup (rychlé odmítnutí zjevné duplicity bez volání OpenWeatherMap -> `409 Conflict`).
    2. Zavolat `get_weather(name)` (`backend/src/weather_api/services/weather_service.py`) – neexistující město vrátí `404 Not Found` a neuloží se.
    3. Název pro uložení kanonizovat na `f"{weather['name']},{weather['country']}"` (pokud je `country` neprázdné, jinak `weather['name']`) a podruhé zkontrolovat duplicitu (zachytí např. `"prague"` vs existující `"Prague,CZ"` -> `409 Conflict`).
- **Návratový kontrakt**:
  - Vracet kompletní objekt ve stejném tvaru jako `GET /api/cities` (a v `camelCase` dle `AGENTS.md`):
    ```json
    {
      "id": 5,
      "name": "London,GB",
      "searches": 0,
      "weather": { ... }
    }
    ```
  - Poznámka: `POST /api/cities` zůstává veřejné (na rozdíl od `DELETE /api/cities/{city_id}` chráněného přes `verify_admin_token`), aby šlo města přidávat bez přihlášení.

---

## 2. Frontend – API klient, typy a stavový hook

- **Typová kontrola** (`frontend/src/types/weather.ts`):
  - Extrahovat type guard `isCityItem` (sdílený s existující funkcí `parseCitiesResponse`) pro validaci odpovědi z `POST /api/cities`.
- **API volání** (`frontend/src/api/weatherApi.ts`):
  - Rozšířit helper `fetchJson` o volitelný parametr `init?: RequestInit` (aby se sdílelo parsování `body.detail` při `!res.ok` pro `400`, `404`, `409` i `502`).
  - Přidat `createCity(name: string): Promise<CityItem>`, které pošle `POST /api/cities` s hlavičkou `Content-Type: application/json` a `{ name }`.
- **Hook `useCities`** (`frontend/src/hooks/useCities.ts`):
  - Přidat funkci `addCity(name: string): Promise<void>`, která zavolá `createCity` a po úspěchu aktualizuje lokální stav funkčně:
    `setCities((prev) => (prev.some((c) => c.id === created.id) ? prev : [...prev, created]))`.
  - Díky vrácenému `weather` s `units: "metric"` vykreslí `WeatherCard` (`useWeather`) novou kartu rovnou bez dalšího `GET /api/weather` dotazu.

---

## 3. Frontend – tlačítko v pravém horním rohu a modální okno

- **Nová komponenta `frontend/src/components/AddCityModal.tsx`**:
  - Modální dialog (zavření klávesou `Escape` nebo klikem mimo obsah, autofocus na vstupní pole).
  - Formulář s textovým polem pro název města (např. placeholder `e.g. London,GB` – držet anglické texty konzistentní se zbytkem aplikace).
  - Ošetření stavů a ochrana proti race conditions:
    - Prázdný vstup / inline validační a serverová chyba.
    - Během `submitting === true` disablovat submit tlačítko, přidat guard `if (submitting) return;` v `handleSubmit` a zablokovat zavření modálu klikem mimo / `Escape`.
- **Úprava hlavičky** (`frontend/src/App.tsx`):
  - Změnit `<header>` na flex layout (`flex items-center justify-between gap-4 mb-8`).
  - Vpravo přidat tlačítko `+ Add city` (ikona `PlusIcon` z `lucide-react`), které otevře `AddCityModal`.

---

## 4. Ověření po implementaci

- **Backend**: `uv run pytest` v adresáři `backend/`
- **Frontend**: `pnpm build` a `pnpm lint` v adresáři `frontend/`
