import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import {
  Mic, Sprout, CloudSun, TrendingUp, Landmark, PawPrint, BookOpen, LayoutDashboard,
  ArrowRight, Sparkles, Leaf, ShieldCheck, Languages, Brain,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";

const MODULES = [
  { icon: Mic, label: "AI Voice Assistant", desc: "Speak naturally in your language and get grounded answers." },
  { icon: Sprout, label: "My Farm", desc: "Track soil, water source, crop history in one profile." },
  { icon: Landmark, label: "Crop Advisory", desc: "Suitability, sowing, and fertilizer plans backed by rules." },
  { icon: CloudSun, label: "Weather Intelligence", desc: "Live forecasts tied directly into every recommendation." },
  { icon: TrendingUp, label: "Market Prices", desc: "Mandi rates to time your sale for the best return." },
  { icon: Landmark, label: "Government Schemes", desc: "Subsidy, insurance and credit schemes matched to you." },
  { icon: PawPrint, label: "Livestock Advisory", desc: "Feeding, health, and breeding guidance for every animal." },
  { icon: BookOpen, label: "Knowledge Hub", desc: "Cited excerpts from ICAR, TNAU, and KVK sources." },
];

const PIPELINE = [
  "Voice Input", "Speech-to-Text", "Language Detection", "Intent Classification",
  "Entity Recognition", "Context Builder", "RAG Retrieval", "Recommendation Engine",
  "Sustainability Engine", "LLM Explanation", "Text-to-Speech", "Farmer Response",
];

export default function Landing() {
  return (
    <div className="overflow-hidden">
      {/* Hero */}
      <section className="relative mx-auto max-w-7xl px-6 pb-20 pt-16 md:pt-24">
        <motion.div
          initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6 }}
          className="mx-auto max-w-3xl text-center"
        >
          <span className="mx-auto mb-6 inline-flex items-center gap-2 rounded-full bg-primary-100 px-4 py-1.5 text-sm font-semibold text-primary-800">
            <Sparkles size={15} /> Built for ZeAI Hackathon 2026
          </span>
          <h1 className="font-heading text-4xl font-extrabold leading-tight text-slate-900 md:text-6xl">
            Voice of Agriculture — <span className="text-gradient-primary">Intelligent Decisions</span>, Not Chat Replies
          </h1>
          <p className="mx-auto mt-6 max-w-2xl text-lg text-slate-600">
            KrishiVani AI reasons over your crop, soil, weather, and history before it ever speaks —
            grounded in trusted agricultural knowledge, explainable, and multilingual by design.
          </p>
          <div className="mt-8 flex flex-col items-center justify-center gap-3 sm:flex-row">
            <Link to="/register">
              <Button size="lg">
                Get Started Free <ArrowRight size={18} />
              </Button>
            </Link>
            <Link to="/about">
              <Button size="lg" variant="secondary">How It Works</Button>
            </Link>
          </div>
        </motion.div>
      </section>

      {/* Pipeline strip */}
      <section className="mx-auto max-w-7xl px-6 pb-20">
        <Card className="p-6">
          <p className="mb-4 text-center text-sm font-semibold uppercase tracking-wide text-primary-700">
            The Reasoning Pipeline
          </p>
          <div className="flex flex-wrap items-center justify-center gap-2">
            {PIPELINE.map((step, i) => (
              <div key={step} className="flex items-center gap-2">
                <span className="rounded-full border border-primary-200 bg-primary-50 px-3 py-1.5 text-xs font-medium text-primary-800">
                  {step}
                </span>
                {i < PIPELINE.length - 1 && <ArrowRight size={13} className="text-primary-300" />}
              </div>
            ))}
          </div>
        </Card>
      </section>

      {/* Modules grid */}
      <section className="mx-auto max-w-7xl px-6 pb-20">
        <div className="mb-10 text-center">
          <h2 className="font-heading text-3xl font-bold text-slate-900">One Platform, Every Module</h2>
          <p className="mt-2 text-slate-600">Replacing a dozen disconnected apps with one decision-support system.</p>
        </div>
        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
          {MODULES.map((m, i) => (
            <motion.div
              key={m.label}
              initial={{ opacity: 0, y: 16 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }}
              transition={{ duration: 0.4, delay: i * 0.05 }}
            >
              <Card className="h-full transition-transform hover:-translate-y-1">
                <CardHeader>
                  <span className="mb-2 flex h-11 w-11 items-center justify-center rounded-xl bg-primary-600 text-white">
                    <m.icon size={20} />
                  </span>
                  <CardTitle className="text-base">{m.label}</CardTitle>
                  <CardDescription>{m.desc}</CardDescription>
                </CardHeader>
              </Card>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Differentiators */}
      <section className="mx-auto max-w-7xl px-6 pb-24">
        <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
          {[
            { icon: Brain, title: "Decision Engine First", desc: "Rules + agricultural knowledge decide the recommendation. The LLM only explains it — never invents it." },
            { icon: Languages, title: "Voice-First, Multilingual", desc: "Speak in Hindi, Tamil, Telugu, and more — get a spoken answer back in the same language." },
            { icon: ShieldCheck, title: "Explainable & Grounded", desc: "Every answer cites its reasoning trace and source documents, not just a confident guess." },
          ].map((d) => (
            <Card key={d.title} className="glass-dark border-none text-white">
              <CardContent className="pt-6">
                <span className="mb-3 flex h-11 w-11 items-center justify-center rounded-xl bg-white/15">
                  <d.icon size={20} />
                </span>
                <h3 className="mb-2 font-heading text-lg font-semibold">{d.title}</h3>
                <p className="text-sm text-primary-100">{d.desc}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section className="mx-auto max-w-4xl px-6 pb-24 text-center">
        <Card className="p-10">
          <Leaf className="mx-auto mb-4 text-primary-600" size={36} />
          <h2 className="font-heading text-2xl font-bold text-slate-900 md:text-3xl">
            Ready to farm smarter?
          </h2>
          <p className="mx-auto mt-2 max-w-xl text-slate-600">
            Create your farm profile and get your first grounded recommendation in under two minutes.
          </p>
          <Link to="/register" className="mt-6 inline-block">
            <Button size="lg">
              <LayoutDashboard size={18} /> Create Free Account
            </Button>
          </Link>
        </Card>
      </section>
    </div>
  );
}
