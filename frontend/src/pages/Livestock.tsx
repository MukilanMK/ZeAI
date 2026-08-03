import { useEffect, useState } from "react";
import { Plus, X, Trash2 } from "lucide-react";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input, Label, Select } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Spinner } from "@/components/ui/spinner";
import type { LivestockEntry } from "@/types";

const ANIMAL_TYPES = ["cattle", "buffalo", "goat", "poultry", "bee"];

export default function Livestock() {
  const [entries, setEntries] = useState<LivestockEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState({ animal_type: "cattle", breed: "", count: "1", age_months: "" });

  useEffect(() => {
    load();
  }, []);

  async function load() {
    setLoading(true);
    const { data } = await api.get<LivestockEntry[]>("/livestock");
    setEntries(data);
    setLoading(false);
  }

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    try {
      const { data } = await api.post<LivestockEntry>("/livestock", {
        animal_type: form.animal_type, breed: form.breed || undefined,
        count: parseInt(form.count, 10), age_months: form.age_months ? parseInt(form.age_months, 10) : undefined,
      });
      setEntries((e) => [data, ...e]);
      setShowForm(false);
      setForm({ animal_type: "cattle", breed: "", count: "1", age_months: "" });
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete(id: string) {
    await api.delete(`/livestock/${id}`);
    setEntries((e) => e.filter((x) => x.id !== id));
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-heading text-2xl font-bold text-slate-900">Livestock Advisory</h1>
          <p className="text-sm text-slate-500">Track your animals — ask the Voice Assistant for feeding, health, and breeding guidance.</p>
        </div>
        <Button onClick={() => setShowForm((s) => !s)}><Plus size={16} /> Add Livestock</Button>
      </div>

      {showForm && (
        <Card>
          <CardHeader className="flex-row items-center justify-between space-y-0">
            <CardTitle>New Livestock Entry</CardTitle>
            <button onClick={() => setShowForm(false)}><X size={18} /></button>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleCreate} className="grid grid-cols-2 gap-4 sm:grid-cols-4">
              <div className="space-y-1.5">
                <Label>Animal type</Label>
                <Select value={form.animal_type} onChange={(e) => setForm({ ...form, animal_type: e.target.value })}>
                  {ANIMAL_TYPES.map((a) => <option key={a} value={a}>{a}</option>)}
                </Select>
              </div>
              <div className="space-y-1.5">
                <Label>Breed (optional)</Label>
                <Input value={form.breed} onChange={(e) => setForm({ ...form, breed: e.target.value })} />
              </div>
              <div className="space-y-1.5">
                <Label>Count</Label>
                <Input type="number" min="1" value={form.count} onChange={(e) => setForm({ ...form, count: e.target.value })} />
              </div>
              <div className="space-y-1.5">
                <Label>Age (months)</Label>
                <Input type="number" min="0" value={form.age_months} onChange={(e) => setForm({ ...form, age_months: e.target.value })} />
              </div>
              <Button type="submit" disabled={saving} className="col-span-2 sm:col-span-4">{saving ? "Saving..." : "Add Entry"}</Button>
            </form>
          </CardContent>
        </Card>
      )}

      {loading ? (
        <div className="flex h-48 items-center justify-center"><Spinner size={26} /></div>
      ) : entries.length === 0 ? (
        <Card><CardContent className="py-12 text-center text-sm text-slate-500">No livestock recorded yet.</CardContent></Card>
      ) : (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {entries.map((entry) => (
            <Card key={entry.id}>
              <CardHeader className="flex-row items-center justify-between space-y-0">
                <CardTitle className="text-base capitalize">{entry.animal_type}</CardTitle>
                <button onClick={() => handleDelete(entry.id)} className="text-slate-400 hover:text-rose-600">
                  <Trash2 size={16} />
                </button>
              </CardHeader>
              <CardContent className="space-y-2 text-sm text-slate-600">
                {entry.breed && <p>Breed: {entry.breed}</p>}
                <p>Count: {entry.count}</p>
                {entry.age_months != null && <p>Age: {entry.age_months} months</p>}
                <Badge variant={entry.health_status === "healthy" ? "default" : "warning"}>{entry.health_status}</Badge>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
