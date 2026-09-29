const form = document.querySelector("#chat-form");
const queryInput = document.querySelector("#query");
const sendButton = document.querySelector("#send-button");
const resetButton = document.querySelector("#reset-button");
const copyButton = document.querySelector("#copy-button");
const saveButton = document.querySelector("#save-button");
const statusText = document.querySelector("#status");
const history = document.querySelector("#history");
const errorBox = document.querySelector("#error");
const quickButtons = document.querySelectorAll(".quick-actions button");

let conversationId = "";
let lastAnswer = "";
let lastQuery = "";

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  await sendQuery(queryInput.value.trim());
});

quickButtons.forEach((button) => {
  button.addEventListener("click", () => {
    queryInput.value = button.dataset.prompt;
    queryInput.focus();
  });
});

resetButton.addEventListener("click", () => {
  conversationId = "";
  lastAnswer = "";
  lastQuery = "";
  history.innerHTML = '<p class="empty">已开启新会话。</p>';
  errorBox.hidden = true;
  copyButton.disabled = true;
  saveButton.disabled = true;
  statusText.textContent = "新会话";
});

copyButton.addEventListener("click", async () => {
  if (!lastAnswer) return;
  await navigator.clipboard.writeText(lastAnswer);
  statusText.textContent = "回答已复制";
});

saveButton.addEventListener("click", async () => {
  try {
    await saveCurrentAnswer();
  } catch (error) {
    showError(error.message);
  }
});

async function sendQuery(query) {
  if (!query) {
    showError("请输入问题。");
    return;
  }

  appendMessage("user", query);
  queryInput.value = "";
  errorBox.hidden = true;
  setBusy(true, "请求中...");

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json; charset=utf-8",
      },
      body: JSON.stringify({ query, conversation_id: conversationId }),
    });

    const data = await response.json();
    if (!response.ok) {
      const details = data.details ? `\n${data.details}` : "";
      throw new Error(`${data.error || "请求失败"}${details}`);
    }

    conversationId = data.conversation_id || conversationId;
    lastQuery = query;
    lastAnswer = cleanAnswer(data.answer) || "无回答。";
    appendMessage("assistant", lastAnswer);
    copyButton.disabled = false;
    saveButton.disabled = false;
    statusText.textContent = conversationId ? `会话：${conversationId}` : "完成";

    if (shouldAutoSave(query)) {
      await saveCurrentAnswer();
    }
  } catch (error) {
    showError(error.message);
  } finally {
    setBusy(false);
  }
}

function appendMessage(role, text) {
  const empty = history.querySelector(".empty");
  if (empty) empty.remove();

  const item = document.createElement("article");
  item.className = `message ${role}`;
  item.innerHTML = `<div class="role">${role === "user" ? "你" : "Agent"}</div><pre></pre>`;
  item.querySelector("pre").textContent = text;
  history.appendChild(item);
  history.scrollTop = history.scrollHeight;
}

function showError(message) {
  errorBox.textContent = `错误：${message}`;
  errorBox.hidden = false;
  statusText.textContent = "出错";
}

function setBusy(isBusy, text = "就绪") {
  sendButton.disabled = isBusy;
  saveButton.disabled = isBusy || !lastAnswer;
  statusText.textContent = isBusy ? text : statusText.textContent || text;
}

function cleanAnswer(text) {
  return String(text || "")
    .replace(/<think>[\s\S]*?<\/think>/g, "")
    .trim();
}

async function saveCurrentAnswer() {
  if (!lastAnswer) return;

  setBusy(true, "保存中...");
  try {
    const response = await fetch("/api/save-note", {
      method: "POST",
      headers: {
        "Content-Type": "application/json; charset=utf-8",
      },
      body: JSON.stringify({
        title: buildNoteTitle(lastQuery),
        content: lastAnswer,
      }),
    });

    const data = await response.json();
    if (!response.ok || !data.ok) {
      throw new Error(data.error || "保存失败");
    }

    statusText.textContent = `已保存：${data.path}`;
  } finally {
    setBusy(false);
  }
}

function shouldAutoSave(query) {
  return /保存|存成|保存为笔记|并保存|保存成/.test(query);
}

function buildNoteTitle(query) {
  const clean = String(query || "学习笔记")
    .replace(/[^\u4e00-\u9fff0-9A-Za-z_-]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 40);
  return clean || "学习笔记";
}
