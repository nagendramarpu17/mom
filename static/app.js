const dropZone = document.getElementById("drop-zone");
const fileInput = document.getElementById("file-input");
const browseBtn = document.getElementById("browse-btn");
const generateBtn = document.getElementById("generate-btn");
const fileNameEl = document.getElementById("file-name");
const statusEl = document.getElementById("status");
const momDocument = document.getElementById("mom-document");

let selectedFile = null;

function setStatus(message, type = "") {
  statusEl.textContent = message;
  statusEl.className = `status ${type}`.trim();
}

function setFile(file) {
  selectedFile = file;
  fileNameEl.textContent = file ? `Selected: ${file.name}` : "";
  generateBtn.disabled = !file;
}

browseBtn.addEventListener("click", (e) => {
  e.stopPropagation();
  fileInput.click();
});

dropZone.addEventListener("click", () => fileInput.click());

fileInput.addEventListener("change", () => {
  const file = fileInput.files[0];
  if (file) setFile(file);
});

dropZone.addEventListener("dragover", (e) => {
  e.preventDefault();
  dropZone.classList.add("dragover");
});

dropZone.addEventListener("dragleave", () => {
  dropZone.classList.remove("dragover");
});

dropZone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropZone.classList.remove("dragover");
  const file = e.dataTransfer.files[0];
  if (file) setFile(file);
});

function renderPoints(container, points) {
  container.innerHTML = "";
  if (!points || points.length === 0) {
    const li = document.createElement("li");
    li.innerHTML = '<p class="point-content">No points recorded.</p>';
    container.appendChild(li);
    return;
  }
  points.forEach((point) => {
    const li = document.createElement("li");
    li.innerHTML = `
      <div class="point-heading">${escapeHtml(point.heading || "Point")}</div>
      <p class="point-content">${escapeHtml(point.content || "")}</p>
    `;
    container.appendChild(li);
  });
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

function renderMom(mom) {
  document.getElementById("mom-title").textContent = mom.title || "Minutes of Meeting";
  document.getElementById("mom-date").textContent = mom.meeting_date || "Not specified";
  document.getElementById("mom-location").textContent = mom.meeting_location || "Not specified";
  document.getElementById("mom-source").textContent =
    mom.source_type === "audio" ? "Audio (transcribed)" : "Transcript file";
  document.getElementById("mom-summary").textContent = mom.summary || "";

  const participantsEl = document.getElementById("mom-participants");
  const participants = mom.participants || [];
  participantsEl.innerHTML = participants.length
    ? `<strong>Participants</strong>${participants.map(escapeHtml).join(" · ")}`
    : "";

  renderPoints(document.getElementById("speaker-points"), mom.speaker_points);
  renderPoints(document.getElementById("complainant-points"), mom.complainant_points);

  const tbody = document.querySelector("#action-items tbody");
  tbody.innerHTML = "";
  const actions = mom.action_items || [];
  if (actions.length === 0) {
    const tr = document.createElement("tr");
    tr.innerHTML = '<td colspan="3">No action items recorded.</td>';
    tbody.appendChild(tr);
  } else {
    actions.forEach((item) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${escapeHtml(item.owner || "—")}</td>
        <td>${escapeHtml(item.action || "—")}</td>
        <td>${escapeHtml(item.due || "TBD")}</td>
      `;
      tbody.appendChild(tr);
    });
  }

  document.getElementById("generated-at").textContent =
    `Generated ${new Date().toLocaleString()}`;

  momDocument.classList.remove("hidden");
  momDocument.scrollIntoView({ behavior: "smooth", block: "start" });
}

generateBtn.addEventListener("click", async () => {
  if (!selectedFile) return;

  const formData = new FormData();
  formData.append("file", selectedFile);

  generateBtn.disabled = true;
  setStatus("Processing file and generating MOM… This may take a minute.", "loading");

  try {
    const response = await fetch("/api/generate", {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Generation failed.");
    }

    renderMom(data.mom);
    setStatus("MOM generated successfully.", "success");
  } catch (err) {
    setStatus(err.message || "An error occurred.", "error");
  } finally {
    generateBtn.disabled = !selectedFile;
  }
});
