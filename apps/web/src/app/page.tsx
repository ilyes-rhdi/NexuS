"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

import { RouteFallback } from "@/components/route-fallback";
import { useAuth } from "@/lib/auth-context";

export default function HomePage() {
  const router = useRouter();
  const { user, loading } = useAuth();

  useEffect(() => {
    if (!loading) {
      router.replace(user ? "/dashboard" : "/landing");
    }
  }, [loading, router, user]);

  return (
    <RouteFallback
      eyebrow="The Clinical Atelier"
      title="Preparing your workspace"
      description="We are checking your session and opening the right entry point for your learning workspace."
    />
  );
}
