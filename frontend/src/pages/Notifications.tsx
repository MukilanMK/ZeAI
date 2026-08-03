import { useEffect, useState } from "react";
import { Bell, CheckCheck, AlertTriangle, Info, AlertCircle } from "lucide-react";
import { api } from "@/lib/api";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Spinner } from "@/components/ui/spinner";
import { formatDate } from "@/lib/utils";
import type { NotificationItem } from "@/types";

const SEVERITY_ICON = { info: Info, warning: AlertTriangle, critical: AlertCircle };
const SEVERITY_COLOR = { info: "text-sky-600 bg-sky-50", warning: "text-amber-600 bg-amber-50", critical: "text-rose-600 bg-rose-50" };

export default function Notifications() {
  const [items, setItems] = useState<NotificationItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    load();
  }, []);

  async function load() {
    setLoading(true);
    const { data } = await api.get<NotificationItem[]>("/notifications");
    setItems(data);
    setLoading(false);
  }

  async function markRead(id: string) {
    await api.patch(`/notifications/${id}/read`);
    setItems((its) => its.map((i) => (i.id === id ? { ...i, is_read: true } : i)));
  }

  async function markAllRead() {
    await api.post("/notifications/read-all");
    setItems((its) => its.map((i) => ({ ...i, is_read: true })));
  }

  const unreadCount = items.filter((i) => !i.is_read).length;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-heading text-2xl font-bold text-slate-900">Notifications</h1>
          <p className="text-sm text-slate-500">{unreadCount} unread</p>
        </div>
        {unreadCount > 0 && (
          <Button variant="secondary" size="sm" onClick={markAllRead}><CheckCheck size={15} /> Mark all read</Button>
        )}
      </div>

      {loading ? (
        <div className="flex h-48 items-center justify-center"><Spinner size={26} /></div>
      ) : items.length === 0 ? (
        <Card><CardContent className="flex flex-col items-center gap-2 py-12 text-center text-sm text-slate-500"><Bell size={28} className="text-slate-300" />No notifications yet.</CardContent></Card>
      ) : (
        <div className="space-y-2">
          {items.map((item) => {
            const Icon = SEVERITY_ICON[item.severity];
            return (
              <Card key={item.id} className={item.is_read ? "opacity-70" : ""}>
                <CardContent className="flex items-start gap-3 pt-5">
                  <span className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-full ${SEVERITY_COLOR[item.severity]}`}>
                    <Icon size={16} />
                  </span>
                  <div className="flex-1">
                    <div className="flex items-center justify-between gap-2">
                      <p className="font-semibold text-slate-800">{item.title}</p>
                      {!item.is_read && (
                        <button onClick={() => markRead(item.id)} className="text-xs font-semibold text-primary-700 hover:underline">
                          Mark read
                        </button>
                      )}
                    </div>
                    <p className="mt-0.5 text-sm text-slate-600">{item.message}</p>
                    <p className="mt-1 text-[11px] text-slate-400">{formatDate(item.created_at)} · {item.category.replace("_", " ")}</p>
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
}
