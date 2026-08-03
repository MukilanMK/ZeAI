import { Leaf, User as UserIcon, Volume2 } from "lucide-react";
import { cn } from "@/lib/utils";
import type { ChatMessage } from "@/types";
import { API_BASE_URL } from "@/lib/api";

export function ChatBubble({ message }: { message: ChatMessage }) {
  const isUser = message.role === "user";
  const audioSrc = message.audio_url
    ? `${API_BASE_URL.replace(/\/api\/v1$/, "")}${message.audio_url}`
    : null;

  return (
    <div className={cn("flex items-start gap-3", isUser && "flex-row-reverse")}>
      <span
        className={cn(
          "flex h-9 w-9 shrink-0 items-center justify-center rounded-full text-white",
          isUser ? "bg-accent-500" : "bg-primary-600"
        )}
      >
        {isUser ? <UserIcon size={16} /> : <Leaf size={16} />}
      </span>
      <div className={cn("max-w-[80%] rounded-2xl px-4 py-3 text-sm", isUser ? "bg-accent-500 text-white" : "glass text-slate-800")}>
        <p className="whitespace-pre-wrap leading-relaxed">{isUser ? message.raw_text : message.response_text ?? message.raw_text}</p>
        <div className="mt-1.5 flex items-center gap-2 text-[11px] opacity-70">
          {message.detected_language && <span className="uppercase">{message.detected_language}</span>}
          {message.intent && <span>· {message.intent.replace("_", " ")}</span>}
        </div>
        {audioSrc && (
          <audio controls src={audioSrc} className="mt-2 h-9 w-full max-w-xs">
            <Volume2 size={14} />
          </audio>
        )}
      </div>
    </div>
  );
}
