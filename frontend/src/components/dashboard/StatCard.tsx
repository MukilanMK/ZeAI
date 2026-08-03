import type { LucideIcon } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { cn } from "@/lib/utils";

export function StatCard({
  icon: Icon, label, value, sub, accent = "primary",
}: { icon: LucideIcon; label: string; value: string | number; sub?: string; accent?: "primary" | "accent" }) {
  return (
    <Card>
      <CardContent className="flex items-center gap-4 pt-6">
        <span
          className={cn(
            "flex h-12 w-12 shrink-0 items-center justify-center rounded-xl text-white",
            accent === "primary" ? "bg-primary-600" : "bg-accent-500"
          )}
        >
          <Icon size={22} />
        </span>
        <div>
          <p className="text-2xl font-bold text-slate-900">{value}</p>
          <p className="text-xs font-medium text-slate-500">{label}</p>
          {sub && <p className="text-[11px] text-slate-400">{sub}</p>}
        </div>
      </CardContent>
    </Card>
  );
}
