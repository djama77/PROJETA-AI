"use client";

import { FormEvent, useCallback, useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";

type Risk = {
  id: number; code: string; category: string; title: string; description: string; causes?: string | null;
  consequences: string; probability: number; impact: number; inherent_score: number; inherent_level: string;
  residual_probability: number; residual_impact: number; residual_score: number; residual_level: string;
  mitigation: string; contingency?: string | null; owner: string; review_date?: string | null; status: string;
};
type Responsibility = { id: number; entity_type: string; entity_id: number; responsibility_role: string; responsible_party: string; notes?: string | null };
type Decision = { id: number; decision_date: string; subject: string; decision: string; authority: string; reference?: string | null; status: string; validation_comment?: string | null };
type Data = { risks: Risk[]; responsibilities: Responsibility[]; decisions: Decision[]; summary: { risks_total: number; risks_critical: number; risks_open: number; decisions_pending: number; decisions_validated: number; responsibility_assignments: number } };
type Task = { id: number; code?: string | null; title: string };
const empty: Data = { risks: [], responsibilities: [], decisions: [], summary: { risks_total: 0, risks_critical: 0, risks_open: 0, decisions_pending: 0, decisions_validated: 0, responsibility_assignments: 0 } };
const field: React.CSSProperties = { width: "100%", border: "1px solid #dfe5ef", borderRadius: 9, padding: "10px 11px", background: "#fff", color: "#17243a", font: "inherit", boxSizing: "border-box" };
const label: React.CSSProperties = { display: "grid", gap: 6, fontSize: 12, color: "#536178", fontWeight: 700 };
const card: React.CSSProperties = { background: "#fff", border: "1px solid #e6eaf1", borderRadius: 14, padding: 18, marginBottom: 16 };
const primary: React.CSSProperties = { border: 0, borderRadius: 8, background: "#6857df", color: "#fff", padding: "10px 14px", fontWeight: 700, cursor: "pointer" };
const secondary: React.CSSProperties = { border: "1px solid #dfe5ef", borderRadius: 8, background: "#fff", color: "#34435a", padding: "9px 12px", fontWeight: 700, cursor: "pointer" };

export default function GovernancePage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const id = params.id;
  const [data, setData] = useState<Data>(empty);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [notice, setNotice] = useState("");
  const [risk, setRisk] = useState({ code: "", category: "operational", title: "", description: "", causes: "", consequences: "", probability: "3", impact: "3", mitigation: "", contingency: "", owner: "", review_date: "" });
  const [assignment, setAssignment] = useState({ entity_type: "task", entity_id: "", responsibility_role: "R", responsible_party: "", notes: "" });
  const [decision, setDecision] = useState({ decision_date: new Date().toISOString().slice(0, 10), subject: "", decision: "", authority: "", reference: "" });
  const [reviews, setReviews] = useState<Record<number, { residual_probability: string; residual_impact: string; status: string; comment: string }>>({});

  const load = useCallback(async () => {
    try {
      const [governanceResponse, ganttResponse] = await Promise.all([
        fetch(`/api/projects/${id}/governance`, { cache: "no-store" }),
        fetch(`/api/projects/${id}/gantt`, { cache: "no-store" })
      ]);
      if ([governanceResponse.status, ganttResponse.status].includes(401)) { router.replace("/login"); return; }
      const [governance, gantt] = await Promise.all([governanceResponse.json(), ganttResponse.json()]);
      if (!governanceResponse.ok) throw new Error(governance.detail || "Chargement de la gouvernance impossible.");
      if (!ganttResponse.ok) throw new Error(gantt.detail || "Chargement des tâches impossible.");
      setData(governance);
      setTasks(gantt.tasks || []);
      setReviews(current => {
        const next = { ...current };
        for (const item of governance.risks || []) if (!next[item.id]) next[item.id] = {
          residual_probability: String(item.residual_probability), residual_impact: String(item.residual_impact),
          status: item.status, comment: ""
        };
        return next;
      });
      if (!assignment.entity_id && gantt.tasks?.length) setAssignment(current => ({ ...current, entity_id: String(gantt.tasks[0].id) }));
    } catch (error) { setNotice(error instanceof Error ? error.message : "Erreur de chargement."); }
    finally { setLoading(false); }
  }, [id, router, assignment.entity_id]);

  useEffect(() => { load(); }, [load]);

  async function submit(url: string, payload: object, success: string) {
    setSaving(true); setNotice("");
    try {
      const response = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      const result = await response.json().catch(() => ({}));
      if (response.status === 401) { router.replace("/login"); return; }
      if (!response.ok) throw new Error(result.detail || "Enregistrement impossible.");
      await load(); setNotice(success);
    } catch (error) { setNotice(error instanceof Error ? error.message : "Erreur d'enregistrement."); }
    finally { setSaving(false); }
  }

  async function submitRisk(event: FormEvent) {
    event.preventDefault();
    await submit(`/api/projects/${id}/governance`, { kind: "risk", ...risk, probability: Number(risk.probability), impact: Number(risk.impact), review_date: risk.review_date || null, causes: risk.causes || null, contingency: risk.contingency || null }, "Risque ajouté au registre. La cotation résiduelle reste au niveau initial tant qu'une revue n'a pas été réalisée.");
    setRisk({ code: "", category: "operational", title: "", description: "", causes: "", consequences: "", probability: "3", impact: "3", mitigation: "", contingency: "", owner: "", review_date: "" });
  }

  async function submitAssignment(event: FormEvent) {
    event.preventDefault();
    await submit(`/api/projects/${id}/governance`, { kind: "responsibility", ...assignment, entity_id: Number(assignment.entity_id) }, "Affectation RACI enregistrée.");
    setAssignment(current => ({ ...current, responsible_party: "", notes: "" }));
  }

  async function submitDecision(event: FormEvent) {
    event.preventDefault();
    await submit(`/api/projects/${id}/governance`, { kind: "decision", ...decision, reference: decision.reference || null }, "Décision inscrite au registre en attente de validation humaine.");
    setDecision({ decision_date: new Date().toISOString().slice(0, 10), subject: "", decision: "", authority: "", reference: "" });
  }

  async function reviewRisk(event: FormEvent, item: Risk) {
    event.preventDefault();
    const value = reviews[item.id];
    await submit(`/api/projects/${id}/governance/risks/${item.id}/review`, {
      residual_probability: Number(value.residual_probability), residual_impact: Number(value.residual_impact),
      status: value.status, comment: value.comment
    }, "Revue du risque enregistrée dans l'historique.");
    setReviews(current => ({ ...current, [item.id]: { ...current[item.id], comment: "" } }));
  }

  async function validateDecision(item: Decision, choice: "validated" | "rejected") {
    const comment = window.prompt(choice === "validated" ? "Commentaire de validation (obligatoire) :" : "Motif du rejet (obligatoire) :");
    if (!comment || comment.trim().length < 5) { setNotice("Un commentaire d'au moins cinq caractères est nécessaire."); return; }
    await submit(`/api/projects/${id}/governance/decisions/${item.id}/validate`, { decision: choice, comment: comment.trim() }, choice === "validated" ? "Décision validée." : "Décision rejetée.");
  }

  if (loading) return <main style={{ padding: 30, fontFamily: "Arial" }}>Chargement des risques et de la gouvernance…</main>;

  return <main style={{ minHeight: "100vh", background: "#f5f7fb", color: "#172033", padding: "28px clamp(16px,4vw,56px)", fontFamily: "Arial,sans-serif" }}>
    <div style={{ maxWidth: 1200, margin: "0 auto" }}>
      <button onClick={() => router.push("/")} style={{ border: 0, background: "transparent", color: "#6555ce", cursor: "pointer", fontWeight: 700, marginBottom: 14 }}>← Portefeuille des projets</button>
      <header style={{ margin: "10px 0 24px" }}>
        <div style={{ color: "#6857df", fontSize: 11, fontWeight: 800, letterSpacing: 1.2 }}>PILOTAGE · LOT 9</div>
        <h1 style={{ fontSize: "clamp(26px,4vw,36px)", margin: "8px 0" }}>Risques et gouvernance</h1>
        <p style={{ color: "#748197", fontSize: 13 }}>Registre des risques, matrice des responsabilités RACI et journal des décisions du projet n° {id}.</p>
      </header>
      {notice && <div role="status" style={{ ...card, padding: 12, color: "#4f5d75" }}>{notice}</div>}
      <section style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(150px,1fr))", gap: 12, marginBottom: 18 }}>
        {[
          ["Risques identifiés", data.summary.risks_total],
          ["Risques critiques", data.summary.risks_critical],
          ["Risques ouverts", data.summary.risks_open],
          ["Décisions en attente", data.summary.decisions_pending],
          ["Affectations RACI", data.summary.responsibility_assignments]
        ].map(([title, value]) => <article key={String(title)} style={card}><strong style={{ display: "block", fontSize: 25 }}>{value}</strong><span style={{ color: "#7c899d", fontSize: 11 }}>{title}</span></article>)}
      </section>

      <section style={card}>
        <h2 style={{ margin: "0 0 6px", fontSize: 18 }}>1. Registre des risques</h2>
        <p style={{ color: "#7c899d", fontSize: 12 }}>Cotation de probabilité et d'impact de 1 à 5. Le niveau résiduel n'est modifié qu'après une revue documentée.</p>
        <form onSubmit={submitRisk} style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(220px,1fr))", gap: 12 }}>
          <label style={label}>Code du risque *<input required value={risk.code} onChange={e => setRisk({ ...risk, code: e.target.value })} style={field} placeholder="RSK-01" /></label>
          <label style={label}>Catégorie<select value={risk.category} onChange={e => setRisk({ ...risk, category: e.target.value })} style={field}>{["strategic","operational","financial","technical","environmental","social","institutional","other"].map(x => <option key={x} value={x}>{x}</option>)}</select></label>
          <label style={label}>Intitulé *<input required value={risk.title} onChange={e => setRisk({ ...risk, title: e.target.value })} style={field} /></label>
          <label style={label}>Responsable du risque *<input required value={risk.owner} onChange={e => setRisk({ ...risk, owner: e.target.value })} style={field} /></label>
          <label style={label}>Probabilité initiale (1–5)<input type="number" min="1" max="5" required value={risk.probability} onChange={e => setRisk({ ...risk, probability: e.target.value })} style={field} /></label>
          <label style={label}>Impact initial (1–5)<input type="number" min="1" max="5" required value={risk.impact} onChange={e => setRisk({ ...risk, impact: e.target.value })} style={field} /></label>
          <label style={label}>Date de revue prévue<input type="date" value={risk.review_date} onChange={e => setRisk({ ...risk, review_date: e.target.value })} style={field} /></label>
          <label style={{ ...label, gridColumn: "1 / -1" }}>Description du risque *<textarea required rows={2} value={risk.description} onChange={e => setRisk({ ...risk, description: e.target.value })} style={field} /></label>
          <label style={label}>Causes possibles<textarea rows={2} value={risk.causes} onChange={e => setRisk({ ...risk, causes: e.target.value })} style={field} /></label>
          <label style={label}>Conséquences possibles *<textarea required rows={2} value={risk.consequences} onChange={e => setRisk({ ...risk, consequences: e.target.value })} style={field} /></label>
          <label style={label}>Mesures de prévention / atténuation *<textarea required rows={2} value={risk.mitigation} onChange={e => setRisk({ ...risk, mitigation: e.target.value })} style={field} /></label>
          <label style={label}>Plan de contingence<textarea rows={2} value={risk.contingency} onChange={e => setRisk({ ...risk, contingency: e.target.value })} style={field} /></label>
          <button disabled={saving} style={{ ...primary, gridColumn: "1 / -1" }}>{saving ? "Enregistrement…" : "Ajouter au registre des risques"}</button>
        </form>
        <div style={{ marginTop: 18, display: "grid", gap: 12 }}>
          {data.risks.length === 0 ? <p style={{ color: "#8995a8", fontSize: 13 }}>Aucun risque enregistré pour ce projet.</p> : data.risks.map(item => <article key={item.id} style={{ border: "1px solid #e6eaf1", borderRadius: 11, padding: 14 }}>
            <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", gap: 8 }}>
              <div><strong>{item.code} · {item.title}</strong><p style={{ margin: "5px 0", color: "#7c899d", fontSize: 11 }}>{item.category} · Responsable : {item.owner} · Statut : {item.status}</p></div>
              <div style={{ fontSize: 12, textAlign: "right" }}><strong>Initial {item.inherent_score}/25 · {item.inherent_level}</strong><br/><span style={{ color: "#6555ce" }}>Résiduel {item.residual_score}/25 · {item.residual_level}</span></div>
            </div>
            <p style={{ fontSize: 12, color: "#536178" }}>{item.description}</p>
            <p style={{ fontSize: 11, color: "#536178" }}><strong>Atténuation :</strong> {item.mitigation}</p>
            <form onSubmit={e => reviewRisk(e, item)} style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(150px,1fr))", gap: 9, alignItems: "end", borderTop: "1px solid #edf0f5", paddingTop: 12 }}>
              <label style={label}>Probabilité résiduelle<select required value={reviews[item.id]?.residual_probability || String(item.residual_probability)} onChange={e => setReviews(current => ({ ...current, [item.id]: { ...current[item.id], residual_probability: e.target.value } }))} style={field}>{[1,2,3,4,5].map(x => <option key={x} value={x}>{x}</option>)}</select></label>
              <label style={label}>Impact résiduel<select required value={reviews[item.id]?.residual_impact || String(item.residual_impact)} onChange={e => setReviews(current => ({ ...current, [item.id]: { ...current[item.id], residual_impact: e.target.value } }))} style={field}>{[1,2,3,4,5].map(x => <option key={x} value={x}>{x}</option>)}</select></label>
              <label style={label}>Statut<select value={reviews[item.id]?.status || item.status} onChange={e => setReviews(current => ({ ...current, [item.id]: { ...current[item.id], status: e.target.value } }))} style={field}><option value="open">Ouvert</option><option value="mitigating">Mesures en cours</option><option value="accepted">Accepté</option><option value="closed">Clôturé</option></select></label>
              <label style={{ ...label, gridColumn: "1 / -1" }}>Commentaire de revue *<input required minLength={5} value={reviews[item.id]?.comment || ""} onChange={e => setReviews(current => ({ ...current, [item.id]: { ...current[item.id], comment: e.target.value } }))} style={field} placeholder="Mesures engagées, évolution observée…" /></label>
              <button disabled={saving} style={primary}>Enregistrer la revue</button>
            </form>
          </article>)}
        </div>
      </section>

      <section style={card}>
        <h2 style={{ margin: "0 0 6px", fontSize: 18 }}>2. Matrice des responsabilités RACI</h2>
        <p style={{ color: "#7c899d", fontSize: 12 }}>R : réalise · A : redevable de la décision · C : consulté · I : informé. Une seule personne ou entité A est autorisée par tâche ou activité.</p>
        <form onSubmit={submitAssignment} style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(180px,1fr))", gap: 10, alignItems: "end" }}>
          <label style={label}>Tâche du WBS<select required value={assignment.entity_id} onChange={e => setAssignment({ ...assignment, entity_id: e.target.value })} style={field}><option value="">Choisir une tâche</option>{tasks.map(t => <option key={t.id} value={t.id}>{t.code ? t.code + " · " : ""}{t.title}</option>)}</select></label>
          <label style={label}>Rôle RACI<select value={assignment.responsibility_role} onChange={e => setAssignment({ ...assignment, responsibility_role: e.target.value })} style={field}><option value="R">R — Réalise</option><option value="A">A — Redevable</option><option value="C">C — Consulté</option><option value="I">I — Informé</option></select></label>
          <label style={label}>Personne / entité *<input required value={assignment.responsible_party} onChange={e => setAssignment({ ...assignment, responsible_party: e.target.value })} style={field} placeholder="Nom, fonction ou service" /></label>
          <label style={label}>Précisions<input value={assignment.notes} onChange={e => setAssignment({ ...assignment, notes: e.target.value })} style={field} /></label>
          <button disabled={saving || !tasks.length || !assignment.entity_id} style={primary}>Affecter la responsabilité</button>
        </form>
        {data.responsibilities.length === 0 ? <p style={{ color: "#8995a8", fontSize: 12, marginTop: 14 }}>Aucune responsabilité affectée. Créez d'abord des tâches dans le module WBS.</p> : <div style={{ overflowX: "auto", marginTop: 14 }}><table style={{ width: "100%", borderCollapse: "collapse", fontSize: 12 }}><thead><tr>{["Élément","Rôle","Responsable","Notes"].map(x => <th key={x} style={{ textAlign: "left", padding: 9, borderBottom: "1px solid #e6eaf1" }}>{x}</th>)}</tr></thead><tbody>{data.responsibilities.map(item => <tr key={item.id}><td style={{ padding: 9, borderBottom: "1px solid #edf0f5" }}>{item.entity_type} #{item.entity_id}</td><td style={{ padding: 9, borderBottom: "1px solid #edf0f5" }}><strong>{item.responsibility_role}</strong></td><td style={{ padding: 9, borderBottom: "1px solid #edf0f5" }}>{item.responsible_party}</td><td style={{ padding: 9, borderBottom: "1px solid #edf0f5" }}>{item.notes || "—"}</td></tr>)}</tbody></table></div>}
      </section>

      <section style={card}>
        <h2 style={{ margin: "0 0 6px", fontSize: 18 }}>3. Registre des décisions et instances de gouvernance</h2>
        <p style={{ color: "#7c899d", fontSize: 12 }}>Les décisions sont enregistrées en brouillon. Leur validation ou leur rejet exige un rôle habilité et un commentaire explicite.</p>
        <form onSubmit={submitDecision} style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(210px,1fr))", gap: 10 }}>
          <label style={label}>Date de décision *<input type="date" required value={decision.decision_date} onChange={e => setDecision({ ...decision, decision_date: e.target.value })} style={field} /></label>
          <label style={label}>Instance / autorité *<input required value={decision.authority} onChange={e => setDecision({ ...decision, authority: e.target.value })} style={field} placeholder="Comité de pilotage…" /></label>
          <label style={label}>Référence du procès-verbal<input value={decision.reference} onChange={e => setDecision({ ...decision, reference: e.target.value })} style={field} /></label>
          <label style={{ ...label, gridColumn: "1 / -1" }}>Objet *<input required value={decision.subject} onChange={e => setDecision({ ...decision, subject: e.target.value })} style={field} /></label>
          <label style={{ ...label, gridColumn: "1 / -1" }}>Décision consignée *<textarea required rows={3} value={decision.decision} onChange={e => setDecision({ ...decision, decision: e.target.value })} style={field} /></label>
          <button disabled={saving} style={{ ...primary, gridColumn: "1 / -1" }}>Inscrire la décision</button>
        </form>
        <div style={{ display: "grid", gap: 10, marginTop: 16 }}>
          {data.decisions.map(item => <article key={item.id} style={{ border: "1px solid #e6eaf1", borderRadius: 10, padding: 13 }}>
            <div style={{ display: "flex", justifyContent: "space-between", gap: 8, flexWrap: "wrap" }}><strong>{item.subject}</strong><span style={{ fontSize: 11, color: item.status === "validated" ? "#22845c" : item.status === "rejected" ? "#b34c4c" : "#8a6a22" }}>{item.status}</span></div>
            <p style={{ fontSize: 12, color: "#536178" }}>{item.decision}</p>
            <small style={{ color: "#8995a8" }}>{item.decision_date} · {item.authority} · {item.reference || "Sans référence"}</small>
            {item.status === "draft" && <div style={{ display: "flex", gap: 8, marginTop: 10, flexWrap: "wrap" }}><button disabled={saving} onClick={() => validateDecision(item, "validated")} style={primary}>Valider</button><button disabled={saving} onClick={() => validateDecision(item, "rejected")} style={secondary}>Rejeter</button></div>}
            {item.validation_comment && <p style={{ fontSize: 11, color: "#69778d" }}>Commentaire : {item.validation_comment}</p>}
          </article>)}
          {data.decisions.length === 0 && <p style={{ color: "#8995a8", fontSize: 12 }}>Aucune décision enregistrée.</p>}
        </div>
      </section>
      <p style={{ color: "#8995a8", fontSize: 10, lineHeight: 1.6 }}>Les scores de risques sont des outils d'aide à l'analyse et ne remplacent pas l'appréciation du comité de pilotage. Toute décision demeure soumise à une validation humaine et à une traçabilité dans le journal du projet.</p>
    </div>
  </main>;
}
