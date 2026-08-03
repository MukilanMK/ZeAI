import { useEffect, useRef, useState } from "react";
import { Send, Sprout } from "lucide-react";
import { api } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input, Select } from "@/components/ui/input";
import { Card, CardContent } from "@/components/ui/card";
import { Spinner } from "@/components/ui/spinner";
import { MicButton } from "@/components/voice/MicButton";
import { ChatBubble } from "@/components/voice/ChatBubble";
import { PipelineTrace } from "@/components/voice/PipelineTrace";
import { RecommendationCard } from "@/components/dashboard/RecommendationCard";
import { useVoiceRecorder } from "@/hooks/useVoiceRecorder";
import type { AssistantReply, ChatMessage, Farm } from "@/types";

const SUGGESTIONS = [
  "What crop should I grow this season?",
  "My cotton leaves are curling, what should I do?",
  "How much fertilizer does wheat need?",
  "Which government scheme can help me buy a drip system?",
];

export default function VoiceAssistant() {
  const [farms, setFarms] = useState<Farm[]>([]);
  const [farmId, setFarmId] = useState<string>("");
  const [sessionId, setSessionId] = useState<string | undefined>();
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [textInput, setTextInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [latest, setLatest] = useState<AssistantReply | null>(null);
  const [micError, setMicError] = useState<string | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);
  const recorder = useVoiceRecorder();

  useEffect(() => {
    api.get("/farms").then(({ data }) => {
      setFarms(data);
      if (data.length) setFarmId(data[0].id);
    }).catch(() => {});
  }, []);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, loading]);

  async function refreshMessages(sid: string) {
    const { data } = await api.get<ChatMessage[]>(`/assistant/sessions/${sid}/messages`);
    setMessages(data);
  }

  async function handleReply(promise: Promise<{ data: AssistantReply }>) {
    setLoading(true);
    try {
      const { data } = await promise;
      setSessionId(data.session_id);
      setLatest(data);
      await refreshMessages(data.session_id);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }

  function sendText(text: string) {
    if (!text.trim() || loading) return;
    setTextInput("");
    handleReply(api.post("/assistant/text", { session_id: sessionId, text, farm_id: farmId || undefined }));
  }

  async function toggleRecording() {
    setMicError(null);
    if (recorder.isRecording) {
      const blob = await recorder.stop();
      if (!blob) return;
      const formData = new FormData();
      formData.append("audio", blob, "voice.webm");
      if (sessionId) formData.append("session_id", sessionId);
      if (farmId) formData.append("farm_id", farmId);
      handleReply(api.post("/assistant/voice", formData, { headers: { "Content-Type": "multipart/form-data" } }));
    } else {
      await recorder.start();
      if (recorder.error) setMicError(recorder.error);
    }
  }

  return (
    <div className="grid grid-cols-1 gap-6 lg:grid-cols-[1fr_360px]">
      <Card className="flex h-[calc(100vh-8rem)] flex-col">
        <div className="flex items-center justify-between gap-3 border-b border-primary-100 p-4">
          <div>
            <h1 className="font-heading text-lg font-bold text-slate-900">AI Voice Assistant</h1>
            <p className="text-xs text-slate-500">Ask by voice or text — grounded in your farm's context</p>
          </div>
          {farms.length > 0 && (
            <div className="flex items-center gap-2">
              <Sprout size={16} className="text-primary-600" />
              <Select value={farmId} onChange={(e) => setFarmId(e.target.value)} className="h-9 w-40 text-xs">
                {farms.map((f) => <option key={f.id} value={f.id}>{f.name}</option>)}
              </Select>
            </div>
          )}
        </div>

        <div ref={scrollRef} className="scrollbar-thin flex-1 space-y-4 overflow-y-auto p-5">
          {messages.length === 0 && (
            <div className="flex h-full flex-col items-center justify-center gap-4 text-center">
              <p className="text-sm text-slate-500">Try asking:</p>
              <div className="flex flex-wrap justify-center gap-2">
                {SUGGESTIONS.map((s) => (
                  <button
                    key={s}
                    onClick={() => sendText(s)}
                    className="rounded-full border border-primary-200 bg-primary-50 px-3.5 py-1.5 text-xs font-medium text-primary-800 hover:bg-primary-100"
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>
          )}
          {messages.map((m) => <ChatBubble key={m.id} message={m} />)}
          {loading && (
            <div className="flex items-center gap-2 text-sm text-slate-400">
              <Spinner size={16} /> Thinking through the recommendation...
            </div>
          )}
        </div>

        <div className="border-t border-primary-100 p-4">
          {micError && <p className="mb-2 text-xs font-medium text-rose-600">{micError}</p>}
          <form
            onSubmit={(e) => { e.preventDefault(); sendText(textInput); }}
            className="flex items-center gap-3"
          >
            <MicButton isRecording={recorder.isRecording} disabled={loading} onClick={toggleRecording} />
            <Input
              value={textInput}
              onChange={(e) => setTextInput(e.target.value)}
              placeholder={recorder.isRecording ? "Listening... tap to stop" : "Type your question, or use the mic..."}
              disabled={recorder.isRecording || loading}
            />
            <Button type="submit" size="icon" disabled={loading || !textInput.trim()}>
              <Send size={16} />
            </Button>
          </form>
        </div>
      </Card>

      <div className="space-y-5">
        {latest?.recommendation ? (
          <RecommendationCard recommendation={latest.recommendation} defaultExpanded />
        ) : (
          <Card>
            <CardContent className="py-8 text-center text-sm text-slate-500">
              Your latest recommendation and its reasoning will appear here.
            </CardContent>
          </Card>
        )}
        {latest?.pipeline_trace && <PipelineTrace steps={latest.pipeline_trace.steps} />}
      </div>
    </div>
  );
}
