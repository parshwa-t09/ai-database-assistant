
/* =========================================================
   QUERYAI - INTELLIGENT DATA WORKSPACE
   Frontend Application Controller
   ========================================================= */

"use strict";


/* ================= CONFIGURATION ================= */

const API_BASE_URL = "http://127.0.0.1:8000";
const HEALTH_CHECK_INTERVAL = 30000;
const THEME_STORAGE_KEY = "queryai-theme";


/* ================= APPLICATION STATE ================= */

let sessionId = null;
let sessions = [];
let isBusy = false;
let confirmationResolver = null;
let healthCheckRunning = false;


/* ================= DOM REFERENCES ================= */

const chatMessages = document.getElementById("chat-messages");
const chatContent = document.getElementById("chat-content");
const chatForm = document.getElementById("chat-form");
const questionInput = document.getElementById("question-input");
const sendButton = document.getElementById("send-button");

const newChatButton = document.getElementById("new-chat-button");
const deleteAllButton = document.getElementById("delete-all-button");
const conversationList = document.getElementById("conversation-list");
const conversationSearch = document.getElementById("conversation-search");

const welcomeScreen = document.getElementById("welcome-screen");
const suggestionCards = document.querySelectorAll(".suggestion-card");

const themeToggle = document.getElementById("theme-toggle");

const connectionStatus = document.getElementById("connection-status");
const statusText = document.getElementById("status-text");

const sidebar = document.getElementById("sidebar");
const sidebarOverlay = document.getElementById("sidebar-overlay");
const menuButton = document.getElementById("menu-button");
const closeSidebarButton = document.getElementById("close-sidebar-button");

const confirmationModal = document.getElementById("confirmation-modal");
const modalTitle = document.getElementById("modal-title");
const modalDescription = document.getElementById("modal-description");
const modalCancel = document.getElementById("modal-cancel");
const modalConfirm = document.getElementById("modal-confirm");

const toastContainer = document.getElementById("toast-container");


/* ================= ICON UTILITIES ================= */

function refreshIcons() {
    if (window.lucide) {
        window.lucide.createIcons();
    }
}


function createIcon(name) {
    const icon = document.createElement("i");

    icon.setAttribute("data-lucide", name);
    icon.setAttribute("aria-hidden", "true");

    return icon;
}


/* ================= API SERVICE ================= */

async function apiRequest(url, options = {}) {
    const response = await fetch(
        `${API_BASE_URL}${url}`,
        options
    );

    const rawBody = await response.text();

    let data = {};

    if (rawBody) {
        try {
            data = JSON.parse(rawBody);
        } catch {
            throw new Error(
                `Invalid server response (${response.status}).`
            );
        }
    }

    if (!response.ok) {
        let detail = data.detail;

        if (Array.isArray(detail)) {
            detail = detail
                .map(item => item.msg || "Validation error")
                .join(", ");
        }

        throw new Error(
            typeof detail === "string"
                ? detail
                : `API request failed (${response.status}).`
        );
    }

    return data;
}


/* ================= BACKEND HEALTH MONITOR ================= */

async function checkBackendHealth() {

    if (healthCheckRunning) {
        return;
    }

    healthCheckRunning = true;

    connectionStatus.classList.remove(
        "online",
        "offline",
        "checking"
    );

    connectionStatus.classList.add("checking");
    statusText.textContent = "Checking...";

    const controller = new AbortController();

    const timeout = setTimeout(() => {
        controller.abort();
    }, 5000);

    try {
        await apiRequest("/health", {
            signal: controller.signal
        });

        connectionStatus.classList.remove("checking");
        connectionStatus.classList.add("online");

        statusText.textContent = "API online";

    } catch (error) {

        connectionStatus.classList.remove("checking");
        connectionStatus.classList.add("offline");

        statusText.textContent = "API offline";

        console.error("Health check failed:", error);

    } finally {

        clearTimeout(timeout);
        healthCheckRunning = false;
    }
}


/* ================= THEME MANAGEMENT ================= */

