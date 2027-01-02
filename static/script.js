let currentThreadId = localStorage.getItem("travel_thread_id") || null;
let pendingThreadId = null;
let latestAnswerMarkdown = "";

const AGENT_NAMES = {
    flight_agent: "Flights",
    hotel_agent: "Hotels",
    weather_agent: "Weather",
    budget_agent: "Budget",
    itinerary_agent: "Itinerary"
};

const byId = (id) => document.getElementById(id);
const toggle = (id, visible) => byId(id).classList.toggle("hidden", !visible);

function setPrompt(text) {
    byId("userInput").value = text;
}

function setLoading(isLoading) {
    byId("sendBtn").disabled = isLoading;
    toggle("btnText", !isLoading);
    toggle("btnLoader", isLoading);
}

function showError(message) {
    byId("errorBox").textContent = message;
    toggle("errorBox", true);
}

function hideError() {
    byId("errorBox").textContent = "";
    toggle("errorBox", false);
}

function showAgents(data) {
    const agents = data.selected_agents || [];

    byId("agentList").replaceChildren(...agents.map((name) => {
        const item = document.createElement("li");
        item.textContent = AGENT_NAMES[name] || name;
        return item;
    }));

    byId("agentReason").textContent = data.supervisor_reasoning || "";
    toggle("agentSection", agents.length > 0);
}

function showResult(data) {
    // Qwen models can return their reasoning inside <think> tags
    const answer = (data.answer || "").replace(/<think>[\s\S]*?<\/think>/g, "").trim();
    const blocked = data.guardrail_allowed === false;
    const needsReview = Boolean(data.requires_approval);

    latestAnswerMarkdown = blocked ? "" : answer;
    pendingThreadId = needsReview ? data.thread_id : null;

    // Sanitize: the answer can contain text pulled from web search results
    if (window.marked && window.DOMPurify) {
        byId("resultBox").innerHTML = DOMPurify.sanitize(marked.parse(answer));
    } else {
        byId("resultBox").innerText = answer;
    }

    byId("resultTitle").textContent =
        blocked ? "We can only help with travel" : needsReview ? "Draft itinerary" : "Your AI Travel Plan";
    byId("threadInfo").textContent = `Thread ID: ${data.thread_id}`;
    byId("approvalText").textContent = data.approval_request || "";
    byId("feedbackInput").value = "";

    showAgents(data);
    toggle("approvalSection", needsReview);
    document.querySelector(".download-btn").classList.toggle("hidden", blocked || needsReview);
    toggle("resultSection", true);

    byId("resultSection").scrollIntoView({ behavior: "smooth", block: "start" });
}

async function postJSON(url, body) {
    const response = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body)
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok || !data.success) {
        throw new Error(data.error || `Request failed (${response.status}).`);
    }

    return data;
}

async function sendMessage() {
    if (byId("sendBtn").disabled) return;

    hideError();
    const message = byId("userInput").value.trim();

    if (!message) {
        showError("Please enter your travel request first.");
        return;
    }

    setLoading(true);
    pendingThreadId = null;
    ["approvalSection", "resultSection", "agentSection"].forEach((id) => toggle(id, false));

    try {
        const data = await postJSON("/api/travel", { message, thread_id: currentThreadId });

        currentThreadId = data.thread_id;
        localStorage.setItem("travel_thread_id", currentThreadId);
        showResult(data);
    } catch (error) {
        showError(error.message);
    } finally {
        setLoading(false);
    }
}

async function submitReview(approved) {
    if (!pendingThreadId) return;

    hideError();
    const feedback = byId("feedbackInput").value.trim();

    if (!approved && !feedback) {
        showError("Describe the changes you want, then select Revise plan.");
        return;
    }

    const buttons = [byId("approveBtn"), byId("reviseBtn")];
    const clicked = buttons[approved ? 0 : 1];
    const label = clicked.textContent;

    buttons.forEach((button) => (button.disabled = true));
    clicked.textContent = approved ? "Finalizing..." : "Revising...";
    setLoading(true);

    try {
        const data = await postJSON("/api/travel/approve", {
            thread_id: pendingThreadId,
            approved,
            feedback
        });
        showResult(data);
    } catch (error) {
        showError(error.message);
    } finally {
        buttons.forEach((button) => (button.disabled = false));
        clicked.textContent = label;
        setLoading(false);
    }
}

function copyResult() {
    const text = byId("resultBox").innerText;
    if (!text) return;

    navigator.clipboard.writeText(text)
        .then(() => {
            const copyBtn = document.querySelector(".result-header .copy-btn");
            copyBtn.textContent = "Copied!";
            setTimeout(() => (copyBtn.textContent = "Copy"), 1400);
        })
        .catch(() => showError("Could not copy result."));
}

function downloadPDF() {
    if (!latestAnswerMarkdown) {
        showError("No travel plan available to download.");
        return;
    }

    const downloadBtn = document.querySelector(".download-btn");
    const oldText = downloadBtn.textContent;

    downloadBtn.textContent = "Preparing PDF...";
    downloadBtn.disabled = true;

    html2pdf()
        .set({
            margin: 0.5,
            filename: "ai-travel-plan.pdf",
            image: { type: "jpeg", quality: 0.98 },
            html2canvas: { scale: 2, useCORS: true, backgroundColor: "#0d1622" },
            jsPDF: { unit: "in", format: "a4", orientation: "portrait" },
            pagebreak: { mode: ["avoid-all", "css", "legacy"] }
        })
        .from(byId("pdfContent"))
        .save()
        .catch(() => showError("Could not download PDF."))
        .then(() => {
            downloadBtn.textContent = oldText;
            downloadBtn.disabled = false;
        });
}

document.addEventListener("keydown", (event) => {
    if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
        sendMessage();
    }
});