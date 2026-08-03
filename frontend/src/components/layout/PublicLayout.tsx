import { Link, Outlet, useLocation } from "react-router-dom";
import { Leaf, Menu, X } from "lucide-react";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { useAuthStore } from "@/store/authStore";

const NAV_LINKS = [
  { to: "/", label: "Home" },
  { to: "/about", label: "About" },
];

export default function PublicLayout() {
  const location = useLocation();
  const { isAuthenticated } = useAuthStore();
  const [open, setOpen] = useState(false);

  return (
    <div className="flex min-h-screen flex-col">
      <header className="sticky top-0 z-40 glass">
        <nav className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <Link to="/" className="flex items-center gap-2 font-heading text-xl font-bold text-primary-800">
            <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-primary-600 text-white">
              <Leaf size={20} />
            </span>
            KrishiVani <span className="text-accent-600">AI</span>
          </Link>

          <div className="hidden items-center gap-8 md:flex">
            {NAV_LINKS.map((link) => (
              <Link
                key={link.to}
                to={link.to}
                className={`text-sm font-medium transition-colors hover:text-primary-700 ${
                  location.pathname === link.to ? "text-primary-700" : "text-slate-600"
                }`}
              >
                {link.label}
              </Link>
            ))}
          </div>

          <div className="hidden items-center gap-3 md:flex">
            {isAuthenticated ? (
              <Link to="/dashboard">
                <Button>Go to Dashboard</Button>
              </Link>
            ) : (
              <>
                <Link to="/login">
                  <Button variant="ghost">Login</Button>
                </Link>
                <Link to="/register">
                  <Button>Get Started</Button>
                </Link>
              </>
            )}
          </div>

          <button className="md:hidden" onClick={() => setOpen((o) => !o)} aria-label="Toggle menu">
            {open ? <X /> : <Menu />}
          </button>
        </nav>

        {open && (
          <div className="flex flex-col gap-3 border-t border-white/60 px-6 py-4 md:hidden">
            {NAV_LINKS.map((link) => (
              <Link key={link.to} to={link.to} onClick={() => setOpen(false)} className="text-sm font-medium text-slate-700">
                {link.label}
              </Link>
            ))}
            <Link to={isAuthenticated ? "/dashboard" : "/login"} onClick={() => setOpen(false)}>
              <Button className="w-full">{isAuthenticated ? "Dashboard" : "Login"}</Button>
            </Link>
          </div>
        )}
      </header>

      <main className="flex-1">
        <Outlet />
      </main>

      <footer className="border-t border-primary-100 bg-white/60 py-8">
        <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-4 px-6 text-sm text-slate-500 md:flex-row">
          <p>© {new Date().getFullYear()} KrishiVani AI — Built for ZeAI Hackathon 2026.</p>
          <div className="flex gap-6">
            <Link to="/about" className="hover:text-primary-700">About</Link>
            <a href="#" className="hover:text-primary-700">Privacy</a>
            <a href="#" className="hover:text-primary-700">Contact</a>
          </div>
        </div>
      </footer>
    </div>
  );
}
