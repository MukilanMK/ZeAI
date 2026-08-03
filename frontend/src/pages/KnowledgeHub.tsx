import { useEffect, useState } from "react";
import { BookOpen, Search, FileText } from "lucide-react";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Spinner } from "@/components/ui/spinner";
import type { KnowledgeDocument } from "@/types";

interface SearchHit {
  document_id: string | null;
  title: string;
  source_org: string;
  chunk_text: string;
  score: number;
}

export default function KnowledgeHub() {
  const [documents, setDocuments] = useState<KnowledgeDocument[]>([]);
  const [query, setQuery] = useState("");
  const [hits, setHits] = useState<SearchHit[] | null>(null);
  const [searching, setSearching] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get<KnowledgeDocument[]>("/knowledge/documents").then(({ data }) => setDocuments(data)).finally(() => setLoading(false));
  }, []);

  async function handleSearch(e: React.FormEvent) {
    e.preventDefault();
    if (!query.trim()) return;
    setSearching(true);
    try {
      const { data } = await api.post<SearchHit[]>("/knowledge/search", { query, top_k: 5 });
      setHits(data);
    } finally {
      setSearching(false);
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-heading text-2xl font-bold text-slate-900">Knowledge Hub</h1>
        <p className="text-sm text-slate-500">Trusted agricultural documents behind every grounded recommendation.</p>
      </div>

      <Card>
        <CardContent className="pt-6">
          <form onSubmit={handleSearch} className="flex gap-3">
            <div className="relative flex-1">
              <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
              <Input className="pl-9" placeholder="Search the knowledge base, e.g. 'zinc deficiency in rice'" value={query} onChange={(e) => setQuery(e.target.value)} />
            </div>
            <Button type="submit" disabled={searching}>{searching ? "Searching..." : "Search"}</Button>
          </form>
        </CardContent>
      </Card>

      {hits && (
        <div className="space-y-3">
          <h2 className="font-heading text-sm font-bold uppercase tracking-wide text-primary-800">Search Results</h2>
          {hits.length === 0 ? (
            <p className="text-sm text-slate-500">No matches found — try a different phrase.</p>
          ) : (
            hits.map((h, i) => (
              <Card key={i}>
                <CardContent className="space-y-1.5 pt-5">
                  <div className="flex items-center justify-between">
                    <p className="font-semibold text-slate-800">{h.title}</p>
                    <Badge variant="outline">{Math.round(h.score * 100)}% match</Badge>
                  </div>
                  <p className="text-xs font-medium text-primary-700">{h.source_org}</p>
                  <p className="text-sm text-slate-600">{h.chunk_text}</p>
                </CardContent>
              </Card>
            ))
          )}
        </div>
      )}

      <div>
        <h2 className="mb-3 font-heading text-sm font-bold uppercase tracking-wide text-primary-800">All Documents</h2>
        {loading ? (
          <div className="flex h-40 items-center justify-center"><Spinner size={24} /></div>
        ) : (
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {documents.map((doc) => (
              <Card key={doc.id}>
                <CardHeader>
                  <span className="mb-2 flex h-9 w-9 items-center justify-center rounded-lg bg-primary-100 text-primary-700">
                    <FileText size={16} />
                  </span>
                  <CardTitle className="text-base">{doc.title}</CardTitle>
                </CardHeader>
                <CardContent className="space-y-2">
                  <div className="flex flex-wrap gap-2">
                    <Badge>{doc.source_org}</Badge>
                    <Badge variant="outline">{doc.category}</Badge>
                  </div>
                  <p className="text-sm text-slate-600">{doc.summary}</p>
                  <p className="flex items-center gap-1.5 text-xs text-slate-400"><BookOpen size={12} /> {doc.chunk_count} indexed chunks</p>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
