"use client";

import { ChangeEvent, FormEvent, useCallback, useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";

type DocumentItem = {
  id: number; project_id?: number | null; original_filename: string; extension: string;
  media_type: string; size_bytes: number; category: string; description?: string | null;
  extraction_status: string; extraction_error?: string | null; created_at: string;
};
type Project = { id: number; title: string; reference_code?: string | null };
const categories = [
  ["gestion-projet", "Gestion de projet"], ["diagnostic", "Diagnostic"],
  ["cadre-logique", "Cadre logique"], ["planification", "Planification"],
  ["budget", "Budget"], ["suivi-evaluation", "Suivi-évaluation"],
  ["reference-institutionnelle", "Référence institutionnelle"], ["other", "Autre"]
];
const accepted = [".pdf", ".docx", ".xlsx", ".pptx", ".txt", ".csv"];
const field: React.CSSProperties = { width: "100%", border: "1px solid #dfe5ef", borderRadius: 9, padding: "10px 11px", background: "#fff", color: "#17243a", font: "inherit", boxSizing: "border-box" };
const label: React.CSSProperties = { display: "grid", gap: 6, fontSize: 12, color: "#536178", fontWeight: 700 };
const card: React.CSSProperties = { background: "#fff", border: "1px solid #e6eaf1", borderRadius: 14, padding: 18, marginBottom: 16 };
const primary: React.CSSProperties = { border: 0, borderRadius: 8, background: "#6857df", color: "#fff", padding: "10px 14px", fontWeight: 700, cursor: "pointer" };

function formatSize(bytes: number) {
  if (bytes < 1024) return bytes + " octets";
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " Ko";
  return (bytes / (1024 * 1024)).toFixed(1) + " Mo";
}
function statusLabel(status: string) {
  if (status === "extracted") return "Texte extrait";
  if (status === "needs_ocr") return "OCR nécessaire";
  if (status === "failed") return "Extraction impossible";
  return "En attente";
}
function statusColor(status: string) {
  if (status === "extracted") return "#22845c";
  if (status === "needs_ocr") return "#9a6a18";
  if (status === "failed") return "#b34c4c";
  return "#718096";
}

export default function DocumentsPage() {
  const router = useRouter();
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [category, setCategory] = useState("gestion-projet");
  const [projectId, setProjectId] = useState("");
  const [description, setDescription] = useState("");
  const [search, setSearch] = useState("");
  const [files, setFiles] = useState<File[]>([]);
  const [message, setMessage] = useState("Importez des documents de référence. Les fichiers sont stockés sur le serveur et leur texte est extrait lorsque le format le permet.");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [preview, setPreview] = useState<{ name: string; text: string; status: string } | null>(null);

  const load = useCallback(async () => {
    try {
      const [docsResponse, projectsResponse] = await Promise.all([
        fetch("/api/documents", { cache: "no-store" }),
        fetch("/api/projects/portfolio?limit=200", { cache: "no-store" })
      ]);
      if ([docsResponse.status, projectsResponse.status].includes(401)) { router.replace("/login"); return; }
      const [docs, portfolio] = await Promise.all([docsResponse.json(), projectsResponse.json()]);
      if (!docsResponse.ok) throw new Error(docs.detail || "Chargement des documents impossible.");
      if (!projectsResponse.ok) throw new Error(portfolio.detail || "Chargement des projets impossible.");
      setDocuments(docs.items || []);
      setProjects(Array.isArray(portfolio) ? portfolio : (portfolio.items || []));
    } catch (error) { setMessage(error instanceof Error ? error.message : "Erreur de chargement."); }
    finally { setLoading(false); }
  }, [router]);

  useEffect(() => { load(); }, [load]);

  const visibleDocuments = useMemo(() => documents.filter(doc =>
    (doc.original_filename + " " + doc.category + " " + (doc.description || "")).toLocaleLowerCase("fr").includes(search.toLocaleLowerCase("fr"))
  ), [documents, search]);

  function handleFiles(event: ChangeEvent<HTMLInputElement>) {
    setFiles(Array.from(event.target.files || []));
    event.target.value = "";
  }

  async function upload(event: FormEvent) {
    event.preventDefault();
    if (!files.length) { setMessage("Sélectionnez au moins un fichier."); return; }
    setSaving(true); setMessage("");
    let uploaded = 0;
    const errors: string[] = [];
    for (const file of files) {
      const extension = "." + (file.name.split(".").pop() || "").toLowerCase();
      if (!accepted.includes(extension)) { errors.push(file.name + " : format non accepté."); continue; }
      if (file.size > 15 * 1024 * 1024) { errors.push(file.name + " : dépasse 15 Mo."); continue; }
      const form = new FormData();
      form.append("file", file);
      form.append("category", category);
      if (projectId) form.append("project_id", projectId);
      if (description.trim()) form.append("description", description.trim());
      try {
        const response = await fetch("/api/documents", { method: "POST", body: form });
        const result = await response.json().catch(() => ({}));
        if (response.status === 401) { router.replace("/login"); return; }
        if (!response.ok) errors.push(file.name + " : " + (result.detail || "échec de l'import."));
        else uploaded++;
      } catch { errors.push(file.name + " : serveur indisponible."); }
    }
    setFiles([]); setDescription("");
    await load();
    setMessage(uploaded + " document(s) importé(s)." + (errors.length ? " À vérifier : " + errors.join(" ") : ""));
    setSaving(false);
  }

  async function openPreview(item: DocumentItem) {
    setPreview({ name: item.original_filename, text: "Chargement du texte extrait…", status: item.extraction_status });
    try {
      const response = await fetch("/api/documents/" + item.id, { cache: "no-store" });
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail || "Aperçu indisponible.");
      setPreview({ name: item.original_filename, text: result.extracted_text || result.extraction_error || "Aucun texte extrait.", status: result.extraction_status });
    } catch (error) {
      setPreview({ name: item.original_filename, text: error instanceof Error ? error.message : "Erreur.", status: item.extraction_status });
    }
  }

  async function remove(item: DocumentItem) {
    if (!window.confirm("Supprimer définitivement « " + item.original_filename + " » ?")) return;
    const response = await fetch("/api/documents/" + item.id, { method: "DELETE" });
    if (response.status === 401) { router.replace("/login"); return; }
    if (!response.ok) {
      const result = await response.json().catch(() => ({}));
      setMessage(result.detail || "Suppression impossible.");
      return;
    }
    await load(); setMessage("Document supprimé.");
  }

  const totalSize = documents.reduce((sum, doc) => sum + doc.size_bytes, 0);

  return <main style={{ minHeight: "100vh", background: "#f5f7fb", color: "#172033", padding: "30px clamp(16px,4vw,56px)", fontFamily: "Arial,sans-serif" }}>
    <div style={{ maxWidth: 1180, margin: "0 auto" }}>
      <button onClick={() => router.push("/")} style={{ border: 0, background: "transparent", color: "#6555ce", cursor: "pointer", fontWeight: 700, marginBottom: 14 }}>← Retour au tableau de bord</button>
      <header style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "flex-end", gap: 16, margin: "14px 0 24px" }}>
        <div><div style={{ color: "#6656c7", fontSize: 11, fontWeight: 800, letterSpacing: 1.3 }}>ESPACE DE TRAVAIL · LOT 10</div><h1 style={{ fontSize: "clamp(28px,4vw,38px)", margin: "8px 0" }}>Bibliothèque documentaire</h1><p style={{ color: "#68758a", margin: 0, fontSize: 13 }}>Centralisez les sources de vos projets et conservez la traçabilité de leur contenu.</p></div>
        <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}><span style={{ ...card, padding: "10px 13px", margin: 0, fontSize: 12 }}><strong>{documents.length}</strong> document(s)</span><span style={{ ...card, padding: "10px 13px", margin: 0, fontSize: 12 }}><strong>{formatSize(totalSize)}</strong> stockés</span></div>
      </header>

      {message && <div role="status" style={{ ...card, padding: 12, color: "#536178", fontSize: 12 }}>{message}</div>}

      <section style={card}>
        <h2 style={{ margin: "0 0 6px", fontSize: 18 }}>1. Importer des documents</h2>
        <p style={{ color: "#7c899d", fontSize: 12 }}>Formats pris en charge : PDF, DOCX, XLSX, PPTX, TXT et CSV. Taille maximale : 15 Mo par fichier.</p>
        <form onSubmit={upload} style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(210px,1fr))", gap: 12 }}>
          <label style={label}>Catégorie<select value={category} onChange={e => setCategory(e.target.value)} style={field}>{categories.map(([value, name]) => <option key={value} value={value}>{name}</option>)}</select></label>
          <label style={label}>Projet associé<select value={projectId} onChange={e => setProjectId(e.target.value)} style={field}><option value="">Document général / non rattaché</option>{projects.map(project => <option key={project.id} value={project.id}>{project.title}</option>)}</select></label>
          <label style={{ ...label, gridColumn: "1 / -1" }}>Description ou référence<textarea rows={2} value={description} onChange={e => setDescription(e.target.value)} style={field} placeholder="Ex. Rapport statistique, édition, institution, année…" /></label>
          <label style={{ ...label, gridColumn: "1 / -1", border: "1px dashed #b9c3d5", borderRadius: 12, padding: 18, background: "#fafbfe" }}>Sélectionner un ou plusieurs fichiers<input type="file" multiple accept={accepted.join(",")} onChange={handleFiles} style={{ marginTop: 8, fontWeight: 400 }} /><span style={{ color: "#8995a8", fontSize: 11, fontWeight: 400 }}>{files.length ? files.map(file => file.name).join(" · ") : "Aucun fichier sélectionné."}</span></label>
          <button disabled={saving || !files.length} style={{ ...primary, gridColumn: "1 / -1", opacity: saving || !files.length ? .6 : 1 }}>{saving ? "Import et extraction en cours…" : "Importer et extraire le texte"}</button>
        </form>
      </section>

      <section style={card}>
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", gap: 12, alignItems: "center" }}><div><h2 style={{ margin: 0, fontSize: 18 }}>2. Documents enregistrés</h2><p style={{ color: "#7c899d", fontSize: 12, margin: "5px 0 0" }}>Recherche par nom, catégorie ou description.</p></div><input value={search} onChange={e => setSearch(e.target.value)} placeholder="Rechercher un document…" style={{ ...field, maxWidth: 320 }} /></div>
        {loading ? <p style={{ color: "#8995a8", fontSize: 13 }}>Chargement des documents…</p> : visibleDocuments.length === 0 ? <p style={{ color: "#8995a8", fontSize: 13, marginTop: 18 }}>Aucun document correspondant.</p> : <div style={{ display: "grid", gap: 10, marginTop: 16 }}>
          {visibleDocuments.map(item => <article key={item.id} style={{ border: "1px solid #e7ebf2", borderRadius: 11, padding: 13, display: "grid", gridTemplateColumns: "minmax(0,1fr) auto", gap: 12, alignItems: "center" }}>
            <div style={{ minWidth: 0 }}><strong style={{ overflowWrap: "anywhere", fontSize: 13 }}>{item.original_filename}</strong><p style={{ margin: "5px 0", color: "#8995a8", fontSize: 10 }}>{item.extension.toUpperCase()} · {formatSize(item.size_bytes)} · {categories.find(c => c[0] === item.category)?.[1] || item.category} · {item.project_id ? "Projet #" + item.project_id : "Document général"}</p><span style={{ fontSize: 10, fontWeight: 700, color: statusColor(item.extraction_status) }}>{statusLabel(item.extraction_status)}</span>{item.extraction_error && <p style={{ color: "#9a6a18", fontSize: 10, margin: "4px 0 0" }}>{item.extraction_error}</p>}</div>
            <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "flex-end", gap: 6 }}><button onClick={() => openPreview(item)} style={{ ...field, width: "auto", cursor: "pointer", fontSize: 11 }}>Aperçu</button><a href={"/api/documents/" + item.id + "/download"} style={{ ...field, width: "auto", textDecoration: "none", fontSize: 11 }}>Télécharger</a><button onClick={() => remove(item)} style={{ ...field, width: "auto", cursor: "pointer", color: "#a84d4d", fontSize: 11 }}>Supprimer</button></div>
          </article>)}
        </div>}
      </section>

      {preview && <div role="dialog" aria-modal="true" aria-label="Aperçu du document" style={{ position: "fixed", inset: 0, background: "rgba(18,28,48,.45)", display: "grid", placeItems: "center", padding: 16, zIndex: 50 }} onClick={() => setPreview(null)}><section style={{ width: "min(900px,100%)", maxHeight: "85vh", overflow: "auto", background: "#fff", borderRadius: 14, padding: 20 }} onClick={e => e.stopPropagation()}><div style={{ display: "flex", justifyContent: "space-between", gap: 10 }}><div><h2 style={{ fontSize: 17, margin: 0 }}>{preview.name}</h2><p style={{ fontSize: 11, color: statusColor(preview.status) }}>{statusLabel(preview.status)}</p></div><button onClick={() => setPreview(null)} style={primary}>Fermer</button></div><pre style={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere", fontSize: 11, lineHeight: 1.6, color: "#43516a", background: "#f7f8fb", padding: 14, borderRadius: 8 }}>{preview.text}</pre></section></div>}
    </div>
  </main>;
}
