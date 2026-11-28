
import { useState } from "react";

function Weather() {
  const [city, setCity] = useState("");
  const [weather, setWeather] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const getWeather = async () => {
    if (!city.trim()) {
      setError("Please enter a city or village name.");
      return;
    }

    setLoading(true);
    setError("");
    setWeather(null);

    try {
      // Step 1: Find location coordinates
      const geoResponse = await fetch(
        `https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(city)}&count=1&language=en&format=json`
      );

      if (!geoResponse.ok) {
        throw new Error("Location search failed.");
      }

      const geoData = await geoResponse.json();

      if (!geoData.results?.length) {
        throw new Error("Location not found. Try another name.");
      }

      const location = geoData.results[0];

      // Step 2: Get current weather and 3-day forecast
      const url = new URL("https://api.open-meteo.com/v1/forecast");

      url.search = new URLSearchParams({
        latitude: location.latitude,
        longitude: location.longitude,
        current:
          "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
        daily:
          "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        timezone: "auto",
        forecast_days: "3"
      });

      const response = await fetch(url);
      const data = await response.json();

      if (!response.ok || !data.current || !data.daily) {
        throw new Error("Unable to retrieve weather data.");
      }

      // Step 3: Store weather data
      setWeather({
        city: location.name,
        country: location.country,
        temperature: data.current.temperature_2m,
        humidity: data.current.relative_humidity_2m,
        wind: data.current.wind_speed_10m,
        precipitation: data.current.precipitation,

        rain: data.daily.precipitation_probability_max?.[0] ?? 0,

        forecast: data.daily.time.map((date, index) => ({
          date,
          maxTemp: data.daily.temperature_2m_max[index],
          minTemp: data.daily.temperature_2m_min[index],
          rain: data.daily.precipitation_probability_max[index]
        }))
      });

    } catch (err) {
      setError(err.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  };

  const getAdvice = () => {
    if (weather.rain >= 70) {
      return "High rain probability. Check local forecasts before irrigation or field operations.";
    }

    if (weather.temperature >= 35) {
      return "High temperature. Monitor soil moisture and crop water stress.";
    }

    if (weather.humidity >= 80) {
      return "High humidity. Monitor crops regularly for signs of disease.";
    }

    return "Weather conditions retrieved. Continue regular crop monitoring.";
  };

  return (
    <section style={{
      background: "white",
      padding: "30px",
      borderRadius: "16px",
      marginBottom: "30px"
    }}>
      <h2>🌦️ Weather-Based Smart Farming</h2>

      <p style={{ margin: "12px 0" }}>
        Check weather conditions for your farming location.
      </p>

      <div style={{
        display: "flex",
        gap: "10px",
        flexWrap: "wrap"
      }}>
        <input
          type="text"
          placeholder="Enter city or village"
          value={city}
          onChange={(e) => setCity(e.target.value)}
          style={{
            padding: "12px",
            border: "1px solid #ccc",
            borderRadius: "8px",
            flex: "1",
            minWidth: "180px"
          }}
        />

        <button
          onClick={getWeather}
          disabled={loading}
          style={{
            background: "#17452b",
            color: "white",
            border: "none",
            padding: "12px 22px",
            borderRadius: "8px",
            cursor: "pointer"
          }}
        >
          {loading ? "Loading..." : "Check Weather"}
        </button>
      </div>

      {error && (
        <p style={{ color: "red", marginTop: "15px" }}>
          {error}
        </p>
      )}

      {weather && (
        <div style={{ marginTop: "25px" }}>
          <h3>📍 {weather.city}, {weather.country}</h3>

          {/* Current Weather */}
          <div style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(140px, 1fr))",
            gap: "12px",
            marginTop: "18px"
          }}>
            {[
              ["🌡️ Temperature", `${weather.temperature} °C`],
              ["💧 Humidity", `${weather.humidity}%`],
              ["🌧️ Rain probability", `${weather.rain}%`],
              ["💨 Wind speed", `${weather.wind} km/h`],
              ["☔ Current precipitation", `${weather.precipitation} mm`]
            ].map(([label, value]) => (
              <div key={label} style={{
                background: "#f0f7ef",
                padding: "16px",
                borderRadius: "10px"
              }}>
                <p>{label}</p>
                <h3 style={{ marginTop: "8px" }}>{value}</h3>
              </div>
            ))}
          </div>

          {/* Farming Suggestion */}
          <div style={{
            background: "#e7f5e9",
            padding: "18px",
            borderRadius: "10px",
            marginTop: "20px"
          }}>
            <h3>🌱 Farming Suggestion</h3>
            <p style={{ marginTop: "8px" }}>{getAdvice()}</p>
          </div>

          {/* 3-Day Forecast */}
          <div style={{ marginTop: "25px" }}>
            <h3>📅 3-Day Weather Forecast</h3>

            <div style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))",
              gap: "12px",
              marginTop: "15px"
            }}>
              {weather.forecast.map((day, index) => (
                <div key={day.date} style={{
                  background: "#f0f7ef",
                  padding: "18px",
                  borderRadius: "10px"
                }}>
                  <h4>
                    {index === 0
                      ? "Today"
                      : new Date(day.date + "T12:00:00").toLocaleDateString(
                          "en-IN",
                          { weekday: "long" }
                        )}
                  </h4>

                  <p style={{ marginTop: "10px" }}>
                    🌡️ Max: {day.maxTemp} °C
                  </p>

                  <p>❄️ Min: {day.minTemp} °C</p>

                  <p>🌧️ Rain: {day.rain ?? "N/A"}%</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      <p style={{
        fontSize: "12px",
        color: "#777",
        marginTop: "20px"
      }}>
        Weather data provided by Open-Meteo.
      </p>
    </section>
  );
}

export default Weather;
