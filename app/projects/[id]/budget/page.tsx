"use client";

import { FormEvent, useCallback, useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";

type BudgetLine = { id: number; label: string; category: string; quantity: string; unit: string; unit_cost: string; amount: string; currency: string; funding_source?: string | null; status: string; activity_id?: number | null };
type FundingSource = { id: number; name: string; source_type: string; currency: string; expected_amount: string; secured_amount: string; status: string };
type Expenditure = { id: number; reference: string; label: string; expenditure_date: string; amount: string; currency: string; verification_status: string; evidence_reference?: string | null };
type Activity = { id: number; title: string };
type BudgetData = { lines: BudgetLine[]; funding_sources: FundingSource[]; expenditures: Expenditure[]; totals_by_currency: Record<string, { planned: string; spent_verified: string }> };

const field = { width: "100%", border: "1px solid #dfe5ef", borderRadius: 9, padding: "10px 11px", background: "#fff", color: "#17243a", font: "inherit", boxSizing: "border-box" as const };
const label = { display: "grid", gap: 6, fontSize: 13, color: "#46536a", fontWeight: 600 as const };
const card = { background: "#fff", border: "1px solid #e6eaf1", borderRadius: 15, padding: 20, marginBottom: 18 };
const primary = { border: 0, borderRadius: 9, background: "#6857df", color: "#fff", padding: "10px 15px", fontWeight: 700, cursor: "pointer" as const };

export default function BudgetPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const id = params.id;
  const [projectTitle, setProjectTitle] = useState("Projet");
  const [data, setData] = useState<BudgetData>({ lines: [], funding_sources: [], expenditures: [], totals_by_currency: {} });
  const [activities, setActivities] = useState<Activity[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [reviewingId, setReviewingId] = useState<number | null>(null);
  const [notice, setNotice] = useState("");
  const [kind, setKind] = useState("line");
  const [line, setLine] = useState({ activity_id: "", code: "", category: "services", label: "", quantity: "1", unit: "unité", unit_cost: "0", currency: "DJF", period: "", funding_source: "", assumption: "", justification: "" });
  const [funding, setFunding] = useState({ name: "", source_type: "public", currency: "DJF", expected_amount: "0", secured_amount: "0", reference: "", notes: "" });
  const [expense, setExpense] = useState({ budget_line_id: "", funding_source_id: "", reference: "", label: "", expenditure_date: new Date().toISOString().slice(0, 10), amount: "0", currency: "DJF", evidence_reference: "" });

  const load = useCallback(async () => {
    try {
      const [budgetRes, activityRes, portfolioRes] = await Promise.all([
        fetch(`/api/projects/${id}/budget`, { cache: "no-store" }),
        fetch(`/api/projects/${id}/activities`, { cache: "no-store" }),
        fetch("/api/projects/portfolio?limit=200", { cache: "no-store" })
      ]);
      if ([budgetRes.status, activityRes.status, portfolioRes.status].includes(401)) { router.replace("/login"); return; }
      const [budget, activityData, portfolio] = await Promise.all([budgetRes.json(), activityRes.json(), portfolioRes.json()]);
      for (const [res, value] of [[budgetRes, budget], [activityRes, activityData], [portfolioRes, portfolio] ] as const) if (!res.ok) throw new Error(value?.detail || "Chargement impossible.");
      const projects = Array.isArray(portfolio) ? portfolio : (portfolio.items || []);
      const project = projects.find((item: { id: number }) => item.id === Number(id));
      if (!project) throw new Error("Projet introuvable dans votre organisation.");
      setProjectTitle(project.title);
      setData(budget);
      setActivities(activityData);
    } catch (error) { setNotice(error instanceof Error ? error.message : "Erreur de chargement."); }
    finally { setLoading(false); }
  }, [id, router]);

  useEffect(() => { load(); }, [load]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setSaving(true); setNotice("");
    try {
      let payload: Record<string, unknown>;
      if (kind === "line") payload = { kind, ...line, activity_id: line.activity_id ? Number(line.activity_id) : null, quantity: line.quantity, unit_cost: line.unit_cost, period: line.period || null };
      else if (kind === "funding_source") payload = { kind, ...funding, expected_amount: funding.expected_amount, secured_amount: funding.secured_amount };
      else payload = { kind: "expenditure", ...expense, budget_line_id: expense.budget_line_id ? Number(expense.budget_line_id) : null, funding_source_id: expense.funding_source_id ? Number(expense.funding_source_id) : null };
      const response = await fetch(`/api/projects/${id}/budget`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail || "Enregistrement impossible.");
      await load();
      setNotice("Enregistrement effectué. Les dépenses restent non vérifiées jusqu'à leur contrôle.");
      if (kind === "line") setLine({ activity_id: "", code: "", category: "services", label: "", quantity: "1", unit: "unité", unit_cost: "0", currency: "DJF", period: "", funding_source: "", assumption: "", justification: "" });
      if (kind === "funding_source") setFunding({ name: "", source_type: "public", currency: "DJF", expected_amount: "0", secured_amount: "0", reference: "", notes: "" });
      if (kind === "expenditure") setExpense({ budget_line_id: "", funding_source_id: "", reference: "", label: "", expenditure_date: new Date().toISOString().slice(0, 10), amount: "0", currency: "DJF", evidence_reference: "" });
    } catch (error) { setNotice(error instanceof Error ? error.message : "Erreur d'enregistrement."); }
    finally { setSaving(false); }
  }

  async function validateBudgetLine(lineId: number) {
    setReviewingId(lineId); setNotice("");
    try {
      const response = await fetch(`/api/budget/lines/${lineId}/validate`, { method: "POST" });
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail || "Validation impossible.");
      await load();
      setNotice("Ligne budgétaire validée.");
    } catch (error) { setNotice(error instanceof Error ? error.message : "Erreur de validation."); }
    finally { setReviewingId(null); }
  }

  async function reviewExpenditure(expenditureId: number, decision: "verified" | "rejected") {
    setReviewingId(expenditureId); setNotice("");
    try {
      const response = await fetch(`/api/budget/expenditures/${expenditureId}/review`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ decision, comment: decision === "verified" ? "Pièce justificative contrôlée par un utilisateur habilité." : "Dépense rejetée après revue." })
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail || "Revue impossible.");
      await load();
      setNotice(decision === "verified" ? "Dépense vérifiée." : "Dépense rejetée.");
    } catch (error) { setNotice(error instanceof Error ? error.message : "Erreur de revue."); }
    finally { setReviewingId(null); }
  }

  if (loading) return <main style={{ padding: 32, fontFamily: "Arial" }}>Chargement du budget…</main>;

  return <main style={{ minHeight: "100vh", background: "#f5f7fb", color: "#172033", padding: "28px clamp(16px,4vw,56px)", fontFamily: "Arial, sans-serif" }}>
    <div style={{ maxWidth: 1180, margin: "0 auto" }}>
      <button onClick={() => router.push("/")} style={{ border: 0, background: "transparent", color: "#6555ce", cursor: "pointer", fontWeight: 700, marginBottom: 14 }}>← Portefeuille</button>
      <div style={{ marginBottom: 22 }}><div style={{ color: "#78849a", fontSize: 11, letterSpacing: 1.2, fontWeight: 700 }}>PLANIFICATION FINANCIÈRE</div><h1 style={{ margin: "7px 0" }}>Budget et ressources</h1><p style={{ color: "#66738a", margin: 0 }}>{projectTitle} · Prévisions, financements et dépenses vérifiées</p></div>
      {notice && <div role="status" style={{ background: "#eef2ff", borderRadius: 9, padding: 12, marginBottom: 16, color: "#33417a" }}>{notice}</div>}

      <section style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(190px,1fr))", gap: 12, marginBottom: 18 }}>
        {Object.entries(data.totals_by_currency).map(([currency, total]) => <article key={currency} style={{ ...card, margin: 0 }}><div style={{ color: "#718096", fontSize: 12 }}>Budget prévisionnel · {currency}</div><strong style={{ display: "block", fontSize: 24, marginTop: 7 }}>{Number(total.planned).toLocaleString("fr-FR")} {currency}</strong><div style={{ color: "#718096", fontSize: 12, marginTop: 8 }}>Dépenses vérifiées : {Number(total.spent_verified).toLocaleString("fr-FR")} {currency}</div></article>)}
        {Object.keys(data.totals_by_currency).length === 0 && <article style={{ ...card, margin: 0, color: "#718096" }}>Aucune ligne budgétaire enregistrée.</article>}
      </section>

      <section style={card}>
        <h2 style={{ marginTop: 0 }}>Nouvel enregistrement</h2>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginBottom: 16 }}>
          {[["line", "Ligne budgétaire"], ["funding_source", "Financement"], ["expenditure", "Dépense"]].map(([value, text]) => <button key={value} type="button" onClick={() => setKind(value)} style={{ border: "1px solid #dfe5ef", borderRadius: 9, padding: "9px 13px", background: kind === value ? "#eeeaff" : "#fff", color: "#44358e", fontWeight: 700, cursor: "pointer" }}>{text}</button>)}
        </div>
        <form onSubmit={submit} style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(210px,1fr))", gap: 12 }}>
          {kind === "line" && <>
            <label style={label}>Libellé<input required value={line.label} onChange={e => setLine({ ...line, label: e.target.value })} style={field} /></label>
            <label style={label}>Catégorie<select value={line.category} onChange={e => setLine({ ...line, category: e.target.value })} style={field}><option value="services">Services</option><option value="personnel">Personnel</option><option value="equipment">Équipements</option><option value="travel">Déplacements</option><option value="operations">Fonctionnement</option><option value="other">Autre</option></select></label>
            <label style={label}>Activité associée<select value={line.activity_id} onChange={e => setLine({ ...line, activity_id: e.target.value })} style={field}><option value="">Sans activité associée</option>{activities.map(a => <option key={a.id} value={a.id}>{a.title}</option>)}</select></label>
            <label style={label}>Quantité<input required type="number" min="0.001" step="0.001" value={line.quantity} onChange={e => setLine({ ...line, quantity: e.target.value })} style={field} /></label>
            <label style={label}>Unité<input required value={line.unit} onChange={e => setLine({ ...line, unit: e.target.value })} style={field} /></label>
            <label style={label}>Coût unitaire<input required type="number" min="0" step="0.01" value={line.unit_cost} onChange={e => setLine({ ...line, unit_cost: e.target.value })} style={field} /></label>
            <label style={label}>Devise<select value={line.currency} onChange={e => setLine({ ...line, currency: e.target.value })} style={field}><option>DJF</option><option>USD</option><option>EUR</option></select></label>
            <label style={label}>Période budgétaire<input value={line.period} onChange={e => setLine({ ...line, period: e.target.value })} placeholder="2027" style={field} /></label>
            <label style={label}>Source envisagée<input value={line.funding_source} onChange={e => setLine({ ...line, funding_source: e.target.value })} style={field} /></label>
            <label style={{ ...label, gridColumn: "1 / -1" }}>Hypothèse de calcul<textarea value={line.assumption} onChange={e => setLine({ ...line, assumption: e.target.value })} style={{ ...field, minHeight: 65 }} /></label>
            <label style={{ ...label, gridColumn: "1 / -1" }}>Justification<textarea value={line.justification} onChange={e => setLine({ ...line, justification: e.target.value })} style={{ ...field, minHeight: 65 }} /></label>
          </>}
          {kind === "funding_source" && <>
            <label style={label}>Nom de la source<input required value={funding.name} onChange={e => setFunding({ ...funding, name: e.target.value })} style={field} /></label>
            <label style={label}>Type<select value={funding.source_type} onChange={e => setFunding({ ...funding, source_type: e.target.value })} style={field}><option value="public">Financement public</option><option value="donor">Partenaire / bailleur</option><option value="institutional">Contribution institutionnelle</option><option value="private">Autre contribution</option></select></label>
            <label style={label}>Montant attendu<input type="number" min="0" step="0.01" value={funding.expected_amount} onChange={e => setFunding({ ...funding, expected_amount: e.target.value })} style={field} /></label>
            <label style={label}>Montant acquis<input type="number" min="0" step="0.01" value={funding.secured_amount} onChange={e => setFunding({ ...funding, secured_amount: e.target.value })} style={field} /></label>
            <label style={label}>Devise<select value={funding.currency} onChange={e => setFunding({ ...funding, currency: e.target.value })} style={field}><option>DJF</option><option>USD</option><option>EUR</option></select></label>
            <label style={label}>Référence<input value={funding.reference} onChange={e => setFunding({ ...funding, reference: e.target.value })} style={field} /></label>
            <label style={{ ...label, gridColumn: "1 / -1" }}>Notes<textarea value={funding.notes} onChange={e => setFunding({ ...funding, notes: e.target.value })} style={{ ...field, minHeight: 65 }} /></label>
          </>}
          {kind === "expenditure" && <>
            <label style={label}>Référence justificative<input required value={expense.reference} onChange={e => setExpense({ ...expense, reference: e.target.value })} style={field} /></label>
            <label style={label}>Libellé<input required value={expense.label} onChange={e => setExpense({ ...expense, label: e.target.value })} style={field} /></label>
            <label style={label}>Date<input required type="date" value={expense.expenditure_date} onChange={e => setExpense({ ...expense, expenditure_date: e.target.value })} style={field} /></label>
            <label style={label}>Montant<input required type="number" min="0.01" step="0.01" value={expense.amount} onChange={e => setExpense({ ...expense, amount: e.target.value })} style={field} /></label>
            <label style={label}>Devise<select value={expense.currency} onChange={e => setExpense({ ...expense, currency: e.target.value })} style={field}><option>DJF</option><option>USD</option><option>EUR</option></select></label>
            <label style={label}>Ligne budgétaire<select value={expense.budget_line_id} onChange={e => setExpense({ ...expense, budget_line_id: e.target.value })} style={field}><option value="">Non associée</option>{data.lines.map(item => <option key={item.id} value={item.id}>{item.label}</option>)}</select></label>
            <label style={label}>Source de financement<select value={expense.funding_source_id} onChange={e => setExpense({ ...expense, funding_source_id: e.target.value })} style={field}><option value="">Non précisée</option>{data.funding_sources.map(item => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>
            <label style={{ ...label, gridColumn: "1 / -1" }}>Référence de la pièce / justificatif<textarea value={expense.evidence_reference} onChange={e => setExpense({ ...expense, evidence_reference: e.target.value })} style={{ ...field, minHeight: 65 }} /></label>
          </>}
          <div style={{ gridColumn: "1 / -1" }}><button disabled={saving} style={primary}>{saving ? "Enregistrement…" : "Enregistrer"}</button></div>
        </form>
      </section>

      <section style={card}><h2 style={{ marginTop: 0 }}>Lignes budgétaires</h2>{data.lines.length === 0 ? <p style={{ color: "#718096" }}>Aucune ligne pour le moment.</p> : <div style={{ overflowX: "auto" }}><table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}><thead><tr>{["Libellé", "Catégorie", "Quantité", "Coût unitaire", "Montant", "Devise", "Statut"].map(x => <th key={x} style={{ textAlign: "left", padding: 9, borderBottom: "1px solid #e6eaf1" }}>{x}</th>)}<th style={{ textAlign: "left", padding: 9, borderBottom: "1px solid #e6eaf1" }}>Validation</th></tr></thead><tbody>{data.lines.map(item => <tr key={item.id}>{[item.label, item.category, item.quantity + " " + item.unit, item.unit_cost, item.amount, item.currency, item.status].map((v, i) => <td key={i} style={{ padding: 9, borderBottom: "1px solid #eef1f5" }}>{v}</td>)}<td style={{ padding: 9, borderBottom: "1px solid #eef1f5" }}>{item.status === "draft" && <button disabled={reviewingId === item.id} onClick={() => validateBudgetLine(item.id)} style={{ ...primary, padding: "6px 9px", fontSize: 11 }}>Valider</button>}</td></tr>)}</tbody></table></div>}</section>

      <section style={card}><h2 style={{ marginTop: 0 }}>Sources de financement</h2>{data.funding_sources.length === 0 ? <p style={{ color: "#718096" }}>Aucune source enregistrée.</p> : data.funding_sources.map(item => <div key={item.id} style={{ padding: "10px 0", borderBottom: "1px solid #eef1f5", display: "flex", justifyContent: "space-between", gap: 12, flexWrap: "wrap" }}><div><strong>{item.name}</strong><div style={{ color: "#718096", fontSize: 12 }}>{item.source_type} · {item.status}</div></div><div style={{ textAlign: "right", fontSize: 13 }}>Acquis : {Number(item.secured_amount).toLocaleString("fr-FR")} {item.currency}<br />Attendu : {Number(item.expected_amount).toLocaleString("fr-FR")} {item.currency}</div></div>)}</section>

      <section style={card}><h2 style={{ marginTop: 0 }}>Dépenses enregistrées</h2><p style={{ color: "#718096", fontSize: 13 }}>Une dépense saisie n'est pas considérée comme vérifiée. La validation par une personne habilitée est requise avant son inclusion dans les totaux de dépenses vérifiées.</p>{data.expenditures.length === 0 ? <p style={{ color: "#718096" }}>Aucune dépense enregistrée.</p> : data.expenditures.map(item => <div key={item.id} style={{ padding: "10px 0", borderBottom: "1px solid #eef1f5", display: "flex", justifyContent: "space-between", gap: 12, flexWrap: "wrap" }}><div><strong>{item.reference} · {item.label}</strong><div style={{ color: "#718096", fontSize: 12 }}>{item.expenditure_date} · {item.verification_status}</div></div><div style={{ display: "grid", justifyItems: "end", gap: 6 }}><strong>{Number(item.amount).toLocaleString("fr-FR")} {item.currency}</strong>{item.verification_status === "unverified" && <div style={{ display: "flex", gap: 6 }}><button disabled={reviewingId === item.id} onClick={() => reviewExpenditure(item.id, "verified")} style={{ ...primary, padding: "6px 9px", fontSize: 11 }}>Vérifier</button><button disabled={reviewingId === item.id} onClick={() => reviewExpenditure(item.id, "rejected")} style={{ ...primary, background: "#fff", color: "#a33", border: "1px solid #eccaca", padding: "6px 9px", fontSize: 11 }}>Rejeter</button></div>}</div></div>)}</section>

      <div style={{ display: "flex", gap: 10, marginBottom: 40, flexWrap: "wrap" }}><button onClick={() => router.push(`/projects/${id}/planning`)} style={{ ...primary, background: "#fff", color: "#5142a8", border: "1px solid #ddd8f5" }}>← Planification WBS/Gantt</button><button onClick={() => router.push("/")} style={{ ...primary, background: "#fff", color: "#5142a8", border: "1px solid #ddd8f5" }}>Retour au portefeuille</button></div>
    </div>
  </main>;
}