function applyTheme(theme) {

    const selectedTheme =
        theme === "dark" ? "dark" : "light";

    document.documentElement.setAttribute(
        "data-theme",
        selectedTheme
    );

    themeToggle.replaceChildren(
        createIcon(
            selectedTheme === "dark" ? "sun" : "moon"
        )
    );

    const label = selectedTheme === "dark"
        ? "Switch to light mode"
        : "Switch to dark mode";

    themeToggle.title = label;
    themeToggle.setAttribute("aria-label", label);

    try {
        localStorage.setItem(
            THEME_STORAGE_KEY,
            selectedTheme
        );
    } catch (error) {
        console.warn("Unable to save theme:", error);
    }

    refreshIcons();
}


function initializeTheme() {

    let savedTheme = "light";

    try {
        savedTheme =
            localStorage.getItem(THEME_STORAGE_KEY)
            || "light";
    } catch (error) {
        console.warn("Unable to load theme:", error);
    }

    applyTheme(savedTheme);
}


themeToggle.addEventListener("click", () => {

    const currentTheme =
        document.documentElement.getAttribute("data-theme");

    applyTheme(
        currentTheme === "dark" ? "light" : "dark"
    );
});


/* ================= MOBILE SIDEBAR ================= */

function openSidebar() {

    sidebar.classList.add("open");
    sidebarOverlay.classList.add("active");

    menuButton.setAttribute("aria-expanded", "true");

    closeSidebarButton.focus();
}


function closeSidebar() {

    sidebar.classList.remove("open");
    sidebarOverlay.classList.remove("active");

    menuButton.setAttribute("aria-expanded", "false");
}


menuButton.addEventListener("click", openSidebar);

closeSidebarButton.addEventListener("click", () => {
    closeSidebar();
    menuButton.focus();
});

sidebarOverlay.addEventListener("click", closeSidebar);


document.addEventListener("keydown", event => {

    if (
        event.key === "Escape"
        && sidebar.classList.contains("open")
        && !confirmationModal.open
    ) {
        closeSidebar();
        menuButton.focus();
    }
});


/* ================= TOAST NOTIFICATIONS ================= */

function showToast(message, type = "success") {

    const toast = document.createElement("div");

    toast.classList.add("toast", type);

    const iconName = type === "error"
        ? "alert-circle"
        : "check-circle";

    const icon = createIcon(iconName);

    const text = document.createElement("span");
    text.textContent = message;

    toast.append(icon, text);

    toastContainer.appendChild(toast);

    refreshIcons();

    setTimeout(() => {
        toast.remove();
    }, 3500);
}


/* ================= CONFIRMATION MODAL ================= */

function showConfirmation(title, description) {

    if (confirmationModal.open) {
        return Promise.resolve(false);
    }

    modalTitle.textContent = title;
    modalDescription.textContent = description;

    return new Promise(resolve => {

        confirmationResolver = resolve;

        confirmationModal.showModal();

        modalCancel.focus();
    });
}


function resolveConfirmation(confirmed) {

    const resolver = confirmationResolver;

    confirmationResolver = null;

    if (confirmationModal.open) {
        confirmationModal.close();
    }

    if (resolver) {
        resolver(confirmed);
    }
}


modalCancel.addEventListener("click", () => {
    resolveConfirmation(false);
});


modalConfirm.addEventListener("click", () => {
    resolveConfirmation(true);
});


confirmationModal.addEventListener("cancel", event => {

    event.preventDefault();

    resolveConfirmation(false);
});


confirmationModal.addEventListener("close", () => {

    if (confirmationResolver) {

        const resolver = confirmationResolver;

        confirmationResolver = null;

        resolver(false);
    }
});


/* ================= APPLICATION STATE CONTROL ================= */

function setBusy(busy) {

    isBusy = busy;

    sendButton.disabled = busy;
    newChatButton.disabled = busy;

    deleteAllButton.disabled =
        busy || sessions.length === 0;

    questionInput.disabled = busy;

    suggestionCards.forEach(card => {
        card.disabled = busy;
    });

    conversationList
        .querySelectorAll("button")
        .forEach(button => {
            button.disabled = busy;
        });

    chatForm.setAttribute(
        "aria-busy",
        String(busy)
    );
}


/* ================= CHAT UTILITIES ================= */

