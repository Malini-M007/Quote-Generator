const generateButton = document.getElementById("generate-button");
const buttonLabel = document.getElementById("button-label");
const quoteText = document.getElementById("quote-text");
const quoteAuthor = document.getElementById("quote-author");
const historyBody = document.getElementById("history-body");
const statusMessage = document.getElementById("status-message");
const historyCount = document.getElementById("history-count");

function addCell(row, value) {
    const cell = document.createElement("td");
    cell.textContent = value;
    row.appendChild(cell);
}

function renderHistory(items) {
    historyBody.replaceChildren();
    if (!items.length) {
        const row = document.createElement("tr");
        row.className = "empty-row";
        const cell = document.createElement("td");
        cell.colSpan = 3;
        cell.textContent = "Your fetched quotes will appear here.";
        row.appendChild(cell);
        historyBody.appendChild(row);
    } else {
        items.forEach((item) => {
            const row = document.createElement("tr");
            addCell(row, item.quote_text);
            addCell(row, item.author);
            addCell(row, item.fetched_at);
            historyBody.appendChild(row);
        });
    }
    historyCount.textContent = `${items.length} / 10 saved`;
}

generateButton.addEventListener("click", async () => {
    generateButton.disabled = true;
    buttonLabel.textContent = "Finding inspiration...";
    statusMessage.textContent = "";
    statusMessage.classList.remove("error");

    try {
        const response = await fetch("/generate", { method: "POST" });
        const data = await response.json();

        if (data.success) {
            quoteText.textContent = data.quote.text;
            quoteAuthor.textContent = `— ${data.quote.author}`;
            statusMessage.textContent = data.message;
        } else {
            statusMessage.textContent = data.message || "Something went wrong. Please try again.";
            statusMessage.classList.add("error");
        }
        if (Array.isArray(data.history)) renderHistory(data.history);
    } catch (error) {
        statusMessage.textContent = "We couldn't reach the server. Please check your connection and try again.";
        statusMessage.classList.add("error");
    } finally {
        generateButton.disabled = false;
        buttonLabel.textContent = "Generate new quote";
    }
});
