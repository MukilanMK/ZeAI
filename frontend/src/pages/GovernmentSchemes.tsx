import { useEffect, useState } from "react";
import { Landmark, ExternalLink, ChevronDown, ChevronUp } from "lucide-react";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Spinner } from "@/components/ui/spinner";
import type { Scheme } from "@/types";

export default function GovernmentSchemes() {
  const [schemes, setSchemes] = useState<Scheme[]>([]);
  const [loading, setLoading] = useState(true);
  const [expanded, setExpanded] = useState<string | null>(null);
  const [forProfile, setForProfile] = useState(true);

  useEffect(() => {
    setLoading(true);
    api
      .get("/schemes", { params: { for_my_profile: forProfile } })
      .then(({ data }) => setSchemes(data))
      .finally(() => setLoading(false));
  }, [forProfile]);

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
        <div>
          <h1 className="font-heading text-2xl font-bold text-slate-900">Government Schemes</h1>
          <p className="text-sm text-slate-500">Income support, insurance, credit, and infrastructure programs.</p>
        </div>
        <Button variant={forProfile ? "default" : "secondary"} size="sm" onClick={() => setForProfile((v) => !v)}>
          {forProfile ? "Showing: My State" : "Showing: All"}
        </Button>
      </div>

      {loading ? (
        <div className="flex h-64 items-center justify-center"><Spinner size={28} /></div>
      ) : (
        <div className="space-y-4">
          {schemes.map((s) => (
            <Card key={s.id}>
              <CardHeader className="flex-row items-start justify-between space-y-0">
                <div>
                  <div className="mb-2 flex flex-wrap gap-2">
                    <Badge>{s.category}</Badge>
                    <Badge variant="outline">{s.level === "central" ? "Central" : s.state}</Badge>
                  </div>
                  <CardTitle className="flex items-center gap-2 text-base"><Landmark size={16} className="text-primary-600" /> {s.name}</CardTitle>
                </div>
                <button onClick={() => setExpanded(expanded === s.id ? null : s.id)}>
                  {expanded === s.id ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
                </button>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-slate-600">{s.description}</p>
                {expanded === s.id && (
                  <div className="mt-4 space-y-3 rounded-xl bg-primary-50/70 p-4 text-sm">
                    <div><p className="font-semibold text-slate-800">Eligibility</p><p className="text-slate-600">{s.eligibility}</p></div>
                    <div><p className="font-semibold text-slate-800">Benefits</p><p className="text-slate-600">{s.benefits}</p></div>
                    <div><p className="font-semibold text-slate-800">How to Apply</p><p className="text-slate-600">{s.application_process}</p></div>
                    {s.official_url && (
                      <a href={s.official_url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 font-semibold text-primary-700 hover:underline">
                        Official portal <ExternalLink size={13} />
                      </a>
                    )}
                  </div>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
