import { NavLink } from "react-router-dom";
import {
  LayoutDashboard, Mic, Sprout, Wheat, CloudSun, TrendingUp, Landmark,
  PawPrint, BookOpen, Bell, User, ShieldCheck, Leaf, X,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useAuthStore } from "@/store/authStore";

const NAV_ITEMS = [
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { to: "/assistant", label: "Voice Assistant", icon: Mic },
  { to: "/my-farm", label: "My Farm", icon: Sprout },
  { to: "/crop-advisory", label: "Crop Advisory", icon: Wheat },
  { to: "/weather", label: "Weather", icon: CloudSun },
  { to: "/market", label: "Market Prices", icon: TrendingUp },
  { to: "/schemes", label: "Govt. Schemes", icon: Landmark },
  { to: "/livestock", label: "Livestock", icon: PawPrint },
  { to: "/knowledge", label: "Knowledge Hub", icon: BookOpen },
  { to: "/notifications", label: "Notifications", icon: Bell },
  { to: "/profile", label: "Profile", icon: User },
];

export default function Sidebar({ mobileOpen, onClose }: { mobileOpen: boolean; onClose: () => void }) {
  const user = useAuthStore((s) => s.user);

  const items = user?.role === "admin"
    ? [...NAV_ITEMS, { to: "/admin", label: "Admin", icon: ShieldCheck }]
    : NAV_ITEMS;

  return (
    <>
      {mobileOpen && (
        <div className="fixed inset-0 z-40 bg-black/30 backdrop-blur-sm lg:hidden" onClick={onClose} />
      )}
      <aside
        className={cn(
          "fixed inset-y-0 left-0 z-50 flex w-64 flex-col border-r border-primary-100 bg-white/90 backdrop-blur-xl transition-transform lg:sticky lg:top-0 lg:h-screen lg:translate-x-0",
          mobileOpen ? "translate-x-0" : "-translate-x-full"
        )}
      >
        <div className="flex items-center justify-between px-5 py-5">
          <div className="flex items-center gap-2 font-heading text-lg font-bold text-primary-800">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary-600 text-white">
              <Leaf size={17} />
            </span>
            KrishiVani
          </div>
          <button className="lg:hidden" onClick={onClose}><X size={20} /></button>
        </div>

        <nav className="flex-1 space-y-1 overflow-y-auto px-3 pb-4 scrollbar-thin">
          {items.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              onClick={onClose}
              className={({ isActive }) =>
                cn(
                  "flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition-colors",
                  isActive
                    ? "bg-primary-600 text-white shadow-sm"
                    : "text-slate-600 hover:bg-primary-50 hover:text-primary-800"
                )
              }
            >
              <Icon size={18} />
              {label}
            </NavLink>
          ))}
        </nav>

        <div className="border-t border-primary-100 p-4 text-xs text-slate-400">
          KrishiVani AI · ZeAI Hackathon 2026
        </div>
      </aside>
    </>
  );
}
