import { useEffect, useState } from "react";
import { TrendingUp, Search } from "lucide-react";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Spinner } from "@/components/ui/spinner";
import { formatDate } from "@/lib/utils";
import type { MarketPrice } from "@/types";

export default function MarketPrices() {
  const [prices, setPrices] = useState<MarketPrice[]>([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const timer = setTimeout(() => {
      setLoading(true);
      api
        .get("/market/prices", { params: search ? { commodity: search } : {} })
        .then(({ data }) => setPrices(data))
        .finally(() => setLoading(false));
    }, 300);
    return () => clearTimeout(timer);
  }, [search]);

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
        <div>
          <h1 className="font-heading text-2xl font-bold text-slate-900">Market Prices</h1>
          <p className="text-sm text-slate-500">Latest mandi rates to time your sale.</p>
        </div>
        <div className="relative w-full sm:w-64">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
          <Input className="pl-9" placeholder="Search commodity..." value={search} onChange={(e) => setSearch(e.target.value)} />
        </div>
      </div>

      {loading ? (
        <div className="flex h-64 items-center justify-center"><Spinner size={28} /></div>
      ) : prices.length === 0 ? (
        <Card><CardContent className="py-12 text-center text-sm text-slate-500">No market data found.</CardContent></Card>
      ) : (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {prices.map((p) => (
            <Card key={p.id}>
              <CardHeader className="flex-row items-center justify-between space-y-0">
                <CardTitle className="text-base">{p.commodity}</CardTitle>
                <TrendingUp size={16} className="text-primary-600" />
              </CardHeader>
              <CardContent className="space-y-2">
                <p className="text-2xl font-bold text-slate-900">₹{p.modal_price.toLocaleString("en-IN")}<span className="text-xs font-normal text-slate-400"> /{p.unit}</span></p>
                <p className="text-xs text-slate-500">Range: ₹{p.min_price.toLocaleString("en-IN")} – ₹{p.max_price.toLocaleString("en-IN")}</p>
                <p className="text-xs text-slate-500">{p.market_name}, {p.state}</p>
                <p className="text-[11px] text-slate-400">Updated {formatDate(p.price_date)} · {p.source}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
