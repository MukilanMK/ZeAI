import { useState } from "react";
import { Save, User as UserIcon } from "lucide-react";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input, Label, Select } from "@/components/ui/input";
import { useAuthStore } from "@/store/authStore";

const FARMER_TYPES = [
  ["small_farmer", "Small Farmer"], ["marginal_farmer", "Marginal Farmer"], ["medium_farmer", "Medium Farmer"],
  ["organic_farmer", "Organic Farmer"], ["dairy_farmer", "Dairy Farmer"], ["goat_farmer", "Goat Farmer"],
  ["poultry_farmer", "Poultry Farmer"], ["beekeeper", "Beekeeper"], ["home_garden_user", "Home Garden User"],
];

const LANGUAGES = [
  ["en", "English"], ["hi", "Hindi"], ["ta", "Tamil"], ["te", "Telugu"], ["kn", "Kannada"],
  ["ml", "Malayalam"], ["mr", "Marathi"], ["bn", "Bengali"], ["gu", "Gujarati"], ["pa", "Punjabi"],
];

export default function Profile() {
  const user = useAuthStore((s) => s.user);
  const fetchMe = useAuthStore((s) => s.fetchMe);
  const [form, setForm] = useState({
    full_name: user?.full_name ?? "", phone: user?.phone ?? "", farmer_type: user?.farmer_type ?? "small_farmer",
    preferred_language: user?.preferred_language ?? "en", state: user?.state ?? "", district: user?.district ?? "", village: user?.village ?? "",
  });
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    setSaved(false);
    try {
      await api.patch("/users/me", form);
      await fetchMe();
      setSaved(true);
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div className="flex items-center gap-4">
        <span className="flex h-16 w-16 items-center justify-center rounded-2xl bg-primary-600 text-2xl font-bold text-white">
          {user?.full_name?.[0] ?? <UserIcon />}
        </span>
        <div>
          <h1 className="font-heading text-2xl font-bold text-slate-900">{user?.full_name}</h1>
          <p className="text-sm text-slate-500">{user?.email}</p>
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Profile Details</CardTitle>
          <CardDescription>Kept up to date, this profile sharpens every recommendation.</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div className="space-y-1.5 sm:col-span-2">
              <Label>Full name</Label>
              <Input value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
            </div>
            <div className="space-y-1.5">
              <Label>Phone</Label>
              <Input value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
            </div>
            <div className="space-y-1.5">
              <Label>Farmer type</Label>
              <Select value={form.farmer_type} onChange={(e) => setForm({ ...form, farmer_type: e.target.value })}>
                {FARMER_TYPES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
              </Select>
            </div>
            <div className="space-y-1.5">
              <Label>Preferred language</Label>
              <Select value={form.preferred_language} onChange={(e) => setForm({ ...form, preferred_language: e.target.value })}>
                {LANGUAGES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
              </Select>
            </div>
            <div className="space-y-1.5">
              <Label>State</Label>
              <Input value={form.state} onChange={(e) => setForm({ ...form, state: e.target.value })} />
            </div>
            <div className="space-y-1.5">
              <Label>District</Label>
              <Input value={form.district} onChange={(e) => setForm({ ...form, district: e.target.value })} />
            </div>
            <div className="space-y-1.5 sm:col-span-2">
              <Label>Village</Label>
              <Input value={form.village} onChange={(e) => setForm({ ...form, village: e.target.value })} />
            </div>
            {saved && <p className="text-sm font-medium text-primary-700 sm:col-span-2">Profile updated.</p>}
            <Button type="submit" disabled={saving} className="sm:col-span-2">
              <Save size={16} /> {saving ? "Saving..." : "Save Changes"}
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
