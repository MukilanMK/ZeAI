import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Bell, LogOut, Menu } from "lucide-react";
import { api } from "@/lib/api";
import { useAuthStore } from "@/store/authStore";
import { Button } from "@/components/ui/button";

export default function Topbar({ onMenuClick }: { onMenuClick: () => void }) {
  const { user, logout } = useAuthStore();
  const navigate = useNavigate();
  const [unread, setUnread] = useState(0);

  useEffect(() => {
    api
      .get("/notifications", { params: { unread_only: true } })
      .then(({ data }) => setUnread(data.length))
      .catch(() => setUnread(0));
  }, []);

  return (
    <header className="sticky top-0 z-30 flex items-center justify-between border-b border-primary-100 bg-white/70 px-6 py-3.5 backdrop-blur-xl">
      <div className="flex items-center gap-3">
        <button className="lg:hidden" onClick={onMenuClick} aria-label="Open menu">
          <Menu size={22} />
        </button>
        <div>
          <p className="text-sm text-slate-500">Welcome back,</p>
          <p className="font-heading font-semibold text-slate-900">{user?.full_name ?? "Farmer"}</p>
        </div>
      </div>

      <div className="flex items-center gap-3">
        <Link to="/notifications" className="relative rounded-xl p-2.5 hover:bg-primary-50">
          <Bell size={20} className="text-slate-600" />
          {unread > 0 && (
            <span className="absolute right-1.5 top-1.5 flex h-4 w-4 items-center justify-center rounded-full bg-rose-500 text-[10px] font-bold text-white">
              {unread > 9 ? "9+" : unread}
            </span>
          )}
        </Link>
        <Button
          variant="ghost"
          size="sm"
          onClick={() => {
            logout();
            navigate("/login");
          }}
        >
          <LogOut size={16} /> Logout
        </Button>
      </div>
    </header>
  );
}