function scrollToBottom() {

    chatContent.scrollTop = chatContent.scrollHeight;
}


function showWelcomeScreen() {

    chatMessages.replaceChildren();

    welcomeScreen.hidden = false;

    chatContent.scrollTop = 0;
}


function hideWelcomeScreen() {

    welcomeScreen.hidden = true;
}


function clearChat() {

    chatMessages.replaceChildren();
}


function resizeTextarea() {

    questionInput.style.height = "auto";

    questionInput.style.height =
        `${Math.min(questionInput.scrollHeight, 180)}px`;
}


/* ================= MESSAGE RENDERING ================= */

function addMessage(content, sender, isError = false) {

    hideWelcomeScreen();

    const message = document.createElement("div");

    message.classList.add("message", sender);

    if (isError) {
        message.classList.add("error");
    }

    if (sender === "assistant") {

        const header = document.createElement("div");
        header.className = "message-header";

        const label = document.createElement("span");

        label.textContent = isError
            ? "QueryAI - Error"
            : "QueryAI";

        header.append(
            createIcon(
                isError ? "alert-circle" : "sparkles"
            ),
            label
        );

        message.appendChild(header);
    }

    const body = document.createElement("div");

    body.className = "message-content";
    body.textContent = String(content ?? "");

    message.appendChild(body);

    chatMessages.appendChild(message);

    refreshIcons();
    scrollToBottom();

    return message;
}


/* ================= LOADING ANIMATION ================= */

function showLoadingMessage() {

    hideWelcomeScreen();

    const message = document.createElement("div");

    message.classList.add(
        "message",
        "assistant",
        "loading-message"
    );

    const dots = document.createElement("div");

    dots.className = "loading-dots";
    dots.setAttribute("aria-hidden", "true");

    for (let i = 0; i < 3; i++) {
        dots.appendChild(document.createElement("span"));
    }

    const text = document.createElement("span");

    text.className = "loading-text";

    text.textContent =
        "Analyzing your question and querying the database...";

    message.append(dots, text);

    chatMessages.appendChild(message);

    scrollToBottom();

    return message;
}


/* ================= SQL SYNTAX HIGHLIGHTING ================= */

const SQL_KEYWORDS = new Set([
    "SELECT", "FROM", "WHERE", "JOIN", "INNER",
    "LEFT", "RIGHT", "FULL", "OUTER", "CROSS",
    "ON", "AS", "AND", "OR", "NOT", "NULL",
    "IS", "IN", "BETWEEN", "LIKE", "ILIKE",
    "GROUP", "BY", "ORDER", "HAVING", "LIMIT",
    "OFFSET", "ASC", "DESC", "DISTINCT",
    "CASE", "WHEN", "THEN", "ELSE", "END",
    "WITH", "UNION", "ALL", "EXISTS",
    "TRUE", "FALSE", "INTERVAL", "OVER",
    "PARTITION", "FILTER", "CAST", "FETCH",
    "FIRST", "ROWS", "ONLY"
]);


const SQL_FUNCTIONS = new Set([
    "COUNT", "SUM", "AVG", "MIN", "MAX",
    "ROUND", "COALESCE", "LOWER", "UPPER",
    "LENGTH", "CONCAT", "DATE_TRUNC",
    "EXTRACT", "NOW", "CURRENT_DATE",
    "ROW_NUMBER", "RANK", "DENSE_RANK",
    "ABS", "NULLIF", "TO_CHAR"
]);


function highlightSQL(sql, target) {

    const pattern =
        /(--[^\n]*|\/\*[\s\S]*?\*\/|'(?:''|[^'])*'|"(?:""|[^"])*"|\b\d+(?:\.\d+)?\b|\b[A-Za-z_][A-Za-z0-9_]*\b)/g;

    let lastIndex = 0;

    for (const match of sql.matchAll(pattern)) {

        const token = match[0];
        const index = match.index;

        target.appendChild(
            document.createTextNode(
                sql.slice(lastIndex, index)
            )
        );

        let className = "";

        if (
            token.startsWith("--")
            || token.startsWith("/*")
        ) {
            className = "sql-comment";

        } else if (token.startsWith("'")) {

            className = "sql-string";

        } else if (/^\d/.test(token)) {

            className = "sql-number";

        } else if (
            SQL_KEYWORDS.has(token.toUpperCase())
        ) {

            className = "sql-keyword";

        } else if (
            SQL_FUNCTIONS.has(token.toUpperCase())
        ) {

            className = "sql-function";
        }

        if (className) {

            const span = document.createElement("span");

            span.className = className;
            span.textContent = token;

            target.appendChild(span);

        } else {

            target.appendChild(
                document.createTextNode(token)
            );
        }

        lastIndex = index + token.length;
    }

    target.appendChild(
        document.createTextNode(
            sql.slice(lastIndex)
        )
    );
}


