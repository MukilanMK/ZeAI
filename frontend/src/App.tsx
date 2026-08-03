import { useEffect } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import { useAuthStore } from "@/store/authStore";
import { getToken } from "@/lib/api";
import { FullPageSpinner } from "@/components/ui/spinner";

import PublicLayout from "@/components/layout/PublicLayout";
import AppLayout from "@/components/layout/AppLayout";

import Landing from "@/pages/Landing";
import About from "@/pages/About";
import Login from "@/pages/Login";
import Register from "@/pages/Register";
import Dashboard from "@/pages/Dashboard";
import VoiceAssistant from "@/pages/VoiceAssistant";
import MyFarm from "@/pages/MyFarm";
import CropAdvisory from "@/pages/CropAdvisory";
import Weather from "@/pages/Weather";
import MarketPrices from "@/pages/MarketPrices";
import GovernmentSchemes from "@/pages/GovernmentSchemes";
import Livestock from "@/pages/Livestock";
import KnowledgeHub from "@/pages/KnowledgeHub";
import Notifications from "@/pages/Notifications";
import Profile from "@/pages/Profile";
import AdminDashboard from "@/pages/AdminDashboard";
import NotFound from "@/pages/NotFound";

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated, isLoading } = useAuthStore();
  if (isLoading) return <FullPageSpinner />;
  if (!isAuthenticated) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

function AdminRoute({ children }: { children: React.ReactNode }) {
  const { user, isLoading } = useAuthStore();
  if (isLoading) return <FullPageSpinner />;
  if (!user || user.role !== "admin") return <Navigate to="/dashboard" replace />;
  return <>{children}</>;
}

export default function App() {
  const fetchMe = useAuthStore((s) => s.fetchMe);
  const isLoading = useAuthStore((s) => s.isLoading);

  useEffect(() => {
    if (getToken()) {
      fetchMe();
    } else {
      useAuthStore.setState({ isLoading: false });
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  if (isLoading) return <FullPageSpinner />;

  return (
    <Routes>
      <Route element={<PublicLayout />}>
        <Route path="/" element={<Landing />} />
        <Route path="/about" element={<About />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
      </Route>

      <Route
        element={
          <ProtectedRoute>
            <AppLayout />
          </ProtectedRoute>
        }
      >
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/assistant" element={<VoiceAssistant />} />
        <Route path="/my-farm" element={<MyFarm />} />
        <Route path="/crop-advisory" element={<CropAdvisory />} />
        <Route path="/weather" element={<Weather />} />
        <Route path="/market" element={<MarketPrices />} />
        <Route path="/schemes" element={<GovernmentSchemes />} />
        <Route path="/livestock" element={<Livestock />} />
        <Route path="/knowledge" element={<KnowledgeHub />} />
        <Route path="/notifications" element={<Notifications />} />
        <Route path="/profile" element={<Profile />} />
        <Route
          path="/admin"
          element={
            <AdminRoute>
              <AdminDashboard />
            </AdminRoute>
          }
        />
      </Route>

      <Route path="*" element={<NotFound />} />
    </Routes>
  );
}
