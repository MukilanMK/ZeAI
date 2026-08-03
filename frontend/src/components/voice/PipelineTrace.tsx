import { useState } from "react";
import { ChevronRight, Workflow } from "lucide-react";
import { cn } from "@/lib/utils";

interface Step {
  stage: string;
  output: unknown;
  confidence?: number;
  language?: string;
}

const STAGE_LABELS: Record<string, string> = {
  stt: "Speech-to-Text", language_detection: "Language Detection", intent_classification: "Intent Classification",
  entity_recognition: "Entity Recognition", context_builder: "Context Builder", rag_retrieval: "RAG Retrieval",
  recommendation_engine: "Recommendation Engine", sustainability_engine: "Sustainability Engine",
  llm_explanation: "LLM Explanation", tts: "Text-to-Speech",
};

export function PipelineTrace({ steps }: { steps: Step[] }) {
  const [openIndex, setOpenIndex] = useState<number | null>(null);

  if (!steps?.length) return null;

  return (
    <div className="rounded-2xl border border-primary-100 bg-white/70 p-4">
      <p className="mb-3 flex items-center gap-1.5 text-xs font-bold uppercase tracking-wide text-primary-800">
        <Workflow size={13} /> AI Pipeline Trace
      </p>
      <div className="space-y-1.5">
        {steps.map((step, i) => (
          <div key={i} className="rounded-lg bg-primary-50/60">
            <button
              type="button"
              onClick={() => setOpenIndex(openIndex === i ? null : i)}
              className="flex w-full items-center justify-between gap-2 px-3 py-2 text-left"
            >
              <span className="flex items-center gap-2 text-xs font-medium text-slate-700">
                <ChevronRight size={12} className={cn("transition-transform", openIndex === i && "rotate-90")} />
                {STAGE_LABELS[step.stage] ?? step.stage}
              </span>
              {step.confidence !== undefined && (
                <span className="text-[10px] text-slate-400">{Math.round(step.confidence * 100)}% conf.</span>
              )}
            </button>
            {openIndex === i && (
              <pre className="scrollbar-thin max-h-40 overflow-auto rounded-b-lg bg-slate-900 px-3 py-2 text-[10px] text-primary-200">
                {typeof step.output === "string" ? step.output : JSON.stringify(step.output, null, 2)}
              </pre>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
