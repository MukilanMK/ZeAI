import { useEffect, useState } from "react";
import { Wand2 } from "lucide-react";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input, Label, Select } from "@/components/ui/input";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { Spinner } from "@/components/ui/spinner";
import { RecommendationCard } from "@/components/dashboard/RecommendationCard";
import type { Farm, Recommendation } from "@/types";

const CATEGORIES = [
  ["crop", "Crop Suitability"], ["fertilizer", "Fertilizer Plan"], ["irrigation", "Irrigation Method"],
  ["disease", "Pest / Disease"], ["sustainability", "Sustainability Plan"],
];

export default function CropAdvisory() {
  const [farms, setFarms] = useState<Farm[]>([]);
  const [farmId, setFarmId] = useState("");
  const [category, setCategory] = useState("crop");
  const [crop, setCrop] = useState("");
  const [symptom, setSymptom] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
  const [filterTab, setFilterTab] = useState("all");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([api.get("/farms"), api.get("/recommendations", { params: { limit: 30 } })])
      .then(([farmsRes, recsRes]) => {
        setFarms(farmsRes.data);
        if (farmsRes.data.length) setFarmId(farmsRes.data[0].id);
        setRecommendations(recsRes.data);
      })
      .finally(() => setLoading(false));
  }, []);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    try {
      const { data } = await api.post<Recommendation>("/recommendations", {
        farm_id: farmId || undefined, category, crop: crop || undefined, disease_symptom: symptom || undefined,
      });
      setRecommendations((r) => [data, ...r]);
    } finally {
      setSubmitting(false);
    }
  }

  const filtered = filterTab === "all" ? recommendations : recommendations.filter((r) => r.category === filterTab);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-heading text-2xl font-bold text-slate-900">Crop Advisory</h1>
        <p className="text-sm text-slate-500">Structured, explainable recommendations from the decision engine.</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><Wand2 size={18} className="text-primary-600" /> Get a Recommendation</CardTitle>
          <CardDescription>Choose a category and let the engine reason over your farm's context.</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="grid grid-cols-1 gap-4 sm:grid-cols-4">
            <div className="space-y-1.5">
              <Label>Category</Label>
              <Select value={category} onChange={(e) => setCategory(e.target.value)}>
                {CATEGORIES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
              </Select>
            </div>
            <div className="space-y-1.5">
              <Label>Farm</Label>
              <Select value={farmId} onChange={(e) => setFarmId(e.target.value)}>
                <option value="">— Not specified —</option>
                {farms.map((f) => <option key={f.id} value={f.id}>{f.name}</option>)}
              </Select>
            </div>
            <div className="space-y-1.5">
              <Label>Crop (optional)</Label>
              <Input placeholder="e.g. rice, cotton, wheat" value={crop} onChange={(e) => setCrop(e.target.value)} />
            </div>
            {category === "disease" ? (
              <div className="space-y-1.5">
                <Label>Symptom</Label>
                <Input placeholder="e.g. leaf curl, aphid" value={symptom} onChange={(e) => setSymptom(e.target.value)} />
              </div>
            ) : (
              <div />
            )}
            <Button type="submit" disabled={submitting} className="sm:col-span-4">
              {submitting ? "Reasoning..." : "Get Recommendation"}
            </Button>
          </form>
        </CardContent>
      </Card>

      <Tabs value={filterTab} onValueChange={setFilterTab}>
        <TabsList>
          <TabsTrigger value="all">All</TabsTrigger>
          {CATEGORIES.map(([v, l]) => <TabsTrigger key={v} value={v}>{l}</TabsTrigger>)}
        </TabsList>
      </Tabs>

      {loading ? (
        <div className="flex h-40 items-center justify-center"><Spinner size={24} /></div>
      ) : filtered.length === 0 ? (
        <Card><CardContent className="py-12 text-center text-sm text-slate-500">No recommendations in this category yet.</CardContent></Card>
      ) : (
        <div className="space-y-4">
          {filtered.map((r) => <RecommendationCard key={r.id} recommendation={r} />)}
        </div>
      )}
    </div>
  );
}
