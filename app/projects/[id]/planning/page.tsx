"use client";

import { FormEvent, useCallback, useEffect, useMemo, useState } from "react";
import { useParams, useRouter } from "next/navigation";

type Task = { id: number; parent_task_id?: number | null; code?: string | null; title: string; description?: string | null; responsible?: string | null; start_date?: string | null; end_date?: string | null; duration_days?: number | null; progress: number; status: string; sort_order: number };
type Dependency = { id: number; predecessor_task_id: number; successor_task_id: number; dependency_type: string; lag_days: number };
const field = { width: "100%", border: "1px solid #dfe5ef", borderRadius: 9, padding: "10px 11px", background: "#fff", color: "#17243a", font: "inherit", boxSizing: "border-box" as const };
const label = { display: "grid", gap: 6, fontSize: 13, color: "#46536a", fontWeight: 600 as const };
const card = { background: "#fff", border: "1px solid #e6eaf1", borderRadius: 15, padding: 20, marginBottom: 18 };
const primary = { border: 0, borderRadius: 9, background: "#6857df", color: "#fff", padding: "10px 15px", fontWeight: 700, cursor: "pointer" as const };

export default function PlanningPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const id = params.id;
  const [projectTitle, setProjectTitle] = useState("Projet");
  const [tasks, setTasks] = useState<Task[]>([]);
  const [dependencies, setDependencies] = useState<Dependency[]>([]);
  const [schedule, setSchedule] = useState<{ start_date?: string | null; end_date?: string | null; dated_tasks: number; undated_tasks: number }>({ dated_tasks: 0, undated_tasks: 0 });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [notice, setNotice] = useState("");
  const [task, setTask] = useState({ parent_task_id: "", code: "", title: "", description: "", responsible: "", start_date: "", end_date: "", duration_days: "", progress: 0, status: "planned", sort_order: 0 });
  const [dependency, setDependency] = useState({ predecessor_task_id: "", successor_task_id: "", dependency_type: "FS", lag_days: 0 });

  const load = useCallback(async () => {
    try {
      const [taskRes, depRes, ganttRes, portfolioRes] = await Promise.all([
        fetch(`/api/projects/${id}/tasks`, { cache: "no-store" }),
        fetch(`/api/projects/${id}/dependencies`, { cache: "no-store" }),
        fetch(`/api/projects/${id}/gantt`, { cache: "no-store" }),
        fetch("/api/projects/portfolio?limit=200", { cache: "no-store" })
      ]);
      if ([taskRes.status, depRes.status, ganttRes.status, portfolioRes.status].includes(401)) { router.replace("/login"); return; }
      const [taskData, depData, ganttData, portfolio] = await Promise.all([taskRes.json(), depRes.json(), ganttRes.json(), portfolioRes.json()]);
      for (const [res, data] of [[taskRes, taskData], [depRes, depData], [ganttRes, ganttData], [portfolioRes, portfolio]] as const) if (!res.ok) throw new Error(data?.detail || "Chargement impossible.");
      const projects = Array.isArray(portfolio) ? portfolio : (portfolio.items || []);
      const project = projects.find((item: { id: number }) => item.id === Number(id));
      if (!project) throw new Error("Projet introuvable dans votre organisation.");
      setProjectTitle(project.title);
      setTasks(taskData); setDependencies(depData); setSchedule(ganttData.schedule || { dated_tasks: 0, undated_tasks: taskData.length });
    } catch (e) { setNotice(e instanceof Error ? e.message : "Erreur de chargement."); }
    finally { setLoading(false); }
  }, [id, router]);

  useEffect(() => { load(); }, [load]);

  const timeline = useMemo(() => {
    if (!schedule.start_date || !schedule.end_date) return null;
    const start = new Date(schedule.start_date + "T00:00:00Z").getTime();
    const end = new Date(schedule.end_date + "T00:00:00Z").getTime();
    return { start, days: Math.max(1, Math.round((end - start) / 86400000) + 1) };
  }, [schedule]);

  async function addTask(event: FormEvent) {
    event.preventDefault(); setSaving(true); setNotice("");
    try {
      const payload = { ...task, parent_task_id: task.parent_task_id ? Number(task.parent_task_id) : null, duration_days: task.duration_days ? Number(task.duration_days) : null, start_date: task.start_date || null, end_date: task.end_date || null };
      const response = await fetch(`/api/projects/${id}/tasks`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Création de tâche impossible.");
      setTask({ parent_task_id: "", code: "", title: "", description: "", responsible: "", start_date: "", end_date: "", duration_days: "", progress: 0, status: "planned", sort_order: 0 });
      await load(); setNotice("Tâche ajoutée à la structure WBS.");
    } catch (e) { setNotice(e instanceof Error ? e.message : "Erreur d'enregistrement."); }
    finally { setSaving(false); }
  }

  async function addDependency(event: FormEvent) {
    event.preventDefault(); setSaving(true); setNotice("");
    try {
      const response = await fetch(`/api/projects/${id}/dependencies`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ...dependency, predecessor_task_id: Number(dependency.predecessor_task_id), successor_task_id: Number(dependency.successor_task_id) }) });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Création de dépendance impossible.");
      setDependency({ predecessor_task_id: "", successor_task_id: "", dependency_type: "FS", lag_days: 0 });
      await load(); setNotice("Dépendance enregistrée.");
    } catch (e) { setNotice(e instanceof Error ? e.message : "Erreur d'enregistrement."); }
    finally { setSaving(false); }
  }

  function taskBar(item: Task) {
    if (!timeline || !item.start_date || !item.end_date) return null;
    const start = new Date(item.start_date + "T00:00:00Z").getTime();
    const end = new Date(item.end_date + "T00:00:00Z").getTime();
    const left = Math.max(0, ((start - timeline.start) / 86400000) / timeline.days * 100);
    const width = Math.max(1.5, ((end - start) / 86400000 + 1) / timeline.days * 100);
    return <div style={{ height: 12, borderRadius: 20, background: "#e9e7fb", position: "relative", overflow: "hidden", minWidth: 100 }}><div title={item.title + " · " + item.progress + "%"} style={{ position: "absolute", left: left + "%", width: Math.min(width, 100 - left) + "%", height: "100%", background: item.status === "completed" ? "#2e9d72" : item.status === "blocked" ? "#d97706" : "#7566db", borderRadius: 20 }} /><span style={{ position: "absolute", left: "4px", top: -1, fontSize: 9, color: "#fff" }}>{item.progress > 0 ? item.progress + "%" : ""}</span></div>;
  }

  if (loading) return <main style={{ padding: 32, fontFamily: "Arial" }}>Chargement de la planification…</main>;

  return <main style={{ minHeight: "100vh", background: "#f5f7fb", color: "#172033", padding: "28px clamp(16px,4vw,56px)", fontFamily: "Arial,sans-serif" }}>
    <div style={{ maxWidth: 1160, margin: "0 auto" }}>
      <a href={`/projects/${id}/objectives`} style={{ color: "#5e6b82", textDecoration: "none", fontSize: 14 }}>← Retour aux objectifs et au cadre logique</a>
      <header style={{ margin: "24px 0" }}>
        <div style={{ color: "#6857df", fontSize: 12, fontWeight: 700, letterSpacing: 1.2 }}>PLANIFICATION / LOT 3</div>
        <h1 style={{ fontSize: "clamp(27px,4vw,38px)", margin: "8px 0" }}>Structure WBS et calendrier Gantt</h1>
        <p style={{ color: "#68758a", margin: 0 }}>{projectTitle} · Décomposer le travail, ordonner les tâches et visualiser les échéances.</p>
      </header>
      {notice && <div role="status" style={{ ...card, padding: 13 }}>{notice}</div>}

      <section style={card}>
        <h2 style={{ marginTop: 0 }}>1. Décomposition du travail (WBS / SDP)</h2>
        <p style={{ color: "#718096", fontSize: 13 }}>Créez des lots et sous-tâches. Une tâche peut être rattachée à un lot parent. Les dates sont nécessaires pour son affichage dans le Gantt.</p>
        <form onSubmit={addTask} style={{ display: "grid", gap: 12 }}>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 2fr 1fr", gap: 12 }}>
            <label style={label}>Code<input value={task.code} onChange={e => setTask({ ...task, code: e.target.value })} style={field} placeholder="1.1" /></label>
            <label style={label}>Intitulé de la tâche<input required minLength={3} value={task.title} onChange={e => setTask({ ...task, title: e.target.value })} style={field} /></label>
            <label style={label}>Tâche parente<select value={task.parent_task_id} onChange={e => setTask({ ...task, parent_task_id: e.target.value })} style={field}><option value="">Niveau racine</option>{tasks.map(t => <option key={t.id} value={t.id}>{t.code ? t.code + " — " : ""}{t.title}</option>)}</select></label>
          </div>
          <label style={label}>Description<textarea rows={2} value={task.description} onChange={e => setTask({ ...task, description: e.target.value })} style={field} /></label>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(160px,1fr))", gap: 12 }}>
            <label style={label}>Responsable<input value={task.responsible} onChange={e => setTask({ ...task, responsible: e.target.value })} style={field} /></label>
            <label style={label}>Date de début<input type="date" value={task.start_date} onChange={e => setTask({ ...task, start_date: e.target.value })} style={field} /></label>
            <label style={label}>Date de fin<input type="date" value={task.end_date} onChange={e => setTask({ ...task, end_date: e.target.value })} style={field} /></label>
            <label style={label}>Durée prévue (jours)<input type="number" min="1" max="3650" value={task.duration_days} onChange={e => setTask({ ...task, duration_days: e.target.value })} style={field} /></label>
            <label style={label}>Progression (%)<input type="number" min="0" max="100" value={task.progress} onChange={e => setTask({ ...task, progress: Number(e.target.value) })} style={field} /></label>
            <label style={label}>Statut<select value={task.status} onChange={e => setTask({ ...task, status: e.target.value })} style={field}><option value="planned">Planifiée</option><option value="in_progress">En cours</option><option value="completed">Terminée</option><option value="blocked">Bloquée</option><option value="cancelled">Annulée</option></select></label>
          </div>
          <button disabled={saving} style={{ ...primary, justifySelf: "start" }}>Ajouter la tâche</button>
        </form>
        <div style={{ marginTop: 18, display: "grid", gap: 9 }}>
          {tasks.length === 0 && <p style={{ color: "#8290a4" }}>Aucune tâche dans la WBS.</p>}
          {tasks.map(item => <div key={item.id} style={{ border: "1px solid #edf0f5", borderRadius: 10, padding: 12, marginLeft: item.parent_task_id ? 24 : 0 }}>
            <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", gap: 8 }}><strong>{item.code ? item.code + " · " : ""}{item.title}</strong><span style={{ color: "#718096", fontSize: 12 }}>{item.status} · {item.progress}%</span></div>
            <div style={{ color: "#718096", fontSize: 12, marginTop: 5 }}>{item.responsible || "Responsable à définir"} · {item.start_date || "Début à définir"} → {item.end_date || "Fin à définir"}</div>
          </div>)}
        </div>
      </section>

      <section style={card}>
        <h2 style={{ marginTop: 0 }}>2. Dépendances entre tâches</h2>
        <p style={{ color: "#718096", fontSize: 13 }}>Définissez les liens Finish-to-Start (FS), Start-to-Start (SS), Finish-to-Finish (FF) ou Start-to-Finish (SF). Les cycles sont refusés.</p>
        <form onSubmit={addDependency} style={{ display: "grid", gridTemplateColumns: "2fr 2fr 1fr 1fr auto", gap: 10, alignItems: "end" }}>
          <label style={label}>Prédécesseur<select required value={dependency.predecessor_task_id} onChange={e => setDependency({ ...dependency, predecessor_task_id: e.target.value })} style={field}><option value="">Choisir…</option>{tasks.map(t => <option key={t.id} value={t.id}>{t.title}</option>)}</select></label>
          <label style={label}>Successeur<select required value={dependency.successor_task_id} onChange={e => setDependency({ ...dependency, successor_task_id: e.target.value })} style={field}><option value="">Choisir…</option>{tasks.map(t => <option key={t.id} value={t.id}>{t.title}</option>)}</select></label>
          <label style={label}>Type<select value={dependency.dependency_type} onChange={e => setDependency({ ...dependency, dependency_type: e.target.value })} style={field}><option>FS</option><option>SS</option><option>FF</option><option>SF</option></select></label>
          <label style={label}>Décalage (j)<input type="number" min="-365" max="365" value={dependency.lag_days} onChange={e => setDependency({ ...dependency, lag_days: Number(e.target.value) })} style={field} /></label>
          <button disabled={saving || tasks.length < 2} style={primary}>Lier</button>
        </form>
        <div style={{ marginTop: 14, display: "grid", gap: 8 }}>{dependencies.map(d => <div key={d.id} style={{ padding: 10, background: "#f8f9fc", borderRadius: 8, fontSize: 13 }}>{tasks.find(t => t.id === d.predecessor_task_id)?.title || "Tâche"} → {tasks.find(t => t.id === d.successor_task_id)?.title || "Tâche"} · {d.dependency_type} · {d.lag_days} j</div>)}</div>
      </section>

      <section style={card}>
        <h2 style={{ marginTop: 0 }}>3. Calendrier Gantt</h2>
        <p style={{ color: "#718096", fontSize: 13 }}>Période du projet : {schedule.start_date || "à définir"} au {schedule.end_date || "à définir"} · {schedule.dated_tasks} tâche(s) datée(s), {schedule.undated_tasks} sans dates.</p>
        {timeline && <div style={{ display: "grid", gap: 12, marginTop: 18 }}>
          <div style={{ display: "grid", gridTemplateColumns: "minmax(180px,1fr) 2fr", gap: 12, color: "#718096", fontSize: 11 }}><span>Tâches</span><span style={{ display: "flex", justifyContent: "space-between" }}><span>{schedule.start_date}</span><span>{schedule.end_date}</span></span></div>
          {tasks.map(item => <div key={item.id} style={{ display: "grid", gridTemplateColumns: "minmax(180px,1fr) 2fr", gap: 12, alignItems: "center" }}>
            <span style={{ fontSize: 12, paddingLeft: item.parent_task_id ? 16 : 0 }}>{item.code ? item.code + " " : ""}{item.title}</span>{taskBar(item) || <span style={{ color: "#a0a9b8", fontSize: 11 }}>Dates à renseigner</span>}
          </div>)}
        </div>}
        {!timeline && <p style={{ color: "#8290a4" }}>Renseignez les dates de début et de fin des tâches pour afficher le diagramme.</p>}
      </section>
      <div style={{ display: "flex", justifyContent: "space-between", gap: 12, margin: "20px 0 45px" }}>
        <button className="secondary-button" onClick={() => router.push("/")}>Retour au portefeuille</button>
        <button className="secondary-button" onClick={() => router.push(`/projects/${id}/objectives`)}>Objectifs et cadre logique</button>
      </div>
    </div>
  </main>;
}
