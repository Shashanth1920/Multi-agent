const form = document.getElementById("chat-form");
const questionEl = document.getElementById("question");
const askBtn = document.getElementById("ask-btn");
const resultEl = document.getElementById("result");
const toolsEl = document.getElementById("tools");
const answerEl = document.getElementById("answer");
const loadingEl = document.getElementById("loading");
const errorEl = document.getElementById("error");

const show = (el) => el.classList.remove("hidden");
const hide = (el) => el.classList.add("hidden");

/** Render the "tools used" badges, or a clear "no tools" message. */
function renderTools(tools) {
  if (!tools || tools.length === 0) {
    toolsEl.innerHTML =
      '<span class="badge badge-none">🚫 No tools used — answered by the LLM directly</span>';
    return;
  }

  const chips = tools
    .map((t) => {
      const label = t.count > 1 ? `${t.name} ×${t.count}` : t.name;
      return `<span class="badge badge-tool">🔧 ${label}</span>`;
    })
    .join("");

  toolsEl.innerHTML = `<span class="tools-label">Tools used:</span>${chips}`;
}

/** Render the answer as Markdown when available, else as plain text. */
function renderAnswer(text) {
  if (window.marked && typeof window.marked.parse === "function") {
    answerEl.innerHTML = window.marked.parse(text);
  } else {
    answerEl.textContent = text;
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const message = questionEl.value.trim();
  if (!message) return;

  hide(resultEl);
  hide(errorEl);
  show(loadingEl);
  askBtn.disabled = true;

  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });

    if (!response.ok) {
      throw new Error(`Server returned ${response.status}`);
    }

    const data = await response.json();
    renderTools(data.tools_used);
    renderAnswer(data.response);
    show(resultEl);
  } catch (err) {
    errorEl.textContent = `Error: ${err.message}`;
    show(errorEl);
  } finally {
    hide(loadingEl);
    askBtn.disabled = false;
  }
});
