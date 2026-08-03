import { useEffect, useState } from "react";
import { Plus, MapPin, Droplet, Layers, Wheat, X } from "lucide-react";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input, Label, Select } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Spinner } from "@/components/ui/spinner";
import { formatDate } from "@/lib/utils";
import type { CropRecord, Farm } from "@/types";

const SOIL_TYPES = ["black", "red", "alluvial", "loamy", "sandy", "clay-loam"];
const WATER_SOURCES = ["borewell", "canal", "rainfed", "drip irrigation", "sprinkler", "tank", "river", "well"];
const PRACTICES = ["conventional", "organic", "integrated"];
const SEASONS = ["kharif", "rabi", "zaid"];

const emptyFarmForm = {
  name: "", area_acres: "1", soil_type: "loamy", water_source: "borewell",
  state: "", district: "", village: "", farming_practice: "integrated",
};

export default function MyFarm() {
  const [farms, setFarms] = useState<Farm[]>([]);
  const [selectedFarmId, setSelectedFarmId] = useState<string | null>(null);
  const [crops, setCrops] = useState<CropRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [showFarmForm, setShowFarmForm] = useState(false);
  const [showCropForm, setShowCropForm] = useState(false);
  const [farmForm, setFarmForm] = useState(emptyFarmForm);
  const [cropForm, setCropForm] = useState({ crop_name: "", variety: "", season: "kharif", area_acres: "1" });
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    loadFarms();
  }, []);

  useEffect(() => {
    if (selectedFarmId) loadCrops(selectedFarmId);
  }, [selectedFarmId]);

  async function loadFarms() {
    setLoading(true);
    const { data } = await api.get<Farm[]>("/farms");
    setFarms(data);
    if (data.length && !selectedFarmId) setSelectedFarmId(data[0].id);
    setLoading(false);
  }

  async function loadCrops(farmId: string) {
    const { data } = await api.get<CropRecord[]>(`/farms/${farmId}/crops`);
    setCrops(data);
  }

  async function handleCreateFarm(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    try {
      const { data } = await api.post<Farm>("/farms", { ...farmForm, area_acres: parseFloat(farmForm.area_acres) });
      setFarms((f) => [...f, data]);
      setSelectedFarmId(data.id);
      setShowFarmForm(false);
      setFarmForm(emptyFarmForm);
    } finally {
      setSaving(false);
    }
  }

  async function handleCreateCrop(e: React.FormEvent) {
    e.preventDefault();
    if (!selectedFarmId) return;
    setSaving(true);
    try {
      const { data } = await api.post<CropRecord>(`/farms/${selectedFarmId}/crops`, {
        ...cropForm, area_acres: parseFloat(cropForm.area_acres),
      });
      setCrops((c) => [data, ...c]);
      setShowCropForm(false);
      setCropForm({ crop_name: "", variety: "", season: "kharif", area_acres: "1" });
    } finally {
      setSaving(false);
    }
  }

  async function markHarvested(crop: CropRecord) {
    const { data } = await api.patch<CropRecord>(`/farms/${selectedFarmId}/crops/${crop.id}`, { status: "harvested" });
    setCrops((cs) => cs.map((c) => (c.id === data.id ? data : c)));
  }

  const selectedFarm = farms.find((f) => f.id === selectedFarmId);

  if (loading) return <div className="flex h-96 items-center justify-center"><Spinner size={30} /></div>;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-heading text-2xl font-bold text-slate-900">My Farm</h1>
          <p className="text-sm text-slate-500">Manage your farm profiles and crop history.</p>
        </div>
        <Button onClick={() => setShowFarmForm((s) => !s)}>
          <Plus size={16} /> Add Farm
        </Button>
      </div>

      {showFarmForm && (
        <Card>
          <CardHeader className="flex-row items-center justify-between space-y-0">
            <CardTitle>New Farm</CardTitle>
            <button onClick={() => setShowFarmForm(false)}><X size={18} /></button>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleCreateFarm} className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              <div className="space-y-1.5 sm:col-span-2">
                <Label>Farm name</Label>
                <Input required value={farmForm.name} onChange={(e) => setFarmForm({ ...farmForm, name: e.target.value })} />
              </div>
              <div className="space-y-1.5">
                <Label>Area (acres)</Label>
                <Input type="number" step="0.1" min="0" required value={farmForm.area_acres} onChange={(e) => setFarmForm({ ...farmForm, area_acres: e.target.value })} />
              </div>
              <div className="space-y-1.5">
                <Label>Soil type</Label>
                <Select value={farmForm.soil_type} onChange={(e) => setFarmForm({ ...farmForm, soil_type: e.target.value })}>
                  {SOIL_TYPES.map((s) => <option key={s} value={s}>{s}</option>)}
                </Select>
              </div>
              <div className="space-y-1.5">
                <Label>Water source</Label>
                <Select value={farmForm.water_source} onChange={(e) => setFarmForm({ ...farmForm, water_source: e.target.value })}>
                  {WATER_SOURCES.map((s) => <option key={s} value={s}>{s}</option>)}
                </Select>
              </div>
              <div className="space-y-1.5">
                <Label>Farming practice</Label>
                <Select value={farmForm.farming_practice} onChange={(e) => setFarmForm({ ...farmForm, farming_practice: e.target.value })}>
                  {PRACTICES.map((s) => <option key={s} value={s}>{s}</option>)}
                </Select>
              </div>
              <div className="space-y-1.5">
                <Label>State</Label>
                <Input value={farmForm.state} onChange={(e) => setFarmForm({ ...farmForm, state: e.target.value })} />
              </div>
              <div className="space-y-1.5">
                <Label>District</Label>
                <Input value={farmForm.district} onChange={(e) => setFarmForm({ ...farmForm, district: e.target.value })} />
              </div>
              <div className="space-y-1.5">
                <Label>Village</Label>
                <Input value={farmForm.village} onChange={(e) => setFarmForm({ ...farmForm, village: e.target.value })} />
              </div>
              <Button type="submit" disabled={saving} className="sm:col-span-3">
                {saving ? "Saving..." : "Save Farm"}
              </Button>
            </form>
          </CardContent>
        </Card>
      )}

      {farms.length === 0 && !showFarmForm ? (
        <Card><CardContent className="py-12 text-center text-sm text-slate-500">No farms yet — add your first farm to get personalized recommendations.</CardContent></Card>
      ) : (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
          <div className="space-y-3 lg:col-span-1">
            {farms.map((farm) => (
              <button key={farm.id} onClick={() => setSelectedFarmId(farm.id)} className="block w-full text-left">
                <Card className={selectedFarmId === farm.id ? "ring-2 ring-primary-500" : ""}>
                  <CardContent className="space-y-2 pt-5">
                    <div className="flex items-center justify-between">
                      <h3 className="font-heading font-semibold text-slate-900">{farm.name}</h3>
                      <Badge variant={farm.farming_practice === "organic" ? "default" : "outline"}>{farm.farming_practice}</Badge>
                    </div>
                    <p className="flex items-center gap-1.5 text-xs text-slate-500"><MapPin size={12} /> {[farm.village, farm.district, farm.state].filter(Boolean).join(", ") || "Location not set"}</p>
                    <p className="flex items-center gap-1.5 text-xs text-slate-500"><Layers size={12} /> {farm.area_acres} acres · {farm.soil_type ?? "soil unknown"}</p>
                    <p className="flex items-center gap-1.5 text-xs text-slate-500"><Droplet size={12} /> {farm.water_source ?? "water source unknown"}</p>
                  </CardContent>
                </Card>
              </button>
            ))}
          </div>

          <div className="lg:col-span-2">
            <Card>
              <CardHeader className="flex-row items-center justify-between space-y-0">
                <CardTitle className="flex items-center gap-2"><Wheat size={18} className="text-primary-600" /> Crop History {selectedFarm ? `— ${selectedFarm.name}` : ""}</CardTitle>
                <Button size="sm" variant="secondary" onClick={() => setShowCropForm((s) => !s)}><Plus size={14} /> Add Crop</Button>
              </CardHeader>
              <CardContent className="space-y-4">
                {showCropForm && (
                  <form onSubmit={handleCreateCrop} className="grid grid-cols-2 gap-3 rounded-xl bg-primary-50 p-4 sm:grid-cols-4">
                    <Input placeholder="Crop name" required value={cropForm.crop_name} onChange={(e) => setCropForm({ ...cropForm, crop_name: e.target.value })} />
                    <Input placeholder="Variety (optional)" value={cropForm.variety} onChange={(e) => setCropForm({ ...cropForm, variety: e.target.value })} />
                    <Select value={cropForm.season} onChange={(e) => setCropForm({ ...cropForm, season: e.target.value })}>
                      {SEASONS.map((s) => <option key={s} value={s}>{s}</option>)}
                    </Select>
                    <Input type="number" step="0.1" min="0" placeholder="Acres" value={cropForm.area_acres} onChange={(e) => setCropForm({ ...cropForm, area_acres: e.target.value })} />
                    <Button type="submit" disabled={saving} className="col-span-2 sm:col-span-4">{saving ? "Saving..." : "Add Crop Record"}</Button>
                  </form>
                )}

                {crops.length === 0 ? (
                  <p className="py-6 text-center text-sm text-slate-500">No crop records yet for this farm.</p>
                ) : (
                  <div className="space-y-2">
                    {crops.map((c) => (
                      <div key={c.id} className="flex items-center justify-between rounded-xl border border-primary-100 bg-white/60 px-4 py-3">
                        <div>
                          <p className="font-medium text-slate-800">{c.crop_name} {c.variety && <span className="text-slate-400">({c.variety})</span>}</p>
                          <p className="text-xs text-slate-500">{c.season} · {c.area_acres} acres · sown {formatDate(c.sowing_date)}</p>
                        </div>
                        <div className="flex items-center gap-2">
                          <Badge variant={c.status === "active" ? "default" : c.status === "harvested" ? "outline" : "destructive"}>{c.status}</Badge>
                          {c.status === "active" && (
                            <Button size="sm" variant="ghost" onClick={() => markHarvested(c)}>Mark Harvested</Button>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          </div>
        </div>
      )}
    </div>
  );
}
