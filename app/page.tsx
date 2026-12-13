"use client";

import { useMemo, useState } from "react";

type Project = {
  id: number;
  name: string;
  sector: string;
  location: string;
  stage: string;
  progress: number;
  updated: string;
};

const initialProjects: Project[] = [
  { id: 1, name: "Insertion économique des jeunes", sector: "Emploi & développement", location: "Ali-Sabieh, Djibouti", stage: "Conception", progress: 35, updated: "Exemple de démonstration" },
  { id: 2, name: "Renforcement des services de proximité", sector: "Développement territorial", location: "À définir", stage: "Diagnostic", progress: 18, updated: "Exemple de démonstration" },
  { id: 3, name: "Programme de formation professionnelle", sector: "Éducation & formation", location: "À définir", stage: "Idée", progress: 8, updated: "Exemple de démonstration" }
];

const navigation = [
  { group: "ESPACE DE TRAVAIL", items: [{ label: "Tableau de bord", icon: "⌂" }, { label: "Mes projets", icon: "▦" }, { label: "Bibliothèque documentaire", icon: "▤" }] },
  { group: "CONCEPTION DU PROJET", items: [{ label: "Diagnostic & besoins", icon: "⌕" }, { label: "Parties prenantes", icon: "♧" }, { label: "Objectifs & résultats", icon: "◎" }, { label: "Cadre logique", icon: "▥" }] },
  { group: "PLANIFICATION", items: [{ label: "Activités & WBS", icon: "☷" }, { label: "Calendrier Gantt", icon: "▥" }, { label: "Budget & ressources", icon: "◫" }, { label: "Risques & gouvernance", icon: "◇" }] },
  { group: "PILOTAGE", items: [{ label: "Suivi-évaluation", icon: "⌁" }, { label: "Rapports & livrables", icon: "▧" }] }
];

const modules = [
  { title: "Diagnostic & besoins", text: "Analyser le contexte, les problèmes, les besoins et les opportunités.", icon: "⌕", status: "À construire" },
  { title: "Objectifs & cadre logique", text: "Relier objectifs, résultats, activités, indicateurs et hypothèses.", icon: "◎", status: "À construire" },
  { title: "Planification & Gantt", text: "Décomposer le travail, organiser les tâches et les échéances.", icon: "▥", status: "À construire" },
  { title: "Budget & ressources", text: "Estimer les coûts, les moyens nécessaires et les financements.", icon: "◫", status: "À construire" },
  { title: "Risques & gouvernance", text: "Identifier les risques et clarifier les responsabilités.", icon: "◇", status: "À construire" },
  { title: "Suivi-évaluation", text: "Définir les indicateurs, les sources et les fréquences de suivi.", icon: "⌁", status: "À construire" }
];

