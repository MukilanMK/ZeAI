import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Sprout, Leaf, Bell, CloudSun, Mic, TrendingUp, Landmark, PawPrint, ArrowRight, Droplets, Wind,
} from "lucide-react";
import { api } from "@/lib/api";
import { useAuthStore } from "@/store/authStore";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatCard } from "@/components/dashboard/StatCard";
import { RecommendationCard } from "@/components/dashboard/RecommendationCard";
import { Spinner } from "@/components/ui/spinner";
import type { Farm, Recommendation, WeatherData } from "@/types";

const QUICK_LINKS = [
  { to: "/assistant", label: "Voice Assistant", icon: Mic },
  { to: "/crop-advisory", label: "Crop Advisory", icon: Leaf },
  { to: "/weather", label: "Weather", icon: CloudSun },
  { to: "/market", label: "Market Prices", icon: TrendingUp },
  { to: "/schemes", label: "Govt. Schemes", icon: Landmark },
  { to: "/livestock", label: "Livestock", icon: PawPrint },
];

export default function Dashboard() {
  const user = useAuthStore((s) => s.user);
  const [farms, setFarms] = useState<Farm[]>([]);
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [weather, setWeather] = useState<WeatherData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get("/farms"),
      api.get("/recommendations", { params: { limit: 5 } }),
      api.get("/notifications", { params: { unread_only: true } }),
    ])
      .then(([farmsRes, recsRes, notifRes]) => {
        setFarms(farmsRes.data);
        setRecommendations(recsRes.data);
        setUnreadCount(notifRes.data.length);
        return api.get("/weather/current", { params: farmsRes.data[0] ? { farm_id: farmsRes.data[0].id } : {} });
      })
      .then(({ data }) => setWeather(data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const activeCropsCount = recommendations.filter((r) => r.category === "crop").length;
  const avgScore = recommendations.length
    ? Math.round(recommendations.reduce((sum, r) => sum + r.sustainability_score, 0) / recommendations.length)
    : 0;

  if (loading) {
    return <div className="flex h-96 items-center justify-center"><Spinner size={30} /></div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="font-heading text-2xl font-bold text-slate-900">
            Namaste, {user?.full_name?.split(" ")[0]} 👋
          </h1>
          <p className="text-sm text-slate-500">Here's what's happening on your farm today.</p>
        </div>
        <Link to="/assistant">
          <Button size="lg"><Mic size={18} /> Ask KrishiVani</Button>
        </Link>
      </div>

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <StatCard icon={Sprout} label="My Farms" value={farms.length} />
        <StatCard icon={Leaf} label="Recommendations" value={recommendations.length} accent="accent" />
        <StatCard icon={TrendingUp} label="Avg. Sustainability" value={`${avgScore}/100`} />
        <StatCard icon={Bell} label="Unread Alerts" value={unreadCount} accent="accent" />
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="space-y-6 lg:col-span-2">
          <Card>
            <CardHeader>
              <CardTitle>Recent Recommendations</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {recommendations.length === 0 ? (
                <div className="rounded-xl bg-primary-50 p-6 text-center text-sm text-slate-600">
                  No recommendations yet — ask the Voice Assistant a question to get started.
                </div>
              ) : (
                recommendations.slice(0, 3).map((r) => <RecommendationCard key={r.id} recommendation={r} />)
              )}
              {recommendations.length > 0 && (
                <Link to="/crop-advisory" className="flex items-center justify-center gap-1 text-sm font-semibold text-primary-700 hover:underline">
                  View all in Crop Advisory <ArrowRight size={14} />
                </Link>
              )}
            </CardContent>
          </Card>
        </div>

        <div className="space-y-6">
          {weather && (
            <Card className="overflow-hidden">
              <CardHeader>
                <CardTitle className="flex items-center gap-2"><CloudSun size={18} className="text-primary-600" /> Weather Now</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-4xl font-bold text-slate-900">{Math.round(weather.current.temp_c)}°C</p>
                <p className="text-sm capitalize text-slate-500">{weather.current.condition}</p>
                <div className="mt-4 grid grid-cols-2 gap-3 text-xs text-slate-600">
                  <div className="flex items-center gap-1.5"><Droplets size={14} className="text-sky-500" /> {weather.current.humidity_pct}% humidity</div>
                  <div className="flex items-center gap-1.5"><Wind size={14} className="text-slate-400" /> {weather.current.wind_kmh} km/h</div>
                </div>
                <Link to="/weather" className="mt-4 flex items-center gap-1 text-xs font-semibold text-primary-700 hover:underline">
                  Full forecast <ArrowRight size={12} />
                </Link>
              </CardContent>
            </Card>
          )}

          <Card>
            <CardHeader><CardTitle>Quick Access</CardTitle></CardHeader>
            <CardContent className="grid grid-cols-2 gap-3">
              {QUICK_LINKS.map(({ to, label, icon: Icon }) => (
                <Link
                  key={to}
                  to={to}
                  className="flex flex-col items-center gap-2 rounded-xl border border-primary-100 bg-white/60 p-3 text-center text-xs font-medium text-slate-700 transition-colors hover:bg-primary-50"
                >
                  <Icon size={18} className="text-primary-600" />
                  {label}
                </Link>
              ))}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