/* ================= COPY TO CLIPBOARD ================= */

async function copyToClipboard(text) {

    try {

        if (!navigator.clipboard) {
            throw new Error("Clipboard API unavailable.");
        }

        await navigator.clipboard.writeText(text);

        showToast("SQL copied to clipboard.");

    } catch (error) {

        showToast(
            "Unable to copy SQL. Please copy it manually.",
            "error"
        );

        console.error("Clipboard error:", error);
    }
}


/* ================= PANEL HEADER ================= */

function createPanelHeader(title, iconName) {

    const header = document.createElement("div");

    header.className = "panel-header";

    const heading = document.createElement("h4");

    const label = document.createElement("span");

    label.textContent = title;

    heading.append(
        createIcon(iconName),
        label
    );

    const actions = document.createElement("div");

    actions.className = "panel-actions";

    header.append(heading, actions);

    return {
        header,
        actions
    };
}


/* ================= GENERATED SQL PANEL ================= */

function displaySQL(sql) {

    if (typeof sql !== "string" || !sql.trim()) {
        return;
    }

    hideWelcomeScreen();

    const container = document.createElement("div");

    container.className = "sql-container";

    const { header, actions } = createPanelHeader(
        "Generated SQL",
        "code-2"
    );

    const copyButton = document.createElement("button");

    copyButton.type = "button";
    copyButton.className = "copy-button";

    const label = document.createElement("span");

    label.textContent = "Copy SQL";

    copyButton.append(
        createIcon("copy"),
        label
    );

    copyButton.addEventListener("click", () => {
        copyToClipboard(sql);
    });

    actions.appendChild(copyButton);

    const pre = document.createElement("pre");

    const code = document.createElement("code");

    highlightSQL(sql, code);

    pre.appendChild(code);

    container.append(header, pre);

    chatMessages.appendChild(container);

    refreshIcons();
    scrollToBottom();
}


/* ================= CSV EXPORT ================= */

function formatCSVValue(value) {

    let text = value === null || value === undefined
        ? ""
        : String(value);

    // Prevent spreadsheet formula injection.
    if (
        typeof value === "string"
        && /^[\s]*[=+\-@]/.test(text)
    ) {
        text = "'" + text;
    }

    if (/^[\t\r\n]/.test(text)) {
        text = "'" + text;
    }

    return `"${text.replace(/"/g, '""')}"`;
}


function exportCSV(result) {

    if (
        !result
        || !Array.isArray(result.columns)
        || !Array.isArray(result.rows)
    ) {
        showToast("No results available to export.", "error");
        return;
    }

    const csvRows = [];

    csvRows.push(
        result.columns.map(formatCSVValue).join(",")
    );

    result.rows.forEach(row => {

        csvRows.push(
            row.map(formatCSVValue).join(",")
        );
    });

    const csvContent = csvRows.join("\r\n");

    const blob = new Blob(
        ["\uFEFF", csvContent],
        { type: "text/csv;charset=utf-8;" }
    );

    const url = URL.createObjectURL(blob);

    const link = document.createElement("a");

    const timestamp = new Date()
        .toISOString()
        .replace(/[:.]/g, "-");

    link.href = url;
    link.download = `queryai-results-${timestamp}.csv`;

    document.body.appendChild(link);

    link.click();
    link.remove();

    setTimeout(() => {
        URL.revokeObjectURL(url);
    }, 1000);

    showToast("Database results exported successfully.");
}


/* ================= DATABASE RESULTS PANEL ================= */

