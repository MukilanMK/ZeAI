import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

const AI_STAGES = [
  { stage: "Speech-to-Text", detail: "Multilingual Whisper transcription, supporting Hindi, Tamil, Telugu, Kannada, Malayalam, Marathi, Bengali, Gujarati, Punjabi, and English." },
  { stage: "Language Detection", detail: "Whisper's detected language for voice, with a text-based fallback for typed queries." },
  { stage: "Intent Classification", detail: "Fast keyword scoring first; an LLM structured fallback resolves ambiguous or regional-language phrasing." },
  { stage: "Entity Recognition", detail: "A domain gazetteer extracts crop, soil, disease, livestock, fertilizer, season, location, and quantities." },
  { stage: "Context Builder", detail: "Combines the farmer's profile, farm, active crops, recommendation history, and cached weather." },
  { stage: "RAG Retrieval", detail: "ChromaDB + multilingual sentence embeddings retrieve cited excerpts from ICAR/TNAU/KVK-style sources." },
  { stage: "Recommendation Engine", detail: "Deterministic rules over structured agricultural knowledge tables decide crop, fertilizer, irrigation, disease, and livestock guidance." },
  { stage: "Sustainability Engine", detail: "Scores the recommendation 0-100 and settles organic / chemical / integrated practice type, transparently." },
  { stage: "LLM Explanation", detail: "Groq-hosted Llama 3 turns the engine's decision into fluent, multilingual, spoken-friendly prose — nothing more." },
  { stage: "Text-to-Speech", detail: "Edge neural voices speak the explanation back in the farmer's language." },
];

export default function About() {
  return (
    <div className="mx-auto max-w-5xl px-6 py-16">
      <div className="mb-12 text-center">
        <Badge variant="accent" className="mb-4">About the Platform</Badge>
        <h1 className="font-heading text-4xl font-bold text-slate-900">Decision Support, Not Chat</h1>
        <p className="mx-auto mt-4 max-w-2xl text-slate-600">
          KrishiVani AI is built on one principle: a recommendation engine decides, and the language
          model only explains. This page walks through exactly how that works, stage by stage.
        </p>
      </div>

      <div className="space-y-4">
        {AI_STAGES.map((s, i) => (
          <Card key={s.stage}>
            <CardContent className="flex gap-4 pt-6">
              <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-primary-600 text-sm font-bold text-white">
                {i + 1}
              </span>
              <div>
                <h3 className="font-heading font-semibold text-slate-900">{s.stage}</h3>
                <p className="mt-1 text-sm text-slate-600">{s.detail}</p>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="mt-12 grid grid-cols-1 gap-6 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Why not just prompt an LLM?</CardTitle>
            <CardDescription>Because a confident hallucination is worse than no answer.</CardDescription>
          </CardHeader>
          <CardContent className="text-sm text-slate-600">
            Fertilizer doses, disease treatments, and irrigation choices carry real financial and
            agronomic consequences. KrishiVani AI's Recommendation Engine computes these
            deterministically from structured knowledge tables and the farmer's live context — the LLM's
            role is strictly limited to turning that decision into natural, spoken language.
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>What "explainable" means here</CardTitle>
            <CardDescription>Every recommendation ships with its own reasoning trace.</CardDescription>
          </CardHeader>
          <CardContent className="text-sm text-slate-600">
            Each recommendation records which rules fired and which inputs drove them — visible in the
            Voice Assistant and Crop Advisory pages — plus citations back to the source knowledge
            documents retrieved for that answer.
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
