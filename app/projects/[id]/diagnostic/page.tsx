"use client";

import { FormEvent, useCallback, useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";

type Diagnostic = {
  context_summary: string;
  territorial_context: string;
  institutional_context: string;
  problem_statement: string;
  problem_causes: string;
  problem_effects: string;
  target_groups: string;
  opportunities: string;
  constraints: string;
  strengths: string;
  weaknesses: string;
  swot_opportunities: string;
  threats: string;
  evidence_notes: string;
  status?: string;
};

type Stakeholder = {
  name: string;
  category: string;
  interest_level: number;
  influence_level: number;
  position: string;
  expectations: string;
  contribution: string;
  engagement_strategy: string;
};

type Need = {
  title: string;
  description: string;
  target_group: string;
  priority: number;
  evidence: string;
};

const emptyDiagnostic: Diagnostic = {
  context_summary: "", territorial_context: "", institutional_context: "",
  problem_statement: "", problem_causes: "", problem_effects: "", target_groups: "",
  opportunities: "", constraints: "", strengths: "", weaknesses: "",
  swot_opportunities: "", threats: "", evidence_notes: ""
};

const emptyStakeholder: Stakeholder = {
  name: "", category: "", interest_level: 3, influence_level: 3, position: "unknown",
  expectations: "", contribution: "", engagement_strategy: ""
};

const emptyNeed: Need = { title: "", description: "", target_group: "", priority: 3, evidence: "" };

const fieldStyle = {
  width: "100%", border: "1px solid #dfe5ef", borderRadius: 10, padding: "11px 12px",
  color: "#17243a", background: "#fff", font: "inherit", boxSizing: "border-box" as const
};
const labelStyle = { display: "grid", gap: 7, color: "#46536a", fontSize: 13, fontWeight: 600 as const };
const panelStyle = { background: "#fff", border: "1px solid #e6eaf1", borderRadius: 16, padding: 22, marginBottom: 18 };
const buttonStyle = { border: 0, borderRadius: 9, background: "#6857df", color: "#fff", padding: "11px 16px", fontWeight: 700, cursor: "pointer" as const };

export default function DiagnosticPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const projectId = params.id;
  const [projectName, setProjectName] = useState("Projet");
  const [diagnostic, setDiagnostic] = useState<Diagnostic>(emptyDiagnostic);
  const [stakeholders, setStakeholders] = useState<Stakeholder[]>([]);
  const [needs, setNeeds] = useState<Need[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");
  const [canValidate, setCanValidate] = useState(false);

  const load = useCallback(async () => {
    try {
      const [workspaceResponse, projectResponse, sessionResponse] = await Promise.all([
        fetch(`/api/projects/${projectId}/diagnostic`, { cache: "no-store" }),
        fetch(`/api/projects/portfolio?limit=200`, { cache: "no-store" }),
        fetch("/api/auth/me", { cache: "no-store" })
      ]);
      if ([workspaceResponse.status, projectResponse.status, sessionResponse.status].includes(401)) {
        router.replace("/login");
        return;
      }
      const workspace = await workspaceResponse.json();
      if (!workspaceResponse.ok) throw new Error(workspace.detail || "Impossible de charger le diagnostic.");
      const portfolio = await projectResponse.json();
      if (!projectResponse.ok) throw new Error(portfolio.detail || "Impossible de vérifier le projet.");
      const project = (portfolio.items || portfolio).find((item: { id: number }) => item.id === Number(projectId));
      if (!project) throw new Error("Projet introuvable dans votre organisation.");
      const session = await sessionResponse.json();
      setProjectName(project.title);
      setCanValidate(["admin", "project_manager", "reviewer"].includes(session.role || ""));
      if (workspace.diagnostic) setDiagnostic({ ...emptyDiagnostic, ...workspace.diagnostic });
      setStakeholders((workspace.stakeholders || []).map((item: Stakeholder) => ({ ...item, category: item.category || "", expectations: item.expectations || "", contribution: item.contribution || "", engagement_strategy: item.engagement_strategy || "" })));
      setNeeds((workspace.needs || []).map((item: Need) => ({ ...item, description: item.description || "", target_group: item.target_group || "", evidence: item.evidence || "" })));
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Erreur de chargement.");
    } finally {
      setLoading(false);
    }
  }, [projectId, router]);

  useEffect(() => { load(); }, [load]);

  function updateField(key: keyof Diagnostic, value: string) {
    setDiagnostic(current => ({ ...current, [key]: value }));
  }

  async function save(event?: FormEvent) {
    event?.preventDefault();
    setSaving(true);
    setMessage("");
    try {
      const response = await fetch(`/api/projects/${projectId}/diagnostic`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ diagnostic, stakeholders, needs })
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "L'enregistrement a échoué.");
      setDiagnostic({ ...emptyDiagnostic, ...data.diagnostic });
      setStakeholders(data.stakeholders || []);
      setNeeds(data.needs || []);
      setMessage("Diagnostic, besoins et parties prenantes enregistrés.");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Erreur d'enregistrement.");
    } finally {
      setSaving(false);
    }
  }

  async function validate() {
    setSaving(true);
    setMessage("");
    try {
      const response = await fetch(`/api/projects/${projectId}/diagnostic/validate`, { method: "POST" });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "La validation a échoué.");
      setDiagnostic(current => ({ ...current, status: data.diagnostic?.status || "validated" }));
      setMessage("Diagnostic validé. Toute modification ultérieure le replacera en brouillon.");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Erreur de validation.");
    } finally {
      setSaving(false);
    }
  }

  if (loading) return <main style={{ padding: 36, fontFamily: "Arial" }}>Chargement de l'espace diagnostic…</main>;

  const textArea = (label: string, key: keyof Diagnostic, hint: string) => (
    <label style={labelStyle}>{label}
      <textarea rows={4} value={diagnostic[key] || ""} onChange={event => updateField(key, event.target.value)} placeholder={hint} style={{ ...fieldStyle, resize: "vertical" }} />
    </label>
  );

  return (
    <main style={{ minHeight: "100vh", background: "#f5f7fb", color: "#172033", padding: "28px clamp(16px, 4vw, 56px)", fontFamily: "Arial, sans-serif" }}>
      <div style={{ maxWidth: 1120, margin: "0 auto" }}>
        <a href="/" style={{ color: "#53627a", textDecoration: "none", fontSize: 14 }}>← Retour au portefeuille</a>
        <header style={{ display: "flex", flexWrap: "wrap", alignItems: "flex-end", justifyContent: "space-between", gap: 18, margin: "25px 0" }}>
          <div><div style={{ color: "#6857df", fontSize: 12, fontWeight: 700, letterSpacing: 1.4 }}>CONCEPTION DU PROJET / LOT 1</div><h1 style={{ fontSize: "clamp(27px,4vw,38px)", margin: "9px 0" }}>Diagnostic & analyse des besoins</h1><p style={{ color: "#68758a", margin: 0 }}>{projectName} · Diagnostic de contexte, problème central, besoins et acteurs.</p></div>
          <span style={{ borderRadius: 30, padding: "8px 13px", background: diagnostic.status === "validated" ? "#e4f6ed" : "#fff3db", color: diagnostic.status === "validated" ? "#18794e" : "#946200", fontSize: 12, fontWeight: 700 }}>{diagnostic.status === "validated" ? "Validé" : "Brouillon"}</span>
        </header>

        {message && <div role="status" style={{ ...panelStyle, padding: 13, color: "#46536a" }}>{message}</div>}

        <form onSubmit={save}>
          <section style={panelStyle}>
            <h2 style={{ marginTop: 0 }}>1. Contexte et justification</h2>
            <p style={{ color: "#718096", fontSize: 13 }}>Décrivez les faits documentés. Distinguez les données vérifiées des hypothèses et des informations restant à confirmer.</p>
            <div style={{ display: "grid", gap: 15 }}>
              {textArea("Résumé du contexte", "context_summary", "Situation générale, enjeux et justification du projet…")}
              {textArea("Contexte territorial", "territorial_context", "Territoire concerné, caractéristiques géographiques, sociales et économiques…")}
              {textArea("Contexte institutionnel", "institutional_context", "Politiques publiques, institutions, dispositifs et interventions existantes…")}
            </div>
          </section>

          <section style={panelStyle}>
            <h2 style={{ marginTop: 0 }}>2. Analyse du problème</h2>
            <div style={{ display: "grid", gap: 15 }}>
              {textArea("Problème central", "problem_statement", "Formulez le problème à résoudre, sans le confondre avec une solution…")}
              {textArea("Causes principales", "problem_causes", "Causes directes et indirectes identifiées…")}
              {textArea("Conséquences", "problem_effects", "Effets sur les populations, les institutions ou le territoire…")}
              {textArea("Groupes cibles", "target_groups", "Groupes concernés, bénéficiaires directs et indirects…")}
            </div>
          </section>

          <section style={panelStyle}>
            <h2 style={{ marginTop: 0 }}>3. Opportunités, contraintes et analyse SWOT</h2>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(260px,1fr))", gap: 15 }}>
              {textArea("Opportunités régionales", "opportunities", "Programmes, marchés, ressources et partenariats possibles…")}
              {textArea("Contraintes", "constraints", "Contraintes techniques, financières, institutionnelles ou territoriales…")}
              {textArea("Forces", "strengths", "Atouts internes du porteur ou du dispositif…")}
              {textArea("Faiblesses", "weaknesses", "Limites internes à prendre en compte…")}
              {textArea("Opportunités SWOT", "swot_opportunities", "Facteurs externes favorables…")}
              {textArea("Menaces", "threats", "Facteurs externes défavorables…")}
            </div>
          </section>

          <section style={panelStyle}>
            <div style={{ display: "flex", flexWrap: "wrap", alignItems: "center", justifyContent: "space-between", gap: 12 }}>
              <div><h2 style={{ margin: 0 }}>4. Besoins identifiés</h2><p style={{ color: "#718096", fontSize: 13 }}>Associez chaque besoin à un groupe cible et à un élément de preuve.</p></div>
              <button type="button" className="secondary-button" onClick={() => setNeeds(current => [...current, { ...emptyNeed }])}>＋ Ajouter un besoin</button>
            </div>
            {needs.length === 0 && <p style={{ color: "#718096" }}>Aucun besoin saisi.</p>}
            {needs.map((need, index) => <div key={index} style={{ borderTop: "1px solid #edf0f5", paddingTop: 15, marginTop: 15, display: "grid", gap: 12 }}>
              <div style={{ display: "grid", gridTemplateColumns: "2fr 1fr", gap: 12 }}>
                <label style={labelStyle}>Besoin identifié<input required value={need.title} onChange={e => setNeeds(current => current.map((item, i) => i === index ? { ...item, title: e.target.value } : item))} style={fieldStyle} /></label>
                <label style={labelStyle}>Priorité (1 à 5)<input type="number" min="1" max="5" value={need.priority} onChange={e => setNeeds(current => current.map((item, i) => i === index ? { ...item, priority: Number(e.target.value) } : item))} style={fieldStyle} /></label>
              </div>
              <label style={labelStyle}>Description<textarea rows={2} value={need.description} onChange={e => setNeeds(current => current.map((item, i) => i === index ? { ...item, description: e.target.value } : item))} style={fieldStyle} /></label>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
                <label style={labelStyle}>Groupe cible<input value={need.target_group} onChange={e => setNeeds(current => current.map((item, i) => i === index ? { ...item, target_group: e.target.value } : item))} style={fieldStyle} /></label>
                <label style={labelStyle}>Preuve / source<input value={need.evidence} onChange={e => setNeeds(current => current.map((item, i) => i === index ? { ...item, evidence: e.target.value } : item))} style={fieldStyle} /></label>
              </div>
              <button type="button" onClick={() => setNeeds(current => current.filter((_, i) => i !== index))} style={{ justifySelf: "end", border: 0, color: "#b42318", background: "transparent" }}>Supprimer ce besoin</button>
            </div>)}
          </section>

          <section style={panelStyle}>
            <div style={{ display: "flex", flexWrap: "wrap", alignItems: "center", justifyContent: "space-between", gap: 12 }}>
              <div><h2 style={{ margin: 0 }}>5. Analyse des parties prenantes</h2><p style={{ color: "#718096", fontSize: 13 }}>Identifiez les acteurs, leur influence, leurs intérêts et la stratégie de mobilisation.</p></div>
              <button type="button" className="secondary-button" onClick={() => setStakeholders(current => [...current, { ...emptyStakeholder }])}>＋ Ajouter un acteur</button>
            </div>
            {stakeholders.length === 0 && <p style={{ color: "#718096" }}>Aucune partie prenante saisie.</p>}
            {stakeholders.map((item, index) => <div key={index} style={{ borderTop: "1px solid #edf0f5", paddingTop: 15, marginTop: 15, display: "grid", gap: 12 }}>
              <div style={{ display: "grid", gridTemplateColumns: "2fr 1fr 1fr", gap: 12 }}>
                <label style={labelStyle}>Acteur / institution<input required value={item.name} onChange={e => setStakeholders(current => current.map((x, i) => i === index ? { ...x, name: e.target.value } : x))} style={fieldStyle} /></label>
                <label style={labelStyle}>Catégorie<input value={item.category} onChange={e => setStakeholders(current => current.map((x, i) => i === index ? { ...x, category: e.target.value } : x))} style={fieldStyle} /></label>
                <label style={labelStyle}>Position<select value={item.position} onChange={e => setStakeholders(current => current.map((x, i) => i === index ? { ...x, position: e.target.value } : x))} style={fieldStyle}><option value="unknown">À préciser</option><option value="supportive">Favorable</option><option value="neutral">Neutre</option><option value="resistant">Réservé</option></select></label>
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
                <label style={labelStyle}>Intérêt (1 à 5)<input type="number" min="1" max="5" value={item.interest_level} onChange={e => setStakeholders(current => current.map((x, i) => i === index ? { ...x, interest_level: Number(e.target.value) } : x))} style={fieldStyle} /></label>
                <label style={labelStyle}>Influence (1 à 5)<input type="number" min="1" max="5" value={item.influence_level} onChange={e => setStakeholders(current => current.map((x, i) => i === index ? { ...x, influence_level: Number(e.target.value) } : x))} style={fieldStyle} /></label>
              </div>
              <label style={labelStyle}>Attentes<textarea rows={2} value={item.expectations} onChange={e => setStakeholders(current => current.map((x, i) => i === index ? { ...x, expectations: e.target.value } : x))} style={fieldStyle} /></label>
              <label style={labelStyle}>Contribution potentielle<textarea rows={2} value={item.contribution} onChange={e => setStakeholders(current => current.map((x, i) => i === index ? { ...x, contribution: e.target.value } : x))} style={fieldStyle} /></label>
              <label style={labelStyle}>Stratégie de mobilisation<textarea rows={2} value={item.engagement_strategy} onChange={e => setStakeholders(current => current.map((x, i) => i === index ? { ...x, engagement_strategy: e.target.value } : x))} style={fieldStyle} /></label>
              <button type="button" onClick={() => setStakeholders(current => current.filter((_, i) => i !== index))} style={{ justifySelf: "end", border: 0, color: "#b42318", background: "transparent" }}>Supprimer cet acteur</button>
            </div>)}
          </section>

          <section style={panelStyle}>
            <h2 style={{ marginTop: 0 }}>6. Sources et éléments de preuve</h2>
            {textArea("Références documentaires", "evidence_notes", "Pour chaque information importante, indiquez le document, l'organisme, la date et la page ou section. Distinguez les faits vérifiés des hypothèses à confirmer.")}
          </section>

          <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", gap: 12, margin: "22px 0 42px" }}>
            <button type="button" className="secondary-button" onClick={() => router.push("/")}>Quitter</button>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 10 }}>
              {canValidate && <button type="button" className="secondary-button" disabled={saving} onClick={validate}>Valider le diagnostic</button>}
              <button type="submit" style={buttonStyle} disabled={saving}>{saving ? "Enregistrement…" : "Enregistrer le diagnostic"}</button>
            </div>
          </div>
        </form>
      </div>
    </main>
  );
}