function displayResults(result) {

    if (
        !result
        || !Array.isArray(result.columns)
        || !Array.isArray(result.rows)
    ) {
        return;
    }

    hideWelcomeScreen();

    const container = document.createElement("div");

    container.className = "result-container";

    const { header, actions } = createPanelHeader(
        "Database Results",
        "table-2"
    );

    const exportButton = document.createElement("button");

    exportButton.type = "button";
    exportButton.className = "export-button";

    const exportLabel = document.createElement("span");

    exportLabel.textContent = "Export CSV";

    exportButton.append(
        createIcon("download"),
        exportLabel
    );

    exportButton.addEventListener("click", () => {
        exportCSV(result);
    });

    actions.appendChild(exportButton);

    container.appendChild(header);

    if (result.rows.length === 0) {

        const empty = document.createElement("div");

        empty.className = "empty-result";

        empty.textContent =
            "No records matched your query.";

        container.appendChild(empty);

    } else {

        const wrapper = document.createElement("div");

        wrapper.className = "table-wrapper";

        const table = document.createElement("table");

        const thead = document.createElement("thead");
        const headerRow = document.createElement("tr");

        result.columns.forEach(column => {

            const th = document.createElement("th");

            th.scope = "col";
            th.textContent = column;

            headerRow.appendChild(th);
        });

        thead.appendChild(headerRow);

        table.appendChild(thead);

        const tbody = document.createElement("tbody");

        result.rows.forEach(row => {

            const tr = document.createElement("tr");

            row.forEach(value => {

                const td = document.createElement("td");

                td.textContent = value === null
                    ? "NULL"
                    : String(value);

                tr.appendChild(td);
            });

            tbody.appendChild(tr);
        });

        table.appendChild(tbody);

        wrapper.appendChild(table);

        container.appendChild(wrapper);
    }

    const count = document.createElement("p");

    count.className = "result-count";

    const rowCount =
        result.row_count ?? result.rows.length;

    count.textContent =
        `Total records: ${rowCount}`;

    container.appendChild(count);

    chatMessages.appendChild(container);

    refreshIcons();
    scrollToBottom();
}


/* ================= CONVERSATION LIST ================= */

function renderSessions() {

    const searchTerm =
        conversationSearch.value.trim().toLowerCase();

    conversationList.replaceChildren();

    const filteredSessions = sessions.filter(session => {

        const title =
            session.last_question || "New conversation";

        return title.toLowerCase().includes(searchTerm);
    });

    deleteAllButton.disabled =
        isBusy || sessions.length === 0;

    if (filteredSessions.length === 0) {

        const empty = document.createElement("div");

        empty.className = "sidebar-empty";

        empty.textContent = searchTerm
            ? "No matching conversations."
            : "No conversations yet.";

        conversationList.appendChild(empty);

        return;
    }

    filteredSessions.forEach(session => {

        const item = document.createElement("div");

        item.className = "conversation-item";

        if (session.session_id === sessionId) {
            item.classList.add("active");
        }

        const openButton = document.createElement("button");

        openButton.type = "button";
        openButton.className = "conversation-open";
        openButton.disabled = isBusy;

        if (session.session_id === sessionId) {
            openButton.setAttribute("aria-current", "true");
        }

        const question = document.createElement("span");

        question.className = "conversation-question";

        question.textContent =
            session.last_question || "New conversation";

        openButton.title = question.textContent;

        const details = document.createElement("small");

        const turns = session.total_turns ?? 0;

        details.textContent =
            `${turns} ${turns === 1 ? "question" : "questions"}`;

        openButton.append(question, details);

        openButton.addEventListener("click", () => {

            if (!isBusy) {
                resumeConversation(session.session_id);
            }
        });

        const deleteButton = document.createElement("button");

        deleteButton.type = "button";
        deleteButton.className = "delete-conversation";
        deleteButton.title = "Delete conversation";
        deleteButton.disabled = isBusy;

        deleteButton.setAttribute(
            "aria-label",
            "Delete conversation"
        );

        deleteButton.appendChild(
            createIcon("trash-2")
        );

        deleteButton.addEventListener("click", () => {

            if (!isBusy) {
                deleteConversation(session.session_id);
            }
        });

        item.append(openButton, deleteButton);

        conversationList.appendChild(item);
    });

    refreshIcons();
}


