"use client";

import { ChangeEvent, useMemo, useState } from "react";

type DocumentItem = {
  id: string;
  name: string;
  size: number;
  type: string;
  category: string;
  project: string;
  addedAt: string;
};

const categories = ["Gestion de projet", "Diagnostic", "Cadre logique", "Planification", "Budget", "Suivi-évaluation", "Référence institutionnelle", "Autre"];
const projectOptions = ["Projet d'insertion économique des jeunes à Ali-Sabieh", "Projet de démonstration", "Document général / non rattaché"];

function formatSize(bytes: number) {
  if (bytes < 1024) return bytes + " octets";
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " Ko";
  return (bytes / (1024 * 1024)).toFixed(1) + " Mo";
}

export default function DocumentsPage() {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [category, setCategory] = useState(categories[0]);
  const [project, setProject] = useState(projectOptions[0]);
  const [search, setSearch] = useState("");
  const [message, setMessage] = useState("Ajoutez vos supports de cours, guides, rapports, études et documents de référence.");
  const [dragging, setDragging] = useState(false);

  const visibleDocuments = useMemo(() => documents.filter(doc =>
    (doc.name + " " + doc.category + " " + doc.project).toLowerCase().includes(search.toLowerCase())
  ), [documents, search]);

  function addFiles(fileList: FileList | null) {
    if (!fileList?.length) return;
    const allowed = [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".csv"];
    const incoming: DocumentItem[] = [];
    const rejected: string[] = [];
    Array.from(fileList).forEach(file => {
      const extension = "." + (file.name.split(".").pop() || "").toLowerCase();
      if (!allowed.includes(extension)) {
        rejected.push(file.name);
        return;
      }
      incoming.push({
        id: crypto.randomUUID(),
        name: file.name,
        size: file.size,
        type: extension.toUpperCase().replace(".", ""),
        category,
        project,
        addedAt: new Date().toLocaleDateString("fr-FR")
      });
    });
    setDocuments(current => [...incoming, ...current]);
    setMessage(incoming.length ? incoming.length + " document(s) ajouté(s) à cette session. Le contenu n'est pas encore extrait ni sauvegardé sur un serveur." : "Aucun fichier compatible n'a été ajouté.");
    if (rejected.length) setMessage(current => current + " Fichiers ignorés : " + rejected.join(", "));
  }

  function handleInput(event: ChangeEvent<HTMLInputElement>) {
    addFiles(event.target.files);
    event.target.value = "";
  }

  function removeDocument(id: string) {
    setDocuments(current => current.filter(doc => doc.id !== id));
  }

  const totalSize = documents.reduce((sum, doc) => sum + doc.size, 0);

  return (
    <main style={{ minHeight: "100vh", background: "#f5f7fb", color: "#172033", padding: "32px clamp(18px, 5vw, 64px)", fontFamily: "Arial, sans-serif" }}>
      <div style={{ maxWidth: 1120, margin: "0 auto" }}>
        <a href="/" style={{ color: "#53627a", textDecoration: "none", fontSize: 14 }}>← Retour au tableau de bord</a>
        <header style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "flex-end", gap: 18, margin: "28px 0" }}>
          <div><div style={{ color: "#6656c7", fontSize: 12, fontWeight: 700, letterSpacing: 1.5 }}>ESPACE DE TRAVAIL / DOCUMENTS</div><h1 style={{ fontSize: "clamp(28px, 4vw, 38px)", margin: "10px 0" }}>Bibliothèque documentaire</h1><p style={{ color: "#68758a", margin: 0 }}>Centralisez les documents qui serviront de références à vos projets.</p></div>
          <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}><span style={statStyle}><b>{documents.length}</b> document(s)</span><span style={statStyle}><b>{formatSize(totalSize)}</b> au total</span></div>
        </header>

        <section style={{ background: "white", border: "1px solid #e2e7f0", borderRadius: 18, padding: 24, boxShadow: "0 8px 28px rgba(25,40,75,.04)" }}>
          <h2 style={{ fontSize: 19, margin: "0 0 8px" }}>Ajouter des documents</h2>
          <p style={{ color: "#68758a", fontSize: 14, margin: "0 0 20px" }}>Formats acceptés : PDF, Word, Excel, PowerPoint, TXT et CSV.</p>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(220px,1fr))", gap: 14, marginBottom: 18 }}>
            <label style={labelStyle}>Catégorie<select value={category} onChange={e => setCategory(e.target.value)} style={inputStyle}>{categories.map(item => <option key={item}>{item}</option>)}</select></label>
            <label style={labelStyle}>Rattacher à un projet<select value={project} onChange={e => setProject(e.target.value)} style={inputStyle}>{projectOptions.map(item => <option key={item}>{item}</option>)}</select></label>
          </div>
          <label onDragOver={e => { e.preventDefault(); setDragging(true); }} onDragLeave={() => setDragging(false)} onDrop={e => { e.preventDefault(); setDragging(false); addFiles(e.dataTransfer.files); }} style={{ display: "block", border: "2px dashed " + (dragging ? "#6656c7" : "#cbd3e1"), background: dragging ? "#f3f0ff" : "#fafbfe", borderRadius: 14, padding: "34px 18px", textAlign: "center", cursor: "pointer" }}>
            <span style={{ display: "inline-flex", width: 48, height: 48, alignItems: "center", justifyContent: "center", borderRadius: 14, background: "#eeeaff", color: "#6656c7", fontSize: 25 }}>↑</span>
            <strong style={{ display: "block", margin: "12px 0 5px" }}>Glissez-déposez vos fichiers ici</strong>
            <span style={{ color: "#68758a", fontSize: 13 }}>ou cliquez pour parcourir votre appareil</span>
            <input type="file" multiple accept=".pdf,.doc,.docx,.xls,.xlsx,.ppt,.pptx,.txt,.csv" onChange={handleInput} style={{ display: "none" }} />
          </label>
          <p role="status" style={{ color: "#53627a", fontSize: 13, margin: "14px 0 0" }}>{message}</p>
        </section>

        <section style={{ marginTop: 28 }}>
          <div style={{ display: "flex", flexWrap: "wrap", alignItems: "center", justifyContent: "space-between", gap: 14, marginBottom: 14 }}><div><h2 style={{ fontSize: 20, margin: 0 }}>Documents ajoutés</h2><p style={{ color: "#68758a", fontSize: 13, margin: "5px 0 0" }}>Liste des fichiers sélectionnés pendant cette session.</p></div><input value={search} onChange={e => setSearch(e.target.value)} placeholder="Rechercher un document..." style={{ ...inputStyle, maxWidth: 320, background: "white" }} /></div>
          {visibleDocuments.length === 0 ? <div style={{ background: "white", border: "1px solid #e2e7f0", borderRadius: 16, padding: 34, textAlign: "center", color: "#68758a" }}>{documents.length ? "Aucun document ne correspond à votre recherche." : "Votre bibliothèque est vide. Ajoutez un premier document pour commencer."}</div> :
            <div style={{ display: "grid", gap: 10 }}>{visibleDocuments.map(doc => <article key={doc.id} style={{ display: "flex", alignItems: "center", gap: 14, background: "white", border: "1px solid #e2e7f0", borderRadius: 14, padding: 16 }}>
              <span style={{ width: 44, height: 48, flexShrink: 0, display: "grid", placeItems: "center", borderRadius: 9, background: "#f0efff", color: "#6656c7", fontSize: 11, fontWeight: 800 }}>{doc.type}</span>
              <div style={{ minWidth: 0, flex: 1 }}><strong style={{ display: "block", overflowWrap: "anywhere" }}>{doc.name}</strong><span style={{ color: "#68758a", fontSize: 12 }}>{formatSize(doc.size)} · {doc.category} · {doc.project} · {doc.addedAt}</span></div>
              <button onClick={() => removeDocument(doc.id)} aria-label={"Retirer " + doc.name} style={{ border: 0, background: "#fff1f1", color: "#b33c46", borderRadius: 9, padding: "9px 12px", cursor: "pointer" }}>Retirer</button>
            </article>)}</div>}
        </section>

        <aside style={{ marginTop: 24, borderRadius: 14, background: "#fff8e8", border: "1px solid #f0dfb8", padding: 18, color: "#75551a", fontSize: 13, lineHeight: 1.6 }}>
          <strong>Limite de cette première version</strong><br />Cette page affiche les métadonnées des fichiers sélectionnés, mais ne téléverse pas encore les fichiers vers un serveur. Les éléments disparaissent au rechargement. L'extraction du texte, l'indexation, la recherche dans le contenu et les citations vérifiables seront développées avec le backend et un stockage sécurisé. N'ajoutez pas de documents confidentiels à cette version de démonstration.
        </aside>
        <footer style={{ color: "#8993a5", fontSize: 12, marginTop: 30 }}>PROJETA AI · Bibliothèque documentaire · Prototype fonctionnel côté navigateur</footer>
      </div>
    </main>
  );
}

const statStyle: React.CSSProperties = { background: "white", border: "1px solid #e2e7f0", borderRadius: 12, padding: "10px 14px", color: "#68758a", fontSize: 12 };
const labelStyle: React.CSSProperties = { display: "grid", gap: 7, color: "#53627a", fontSize: 13, fontWeight: 700 };
const inputStyle: React.CSSProperties = { width: "100%", boxSizing: "border-box", border: "1px solid #d8deea", borderRadius: 10, padding: "11px 12px", fontSize: 14, color: "#172033" };
