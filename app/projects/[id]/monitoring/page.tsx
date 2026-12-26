"use client";

import { FormEvent, useCallback, useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";

type Observation = { id: number; period_start: string; period_end: string; value: string; source_reference: string; comment?: string | null; verification_status: string };
type Indicator = { id: number; code: string; name: string; definition: string; unit: string; baseline?: string | null; target: string; direction: string; frequency: string; verification_source: string; disaggregation?: string | null; status: string; latest_verified_value?: string | null; latest_verified_period?: string | null; progress_percent?: string | null; observations: Observation[] };
type Result = { id: number; title: string };
type Logframe = { id: number; level: string; narrative: string };
type Data = { indicators: Indicator[]; summary: { total: number; validated: number; observations_pending: number; observations_verified: number } };

const field = { width: "100%", border: "1px solid #dfe5ef", borderRadius: 9, padding: "10px 11px", background: "#fff", color: "#17243a", font: "inherit", boxSizing: "border-box" as const };
const label = { display: "grid", gap: 6, fontSize: 13, color: "#46536a", fontWeight: 600 as const };
const card = { background: "#fff", border: "1px solid #e6eaf1", borderRadius: 15, padding: 20, marginBottom: 18 };
const primary = { border: 0, borderRadius: 9, background: "#6857df", color: "#fff", padding: "10px 15px", fontWeight: 700, cursor: "pointer" as const };

export default function MonitoringPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const id = params.id;
  const [projectTitle, setProjectTitle] = useState("Projet");
  const [data, setData] = useState<Data>({ indicators: [], summary: { total: 0, validated: 0, observations_pending: 0, observations_verified: 0 } });
  const [results, setResults] = useState<Result[]>([]);
  const [logframe, setLogframe] = useState<Logframe[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [busyId, setBusyId] = useState<number | null>(null);
  const [notice, setNotice] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [indicator, setIndicator] = useState({ code: "", name: "", definition: "", unit: "nombre", baseline: "", target: "", direction: "increase", frequency: "quarterly", verification_source: "", disaggregation: "", result_id: "", logframe_entry_id: "" });
  const [selectedIndicatorId, setSelectedIndicatorId] = useState("");
  const [observation, setObservation] = useState({ period_start: new Date().toISOString().slice(0, 10), period_end: new Date().toISOString().slice(0, 10), value: "", source_reference: "", comment: "" });

  const load = useCallback(async () => {
    try {
      const [monitorRes, resultsRes, logframeRes, portfolioRes] = await Promise.all([
        fetch(`/api/projects/${id}/monitoring`, { cache: "no-store" }),
        fetch(`/api/projects/${id}/results`, { cache: "no-store" }),
        fetch(`/api/projects/${id}/logframe`, { cache: "no-store" }),
        fetch("/api/projects/portfolio?limit=200", { cache: "no-store" })
      ]);
      if ([monitorRes.status, resultsRes.status, logframeRes.status, portfolioRes.status].includes(401)) { router.replace("/login"); return; }
      const [monitor, resultData, logframeData, portfolio] = await Promise.all([monitorRes.json(), resultsRes.json(), logframeRes.json(), portfolioRes.json()]);
      for (const [res, value] of [[monitorRes, monitor], [resultsRes, resultData], [logframeRes, logframeData], [portfolioRes, portfolio]] as const) if (!res.ok) throw new Error(value?.detail || "Chargement impossible.");
      const projects = Array.isArray(portfolio) ? portfolio : (portfolio.items || []);
      const project = projects.find((item: { id: number }) => item.id === Number(id));
      if (!project) throw new Error("Projet introuvable dans votre organisation.");
      setProjectTitle(project.title);
      setData(monitor);
      setResults(resultData);
      setLogframe(logframeData);
      if (!selectedIndicatorId && monitor.indicators?.length) setSelectedIndicatorId(String(monitor.indicators[0].id));
    } catch (error) { setNotice(error instanceof Error ? error.message : "Erreur de chargement."); }
    finally { setLoading(false); }
  }, [id, router, selectedIndicatorId]);

  useEffect(() => { load(); }, [load]);

  async function submitIndicator(event: FormEvent) {
    event.preventDefault(); setSaving(true); setNotice("");
    try {
      const payload = { kind: "indicator", ...indicator, baseline: indicator.baseline === "" ? null : indicator.baseline, target: indicator.target, result_id: indicator.result_id ? Number(indicator.result_id) : null, logframe_entry_id: indicator.logframe_entry_id ? Number(indicator.logframe_entry_id) : null, disaggregation: indicator.disaggregation || null };
      const response = await fetch(`/api/projects/${id}/monitoring`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail || "Création de l'indicateur impossible.");
      setIndicator({ code: "", name: "", definition: "", unit: "nombre", baseline: "", target: "", direction: "increase", frequency: "quarterly", verification_source: "", disaggregation: "", result_id: "", logframe_entry_id: "" });
      setShowForm(false); await load(); setNotice("Indicateur enregistré en brouillon. Une validation humaine est nécessaire avant les observations.");
    } catch (error) { setNotice(error instanceof Error ? error.message : "Erreur d'enregistrement."); }
    finally { setSaving(false); }
  }

  async function submitObservation(event: FormEvent) {
    event.preventDefault(); setSaving(true); setNotice("");
    try {
      const response = await fetch(`/api/projects/${id}/monitoring`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ kind: "observation", indicator_id: Number(selectedIndicatorId), ...observation }) });
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail || "Enregistrement de l'observation impossible.");
      setObservation({ period_start: new Date().toISOString().slice(0, 10), period_end: new Date().toISOString().slice(0, 10), value: "", source_reference: "", comment: "" });
      await load(); setNotice("Valeur enregistrée comme non vérifiée. Elle ne contribue pas encore au progrès validé.");
    } catch (error) { setNotice(error instanceof Error ? error.message : "Erreur d'enregistrement."); }
    finally { setSaving(false); }
  }

  async function postAction(url: string, body?: object) {
    setBusyId(Number(url.match(/\/(\d+)\//)?.[1] || 0)); setNotice("");
    try {
      const response = await fetch(url, { method: "POST", headers: body ? { "Content-Type": "application/json" } : undefined, body: body ? JSON.stringify(body) : undefined });
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail || "Opération impossible.");
      await load(); setNotice("Opération effectuée avec succès.");
    } catch (error) { setNotice(error instanceof Error ? error.message : "Erreur."); }
    finally { setBusyId(null); }
  }

  if (loading) return <main style={{ padding: 32, fontFamily: "Arial" }}>Chargement du suivi-évaluation…</main>;
  const selected = data.indicators.find(item => item.id === Number(selectedIndicatorId));

  return <main style={{ minHeight: "100vh", background: "#f5f7fb", color: "#172033", padding: "28px clamp(16px,4vw,56px)", fontFamily: "Arial, sans-serif" }}>
    <div style={{ maxWidth: 1180, margin: "0 auto" }}>
      <button onClick={() => router.push("/")} style={{ border: 0, background: "transparent", color: "#6555ce", cursor: "pointer", fontWeight: 700, marginBottom: 14 }}>← Portefeuille</button>
      <div style={{ marginBottom: 22 }}><div style={{ color: "#78849a", fontSize: 11, letterSpacing: 1.2, fontWeight: 700 }}>PILOTAGE ET REDEVABILITÉ</div><h1 style={{ margin: "7px 0" }}>Suivi-évaluation</h1><p style={{ color: "#66738a", margin: 0 }}>{projectTitle} · Indicateurs, réalisations et vérification des données</p></div>
      {notice && <div role="status" style={{ background: "#eef2ff", borderRadius: 9, padding: 12, marginBottom: 16, color: "#33417a" }}>{notice}</div>}
      <section style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(180px,1fr))", gap: 12, marginBottom: 18 }}>
        {[
          ["Indicateurs", data.summary.total],
          ["Indicateurs validés", data.summary.validated],
          ["Observations à vérifier", data.summary.observations_pending],
          ["Observations vérifiées", data.summary.observations_verified]
        ].map(([title, value]) => <article key={String(title)} style={{ ...card, margin: 0 }}><div style={{ color: "#718096", fontSize: 12 }}>{title}</div><strong style={{ display: "block", fontSize: 26, marginTop: 7 }}>{value}</strong></article>)}
      </section>

      <section style={card}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12, flexWrap: "wrap" }}><div><h2 style={{ margin: 0 }}>Référentiel des indicateurs</h2><p style={{ color: "#718096", fontSize: 13 }}>Chaque indicateur doit préciser sa définition, sa cible, sa fréquence et sa source de vérification.</p></div><button onClick={() => setShowForm(!showForm)} style={primary}>{showForm ? "Fermer" : "+ Nouvel indicateur"}</button></div>
        {showForm && <form onSubmit={submitIndicator} style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(210px,1fr))", gap: 12, padding: 16, background: "#f8f9fc", borderRadius: 12 }}>
          <label style={label}>Code<input required value={indicator.code} onChange={e => setIndicator({ ...indicator, code: e.target.value })} style={field} placeholder="IND-001" /></label>
          <label style={label}>Intitulé<input required value={indicator.name} onChange={e => setIndicator({ ...indicator, name: e.target.value })} style={field} /></label>
          <label style={label}>Unité de mesure<input required value={indicator.unit} onChange={e => setIndicator({ ...indicator, unit: e.target.value })} style={field} placeholder="personnes, %, DJF..." /></label>
          <label style={label}>Valeur de référence<input type="number" step="0.0001" value={indicator.baseline} onChange={e => setIndicator({ ...indicator, baseline: e.target.value })} style={field} /></label>
          <label style={label}>Cible<input required type="number" step="0.0001" value={indicator.target} onChange={e => setIndicator({ ...indicator, target: e.target.value })} style={field} /></label>
          <label style={label}>Sens attendu<select value={indicator.direction} onChange={e => setIndicator({ ...indicator, direction: e.target.value })} style={field}><option value="increase">Augmentation attendue</option><option value="decrease">Diminution attendue</option></select></label>
          <label style={label}>Fréquence<select value={indicator.frequency} onChange={e => setIndicator({ ...indicator, frequency: e.target.value })} style={field}><option value="monthly">Mensuelle</option><option value="quarterly">Trimestrielle</option><option value="semiannual">Semestrielle</option><option value="annual">Annuelle</option><option value="one_off">Ponctuelle</option></select></label>
          <label style={label}>Résultat attendu<select value={indicator.result_id} onChange={e => setIndicator({ ...indicator, result_id: e.target.value })} style={field}><option value="">Non rattaché</option>{results.map(item => <option key={item.id} value={item.id}>{item.title}</option>)}</select></label>
          <label style={label}>Ligne du cadre logique<select value={indicator.logframe_entry_id} onChange={e => setIndicator({ ...indicator, logframe_entry_id: e.target.value })} style={field}><option value="">Non rattachée</option>{logframe.map(item => <option key={item.id} value={item.id}>{item.level} — {item.narrative.slice(0, 90)}</option>)}</select></label>
          <label style={{ ...label, gridColumn: "1 / -1" }}>Définition et méthode de calcul<textarea required value={indicator.definition} onChange={e => setIndicator({ ...indicator, definition: e.target.value })} style={{ ...field, minHeight: 70 }} /></label>
          <label style={{ ...label, gridColumn: "1 / -1" }}>Source et moyen de vérification<textarea required value={indicator.verification_source} onChange={e => setIndicator({ ...indicator, verification_source: e.target.value })} style={{ ...field, minHeight: 60 }} /></label>
          <label style={{ ...label, gridColumn: "1 / -1" }}>Désagrégation prévue<textarea value={indicator.disaggregation} onChange={e => setIndicator({ ...indicator, disaggregation: e.target.value })} style={{ ...field, minHeight: 55 }} placeholder="Ex. sexe, commune, catégorie…" /></label>
          <div style={{ gridColumn: "1 / -1" }}><button disabled={saving} style={primary}>{saving ? "Enregistrement…" : "Enregistrer l'indicateur"}</button></div>
        </form>}
        {data.indicators.length === 0 ? <p style={{ color: "#718096" }}>Aucun indicateur. Commencez par créer le référentiel de mesure du projet.</p> : <div style={{ display: "grid", gap: 12, marginTop: 14 }}>{data.indicators.map(item => <article key={item.id} style={{ border: "1px solid #e6eaf1", borderRadius: 12, padding: 15 }}>
          <div style={{ display: "flex", justifyContent: "space-between", gap: 10, flexWrap: "wrap" }}><div><div style={{ color: "#718096", fontSize: 11 }}>{item.code} · {item.frequency}</div><h3 style={{ margin: "5px 0" }}>{item.name}</h3><p style={{ margin: 0, color: "#66738a", fontSize: 13 }}>{item.definition}</p></div><span style={{ alignSelf: "start", borderRadius: 20, padding: "5px 10px", background: item.status === "validated" ? "#e7f7ef" : "#fff4db", color: item.status === "validated" ? "#167344" : "#916515", fontSize: 12 }}>{item.status === "validated" ? "Validé" : "Brouillon"}</span></div>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(130px,1fr))", gap: 10, marginTop: 14, fontSize: 13 }}><div>Référence : <strong>{item.baseline ?? "Non définie"} {item.unit}</strong></div><div>Cible : <strong>{item.target} {item.unit}</strong></div><div>Dernière valeur vérifiée : <strong>{item.latest_verified_value ?? "Aucune"} {item.latest_verified_value ? item.unit : ""}</strong></div><div>Progression : <strong>{item.progress_percent === null ? "Non calculable" : Number(item.progress_percent).toLocaleString("fr-FR") + " %"}</strong></div></div>
          {item.status === "draft" && <button disabled={busyId === item.id} onClick={() => postAction(`/api/monitoring/indicators/${item.id}/validate`)} style={{ ...primary, marginTop: 12, padding: "7px 11px", fontSize: 12 }}>Valider l'indicateur</button>}
          <div style={{ marginTop: 14, borderTop: "1px solid #eef1f5", paddingTop: 10 }}><strong style={{ fontSize: 13 }}>Observations ({item.observations.length})</strong>{item.observations.map(obs => <div key={obs.id} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12, flexWrap: "wrap", padding: "8px 0", borderBottom: "1px solid #f0f2f6", fontSize: 13 }}><span>{obs.period_start} → {obs.period_end} · <strong>{obs.value} {item.unit}</strong> · {obs.verification_status}</span>{obs.verification_status === "unverified" && <div style={{ display: "flex", gap: 6 }}><button disabled={busyId === obs.id} onClick={() => postAction(`/api/monitoring/observations/${obs.id}/review`, { decision: "verified", comment: "Valeur et source contrôlées." })} style={{ ...primary, padding: "6px 9px", fontSize: 11 }}>Vérifier</button><button disabled={busyId === obs.id} onClick={() => postAction(`/api/monitoring/observations/${obs.id}/review`, { decision: "rejected", comment: "Valeur rejetée après contrôle." })} style={{ ...primary, background: "#fff", color: "#a33", border: "1px solid #eccaca", padding: "6px 9px", fontSize: 11 }}>Rejeter</button></div>}</div>)}</div>
        </article>)}</div>}
      </section>

      <section style={card}>
        <h2 style={{ marginTop: 0 }}>Enregistrer une réalisation</h2><p style={{ color: "#718096", fontSize: 13 }}>Les valeurs saisies restent provisoires jusqu'à la vérification de leur source.</p>
        <form onSubmit={submitObservation} style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(190px,1fr))", gap: 12 }}>
          <label style={label}>Indicateur<select required value={selectedIndicatorId} onChange={e => setSelectedIndicatorId(e.target.value)} style={field}><option value="">Choisir un indicateur validé</option>{data.indicators.filter(item => item.status === "validated").map(item => <option key={item.id} value={item.id}>{item.code} — {item.name}</option>)}</select></label>
          <label style={label}>Début de période<input required type="date" value={observation.period_start} onChange={e => setObservation({ ...observation, period_start: e.target.value })} style={field} /></label>
          <label style={label}>Fin de période<input required type="date" value={observation.period_end} onChange={e => setObservation({ ...observation, period_end: e.target.value })} style={field} /></label>
          <label style={label}>Valeur observée<input required type="number" step="0.0001" value={observation.value} onChange={e => setObservation({ ...observation, value: e.target.value })} style={field} /></label>
          <label style={{ ...label, gridColumn: "1 / -1" }}>Source / référence justificative<input required value={observation.source_reference} onChange={e => setObservation({ ...observation, source_reference: e.target.value })} style={field} placeholder="Rapport, registre, PV, base de données…" /></label>
          <label style={{ ...label, gridColumn: "1 / -1" }}>Commentaire<textarea value={observation.comment} onChange={e => setObservation({ ...observation, comment: e.target.value })} style={{ ...field, minHeight: 55 }} /></label>
          <div style={{ gridColumn: "1 / -1" }}><button disabled={saving || !selected || selected.status !== "validated"} style={{ ...primary, opacity: saving || !selected || selected.status !== "validated" ? .55 : 1 }}>{saving ? "Enregistrement…" : "Enregistrer la réalisation"}</button></div>
        </form>
      </section>
      <div style={{ display: "flex", gap: 10, flexWrap: "wrap", marginBottom: 40 }}><button onClick={() => router.push(`/projects/${id}/budget`)} style={{ ...primary, background: "#fff", color: "#5142a8", border: "1px solid #ddd8f5" }}>Budget et ressources →</button><button onClick={() => router.push("/")} style={{ ...primary, background: "#fff", color: "#5142a8", border: "1px solid #ddd8f5" }}>Retour au portefeuille</button></div>
    </div>
  </main>;
}
