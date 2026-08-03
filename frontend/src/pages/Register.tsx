import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Leaf, UserPlus } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Input, Label, Select } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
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

export default function Register() {
  const navigate = useNavigate();
  const register = useAuthStore((s) => s.register);
  const [form, setForm] = useState({
    full_name: "", email: "", phone: "", password: "", farmer_type: "small_farmer",
    preferred_language: "en", state: "", district: "", village: "",
  });
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  function update<K extends keyof typeof form>(key: K, value: string) {
    setForm((f) => ({ ...f, [key]: value }));
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      await register({ ...form, phone: form.phone || undefined });
      navigate("/dashboard");
    } catch (err: unknown) {
      const message =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
        "Could not create your account. Please try again.";
      setError(message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex min-h-[calc(100vh-4rem)] items-center justify-center px-6 py-16">
      <Card className="w-full max-w-2xl">
        <CardHeader className="items-center text-center">
          <span className="mb-2 flex h-12 w-12 items-center justify-center rounded-2xl bg-primary-600 text-white">
            <Leaf size={22} />
          </span>
          <CardTitle className="text-2xl">Create your account</CardTitle>
          <CardDescription>Set up your farmer profile to get personalized recommendations</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div className="space-y-1.5 sm:col-span-2">
              <Label htmlFor="full_name">Full name</Label>
              <Input id="full_name" required value={form.full_name} onChange={(e) => update("full_name", e.target.value)} />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="email">Email</Label>
              <Input id="email" type="email" required value={form.email} onChange={(e) => update("email", e.target.value)} />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="phone">Phone (optional)</Label>
              <Input id="phone" value={form.phone} onChange={(e) => update("phone", e.target.value)} />
            </div>
            <div className="space-y-1.5 sm:col-span-2">
              <Label htmlFor="password">Password</Label>
              <Input id="password" type="password" required minLength={6} value={form.password} onChange={(e) => update("password", e.target.value)} />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="farmer_type">Farmer type</Label>
              <Select id="farmer_type" value={form.farmer_type} onChange={(e) => update("farmer_type", e.target.value)}>
                {FARMER_TYPES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
              </Select>
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="preferred_language">Preferred language</Label>
              <Select id="preferred_language" value={form.preferred_language} onChange={(e) => update("preferred_language", e.target.value)}>
                {LANGUAGES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
              </Select>
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="state">State</Label>
              <Input id="state" value={form.state} onChange={(e) => update("state", e.target.value)} placeholder="Tamil Nadu" />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="district">District</Label>
              <Input id="district" value={form.district} onChange={(e) => update("district", e.target.value)} placeholder="Coimbatore" />
            </div>
            <div className="space-y-1.5 sm:col-span-2">
              <Label htmlFor="village">Village</Label>
              <Input id="village" value={form.village} onChange={(e) => update("village", e.target.value)} />
            </div>

            {error && <p className="text-sm font-medium text-rose-600 sm:col-span-2">{error}</p>}

            <Button type="submit" className="sm:col-span-2" disabled={loading}>
              <UserPlus size={16} /> {loading ? "Creating account..." : "Create Account"}
            </Button>
          </form>
          <p className="mt-4 text-center text-sm text-slate-500">
            Already have an account?{" "}
            <Link to="/login" className="font-semibold text-primary-700 hover:underline">
              Login
            </Link>
          </p>
        </CardContent>
      </Card>
    </div>
  );
}
