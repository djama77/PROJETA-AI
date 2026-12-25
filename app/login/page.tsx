"use client";

import { FormEvent, Suspense, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";

function LoginForm() {
  const router = useRouter();
  const search = useSearchParams();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setBusy(true);
    try {
      const response = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        setError(data.detail || "Connexion impossible. Vérifiez vos identifiants.");
        return;
      }
      const requested = search.get("next") || "/";
      const destination = requested.startsWith("/") && !requested.startsWith("//") ? requested : "/";
      router.replace(destination);
      router.refresh();
    } catch {
      setError("Impossible de joindre le service de connexion.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="login-shell">
      <section className="login-card">
        <a className="brand login-brand" href="/"><span className="brand-mark">P</span><span><strong>PROJETA<span className="brand-ai"> AI</span></strong><small>PROJECT WORKSPACE</small></span></a>
        <div className="eyebrow">ESPACE SÉCURISÉ</div>
        <h1>Bienvenue sur PROJETA AI</h1>
        <p className="login-intro">Connectez-vous avec le compte fourni par l'administrateur de votre organisation.</p>
        <form onSubmit={submit} className="login-form">
          <label>Adresse électronique<input type="email" autoComplete="username" required value={email} onChange={event => setEmail(event.target.value)} placeholder="nom@organisation.org" /></label>
          <label>Mot de passe<input type="password" autoComplete="current-password" required value={password} onChange={event => setPassword(event.target.value)} placeholder="Votre mot de passe" /></label>
          {error && <p className="login-error" role="alert">{error}</p>}
          <button className="primary-button login-submit" type="submit" disabled={busy}>{busy ? "Connexion..." : "Se connecter"}</button>
        </form>
        <p className="login-help">Vous n'avez pas encore de compte ? Contactez l'administrateur de votre organisation. La création publique de comptes n'est pas activée.</p>
        <div className="login-footer">PROJETA AI · Accès protégé</div>
      </section>
    </main>
  );
}

export default function LoginPage() {
  return <Suspense fallback={<main className="login-shell"><div className="login-card">Chargement…</div></main>}><LoginForm /></Suspense>;
}