async function loadSessions() {

    try {

        const data = await apiRequest("/sessions");

        sessions = Array.isArray(data.sessions)
            ? data.sessions
            : [];

        renderSessions();

        return sessions;

    } catch (error) {

        conversationList.replaceChildren();

        const message = document.createElement("div");

        message.className = "sidebar-error";

        message.textContent =
            "Unable to load conversations.";

        conversationList.appendChild(message);

        deleteAllButton.disabled = true;

        console.error("Load sessions error:", error);

        throw error;
    }
}


async function refreshSessionsSafely() {

    try {

        await loadSessions();

    } catch (error) {

        showToast(
            "Unable to refresh conversation history.",
            "error"
        );
    }
}


conversationSearch.addEventListener(
    "input",
    renderSessions
);


/* ================= CREATE CONVERSATION ================= */

async function createSessionRequest() {

    const data = await apiRequest("/sessions", {
        method: "POST"
    });

    if (!data.session_id) {
        throw new Error("Session ID was not returned.");
    }

    sessionId = data.session_id;

    return sessionId;
}


async function createSession() {

    if (isBusy) {
        return;
    }

    setBusy(true);

    try {

        await createSessionRequest();

        showWelcomeScreen();

        questionInput.value = "";
        conversationSearch.value = "";

        resizeTextarea();

        await refreshSessionsSafely();

        closeSidebar();

        showToast("New conversation created.");

    } catch (error) {

        showToast(
            "Unable to create conversation: " + error.message,
            "error"
        );

        console.error("Create session error:", error);

    } finally {

        setBusy(false);

        questionInput.focus();
    }
}


/* ================= RESTORE CONVERSATION ================= */

async function restoreConversation(selectedSessionId) {

    const data = await apiRequest(
        `/sessions/${encodeURIComponent(selectedSessionId)}/history`
    );

    sessionId = selectedSessionId;

    clearChat();

    if (
        !Array.isArray(data.history)
        || data.history.length === 0
    ) {

        showWelcomeScreen();

    } else {

        hideWelcomeScreen();

        data.history.forEach(turn => {

            addMessage(turn.question, "user");

            if (turn.sql) {
                displaySQL(turn.sql);
            }
        });

        addMessage(
            "Previous questions and SQL have been restored. "
            + "Historical AI answers and result tables "
            + "are not stored.",
            "system"
        );
    }

    renderSessions();

    scrollToBottom();
}


async function resumeConversation(selectedSessionId) {

    if (isBusy) {
        return;
    }

    setBusy(true);

    try {

        await restoreConversation(selectedSessionId);

        questionInput.value = "";

        resizeTextarea();

        closeSidebar();

    } catch (error) {

        showToast(
            "Unable to restore conversation: " + error.message,
            "error"
        );

        console.error("Resume conversation error:", error);

    } finally {

        setBusy(false);

        questionInput.focus();
    }
}


/* ================= DELETE CONVERSATION ================= */

async function deleteConversation(selectedSessionId) {

    if (isBusy) {
        return;
    }

    setBusy(true);

    try {

        const confirmed = await showConfirmation(
            "Delete conversation?",
            "This conversation and its saved history "
            + "will be permanently deleted. "
            + "This action cannot be undone."
        );

        if (!confirmed) {
            return;
        }

        await apiRequest(
            `/sessions/${encodeURIComponent(selectedSessionId)}`,
            { method: "DELETE" }
        );

        sessions = sessions.filter(
            session => session.session_id !== selectedSessionId
        );

        if (sessionId === selectedSessionId) {

            sessionId = null;

            questionInput.value = "";

            resizeTextarea();

            showWelcomeScreen();
        }

        renderSessions();

        await refreshSessionsSafely();

        showToast("Conversation deleted.");

    } catch (error) {

        showToast(
            "Unable to delete conversation: " + error.message,
            "error"
        );

        console.error("Delete conversation error:", error);

    } finally {

        setBusy(false);
    }
}


