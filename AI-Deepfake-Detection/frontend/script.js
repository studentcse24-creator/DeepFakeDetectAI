
const API_URL = "http://127.0.0.1:8000";

const fileInput = document.getElementById("fileInput");
const chooseBtn = document.getElementById("chooseBtn");
const analyzeBtn = document.getElementById("analyzeBtn");
const removeBtn = document.getElementById("removeBtn");
const uploadArea = document.getElementById("uploadArea");
const previewContainer = document.getElementById("previewContainer");
const mediaPreview = document.getElementById("mediaPreview");
const fileName = document.getElementById("fileName");
const message = document.getElementById("message");
const resultSection = document.getElementById("resultSection");
const resultLabel = document.getElementById("resultLabel");
const confidence = document.getElementById("confidence");
const details = document.getElementById("details");
const historyList = document.getElementById("historyList");

let selectedFile = null;
let previewUrl = null;

// Open file selector
chooseBtn.addEventListener("click", () => {
    fileInput.click();
});

// Select file
fileInput.addEventListener("change", (event) => {
    const file = event.target.files[0];

    if (!file) return;

    const allowedTypes = [
        "image/jpeg",
        "image/png",
        "video/mp4"
    ];

    if (!allowedTypes.includes(file.type)) {
        showMessage("Please select a JPG, PNG or MP4 file.");
        fileInput.value = "";
        return;
    }

    selectedFile = file;

    if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
    }

    previewUrl = URL.createObjectURL(file);

    mediaPreview.innerHTML = "";

    if (file.type.startsWith("image/")) {
        const img = document.createElement("img");
        img.src = previewUrl;
        img.alt = "Selected image preview";
        mediaPreview.appendChild(img);
    } else {
        const video = document.createElement("video");
        video.src = previewUrl;
        video.controls = true;
        video.preload = "metadata";
        mediaPreview.appendChild(video);
    }

    fileName.textContent = file.name;

    uploadArea.classList.add("hidden");
    previewContainer.classList.remove("hidden");
    resultSection.classList.add("hidden");

    showMessage("");
});

// Remove selected file
removeBtn.addEventListener("click", resetUpload);

function resetUpload() {
    if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
        previewUrl = null;
    }

    selectedFile = null;
    fileInput.value = "";
    mediaPreview.innerHTML = "";

    previewContainer.classList.add("hidden");
    uploadArea.classList.remove("hidden");
    resultSection.classList.add("hidden");

    showMessage("");
}

// Display messages
function showMessage(text) {
    message.textContent = text;
}

// Analyze media
analyzeBtn.addEventListener("click", async () => {
    if (!selectedFile) {
        showMessage("Please select a file first.");
        return;
    }

    const formData = new FormData();

    // The backend must accept the multipart field named "file".
    formData.append("file", selectedFile);

    analyzeBtn.disabled = true;
    analyzeBtn.textContent = "Analyzing...";
    resultSection.classList.add("hidden");

    showMessage("Uploading media for analysis...");

    try {
        const response = await fetch(`${API_URL}/api/analyze`, {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || data.message || "Analysis request failed."
            );
        }

        displayResult(data);
        loadHistory();

    } catch (error) {
        console.error("Analysis error:", error);

        showMessage(
            "Analysis failed: " + error.message +
            ". Check the backend API request format."
        );

    } finally {
        analyzeBtn.disabled = false;
        analyzeBtn.textContent = "Analyze Media";
    }
});

// Display API result
function displayResult(data) {
    resultSection.classList.remove("hidden");

    resultLabel.textContent = "Media Inspection Completed";
    resultLabel.className = "result-label unknown";

    confidence.textContent = "Authenticity: Not determined";

    details.textContent =
        data.summary ||
        data.warning ||
        "Media inspection completed.";

    if (data.details) {
        details.textContent +=
            " Media details: " + JSON.stringify(data.details);
    }

    if (data.warning) {
        details.textContent += " Warning: " + data.warning;
    }

    resultSection.scrollIntoView({ behavior: "smooth" });
}

// Load analysis history
async function loadHistory() {
    try {
        const response = await fetch(`${API_URL}/api/history`);

        if (!response.ok) {
            throw new Error("Could not retrieve history.");
        }

        const data = await response.json();

        const records = Array.isArray(data)
    ? data
    : data.items || [];

        historyList.innerHTML = "";

        if (records.length === 0) {
            historyList.textContent = "No analysis history available.";
            return;
        }

        records.forEach((record) => {
            const item = document.createElement("div");
            item.className = "history-item";

            const title = document.createElement("strong");
            title.textContent =
                record.filename ||
                record.file_name ||
                record.name ||
                "Media analysis";

            const description = document.createElement("p");
            description.textContent =
                record.prediction ||
                record.label ||
                record.result ||
                "Result unavailable";

            item.appendChild(title);
            item.appendChild(description);

            historyList.appendChild(item);
        });

    } catch (error) {
        historyList.textContent =
            "History is currently unavailable.";
        console.error(error);
    }
}

// Refresh history
document.getElementById("refreshHistory")
    .addEventListener("click", loadHistory);

// Initial history load
loadHistory();
