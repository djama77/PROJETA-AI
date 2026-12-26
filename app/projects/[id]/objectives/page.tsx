"use client";

import { FormEvent, useCallback, useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";

type Objective = { id: number; level: string; title: string; description?: string | null };
type Result = { id: number; objective_id?: number | null; level: string; title: string; description?: string | null; verification_notes?: string | null };
type Logframe = { id: number; objective_id?: number | null; result_id?: number | null; level: string; narrative: string; indicators?: string | null; means_of_verification?: string | null; assumptions?: string | null; risks?: string | null };

const inputStyle = { width: "100%", border: "1px solid #dfe5ef", borderRadius: 9, padding: "11px 12px", color: "#17243a", background: "#fff", font: "inherit", boxSizing: "border-box" as const };
const labelStyle = { display: "grid", gap: 7, color: "#46536a", fontSize: 13, fontWeight: 600 as const };
const cardStyle = { background: "#fff", border: "1px solid #e6eaf1", borderRadius: 15, padding: 20, marginBottom: 18 };
const primary = { border: 0, borderRadius: 9, background: "#6857df", color: "#fff", padding: "10px 15px", fontWeight: 700, cursor: "pointer" as const };

export default function ObjectivesPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const id = params.id;
  const [projectTitle, setProjectTitle] = useState("Projet");
  const [objectives, setObjectives] = useState<Objective[]>([]);
  const [results, setResults] = useState<Result[]>([]);
  const [rows, setRows] = useState<Logframe[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [notice, setNotice] = useState("");
  const [objective, setObjective] = useState({ level: "specific", title: "", description: "" });
  const [result, setResult] = useState({ objective_id: "", level: "output", title: "", description: "", verification_notes: "" });
  const [row, setRow] = useState({ objective_id: "", result_id: "", level: "outcome", narrative: "", indicators: "", means_of_verification: "", assumptions: "", risks: "" });

  const load = useCallback(async () => {
    try {
      const [o, r, l, p] = await Promise.all([
        fetch(`/api/projects/${id}/objectives`, { cache: "no-store" }),
        fetch(`/api/projects/${id}/results`, { cache: "no-store" }),
        fetch(`/api/projects/${id}/logframe`, { cache: "no-store" }),
        fetch("/api/projects/portfolio?limit=200", { cache: "no-store" })
      ]);
      if ([o.status, r.status, l.status, p.status].includes(401)) { router.replace("/login"); return; }
      const [od, rd, ld, pd] = await Promise.all([o.json(), r.json(), l.json(), p.json()]);
      for (const [response, data] of [[o, od], [r, rd], [l, ld], [p, pd]] as const) if (!response.ok) throw new Error(data?.detail || "Chargement impossible.");
      const list = Array.isArray(pd) ? pd : (pd.items || []);
      const project = list.find((x: { id: number }) => x.id === Number(id));
      if (!project) throw new Error("Projet introuvable dans votre organisation.");
      setProjectTitle(project.title);
      setObjectives(od); setResults(rd); setRows(ld);
    } catch (e) { setNotice(e instanceof Error ? e.message : "Erreur de chargement."); }
    finally { setLoading(false); }
  }, [id, router]);

  useEffect(() => { load(); }, [load]);

  async function submit(event: FormEvent, endpoint: string, body: unknown, reset: () => void) {
    event.preventDefault(); setSaving(true); setNotice("");
    try {
      const response = await fetch(`/api/projects/${id}/${endpoint}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Enregistrement impossible.");
      reset(); await load(); setNotice("Élément enregistré avec succès.");
    } catch (e) { setNotice(e instanceof Error ? e.message : "Erreur d'enregistrement."); }
    finally { setSaving(false); }
  }

  if (loading) return <main style={{ padding: 32, fontFamily: "Arial" }}>Chargement du module objectifs et résultats…</main>;

  return <main style={{ minHeight: "100vh", background: "#f5f7fb", color: "#172033", padding: "28px clamp(16px,4vw,56px)", fontFamily: "Arial,sans-serif" }}>
    <div style={{ maxWidth: 1120, margin: "0 auto" }}>
      <a href={`/projects/${id}/diagnostic`} style={{ color: "#5e6b82", textDecoration: "none", fontSize: 14 }}>← Retour au diagnostic</a>
      <header style={{ margin: "24px 0" }}>
        <div style={{ color: "#6857df", fontSize: 12, fontWeight: 700, letterSpacing: 1.2 }}>CONCEPTION DU PROJET / LOT 2</div>
        <h1 style={{ fontSize: "clamp(27px,4vw,38px)", margin: "8px 0" }}>Objectifs, résultats et cadre logique</h1>
        <p style={{ color: "#68758a", margin: 0 }}>{projectTitle} · Construire une chaîne de résultats cohérente et vérifiable.</p>
      </header>
      {notice && <div role="status" style={{ ...cardStyle, padding: 13 }}>{notice}</div>}

      <section style={cardStyle}>
        <h2 style={{ marginTop: 0 }}>1. Objectifs du projet</h2>
        <p style={{ color: "#718096", fontSize: 13 }}>Distinguez l'objectif général des objectifs spécifiques. Formulez des changements attendus, pas uniquement des activités.</p>
        <form onSubmit={e => submit(e, "objectives", objective, () => setObjective({ level: "specific", title: "", description: "" }))} style={{ display: "grid", gap: 12 }}>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 2fr", gap: 12 }}>
            <label style={labelStyle}>Niveau<select value={objective.level} onChange={e => setObjective({ ...objective, level: e.target.value })} style={inputStyle}><option value="general">Objectif général</option><option value="specific">Objectif spécifique</option></select></label>
            <label style={labelStyle}>Intitulé<input required minLength={3} value={objective.title} onChange={e => setObjective({ ...objective, title: e.target.value })} style={inputStyle} placeholder="Décrire le changement visé…" /></label>
          </div>
          <label style={labelStyle}>Description<textarea rows={2} value={objective.description} onChange={e => setObjective({ ...objective, description: e.target.value })} style={inputStyle} /></label>
          <button disabled={saving} style={{ ...primary, justifySelf: "start" }}>Ajouter l’objectif</button>
        </form>
        <div style={{ marginTop: 18, display: "grid", gap: 10 }}>
          {objectives.length === 0 && <p style={{ color: "#8290a4" }}>Aucun objectif enregistré.</p>}
          {objectives.map(item => <div key={item.id} style={{ border: "1px solid #edf0f5", borderRadius: 10, padding: 13 }}><strong>{item.title}</strong><div style={{ color: "#718096", fontSize: 12, marginTop: 5 }}>{item.level === "general" ? "Objectif général" : "Objectif spécifique"}</div>{item.description && <p style={{ marginBottom: 0 }}>{item.description}</p>}</div>)}
        </div>
      </section>

      <section style={cardStyle}>
        <h2 style={{ marginTop: 0 }}>2. Résultats attendus</h2>
        <p style={{ color: "#718096", fontSize: 13 }}>Les résultats doivent contribuer aux objectifs et être formulés comme des produits ou changements observables.</p>
        <form onSubmit={e => submit(e, "results", { ...result, objective_id: result.objective_id ? Number(result.objective_id) : null }, () => setResult({ objective_id: "", level: "output", title: "", description: "", verification_notes: "" }))} style={{ display: "grid", gap: 12 }}>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
            <label style={labelStyle}>Niveau<select value={result.level} onChange={e => setResult({ ...result, level: e.target.value })} style={inputStyle}><option value="output">Produit / extrant</option><option value="outcome">Effet</option><option value="impact">Impact</option></select></label>
            <label style={labelStyle}>Objectif associé<select value={result.objective_id} onChange={e => setResult({ ...result, objective_id: e.target.value })} style={inputStyle}><option value="">Non rattaché</option>{objectives.map(o => <option key={o.id} value={o.id}>{o.title}</option>)}</select></label>
          </div>
          <label style={labelStyle}>Résultat attendu<input required minLength={3} value={result.title} onChange={e => setResult({ ...result, title: e.target.value })} style={inputStyle} /></label>
          <label style={labelStyle}>Description<textarea rows={2} value={result.description} onChange={e => setResult({ ...result, description: e.target.value })} style={inputStyle} /></label>
          <label style={labelStyle}>Éléments de vérification<textarea rows={2} value={result.verification_notes} onChange={e => setResult({ ...result, verification_notes: e.target.value })} style={inputStyle} /></label>
          <button disabled={saving} style={{ ...primary, justifySelf: "start" }}>Ajouter le résultat</button>
        </form>
        <div style={{ marginTop: 18, display: "grid", gap: 10 }}>
          {results.length === 0 && <p style={{ color: "#8290a4" }}>Aucun résultat enregistré.</p>}
          {results.map(item => <div key={item.id} style={{ border: "1px solid #edf0f5", borderRadius: 10, padding: 13 }}><strong>{item.title}</strong><div style={{ color: "#718096", fontSize: 12, marginTop: 5 }}>{item.level} · {objectives.find(o => o.id === item.objective_id)?.title || "Sans objectif associé"}</div>{item.description && <p style={{ marginBottom: 0 }}>{item.description}</p>}</div>)}
        </div>
      </section>

      <section style={cardStyle}>
        <h2 style={{ marginTop: 0 }}>3. Matrice du cadre logique</h2>
        <p style={{ color: "#718096", fontSize: 13 }}>Pour chaque niveau, renseignez la logique d’intervention, les indicateurs, les sources de vérification, les hypothèses et les risques. Les éléments restent soumis à validation humaine.</p>
        <form onSubmit={e => submit(e, "logframe", { ...row, objective_id: row.objective_id ? Number(row.objective_id) : null, result_id: row.result_id ? Number(row.result_id) : null }, () => setRow({ objective_id: "", result_id: "", level: "outcome", narrative: "", indicators: "", means_of_verification: "", assumptions: "", risks: "" }))} style={{ display: "grid", gap: 12 }}>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 12 }}>
            <label style={labelStyle}>Niveau<select value={row.level} onChange={e => setRow({ ...row, level: e.target.value })} style={inputStyle}><option value="impact">Impact</option><option value="outcome">Effet</option><option value="output">Produit</option><option value="activity">Activité</option></select></label>
            <label style={labelStyle}>Objectif<select value={row.objective_id} onChange={e => setRow({ ...row, objective_id: e.target.value })} style={inputStyle}><option value="">Non lié</option>{objectives.map(o => <option key={o.id} value={o.id}>{o.title}</option>)}</select></label>
            <label style={labelStyle}>Résultat<select value={row.result_id} onChange={e => setRow({ ...row, result_id: e.target.value })} style={inputStyle}><option value="">Non lié</option>{results.map(r => <option key={r.id} value={r.id}>{r.title}</option>)}</select></label>
          </div>
          <label style={labelStyle}>Logique d’intervention<textarea required minLength={5} rows={3} value={row.narrative} onChange={e => setRow({ ...row, narrative: e.target.value })} style={inputStyle} /></label>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
            <label style={labelStyle}>Indicateurs<textarea rows={3} value={row.indicators} onChange={e => setRow({ ...row, indicators: e.target.value })} style={inputStyle} /></label>
            <label style={labelStyle}>Sources / moyens de vérification<textarea rows={3} value={row.means_of_verification} onChange={e => setRow({ ...row, means_of_verification: e.target.value })} style={inputStyle} /></label>
            <label style={labelStyle}>Hypothèses<textarea rows={3} value={row.assumptions} onChange={e => setRow({ ...row, assumptions: e.target.value })} style={inputStyle} /></label>
            <label style={labelStyle}>Risques externes<textarea rows={3} value={row.risks} onChange={e => setRow({ ...row, risks: e.target.value })} style={inputStyle} /></label>
          </div>
          <button disabled={saving} style={{ ...primary, justifySelf: "start" }}>Ajouter à la matrice</button>
        </form>
        <div style={{ marginTop: 18, overflowX: "auto" }}>
          <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13, minWidth: 700 }}>
            <thead><tr>{["Niveau", "Logique d’intervention", "Indicateurs", "Vérification", "Hypothèses"].map(x => <th key={x} style={{ textAlign: "left", padding: 10, borderBottom: "1px solid #dfe5ef", color: "#53627a" }}>{x}</th>)}</tr></thead>
            <tbody>{rows.map(item => <tr key={item.id}>{[item.level, item.narrative, item.indicators, item.means_of_verification, item.assumptions].map((x, i) => <td key={i} style={{ verticalAlign: "top", padding: 10, borderBottom: "1px solid #edf0f5" }}>{x || "—"}</td>)}</tr>)}</tbody>
          </table>
          {rows.length === 0 && <p style={{ color: "#8290a4" }}>La matrice est vide.</p>}
        </div>
      </section>
      <div style={{ display: "flex", justifyContent: "space-between", gap: 12, margin: "20px 0 45px" }}>
        <button className="secondary-button" onClick={() => router.push("/")}>Retour au portefeuille</button>
        <button className="secondary-button" onClick={() => router.push(`/projects/${id}/diagnostic`)}>Revenir au diagnostic</button>
      </div>
    </div>
  </main>;
}
