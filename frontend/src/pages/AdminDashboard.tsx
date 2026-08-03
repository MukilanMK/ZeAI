import { useEffect, useState } from "react";
import { Users, Sprout, PawPrint, Leaf, MessageSquare, Gauge, RefreshCw } from "lucide-react";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Spinner } from "@/components/ui/spinner";
import { StatCard } from "@/components/dashboard/StatCard";
import { formatDate } from "@/lib/utils";
import type { User } from "@/types";

interface Stats {
  total_users: number;
  total_farms: number;
  total_livestock_entries: number;
  total_recommendations: number;
  total_chat_messages: number;
  recommendations_by_category: Record<string, number>;
  average_sustainability_score: number | null;
}

export default function AdminDashboard() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  const [reingesting, setReingesting] = useState(false);
  const [reingestResult, setReingestResult] = useState<string | null>(null);

  useEffect(() => {
    load();
  }, []);

  async function load() {
    setLoading(true);
    const [statsRes, usersRes] = await Promise.all([api.get<Stats>("/admin/stats"), api.get<User[]>("/admin/users")]);
    setStats(statsRes.data);
    setUsers(usersRes.data);
    setLoading(false);
  }

  async function handleReingest() {
    setReingesting(true);
    setReingestResult(null);
    try {
      const { data } = await api.post("/admin/knowledge/reingest");
      setReingestResult(`Ingested ${data.documents_processed} documents, ${data.total_chunks} chunks.`);
    } finally {
      setReingesting(false);
    }
  }

  if (loading || !stats) {
    return <div className="flex h-96 items-center justify-center"><Spinner size={30} /></div>;
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-heading text-2xl font-bold text-slate-900">Admin Dashboard</h1>
        <p className="text-sm text-slate-500">Platform-wide usage and knowledge base management.</p>
      </div>

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-5">
        <StatCard icon={Users} label="Users" value={stats.total_users} />
        <StatCard icon={Sprout} label="Farms" value={stats.total_farms} accent="accent" />
        <StatCard icon={PawPrint} label="Livestock Entries" value={stats.total_livestock_entries} />
        <StatCard icon={Leaf} label="Recommendations" value={stats.total_recommendations} accent="accent" />
        <StatCard icon={MessageSquare} label="Chat Messages" value={stats.total_chat_messages} />
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Card>
          <CardHeader><CardTitle className="flex items-center gap-2"><Gauge size={17} className="text-primary-600" /> Recommendations by Category</CardTitle></CardHeader>
          <CardContent className="space-y-2">
            {Object.entries(stats.recommendations_by_category).map(([cat, count]) => (
              <div key={cat} className="flex items-center justify-between text-sm">
                <span className="capitalize text-slate-600">{cat}</span>
                <Badge variant="outline">{count}</Badge>
              </div>
            ))}
            <div className="mt-3 border-t border-primary-100 pt-3 text-sm font-semibold text-slate-800">
              Avg. Sustainability Score: {stats.average_sustainability_score ?? "-"}
            </div>
          </CardContent>
        </Card>

        <Card className="lg:col-span-2">
          <CardHeader className="flex-row items-center justify-between space-y-0">
            <CardTitle>Knowledge Base</CardTitle>
            <Button size="sm" onClick={handleReingest} disabled={reingesting}>
              <RefreshCw size={14} className={reingesting ? "animate-spin" : ""} /> {reingesting ? "Re-ingesting..." : "Re-ingest Documents"}
            </Button>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-slate-600">
              Re-runs chunking and embedding over every document in the knowledge_sources manifest —
              use this after adding or editing agricultural source documents.
            </p>
            {reingestResult && <p className="mt-3 rounded-lg bg-primary-50 p-3 text-sm text-primary-800">{reingestResult}</p>}
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader><CardTitle>Users</CardTitle></CardHeader>
        <CardContent className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-primary-100 text-xs uppercase text-slate-400">
                <th className="pb-2">Name</th>
                <th className="pb-2">Email</th>
                <th className="pb-2">Role</th>
                <th className="pb-2">Location</th>
                <th className="pb-2">Joined</th>
              </tr>
            </thead>
            <tbody>
              {users.map((u) => (
                <tr key={u.id} className="border-b border-primary-50">
                  <td className="py-2.5 font-medium text-slate-800">{u.full_name}</td>
                  <td className="py-2.5 text-slate-600">{u.email}</td>
                  <td className="py-2.5"><Badge variant={u.role === "admin" ? "accent" : "outline"}>{u.role}</Badge></td>
                  <td className="py-2.5 text-slate-600">{[u.district, u.state].filter(Boolean).join(", ") || "-"}</td>
                  <td className="py-2.5 text-slate-400">{formatDate(u.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </CardContent>
      </Card>
    </div>
  );
}
