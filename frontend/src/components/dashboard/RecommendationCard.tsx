import { useState } from "react";
import { ChevronDown, ChevronUp, Leaf, FileText } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { CircularScore } from "@/components/ui/progress";
import { cn, formatDate } from "@/lib/utils";
import type { Recommendation } from "@/types";

const CATEGORY_COLORS: Record<string, "default" | "accent" | "info" | "warning"> = {
  crop: "default", fertilizer: "accent", disease: "warning", irrigation: "info",
  livestock: "accent", sustainability: "default",
};

const PRACTICE_LABEL: Record<string, string> = {
  organic: "Organic", chemical: "Chemical", integrated: "Integrated",
};

export function RecommendationCard({ recommendation, defaultExpanded = false }: { recommendation: Recommendation; defaultExpanded?: boolean }) {
  const [expanded, setExpanded] = useState(defaultExpanded);
  const reasoning = recommendation.reasoning_trace as { rules_fired?: string[]; inputs_used?: Record<string, unknown> };

  return (
    <Card>
      <CardHeader className="flex-row items-start justify-between gap-4 space-y-0">
        <div>
          <div className="mb-2 flex flex-wrap items-center gap-2">
            <Badge variant={CATEGORY_COLORS[recommendation.category] ?? "default"}>{recommendation.category}</Badge>
            <Badge variant="outline">{PRACTICE_LABEL[recommendation.practice_type] ?? recommendation.practice_type}</Badge>
            <span className="text-xs text-slate-400">{formatDate(recommendation.created_at)}</span>
          </div>
          <CardTitle>{recommendation.title}</CardTitle>
        </div>
        <div className="flex flex-col items-center gap-1">
          <CircularScore value={recommendation.sustainability_score} size={64} />
          <span className="text-[10px] font-medium uppercase text-slate-400">Sustainability</span>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        <p className="text-sm leading-relaxed text-slate-700">{recommendation.summary}</p>

        <button
          type="button"
          onClick={() => setExpanded((e) => !e)}
          className="flex items-center gap-1.5 text-xs font-semibold text-primary-700 hover:underline"
        >
          {expanded ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
          Why this recommendation?
        </button>

        {expanded && (
          <div className="space-y-4 rounded-xl bg-primary-50/70 p-4">
            {reasoning?.rules_fired && reasoning.rules_fired.length > 0 && (
              <div>
                <p className="mb-1.5 flex items-center gap-1.5 text-xs font-bold uppercase text-primary-800">
                  <Leaf size={12} /> Rules Applied
                </p>
                <ul className="space-y-1 text-xs text-slate-700">
                  {reasoning.rules_fired.map((r, i) => (
                    <li key={i} className="rounded-lg bg-white/70 px-2.5 py-1.5 font-mono">{r}</li>
                  ))}
                </ul>
              </div>
            )}

            <div className="grid grid-cols-2 gap-3 text-xs text-slate-600 sm:grid-cols-3">
              <div>
                <p className="font-semibold text-slate-800">Confidence</p>
                <p>{Math.round(recommendation.confidence * 100)}%</p>
              </div>
              {recommendation.sustainability_breakdown &&
                Object.entries(recommendation.sustainability_breakdown).slice(0, 5).map(([k, v]) => (
                  <div key={k}>
                    <p className="font-semibold capitalize text-slate-800">{k.replace(/_/g, " ")}</p>
                    <p>+{v}</p>
                  </div>
                ))}
            </div>

            {recommendation.citations && recommendation.citations.length > 0 && (
              <div>
                <p className="mb-1.5 flex items-center gap-1.5 text-xs font-bold uppercase text-primary-800">
                  <FileText size={12} /> Sources
                </p>
                <div className="flex flex-wrap gap-1.5">
                  {recommendation.citations.map((c, i) => (
                    <span key={i} className={cn("rounded-full bg-white px-2.5 py-1 text-[11px] text-slate-600 shadow-sm")}>
                      {c.source_org} — {c.title}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