export default function Home() {
  const [projects, setProjects] = useState(initialProjects);
  const [active, setActive] = useState("Tableau de bord");
  const [showForm, setShowForm] = useState(false);
  const [projectName, setProjectName] = useState("");
  const [projectSector, setProjectSector] = useState("");
  const [notice, setNotice] = useState("");

  const total = projects.length;
  const average = useMemo(() => Math.round(projects.reduce((sum, p) => sum + p.progress, 0) / Math.max(total, 1)), [projects, total]);

  function addProject(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!projectName.trim()) return;
    setProjects(current => [{ id: Date.now(), name: projectName.trim(), sector: projectSector.trim() || "À préciser", location: "À définir", stage: "Idée", progress: 0, updated: "Créé dans cette session" }, ...current]);
    setProjectName("");
    setProjectSector("");
    setShowForm(false);
    setActive("Mes projets");
    setNotice("Projet ajouté à la liste de démonstration. La sauvegarde en base de données sera développée dans une prochaine étape.");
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
                <button key={item.label} className={active === item.label ? "nav-link active" : "nav-link"} onClick={() => { if (item.label === "Bibliothèque documentaire") { window.location.href = "/documents"; return; } setActive(item.label); setNotice(item.label === "Tableau de bord" || item.label === "Mes projets" ? "" : "Ce module est prévu dans la feuille de route. Son développement commencera après validation du socle."); }}>
                  <span className="nav-icon">{item.icon}</span>{item.label}
                </button>
              ))}
            </div>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="help-card"><span className="help-icon">✦</span><strong>Besoin d'un guide ?</strong><p>PROJETA AI vous accompagnera étape par étape dans le montage de vos projets.</p><a href="https://github.com/djama77/PROJETA-AI/blob/main/docs/cahier-des-charges/CAHIER_DES_CHARGES.md" target="_blank" rel="noreferrer">Consulter le cahier des charges ↗</a></div>
          <div className="profile"><div className="avatar">U</div><div><strong>Utilisateur</strong><small>Espace de démonstration</small></div><span className="more">···</span></div>
        </div>
      </aside>

      <section className="main-area">
        <header className="topbar"><div className="breadcrumb">Espace de travail <span>/</span> <strong>{active}</strong></div><div className="top-actions"><span className="status-pill"><i /> Version initiale</span><button className="icon-button" aria-label="Notifications">♧</button><div className="avatar small">U</div></div></header>
        <div className="page-content">
          {active === "Tableau de bord" ? (
            <>
              <div className="welcome-row"><div><div className="eyebrow">VOTRE ESPACE PROJET</div><h1>Bonjour et bienvenue <span>✦</span></h1><p className="subtitle">Transformez vos idées en projets structurés, planifiés et mesurables.</p></div><button className="primary-button" onClick={() => setShowForm(true)}><span>＋</span> Nouveau projet</button></div>
              {notice && <div className="notice">{notice}<button onClick={() => setNotice("")}>×</button></div>}
              <div className="stats-grid">
                <article className="stat-card"><div className="stat-top"><span>Projets dans l'espace</span><span className="stat-icon violet">▦</span></div><strong>{total.toString().padStart(2, "0")}</strong><small>Projets de démonstration inclus</small></article>
                <article className="stat-card"><div className="stat-top"><span>En cours de conception</span><span className="stat-icon blue">◷</span></div><strong>{projects.filter(p => p.stage !== "Idée").length.toString().padStart(2, "0")}</strong><small>Diagnostic ou conception</small></article>
                <article className="stat-card"><div className="stat-top"><span>Avancement moyen</span><span className="stat-icon green">↗</span></div><strong>{average}%</strong><small>Calcul indicatif sur les exemples</small></article>
              </div>

              <div className="section-heading"><div><h2>Vos projets</h2><p>Retrouvez et poursuivez vos travaux de conception.</p></div><button className="text-button" onClick={() => setActive("Mes projets")}>Voir tous les projets <span>→</span></button></div>
              <div className="project-list">
                {projects.slice(0, 3).map(project => <article className="project-card" key={project.id}><div className="project-symbol">{project.name.charAt(0).toUpperCase()}</div><div className="project-main"><div className="project-title-line"><h3>{project.name}</h3><span className={"stage stage-" + project.stage.toLowerCase()}>{project.stage}</span></div><p>{project.sector} <span>·</span> {project.location}</p><div className="progress-line"><span style={{ width: project.progress + "%" }} /></div><small>{project.progress}% de progression <em>{project.updated}</em></small></div><button className="more-button" aria-label={"Options pour " + project.name}>···</button></article>)}
              </div>
              <div className="section-heading modules-heading"><div><h2>Les outils de PROJETA AI</h2><p>Un parcours méthodologique, du diagnostic au suivi-évaluation.</p></div></div>
              <div className="module-grid">{modules.map(module => <button className="module-card" key={module.title} onClick={() => { setActive(module.title); setNotice(module.title + " : module planifié, pas encore développé."); }}><span className="module-icon">{module.icon}</span><span className="module-status">{module.status}</span><strong>{module.title}</strong><p>{module.text}</p><span className="module-arrow">Explorer →</span></button>)}</div>
            </>
          ) : active === "Mes projets" ? (
            <><div className="welcome-row"><div><div className="eyebrow">GESTION DE VOTRE PORTEFEUILLE</div><h1>Mes projets</h1><p className="subtitle">Centralisez vos idées et vos dossiers de conception.</p></div><button className="primary-button" onClick={() => setShowForm(true)}>＋ Nouveau projet</button></div>{notice && <div className="notice">{notice}<button onClick={() => setNotice("")}>×</button></div>}<div className="project-list full-list">{projects.map(project => <article className="project-card" key={project.id}><div className="project-symbol">{project.name.charAt(0).toUpperCase()}</div><div className="project-main"><div className="project-title-line"><h3>{project.name}</h3><span className={"stage stage-" + project.stage.toLowerCase()}>{project.stage}</span></div><p>{project.sector} <span>·</span> {project.location}</p><div className="progress-line"><span style={{ width: project.progress + "%" }} /></div><small>{project.progress}% de progression <em>{project.updated}</em></small></div></article>)}</div></>
          ) : (
            <div className="coming-panel"><span className="coming-icon">✦</span><div className="eyebrow">MODULE EN PRÉPARATION</div><h1>{active}</h1><p>Cette fonctionnalité figure dans le cahier des charges de PROJETA AI. Elle sera développée progressivement, avec les règles méthodologiques, les contrôles de cohérence et les références documentaires nécessaires.</p><button className="secondary-button" onClick={() => setActive("Tableau de bord")}>← Retour au tableau de bord</button></div>
          )}
          <footer className="footer"><span>PROJETA AI <b>·</b> Construire des projets cohérents et mesurables.</span><span>Version 0.1.0 — Prototype d'interface</span></footer>
        </div>
      </section>

      {showForm && <div className="modal-backdrop" role="presentation" onMouseDown={event => { if (event.target === event.currentTarget) setShowForm(false); }}><form className="modal" onSubmit={addProject}><div className="modal-head"><div><div className="eyebrow">NOUVEAU DOSSIER</div><h2>Créer un projet</h2></div><button type="button" className="close-button" onClick={() => setShowForm(false)}>×</button></div><label>Nom du projet<input autoFocus required value={projectName} onChange={event => setProjectName(event.target.value)} placeholder="Ex. Projet d'insertion professionnelle" /></label><label>Secteur ou domaine<input value={projectSector} onChange={event => setProjectSector(event.target.value)} placeholder="Ex. Emploi, santé, éducation..." /></label><div className="modal-note">Cette première version ajoute le projet à la liste de démonstration de votre session. La sauvegarde permanente sera ajoutée avec le backend.</div><div className="modal-actions"><button type="button" className="secondary-button" onClick={() => setShowForm(false)}>Annuler</button><button type="submit" className="primary-button">Créer le projet</button></div></form></div>}
    </main>
  );
}