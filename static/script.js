const $ = id => document.getElementById(id);
let notes = [], selectedId = null, subId = null, editing = null;

function el(tag, props = {}, ...kids) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...kids);
  return node;
}

const button = (label, onclick, cls = "") =>
  el("button", { type: "button", className: "btn " + cls, textContent: label, onclick });

async function api(url, method = "GET", body) {
  const res = await fetch(url, {
    method,
    headers: { "Content-Type": "application/json" },
    body: body && JSON.stringify(body)
  });
  if (res.status === 401) location.href = "/login";
  if (!res.ok) throw new Error("Request failed: " + res.status);
  return res.json();
}

async function load() {
  try {
    notes = await api("/api/notes");
  } catch (e) {
    alert("Could not load notes. Check that the database is running.");
  }
  if (!notes.some(n => n.id === selectedId)) selectedId = null;
  render();
}

function select(id, sub = null) {
  selectedId = id;
  subId = sub;
  editing = null;
  render();
}

function renderList() {
  const q = $("search").value.trim().toLowerCase();
  const hit = x => (x.heading + " " + x.content).toLowerCase().includes(q);
  const found = notes.filter(n => hit(n) || n.subtopics.some(hit));

  $("list").replaceChildren(...found.flatMap(n => {
    const open = n.id === selectedId;
    const subs = q ? n.subtopics.filter(hit) : open ? n.subtopics : [];
    return [
      el("button", { className: "topic" + (open && !subId ? " active" : ""), textContent: n.heading, onclick: () => select(n.id) }),
      ...subs.map(s =>
        el("button", { className: "sub" + (s.id === subId ? " active" : ""), textContent: s.heading, onclick: () => select(n.id, s.id) }))
    ];
  }));

  if (!found.length) $("list").textContent = q ? "No topics matched." : "No concepts yet.";
}

function render() {
  renderList();
  $("editor").hidden = !editing;
  $("reader").hidden = !!editing;

  const note = notes.find(n => n.id === selectedId);
  if (!note) {
    $("reader").textContent = "Click a topic to view it, or + New Concept to add one.";
    return;
  }

  const sub = note.subtopics.find(x => x.id === subId);
  if (sub) {
    $("reader").replaceChildren(
      button("Back to " + note.heading, () => select(note.id), "grey"),
      el("section", {},
        header("h2", sub, "subtopics", "Download (.pdf)", () => downloadPdf([sub])),
        el("div", { className: "text", textContent: sub.content })));
    return;
  }

  $("reader").replaceChildren(
    header("h2", note, "notes", "Download all (.pdf)", () => downloadPdf([note, ...note.subtopics])),
    el("div", { className: "date", textContent: "Saved on " + new Date(note.created_at).toLocaleString() }),
    el("div", { className: "text", textContent: note.content }),
    button("Download this topic only", () => downloadPdf([note]), "grey"),
    ...note.subtopics.map(x =>
      el("section", {},
        header("h3", x, "subtopics", "Download (.pdf)", () => downloadPdf([x])),
        el("div", { className: "text", textContent: x.content }),
        button("Open", () => select(note.id, x.id), "grey"))),
    el("section", {}, button("+ Add Subtopic", () => openEditor("subtopics", null)))
  );
}

function header(tag, item, type, label, download) {
  return el("div", { className: "row" },
    el(tag, { textContent: item.heading }),
    el("div", { className: "row" },
      button("Edit", () => openEditor(type, item)),
      button(label, download, "green"),
      button("Delete", () => remove(type, item), "red")));
}

function openEditor(type, item) {
  editing = { type, id: item?.id };
  const word = type === "notes" ? "Concept" : "Subtopic";
  $("formTitle").textContent = (item ? "Edit " : "New ") + word;
  $("heading").value = item?.heading ?? "";
  $("content").value = item?.content ?? "";
  render();
  $("heading").focus();
}

async function save(e) {
  e.preventDefault();
  const body = { heading: $("heading").value.trim(), content: $("content").value.trim() };
  if (!body.heading || !body.content) return;

  const { type, id } = editing;
  const url = id ? `/api/${type}/${id}`
    : type === "notes" ? "/api/notes" : `/api/notes/${selectedId}/subtopics`;

  try {
    const saved = await api(url, id ? "PUT" : "POST", body);
    if (type === "notes") { selectedId = saved.id; subId = null; }
    else subId = saved.id;
    editing = null;
    await load();
  } catch (err) {
    alert("Could not save. Your text is still in the form.");
  }
}

async function remove(type, item) {
  const extra = type === "notes" ? " and all its subtopics" : "";
  if (!confirm(`Delete "${item.heading}"${extra}? This cannot be undone.`)) return;
  try {
    await api(`/api/${type}/${item.id}`, "DELETE");
    await load();
  } catch (err) {
    alert("Could not delete.");
  }
}

function downloadPdf(items) {
  const doc = new window.jspdf.jsPDF();
  let y = 20;

  function write(text, size, style) {
    doc.setFont("helvetica", style);
    doc.setFontSize(size);
    for (const line of doc.splitTextToSize(text, 174)) {
      if (y > 280) { doc.addPage(); y = 20; }
      doc.text(line, 18, y);
      y += size * 0.5;
    }
    y += 4;
  }

  items.forEach((item, i) => {
    write(item.heading, i ? 14 : 18, "bold");
    write(item.content, 11, "normal");
  });

  const name = items[0].heading.replace(/[^a-z0-9]+/gi, "_");
  doc.save(name + ".pdf");
}

$("editor").onsubmit = save;
$("newBtn").onclick = () => openEditor("notes", null);
$("cancelBtn").onclick = () => { editing = null; render(); };
$("search").oninput = renderList;
load();