/* ================= DELETE ALL CONVERSATIONS ================= */

async function deleteAllConversations() {

    if (isBusy || sessions.length === 0) {
        return;
    }

    setBusy(true);

    try {

        const confirmed = await showConfirmation(
            "Delete all conversations?",
            "All saved conversations and their history "
            + "will be permanently deleted. "
            + "Your PostgreSQL business data will not be affected."
        );

        if (!confirmed) {
            return;
        }

        await apiRequest("/sessions", {
            method: "DELETE"
        });

        sessionId = null;
        sessions = [];

        questionInput.value = "";
        conversationSearch.value = "";

        resizeTextarea();

        showWelcomeScreen();

        renderSessions();

        await refreshSessionsSafely();

        showToast("All conversations deleted.");

    } catch (error) {

        showToast(
            "Unable to delete conversations: " + error.message,
            "error"
        );

        console.error("Delete all error:", error);

    } finally {

        setBusy(false);
    }
}


/* ================= SEND QUESTION ================= */

async function sendQuestion(question) {

    question = question.trim();

    if (!question || isBusy) {
        return;
    }

    setBusy(true);

    let loadingMessage = null;

    try {

        // Automatically create a session when necessary.
        if (!sessionId) {

            await createSessionRequest();

            clearChat();
        }

        hideWelcomeScreen();

        addMessage(question, "user");

        questionInput.value = "";

        resizeTextarea();

        loadingMessage = showLoadingMessage();

        const data = await apiRequest("/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                session_id: sessionId,
                question: question
            })
        });

        loadingMessage.remove();

        loadingMessage = null;

        addMessage(
            data.answer || "No answer received.",
            "assistant"
        );

        if (data.sql) {
            displaySQL(data.sql);
        }

        if (data.data) {
            displayResults(data.data);
        }

        await refreshSessionsSafely();

    } catch (error) {

        if (loadingMessage) {
            loadingMessage.remove();
        }

        addMessage(
            "Unable to process your question. "
            + error.message,
            "assistant",
            true
        );

        questionInput.value = question;

        resizeTextarea();

        showToast("Question processing failed.", "error");

        console.error("Chat error:", error);

    } finally {

        setBusy(false);

        questionInput.focus();

        scrollToBottom();
    }
}


/* ================= FORM SUBMISSION ================= */

chatForm.addEventListener("submit", event => {

    event.preventDefault();

    sendQuestion(questionInput.value);
});


/* ================= KEYBOARD SHORTCUTS ================= */

questionInput.addEventListener("keydown", event => {

    if (
        event.key === "Enter"
        && !event.shiftKey
        && !event.isComposing
    ) {

        event.preventDefault();

        if (!isBusy && questionInput.value.trim()) {

            chatForm.requestSubmit();
        }
    }
});


questionInput.addEventListener(
    "input",
    resizeTextarea
);


/* ================= SUGGESTED QUESTIONS ================= */

suggestionCards.forEach(card => {

    card.addEventListener("click", () => {

        if (isBusy) {
            return;
        }

        const question = card.dataset.question;

        if (question) {

            questionInput.value = question;

            resizeTextarea();

            chatForm.requestSubmit();
        }
    });
});


/* ================= BUTTON EVENTS ================= */

newChatButton.addEventListener(
    "click",
    createSession
);


deleteAllButton.addEventListener(
    "click",
    deleteAllConversations
);


/* ================= APPLICATION INITIALIZATION ================= */

async function initializeApp() {

    initializeTheme();

    refreshIcons();

    resizeTextarea();

    setBusy(true);

    checkBackendHealth();

    setInterval(
        checkBackendHealth,
        HEALTH_CHECK_INTERVAL
    );

    try {

        await loadSessions();

        if (sessions.length > 0) {

            await restoreConversation(
                sessions[0].session_id
            );

        } else {

            showWelcomeScreen();
        }

    } catch (error) {

        showWelcomeScreen();

        showToast(
            "Unable to initialize QueryAI. "
            + "Check that the backend is running.",
            "error"
        );

        console.error("Initialization error:", error);

    } finally {

        setBusy(false);
    }
}


/* ================= START APPLICATION ================= */

initializeApp();
