"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { getToken } from "@/features/authentication/token";

export default function Home() {
  const router = useRouter();

  useEffect(() => {
    router.replace(getToken() ? "/dashboard" : "/login");
  }, [router]);

  return (
    <main className="page-center">
      <div className="spinner" aria-label="Loading" />
    </main>
  );
}
