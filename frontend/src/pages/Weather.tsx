import { useEffect, useState } from "react";
import { CloudSun, Droplets, Wind, AlertTriangle } from "lucide-react";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Select } from "@/components/ui/input";
import { Spinner } from "@/components/ui/spinner";
import { Badge } from "@/components/ui/badge";
import type { Farm, WeatherData } from "@/types";

export default function Weather() {
  const [farms, setFarms] = useState<Farm[]>([]);
  const [farmId, setFarmId] = useState("");
  const [weather, setWeather] = useState<WeatherData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/farms").then(({ data }) => {
      setFarms(data);
      if (data.length) setFarmId(data[0].id);
    });
  }, []);

  useEffect(() => {
    setLoading(true);
    api
      .get("/weather/current", { params: farmId ? { farm_id: farmId } : {} })
      .then(({ data }) => setWeather(data))
      .finally(() => setLoading(false));
  }, [farmId]);

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
        <div>
          <h1 className="font-heading text-2xl font-bold text-slate-900">Weather Intelligence</h1>
          <p className="text-sm text-slate-500">Live-cached forecast feeding directly into your recommendations.</p>
        </div>
        {farms.length > 0 && (
          <Select value={farmId} onChange={(e) => setFarmId(e.target.value)} className="w-56">
            {farms.map((f) => <option key={f.id} value={f.id}>{f.name}</option>)}
          </Select>
        )}
      </div>

      {loading || !weather ? (
        <div className="flex h-64 items-center justify-center"><Spinner size={28} /></div>
      ) : (
        <>
          {weather.source === "synthetic_placeholder" && (
            <Card className="border-amber-200 bg-amber-50">
              <CardContent className="flex items-center gap-2 pt-5 text-sm text-amber-800">
                <AlertTriangle size={16} /> No live weather key configured — showing a placeholder value. Set OPENWEATHER_API_KEY in the backend .env for live data.
              </CardContent>
            </Card>
          )}

          <Card className="glass-dark border-none text-white">
            <CardContent className="flex flex-col items-center gap-2 pt-8 pb-8 text-center">
              <CloudSun size={48} />
              <p className="text-5xl font-bold">{Math.round(weather.current.temp_c)}°C</p>
              <p className="capitalize text-primary-100">{weather.current.condition}</p>
              <div className="mt-4 flex gap-8 text-sm text-primary-100">
                <span className="flex items-center gap-1.5"><Droplets size={15} /> {weather.current.humidity_pct}% Humidity</span>
                <span className="flex items-center gap-1.5"><Wind size={15} /> {weather.current.wind_kmh} km/h Wind</span>
              </div>
            </CardContent>
          </Card>

          {weather.alerts && weather.alerts.length > 0 && (
            <Card className="border-rose-200 bg-rose-50">
              <CardHeader><CardTitle className="text-rose-700">Weather Alerts</CardTitle></CardHeader>
              <CardContent className="space-y-2">
                {weather.alerts.map((a, i) => <Badge key={i} variant="destructive">{a}</Badge>)}
              </CardContent>
            </Card>
          )}

          {weather.forecast.length > 0 && (
            <Card>
              <CardHeader><CardTitle>7-Day Forecast</CardTitle></CardHeader>
              <CardContent className="grid grid-cols-2 gap-3 sm:grid-cols-4 lg:grid-cols-7">
                {weather.forecast.map((day) => (
                  <div key={day.date} className="rounded-xl border border-primary-100 bg-white/60 p-3 text-center">
                    <p className="text-xs font-semibold text-slate-500">
                      {new Date(day.date).toLocaleDateString("en-IN", { weekday: "short" })}
                    </p>
                    <p className="mt-1 text-lg font-bold text-slate-900">{Math.round(day.temp_c)}°</p>
                    <p className="text-[11px] capitalize text-slate-500">{day.condition}</p>
                    <p className="mt-1 text-[11px] text-sky-600">{day.rain_probability_pct}% rain</p>
                  </div>
                ))}
              </CardContent>
            </Card>
          )}
        </>
      )}
    </div>
  );
}
