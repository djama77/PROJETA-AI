"use client";

import { useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";

type Project = {
  id: number;
  name: string;
  sector: string;
  location: string;
  stage: string;
  stageCode: string;
  referenceCode: string;
  versionNumber: number;
  progress: number;
  updated: string;
};

const initialProjects: Project[] = [];
const stageLabels: Record<string, string> = {
  idee: "Idée", diagnostic: "Diagnostic", conception: "Conception",
  planification: "Planification", mise_en_oeuvre: "Mise en œuvre",
  suspendu: "Suspendu", cloture: "Clôturé", annule: "Annulé"
};
const nextStages: Record<string, string[]> = {
  idee: ["diagnostic", "annule"], diagnostic: ["idee", "conception", "suspendu", "annule"],
  conception: ["diagnostic", "planification", "suspendu", "annule"],
  planification: ["conception", "mise_en_oeuvre", "suspendu", "annule"],
  mise_en_oeuvre: ["planification", "suspendu", "cloture"],
  suspendu: ["diagnostic", "conception", "planification", "mise_en_oeuvre", "annule"],
  cloture: [], annule: []
};

const navigation = [
  { group: "ESPACE DE TRAVAIL", items: [{ label: "Tableau de bord", icon: "⌂" }, { label: "Mes projets", icon: "▦" }, { label: "Bibliothèque documentaire", icon: "▤" }] },
  { group: "CONCEPTION DU PROJET", items: [{ label: "Diagnostic & besoins", icon: "⌕" }, { label: "Parties prenantes", icon: "♧" }, { label: "Objectifs & résultats", icon: "◎" }, { label: "Cadre logique", icon: "▥" }] },
  { group: "PLANIFICATION", items: [{ label: "Activités & WBS", icon: "☷" }, { label: "Calendrier Gantt", icon: "▥" }, { label: "Budget & ressources", icon: "◫" }, { label: "Risques & gouvernance", icon: "◇" }] },
  { group: "PILOTAGE", items: [{ label: "Suivi-évaluation", icon: "⌁" }, { label: "Rapports & livrables", icon: "▧" }] }
];

const modules = [
  { title: "Diagnostic & besoins", text: "Analyser le contexte, les problèmes, les besoins et les opportunités.", icon: "⌕", status: "Disponible" },
  { title: "Objectifs & cadre logique", text: "Relier objectifs, résultats, activités, indicateurs et hypothèses.", icon: "◎", status: "Disponible" },
  { title: "Planification & Gantt", text: "Décomposer le travail, organiser les tâches et les échéances.", icon: "▥", status: "Disponible" },
  { title: "Budget & ressources", text: "Estimer les coûts, les moyens nécessaires et les financements.", icon: "◫", status: "Disponible" },
  { title: "Risques & gouvernance", text: "Évaluer les risques, répartir les responsabilités et tracer les décisions.", icon: "◇", status: "Disponible" },
  { title: "Suivi-évaluation", text: "Suivre les indicateurs, les valeurs observées et les résultats vérifiés.", icon: "⌁", status: "Disponible" }
];

export default function Home() {
  const router = useRouter();
  const [projects, setProjects] = useState(initialProjects);
  const [currentUser, setCurrentUser] = useState<{ full_name: string; email: string } | null>(null);
  const [currentRole, setCurrentRole] = useState("viewer");
  const [loadingProjects, setLoadingProjects] = useState(true);
  const [active, setActive] = useState("Tableau de bord");
  const [showForm, setShowForm] = useState(false);
  const [projectName, setProjectName] = useState("");
  const [projectSector, setProjectSector] = useState("");
  const [notice, setNotice] = useState("");
  const [portfolioSearch, setPortfolioSearch] = useState("");
  const [portfolioStage, setPortfolioStage] = useState("all");
  const [transitionTargets, setTransitionTargets] = useState<Record<number, string>>({});
  const [transitionReasons, setTransitionReasons] = useState<Record<number, string>>({});
  const [transitioningProjectId, setTransitioningProjectId] = useState<number | null>(null);
  const [expandedProjectId, setExpandedProjectId] = useState<number | null>(null);
  const [projectHistories, setProjectHistories] = useState<Record<number, { versions: Array<{ id: number; version_number: number; change_summary: string; created_at: string }>; lifecycle: Array<{ id: number; from_stage: string; to_stage: string; reason: string; created_at: string }> }>>({});

  useEffect(() => {
    let active = true;
    async function loadWorkspace() {
      try {
        const sessionResponse = await fetch("/api/auth/me", { cache: "no-store" });
        if (sessionResponse.status === 401) { router.replace("/login"); return; }
        if (!sessionResponse.ok) throw new Error("Session non vérifiable.");
        const session = await sessionResponse.json();
        if (active) { setCurrentUser(session.user); setCurrentRole(session.role || "viewer"); }
        const projectsResponse = await fetch("/api/projects/portfolio?limit=200", { cache: "no-store" });
        if (projectsResponse.status === 401) { router.replace("/login"); return; }
        if (!projectsResponse.ok) throw new Error("Impossible de charger les projets.");
        const portfolio = await projectsResponse.json();
        const records = Array.isArray(portfolio) ? portfolio : (portfolio.items || []);
        if (active) setProjects(records.map((item: { id: number; title: string; reference_code?: string; version_number?: number; sector?: string | null; location?: string | null; stage: string; updated_at: string }) => ({
          id: item.id, name: item.title, sector: item.sector || "À préciser", location: item.location || "À définir",
          stageCode: item.stage, stage: stageLabels[item.stage] || item.stage,
          referenceCode: item.reference_code || "—", versionNumber: item.version_number || 1,
          progress: 0, updated: new Date(item.updated_at).toLocaleDateString("fr-FR")
        })));
      } catch (error) {
        if (active) setNotice(error instanceof Error ? error.message : "Erreur de chargement.");
      } finally { if (active) setLoadingProjects(false); }
    }
    loadWorkspace();
    return () => { active = false; };
  }, [router]);

  async function logout() {
    try {
      await fetch("/api/auth/logout", { method: "POST", cache: "no-store" });
    } finally {
      // Always leave the protected workspace; the API route clears local cookies
      // even when the upstream revocation service is temporarily unavailable.
      router.replace("/login");
      router.refresh();
    }
  }

  const total = projects.length;
  const average = useMemo(() => Math.round(projects.reduce((sum, p) => sum + p.progress, 0) / Math.max(total, 1)), [projects, total]);

  async function addProject(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (projectName.trim().length < 3) return;
    try {
      const response = await fetch("/api/projects", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title: projectName.trim(), sector: projectSector.trim() || null, location: null, stage: "idee" })
      });
      const data = await response.json().catch(() => ({}));
      if (response.status === 401) { router.replace("/login"); return; }
      if (!response.ok) throw new Error(data.detail || "La création du projet a échoué.");
      setProjects(current => [{ id: data.id, name: data.title, sector: data.sector || "À préciser", location: data.location || "À définir", stageCode: data.stage, stage: stageLabels[data.stage] || data.stage, referenceCode: data.reference_code || "—", versionNumber: data.version_number || 1, progress: 0, updated: new Date(data.updated_at).toLocaleDateString("fr-FR") }, ...current]);
      setProjectName("");
      setProjectSector("");
      setShowForm(false);
      setActive("Mes projets");
      setNotice("Projet enregistré dans la base de données de votre organisation.");
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "Erreur lors de la création du projet.");
    }
  }

  const visibleProjects = projects.filter(project =>
    (portfolioStage === "all" || project.stageCode === portfolioStage) &&
    (project.name.toLocaleLowerCase("fr").includes(portfolioSearch.toLocaleLowerCase("fr")) ||
     project.referenceCode.toLocaleLowerCase("fr").includes(portfolioSearch.toLocaleLowerCase("fr")))
  );

  async function loadProjectHistory(projectId: number) {
    if (expandedProjectId === projectId) { setExpandedProjectId(null); return; }
    setExpandedProjectId(projectId);
    if (projectHistories[projectId]) return;
    try {
      const response = await fetch("/api/projects/" + projectId + "/history", { cache: "no-store" });
      const data = await response.json().catch(() => ({}));
      if (response.status === 401) { router.replace("/login"); return; }
      if (!response.ok) throw new Error(data.detail || "Impossible de charger l'historique.");
      setProjectHistories(current => ({ ...current, [projectId]: data }));
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "Erreur de chargement de l'historique.");
    }
  }

  async function transitionProject(project: Project) {
    const target = transitionTargets[project.id] || nextStages[project.stageCode]?.[0];
    const reason = (transitionReasons[project.id] || "").trim();
    if (!target || reason.length < 10) {
      setNotice("Choisissez une étape autorisée et saisissez une justification d'au moins 10 caractères.");
      return;
    }
    setTransitioningProjectId(project.id);
    try {
      const response = await fetch("/api/projects/transition", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ project_id: project.id, to_stage: target, reason })
      });
      const data = await response.json().catch(() => ({}));
      if (response.status === 401) { router.replace("/login"); return; }
      if (!response.ok) throw new Error(data.detail || "La transition a été refusée.");
      setProjects(current => current.map(item => item.id === project.id ? {
        ...item, stageCode: data.stage, stage: stageLabels[data.stage] || data.stage,
        versionNumber: data.version_number, updated: new Date(data.updated_at).toLocaleDateString("fr-FR")
      } : item));
      setTransitionReasons(current => ({ ...current, [project.id]: "" }));
      setNotice("Étape du projet mise à jour. Une nouvelle version et un événement d'historique ont été enregistrés.");
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "Erreur lors de la transition.");
    } finally { setTransitioningProjectId(null); }
  }

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="#" onClick={() => setActive("Tableau de bord")}>
          <span className="brand-mark">P</span>
          <span><strong>PROJETA<span className="brand-ai"> AI</span></strong><small>PROJECT WORKSPACE</small></span>
        </a>
        <button className="workspace-switch"><span className="workspace-dot" /> Espace personnel <span className="chevron">⌄</span></button>
        <nav className="side-nav">
          {navigation.map(section => (
            <div className="nav-section" key={section.group}>
              <p>{section.group}</p>
              {section.items.map(item => (
                <button key={item.label} className={active === item.label ? "nav-link active" : "nav-link"} onClick={() => { if (item.label === "Bibliothèque documentaire") { window.location.href = "/documents"; return; } if ((item.label === "Activités & WBS" || item.label === "Calendrier Gantt") && projects.length > 0) { router.push("/projects/" + projects[0].id + "/planning"); return; } if (item.label === "Risques & gouvernance" && projects.length > 0) { router.push("/projects/" + projects[0].id + "/governance"); return; } setActive(item.label); setNotice(item.label === "Tableau de bord" || item.label === "Mes projets" ? "" : "Ce module est prévu dans la feuille de route. Son développement commencera après validation du socle."); }}>
                  <span className="nav-icon">{item.icon}</span>{item.label}
                </button>
              ))}
            </div>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="help-card"><span className="help-icon">✦</span><strong>Besoin d'un guide ?</strong><p>PROJETA AI vous accompagnera étape par étape dans le montage de vos projets.</p><a href="https://github.com/djama77/PROJETA-AI/blob/main/docs/cahier-des-charges/CAHIER_DES_CHARGES.md" target="_blank" rel="noreferrer">Consulter le cahier des charges ↗</a></div>
          <div className="profile"><div className="avatar">{(currentUser?.full_name || "U").charAt(0).toUpperCase()}</div><div><strong>{currentUser?.full_name || "Utilisateur"}</strong><small>Compte authentifié</small></div><span className="more">···</span></div>
        </div>
      </aside>

      <section className="main-area">
        <header className="topbar"><div className="breadcrumb">Espace de travail <span>/</span> <strong>{active}</strong></div><div className="top-actions"><span className="status-pill"><i /> Session sécurisée</span><span className="user-email">{currentUser?.email || "Chargement du compte..."}</span><button className="secondary-button logout-button" onClick={logout}>Déconnexion</button></div></header>
        <div className="page-content">
          {active === "Tableau de bord" ? (
            <>
              <div className="welcome-row"><div><div className="eyebrow">VOTRE ESPACE PROJET</div><h1>Bonjour et bienvenue <span>✦</span></h1><p className="subtitle">Transformez vos idées en projets structurés, planifiés et mesurables.</p></div>{["admin", "project_manager", "editor"].includes(currentRole) && <button className="primary-button" onClick={() => setShowForm(true)}><span>＋</span> Nouveau projet</button>}</div>
              {notice && <div className="notice">{notice}<button onClick={() => setNotice("")}>×</button></div>}
              <div className="stats-grid">
                <article className="stat-card"><div className="stat-top"><span>Projets dans l'espace</span><span className="stat-icon violet">▦</span></div><strong>{total.toString().padStart(2, "0")}</strong><small>Projets enregistrés dans votre organisation</small></article>
                <article className="stat-card"><div className="stat-top"><span>En cours de conception</span><span className="stat-icon blue">◷</span></div><strong>{projects.filter(p => p.stage !== "Idée").length.toString().padStart(2, "0")}</strong><small>Diagnostic ou conception</small></article>
                <article className="stat-card"><div className="stat-top"><span>Avancement moyen</span><span className="stat-icon green">↗</span></div><strong>{average}%</strong><small>Avancement indicatif non renseigné : 0 % par défaut</small></article>
              </div>

              <div className="section-heading"><div><h2>Vos projets</h2><p>Retrouvez et poursuivez vos travaux de conception.</p></div><button className="text-button" onClick={() => setActive("Mes projets")}>Voir tous les projets <span>→</span></button></div>
              <div className="project-list">
                {loadingProjects ? <p className="empty-projects">Chargement des projets…</p> : projects.length === 0 ? <p className="empty-projects">Aucun projet enregistré. Créez votre premier projet.</p> : projects.slice(0, 3).map(project => <article className="project-card" key={project.id}><div className="project-symbol">{project.name.charAt(0).toUpperCase()}</div><div className="project-main"><div className="project-title-line"><h3>{project.name}</h3><span className={"stage stage-" + project.stage.toLowerCase()}>{project.stage}</span></div><a href={"/projects/" + project.id + "/diagnostic"} style={{ display: "inline-block", margin: "5px 0 8px", color: "#5e4bd0", fontSize: 12, fontWeight: 700, textDecoration: "none" }}>Ouvrir le diagnostic →</a><p>{project.sector} <span>·</span> {project.location}</p><div className="progress-line"><span style={{ width: project.progress + "%" }} /></div><small>{project.progress}% de progression <em>{project.updated}</em></small></div><button className="more-button" aria-label={"Options pour " + project.name}>···</button></article>)}
              </div>
              <div className="section-heading modules-heading"><div><h2>Les outils de PROJETA AI</h2><p>Un parcours méthodologique, du diagnostic au suivi-évaluation.</p></div></div>
              <div className="module-grid">{modules.map(module => <button className="module-card" key={module.title} onClick={() => { if (module.title === "Diagnostic & besoins" && projects.length > 0) { router.push("/projects/" + projects[0].id + "/diagnostic"); return; } if (module.title === "Objectifs & cadre logique" && projects.length > 0) { router.push("/projects/" + projects[0].id + "/objectives"); return; } if (module.title === "Planification & Gantt" && projects.length > 0) { router.push("/projects/" + projects[0].id + "/planning"); return; } if (module.title === "Risques & gouvernance" && projects.length > 0) { router.push("/projects/" + projects[0].id + "/governance"); return; } setActive(module.title); setNotice(["Diagnostic & besoins", "Objectifs & cadre logique", "Planification & Gantt", "Risques & gouvernance"].includes(module.title) ? "Créez d’abord un projet pour ouvrir ce module." : module.title + " : module en cours de développement."); }}><span className="module-icon">{module.icon}</span><span className="module-status">{module.status}</span><strong>{module.title}</strong><p>{module.text}</p><span className="module-arrow">Explorer →</span></button>)}</div>
            </>
          ) : active === "Mes projets" ? (
            <><div className="welcome-row"><div><div className="eyebrow">GESTION DE VOTRE PORTEFEUILLE</div><h1>Portefeuille de projets</h1><p className="subtitle">Suivez les dossiers, leurs références, leurs versions et leurs étapes de validation.</p></div>{["admin", "project_manager", "editor"].includes(currentRole) && <button className="primary-button" onClick={() => setShowForm(true)}>＋ Nouveau projet</button>}</div>{notice && <div className="notice">{notice}<button onClick={() => setNotice("")}>×</button></div>}<div className="portfolio-toolbar"><input aria-label="Rechercher un projet" value={portfolioSearch} onChange={event => setPortfolioSearch(event.target.value)} placeholder="Rechercher par nom ou référence…" /><select aria-label="Filtrer par étape" value={portfolioStage} onChange={event => setPortfolioStage(event.target.value)}><option value="all">Toutes les étapes</option>{Object.entries(stageLabels).map(([code, label]) => <option key={code} value={code}>{label}</option>)}</select><span>{visibleProjects.length} projet(s) affiché(s)</span></div><div className="project-list full-list">{loadingProjects ? <p className="empty-projects">Chargement du portefeuille…</p> : visibleProjects.length === 0 ? <p className="empty-projects">Aucun projet ne correspond à votre recherche.</p> : visibleProjects.map(project => <article className="project-card portfolio-card" key={project.id}><div className="project-symbol">{project.name.charAt(0).toUpperCase()}</div><div className="project-main"><div className="project-title-line"><h3>{project.name}</h3><span className={"stage stage-" + project.stageCode}>{project.stage}</span></div><p><strong>{project.referenceCode}</strong> · {project.sector} · {project.location} · Version {project.versionNumber}</p><small>Dernière mise à jour : {project.updated}</small><div style={{ marginTop: 8 }}><a href={"/projects/" + project.id + "/diagnostic"} style={{ color: "#5e4bd0", fontSize: 12, fontWeight: 700, textDecoration: "none" }}>Ouvrir le diagnostic →</a><span style={{ margin: "0 8px", color: "#c0c6d2" }}>·</span><a href={"/projects/" + project.id + "/budget"} style={{ color: "#5e4bd0", fontSize: 12, fontWeight: 700, textDecoration: "none" }}>Budget & ressources →</a><span style={{ margin: "0 8px", color: "#c0c6d2" }}>·</span><a href={"/projects/" + project.id + "/governance"} style={{ color: "#5e4bd0", fontSize: 12, fontWeight: 700, textDecoration: "none" }}>Risques & gouvernance →</a><span style={{ margin: "0 8px", color: "#c0c6d2" }}>·</span><a href={"/projects/" + project.id + "/monitoring"} style={{ color: "#5e4bd0", fontSize: 12, fontWeight: 700, textDecoration: "none" }}>Suivi-évaluation →</a></div>{["admin", "project_manager"].includes(currentRole) && nextStages[project.stageCode]?.length > 0 && <div className="transition-controls"><select aria-label={"Nouvelle étape pour " + project.name} value={transitionTargets[project.id] || nextStages[project.stageCode][0]} onChange={event => setTransitionTargets(current => ({ ...current, [project.id]: event.target.value }))}>{nextStages[project.stageCode].map(code => <option key={code} value={code}>{stageLabels[code]}</option>)}</select><input aria-label={"Justification pour " + project.name} value={transitionReasons[project.id] || ""} onChange={event => setTransitionReasons(current => ({ ...current, [project.id]: event.target.value }))} placeholder="Justification obligatoire (10 caractères min.)" /><button className="secondary-button" disabled={transitioningProjectId === project.id} onClick={() => transitionProject(project)}>{transitioningProjectId === project.id ? "Enregistrement…" : "Valider l'étape"}</button></div>}<div className="history-toggle-row"><button className="text-button" onClick={() => loadProjectHistory(project.id)}>{expandedProjectId === project.id ? "Masquer l'historique" : "Voir les versions et l'historique"} ↓</button></div>{expandedProjectId === project.id && <div className="history-panel">{!projectHistories[project.id] ? <p>Chargement de l'historique…</p> : <><div><strong>Versions du projet</strong>{projectHistories[project.id].versions.length === 0 ? <p>Aucune version disponible.</p> : projectHistories[project.id].versions.map(version => <p key={version.id}>V{version.version_number} · {version.change_summary} · {new Date(version.created_at).toLocaleDateString("fr-FR")}</p>)}</div><div><strong>Historique des étapes</strong>{projectHistories[project.id].lifecycle.length === 0 ? <p>Aucune transition enregistrée.</p> : projectHistories[project.id].lifecycle.map(event => <p key={event.id}>{stageLabels[event.from_stage] || event.from_stage} → {stageLabels[event.to_stage] || event.to_stage} · {event.reason} · {new Date(event.created_at).toLocaleDateString("fr-FR")}</p>)}</div></>}</div>}</div></article>)}</div></>
          ) : (
            <div className="coming-panel"><span className="coming-icon">✦</span><div className="eyebrow">MODULE EN PRÉPARATION</div><h1>{active}</h1><p>Cette fonctionnalité figure dans le cahier des charges de PROJETA AI. Elle sera développée progressivement, avec les règles méthodologiques, les contrôles de cohérence et les références documentaires nécessaires.</p><button className="secondary-button" onClick={() => setActive("Tableau de bord")}>← Retour au tableau de bord</button></div>
          )}
          <footer className="footer"><span>PROJETA AI <b>·</b> Construire des projets cohérents et mesurables.</span><span>Version 0.1.0 — Prototype d'interface</span></footer>
        </div>
      </section>

      {showForm && <div className="modal-backdrop" role="presentation" onMouseDown={event => { if (event.target === event.currentTarget) setShowForm(false); }}><form className="modal" onSubmit={addProject}><div className="modal-head"><div><div className="eyebrow">NOUVEAU DOSSIER</div><h2>Créer un projet</h2></div><button type="button" className="close-button" onClick={() => setShowForm(false)}>×</button></div><label>Nom du projet<input autoFocus required value={projectName} onChange={event => setProjectName(event.target.value)} placeholder="Ex. Projet d'insertion professionnelle" /></label><label>Secteur ou domaine<input value={projectSector} onChange={event => setProjectSector(event.target.value)} placeholder="Ex. Emploi, santé, éducation..." /></label><div className="modal-note">Le projet sera enregistré dans la base de données de votre organisation et visible par les membres autorisés.</div><div className="modal-actions"><button type="button" className="secondary-button" onClick={() => setShowForm(false)}>Annuler</button><button type="submit" className="primary-button">Créer le projet</button></div></form></div>}
    </main>
  );
}