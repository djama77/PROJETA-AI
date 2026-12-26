import "./diagnostic.css";

"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

type Project = { id: number; title: string; reference_code: string; stage: string };
type DiagnosticData = {
  items: Array<{ id: number; category: string; title: string; description?: string; source_document?: string; source_locator?: string; verification_status: string }>;
  stakeholders: Array<{ id: number; name: string; stakeholder_type: string; influence: number; position: string }>;
  needs: Array<{ id: number; target_group: string; need: string; priority: number; verification_status: string }>;
};

const emptyData: DiagnosticData = { items: [], stakeholders: [], needs: [] };
const labels: Record<string, string> = { context: "Contexte", problem: "Problème", cause: "Cause", effect: "Conséquence", opportunity: "Opportunité", constraint: "Contrainte" };

export default function DiagnosticPage() {
  const router = useRouter();
  const [projects, setProjects] = useState<Project[]>([]);
  const [projectId, setProjectId] = useState("");
  const [data, setData] = useState<DiagnosticData>(emptyData);
  const [kind, setKind] = useState<"items" | "stakeholders" | "needs">("items");
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [form, setForm] = useState({ category: "problem", title: "", description: "", evidence: "", source_document: "", source_locator: "", name: "", stakeholder_type: "institution", influence: "3", position: "neutral", target_group: "", need: "", justification: "", priority: "3" });

  useEffect(() => {
    fetch("/api/projects/portfolio?limit=200", { cache: "no-store" }).then(async r => {
      if (r.status === 401) { router.replace("/login"); return; }
      const body = await r.json();
      if (!r.ok) throw new Error(body.detail || "Impossible de charger les projets.");
      const list = body.items || [];
      setProjects(list);
      if (list.length) setProjectId(String(list[0].id));
    }).catch(e => setNotice(e instanceof Error ? e.message : "Erreur de chargement."));
  }, [router]);

  useEffect(() => {
    if (!projectId) { setData(emptyData); return; }
    fetch("/api/projects/" + projectId + "/diagnostic", { cache: "no-store" }).then(async r => {
      if (r.status === 401) { router.replace("/login"); return; }
      const body = await r.json();
      if (!r.ok) throw new Error(body.detail || "Impossible de charger le diagnostic.");
      setData(body);
    }).catch(e => setNotice(e instanceof Error ? e.message : "Erreur de chargement."));
  }, [projectId, router]);

  async function save(event: React.FormEvent) {
    event.preventDefault();
    if (!projectId) return;
    setBusy(true); setNotice("");
    try {
      const payload = kind === "items"
        ? { kind, data: { category: form.category, title: form.title, description: form.description, evidence: form.evidence, source_document: form.source_document, source_locator: form.source_locator } }
        : kind === "stakeholders"
        ? { kind, data: { name: form.name, stakeholder_type: form.stakeholder_type, influence: Number(form.influence), position: form.position } }
        : { kind, data: { target_group: form.target_group, need: form.need, justification: form.justification, priority: Number(form.priority) } };
      const response = await fetch("/api/projects/" + projectId + "/diagnostic", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      const result = await response.json().catch(() => ({}));
      if (response.status === 401) { router.replace("/login"); return; }
      if (!response.ok) throw new Error(result.detail || "Enregistrement impossible.");
      const refreshed = await fetch("/api/projects/" + projectId + "/diagnostic", { cache: "no-store" });
      setData(await refreshed.json());
      setForm(current => ({ ...current, title: "", description: "", evidence: "", source_document: "", source_locator: "", name: "", target_group: "", need: "", justification: "" }));
      setNotice("Enregistrement effectué. Les informations restent à vérifier par un responsable du projet.");
    } catch (error) { setNotice(error instanceof Error ? error.message : "Erreur d'enregistrement."); }
    finally { setBusy(false); }
  }

  return <main className="diagnostic-shell">
    <header className="diagnostic-header"><a href="/">← PROJETA AI</a><span>MODULE V3 · CONCEPTION</span></header>
    <section className="diagnostic-wrap">
      <div className="eyebrow">ANALYSE DE LA SITUATION</div>
      <h1>Diagnostic et analyse des besoins</h1>
      <p className="intro">Structurez les constats, les parties prenantes et les besoins en conservant les références des éléments justificatifs.</p>
      <label className="project-select">Projet concerné
        <select value={projectId} onChange={e => setProjectId(e.target.value)}><option value="">Sélectionner un projet</option>{projects.map(p => <option key={p.id} value={p.id}>{p.reference_code} — {p.title}</option>)}</select>
      </label>
      {notice && <div className="diagnostic-notice" role="status">{notice}</div>}
      <div className="diagnostic-stats">
        <article><strong>{data.items.length}</strong><span>Éléments d'analyse</span></article>
        <article><strong>{data.stakeholders.length}</strong><span>Parties prenantes</span></article>
        <article><strong>{data.needs.length}</strong><span>Besoins recensés</span></article>
      </div>
      <div className="diagnostic-grid">
        <form className="diagnostic-form" onSubmit={save}>
          <h2>Ajouter une information</h2>
          <div className="kind-tabs">
            <button type="button" className={kind === "items" ? "selected" : ""} onClick={() => setKind("items")}>Analyse</button>
            <button type="button" className={kind === "stakeholders" ? "selected" : ""} onClick={() => setKind("stakeholders")}>Acteurs</button>
            <button type="button" className={kind === "needs" ? "selected" : ""} onClick={() => setKind("needs")}>Besoins</button>
          </div>
          {kind === "items" ? <>
            <label>Catégorie<select value={form.category} onChange={e => setForm({ ...form, category: e.target.value })}>{Object.entries(labels).map(([k,v]) => <option key={k} value={k}>{v}</option>)}</select></label>
            <label>Titre<input required minLength={3} value={form.title} onChange={e => setForm({ ...form, title: e.target.value })} placeholder="Décrire le constat ou le problème" /></label>
            <label>Description<textarea value={form.description} onChange={e => setForm({ ...form, description: e.target.value })} rows={3} /></label>
            <label>Élément justificatif<textarea value={form.evidence} onChange={e => setForm({ ...form, evidence: e.target.value })} rows={2} placeholder="Donnée, observation ou extrait vérifiable" /></label>
            <div className="two-fields"><label>Document source<input value={form.source_document} onChange={e => setForm({ ...form, source_document: e.target.value })} placeholder="Nom du document" /></label><label>Page / repère<input value={form.source_locator} onChange={e => setForm({ ...form, source_locator: e.target.value })} placeholder="Page 12, tableau 3..." /></label></div>
          </> : kind === "stakeholders" ? <>
            <label>Nom de l'acteur ou de l'institution<input required minLength={2} value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} /></label>
            <label>Type<select value={form.stakeholder_type} onChange={e => setForm({ ...form, stakeholder_type: e.target.value })}><option value="institution">Institution</option><option value="public">Bénéficiaires / public</option><option value="partner">Partenaire</option><option value="technical">Acteur technique</option><option value="financial">Partenaire financier</option><option value="civil_society">Société civile</option></select></label>
            <div className="two-fields"><label>Influence (1 à 5)<select value={form.influence} onChange={e => setForm({ ...form, influence: e.target.value })}>{[1,2,3,4,5].map(n => <option key={n}>{n}</option>)}</select></label><label>Position<select value={form.position} onChange={e => setForm({ ...form, position: e.target.value })}><option value="supportive">Favorable</option><option value="neutral">Neutre</option><option value="reserved">Réservée</option><option value="opposed">Opposée</option></select></label></div>
          </> : <>
            <label>Groupe concerné<input required minLength={2} value={form.target_group} onChange={e => setForm({ ...form, target_group: e.target.value })} /></label>
            <label>Besoin identifié<input required minLength={3} value={form.need} onChange={e => setForm({ ...form, need: e.target.value })} /></label>
            <label>Justification<textarea value={form.justification} onChange={e => setForm({ ...form, justification: e.target.value })} rows={3} /></label>
            <label>Priorité<select value={form.priority} onChange={e => setForm({ ...form, priority: e.target.value })}>{[1,2,3,4,5].map(n => <option key={n}>{n}</option>)}</select></label>
          </>}
          <button className="save-button" disabled={busy || !projectId}>{busy ? "Enregistrement…" : "Enregistrer dans le projet"}</button>
        </form>
        <section className="diagnostic-results">
          <h2>Données du diagnostic</h2>
          <p className="hint">Les éléments sont enregistrés dans la base de données du projet. Leur statut initial est « à vérifier ».</p>
          <h3>Constats et analyse</h3>
          {data.items.length ? data.items.map(item => <article key={item.id}><span className="tag">{labels[item.category] || item.category}</span><strong>{item.title}</strong><p>{item.description || "Aucune description complémentaire."}</p><small>{item.source_document ? item.source_document + (item.source_locator ? " · " + item.source_locator : "") : "Aucune source documentaire renseignée"} · À vérifier</small></article>) : <p className="empty">Aucun élément d'analyse enregistré.</p>}
          <h3>Parties prenantes</h3>
          {data.stakeholders.length ? data.stakeholders.map(s => <article key={s.id}><strong>{s.name}</strong><p>{s.stakeholder_type} · Influence {s.influence}/5 · {s.position}</p></article>) : <p className="empty">Aucun acteur recensé.</p>}
          <h3>Besoins</h3>
          {data.needs.length ? data.needs.map(n => <article key={n.id}><strong>{n.need}</strong><p>{n.target_group} · Priorité {n.priority}/5</p><small>À vérifier</small></article>) : <p className="empty">Aucun besoin enregistré.</p>}
        </section>
      </div>
      <p className="method-note">Règle méthodologique : PROJETA AI conserve la distinction entre faits documentés, observations, hypothèses et informations à confirmer. L'application ne transforme pas une proposition de l'IA en donnée validée.</p>
    </section>
  </main>;
}
