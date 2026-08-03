import { Mic, Square } from "lucide-react";
import { cn } from "@/lib/utils";

export function MicButton({
  isRecording, disabled, onClick,
}: { isRecording: boolean; disabled?: boolean; onClick: () => void }) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      aria-label={isRecording ? "Stop recording" : "Start recording"}
      className={cn(
        "relative flex h-16 w-16 shrink-0 items-center justify-center rounded-full text-white shadow-lg transition-all duration-200 disabled:opacity-50",
        isRecording ? "bg-rose-600 hover:bg-rose-700" : "bg-primary-600 hover:bg-primary-700"
      )}
    >
      {isRecording && (
        <>
          <span className="absolute inset-0 animate-ping rounded-full bg-rose-500/50" />
          <span className="absolute -inset-2 animate-pulse rounded-full border-2 border-rose-300/60" />
        </>
      )}
      {isRecording ? <Square size={22} /> : <Mic size={24} />}
    </button>
  );
}
