
// Get tab buttons and sections
const tabs = document.querySelectorAll(".tab");

const textSection = document.getElementById("text-section");
const imageSection = document.getElementById("image-section");
const videoSection = document.getElementById("video-section");

// Handle tab switching
tabs.forEach((tab) => {
    tab.addEventListener("click", () => {

        tabs.forEach((item) => {
            item.classList.remove("active");
        });

        tab.classList.add("active");

        textSection.classList.add("hidden");
        imageSection.classList.add("hidden");
        videoSection.classList.add("hidden");

        const selectedTab = tab.dataset.tab;

        document.getElementById(`${selectedTab}-section`)
            .classList.remove("hidden");
    });
});


// Common elements
const generateButton = document.getElementById("generate-btn");
const textInput = document.getElementById("text-input");
const output = document.getElementById("output");

const copyButton = document.getElementById("copy-btn");
const regenerateButton = document.getElementById("regenerate-btn");
const clearButton = document.getElementById("clear-btn");


// Text customization elements
const categoryInput = document.getElementById("category");
const lengthInput = document.getElementById("length");
const extraInstructionsInput = document.getElementById("extra-instructions");


// Image elements
const imageModeInput = document.getElementById("image-mode");
const imageInput = document.getElementById("image-input");
const imagePreview = document.getElementById("image-preview");
const imagePreviewContainer = document.getElementById("image-preview-container");
const removeImageButton = document.getElementById("remove-image-btn");


// Video elements

// Video elements
const videoInput = document.getElementById("video-input");
const videoPreview = document.getElementById("video-preview");
const fullscreenVideoButton = document.getElementById("fullscreen-video-btn");
const videoPreviewContainer = document.getElementById("video-preview-container");
const removeVideoButton = document.getElementById("remove-video-btn");

// Fullscreen video preview
fullscreenVideoButton.addEventListener("click", async () => {
    try {
        if (videoPreview.requestFullscreen) {
            await videoPreview.requestFullscreen();
        } else if (videoPreview.webkitRequestFullscreen) {
            videoPreview.webkitRequestFullscreen();
        }
    } catch (error) {
        console.error("Fullscreen error:", error);
    }
});

// Video information elements
const videoInfo = document.getElementById("video-info");
const videoName = document.getElementById("video-name");
const videoSize = document.getElementById("video-size");
const videoDuration = document.getElementById("video-duration");
const videoResolution = document.getElementById("video-resolution");
const videoFormat = document.getElementById("video-format");
// Video trimming elements
const videoTrimSection = document.getElementById("video-trim-section");
const trimStart = document.getElementById("trim-start");
const trimEnd = document.getElementById("trim-end");
const trimDuration = document.getElementById("trim-duration");
// Update selected video trimming duration
function updateTrimDuration() {
    const start = Number(trimStart.value);
    const end = Number(trimEnd.value);

    const duration = end - start;

    trimDuration.textContent =
        `Selected Duration: ${duration >= 0 ? duration.toFixed(1) : 0} seconds`;
}

// Listen for trimming changes
trimStart.addEventListener("input", updateTrimDuration);
trimEnd.addEventListener("input", updateTrimDuration);


// Selected files and generation state
let selectedImage = null;
let selectedVideo = null;
let previewUrl = null;
let lastGeneratedType = null;
let videoPreviewUrl = null;

// Display loading animation
function showLoading(message) {
    output.innerHTML = `
        <div class="loading-indicator">
            <div class="loading-spinner"></div>
            <span>${message}</span>
        </div>
    `;
}


// Text prompt generation
async function generateTextPrompt() {

    const userInput = textInput.value.trim();

    if (!userInput) {
        output.textContent = "Please enter your idea first.";
        return;
    }

    showLoading("Generating your text prompt...");
    generateButton.disabled = true;
    regenerateButton.disabled = true;

    try {
        const response = await fetch(
           "https://promptai-1ndq.onrender.com/generate-unified-text",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
               body: JSON.stringify({
                user_input: userInput,
                category: categoryInput.value,
                length: lengthInput.value,
                extra_instructions: extraInstructionsInput.value.trim(),
            })
            }
        );

        if (!response.ok) {
            throw new Error("Text prompt generation failed.");
        }

        const data = await response.json();

        output.textContent = data.generated_prompt;
        lastGeneratedType = "text";

    } catch (error) {
        output.textContent = "Unable to generate prompt. Check your backend.";
        console.error(error);

    } finally {
        generateButton.disabled = false;
        regenerateButton.disabled = false;
    }
}


// Image selection and validation
imageInput.addEventListener("change", () => {

    const file = imageInput.files[0];

    if (!file) return;

    const allowedTypes = [
        "image/jpeg",
        "image/png",
        "image/webp"
    ];

    if (!allowedTypes.includes(file.type)) {
        alert("Please select a JPG, JPEG, PNG or WEBP image.");
        imageInput.value = "";
        return;
    }

    if (file.size > 10 * 1024 * 1024) {
        alert("Image size must not exceed 10 MB.");
        imageInput.value = "";
        return;
    }

    selectedImage = file;

    if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
    }

    previewUrl = URL.createObjectURL(file);

    imagePreview.src = previewUrl;
    imagePreviewContainer.classList.remove("hidden");

    output.textContent = "Image selected. Click Generate Prompt.";
});


// Remove selected image
removeImageButton.addEventListener("click", () => {

    imageInput.value = "";
    selectedImage = null;

    imagePreview.src = "";
    imagePreviewContainer.classList.add("hidden");

    if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
        previewUrl = null;
    }

    output.textContent = "Your generated prompt will appear here.";
});


// Image prompt generation
async function generateImagePrompt() {

    if (!selectedImage) {
        output.textContent = "Please upload an image first.";
        return;
    }

    const formData = new FormData();

    formData.append("file", selectedImage);
    formData.append("mode", imageModeInput.value);

    showLoading("Analyzing your image, Please wait...");
    generateButton.disabled = true;
    regenerateButton.disabled = true;



    try {

    const response = await fetch(
        "https://promptai-1ndq.onrender.com/generate-unified-image",
        {
            method: "POST",
            body: formData
        }
    );

    const data = await response.json();

    console.log("Image API Status:", response.status);
    console.log("Image API Response:", data);

    if (!response.ok) {
        throw new Error(data.detail || `HTTP Error: ${response.status}`);
    }

    if (!data.generated_prompt) {
        throw new Error("Generated prompt is missing from the response.");
    }

    output.textContent = data.generated_prompt;
    lastGeneratedType = "image";

} catch (error) {

    output.textContent = "Image Error: " + error.message;
    console.error("Image Generation Error:", error);

}finally {
        generateButton.disabled = false;
        regenerateButton.disabled = false;
    }
}


// Video selection and validation
videoInput.addEventListener("change", () => {

    const file = videoInput.files[0];

    if (!file) return;

    const allowedExtensions = [
        ".mp4",
        ".mov",
        ".avi",
        ".webm",
        ".mkv"
    ];

    const extension = file.name
        .substring(file.name.lastIndexOf("."))
        .toLowerCase();

    // Validate video format
    if (!allowedExtensions.includes(extension)) {
        alert("Please select an MP4, MOV, AVI, WEBM or MKV video.");
        videoInput.value = "";
        selectedVideo = null;
        return;
    }

    // Validate video size
    if (file.size > 100 * 1024 * 1024) {
        alert("Video size must not exceed 100 MB.");
        videoInput.value = "";
        selectedVideo = null;
        return;
    }

    // Store selected video
    selectedVideo = file;
    // Display basic video information
    videoName.textContent = file.name;

    videoSize.textContent =
        (file.size / (1024 * 1024)).toFixed(2) + " MB";

    videoFormat.textContent =
        extension.substring(1).toUpperCase();

    videoInfo.classList.remove("hidden");

    // Remove previous preview URL
    if (videoPreviewUrl) {
        URL.revokeObjectURL(videoPreviewUrl);
        videoPreviewUrl = null;
    }

    // Create new preview URL
    videoPreviewUrl = URL.createObjectURL(file);

    // Handle video metadata
    videoPreview.onloadedmetadata = function () {

        // Video duration
        const minutes = Math.floor(videoPreview.duration / 60);
        const seconds = Math.floor(videoPreview.duration % 60);

        videoDuration.textContent =
            String(minutes).padStart(2, "0") + ":" +
            String(seconds).padStart(2, "0");

        // Video resolution
        videoResolution.textContent =
            videoPreview.videoWidth + " × " +
            videoPreview.videoHeight;
    // Configure video trimming limits
videoTrimSection.classList.remove("hidden");

trimStart.min = 0;
trimStart.max = videoPreview.duration;
trimStart.value = 0;

trimEnd.min = 0;
trimEnd.max = videoPreview.duration;
trimEnd.value = videoPreview.duration;

updateTrimDuration();

        // Choose a frame approximately one second into the video
        const targetTime = videoPreview.duration > 1
            ? 1
            : videoPreview.duration / 2;

        if (targetTime > 0) {
            videoPreview.currentTime = targetTime;
        }
    };

    // Capture thumbnail after the frame has been decoded
    videoPreview.onseeked = function () {

        if (
            videoPreview.videoWidth === 0 ||
            videoPreview.videoHeight === 0
        ) {
            return;
        }

        const canvas = document.createElement("canvas");

        canvas.width = videoPreview.videoWidth;
        canvas.height = videoPreview.videoHeight;

        const context = canvas.getContext("2d");

        if (!context) return;

        context.drawImage(
            videoPreview,
            0,
            0,
            canvas.width,
            canvas.height
        );

        // Convert frame into JPEG image
        videoThumbnail.src = canvas.toDataURL("image/jpeg");

        // Display thumbnail
        videoThumbnailContainer.classList.remove("hidden");
    };

    // Display video
    videoPreview.src = videoPreviewUrl;
    videoPreview.load();

    videoPreviewContainer.classList.remove("hidden");

    output.textContent =
        "Video selected. Preview it and click Generate Prompt.";
});


// Remove selected video
removeVideoButton.addEventListener("click", () => {

    // Clear video input
    videoInput.value = "";

    // Clear selected video
    selectedVideo = null;

    // Hide video information
    videoInfo.classList.add("hidden");

    // Reset information fields
    videoName.textContent = "";
    videoSize.textContent = "";
    videoDuration.textContent = "";
    videoResolution.textContent = "";
    videoFormat.textContent = "";

    // Clear thumbnail
    videoThumbnail.src = "";
    videoThumbnailContainer.classList.add("hidden");

    // Remove video preview
    videoPreview.pause();
    videoPreview.removeAttribute("src");
    videoPreview.load();

    // Remove video event handlers
    videoPreview.onloadedmetadata = null;
    videoPreview.onseeked = null;

    // Hide preview container
    videoPreviewContainer.classList.add("hidden");

    // Release temporary preview URL
    if (videoPreviewUrl) {
        URL.revokeObjectURL(videoPreviewUrl);
        videoPreviewUrl = null;
    }

    output.textContent =
        "Your generated prompt will appear here.";

});


// Video prompt generation
async function generateVideoPrompt() {

    if (!selectedVideo) {
        output.textContent = "Please upload a video first.";
        return;
    }

    const formData = new FormData();

    formData.append("file", selectedVideo);

    // Add video trimming timestamps
    formData.append("start_time", trimStart.value);
    formData.append("end_time", trimEnd.value);

    showLoading("Analyzing your video, Please wait...");
    generateButton.disabled = true;
    regenerateButton.disabled = true;

    try {
        const response = await fetch(
            "https://promptai-1ndq.onrender.com/generate-unified-video",
            {
                method: "POST",
                body: formData
            }
        );

        if (!response.ok) {
            throw new Error("Video analysis failed.");
        }

        const data = await response.json();

        output.textContent = data.generated_prompt;
        lastGeneratedType = "video";

    } catch (error) {
        output.textContent = "Unable to analyze video. Please try again.";
        console.error(error);

    } finally {
        generateButton.disabled = false;
        regenerateButton.disabled = false;
    }
}
// Main generate button
generateButton.addEventListener("click", (event) => {
    console.log("Generate button clicked");
    console.log("Active tab:", document.querySelector(".tab.active")?.dataset.tab);

    event.preventDefault();

    const activeTab = document.querySelector(".tab.active");

    if (!activeTab) {
        output.textContent = "Please select a tab.";
        return;
    }

    const selectedTab = activeTab.dataset.tab;

    if (selectedTab === "text") {
        generateTextPrompt();

    } else if (selectedTab === "image") {
        generateImagePrompt();

    } else if (selectedTab === "video") {
        generateVideoPrompt();
    }
});


// Regenerate button
regenerateButton.addEventListener("click", () => {

    if (lastGeneratedType === "text") {
        generateTextPrompt();

    } else if (lastGeneratedType === "image") {
        generateImagePrompt();

    } else if (lastGeneratedType === "video") {
        generateVideoPrompt();

    } else {
        output.textContent = "Please generate a prompt first.";
    }
});


// Copy generated prompt
copyButton.addEventListener("click", async () => {

    const generatedPrompt = output.textContent;

    if (
        !generatedPrompt ||
        generatedPrompt === "Your generated prompt will appear here." ||
        generatedPrompt.includes("Analyzing your image") ||
        generatedPrompt.includes("Analyzing your video") ||
        generatedPrompt === "Generating your prompt..."
    ) {
        alert("Please generate a prompt first.");
        return;
    }

    try {
        await navigator.clipboard.writeText(generatedPrompt);

        copyButton.textContent = "Copied!";

        setTimeout(() => {
            copyButton.textContent = "Copy Prompt";
        }, 2000);

    } catch (error) {
        alert("Unable to copy the prompt.");
    }
});


// Clear everything
clearButton.addEventListener("click", () => {

    textInput.value = "";
    categoryInput.value = "General";
    lengthInput.value = "Medium";
    extraInstructionsInput.value = "";

    imageInput.value = "";
    selectedImage = null;

    imagePreview.src = "";
    imagePreviewContainer.classList.add("hidden");

// Clear video information
videoInfo.classList.add("hidden");

videoName.textContent = "";
videoSize.textContent = "";
videoDuration.textContent = "";
videoResolution.textContent = "";
videoFormat.textContent = "";


    if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
        previewUrl = null;
    }

    videoInput.value = "";
    selectedVideo = null;

// Clear video preview
videoPreview.pause();
videoPreview.removeAttribute("src");
videoPreview.load();

videoPreviewContainer.classList.add("hidden");
// Clear video thumbnail
videoThumbnail.src = "";
videoThumbnailContainer.classList.add("hidden");

// Remove video event handlers
videoPreview.onloadedmetadata = null;
videoPreview.onseeked = null;

if (videoPreviewUrl) {
    URL.revokeObjectURL(videoPreviewUrl);
    videoPreviewUrl = null;
}


    output.textContent = "Your generated prompt will appear here.";
    copyButton.textContent = "Copy Prompt";

    lastGeneratedType = null;
});
// ==========================================
// PROMPT HISTORY SYSTEM
// ==========================================

const openHistoryBtn = document.getElementById("open-history-btn");
const closeHistoryBtn = document.getElementById("close-history-btn");
const historySection = document.getElementById("history-section");
const historyContent = document.getElementById("history-content");
const refreshHistoryBtn = document.getElementById("refresh-history-btn");
const historyTabs = document.querySelectorAll(".history-tab");

let savedHistory = [];
let selectedHistoryType = "text";

// Open history
openHistoryBtn.addEventListener("click", () => {
    historySection.style.display = "block";
    loadPromptHistory();
    historySection.scrollIntoView({ behavior: "smooth" });
});

// Close history
closeHistoryBtn.addEventListener("click", () => {
    historySection.style.display = "none";
});

// Load history from backend
async function loadPromptHistory() {

    historyContent.textContent = "Loading history...";

    try {

        const response = await fetch(
           "https://promptai-1ndq.onrender.com/prompt-history",
        );

        if (!response.ok) {
            throw new Error("Unable to fetch history");
        }

        const data = await response.json();

        savedHistory = data.history || [];

        displaySelectedHistory();

    } catch (error) {

        console.error("History Error:", error);

        historyContent.textContent =
            "Unable to load history. Please check your backend server.";

    }
}

// Display selected category
function displaySelectedHistory() {

    historyContent.innerHTML = "";

    const filteredHistory = savedHistory.filter(prompt =>
        String(prompt.input_type).toLowerCase().includes(selectedHistoryType)
    );

    if (filteredHistory.length === 0) {

        const emptyMessage = document.createElement("p");
        emptyMessage.className = "history-empty";
        emptyMessage.textContent =
            "No " + selectedHistoryType + " prompts available yet.";

        historyContent.appendChild(emptyMessage);
        return;
    }

    filteredHistory.forEach(prompt => {

        const card = document.createElement("div");
        card.className = "history-card";

        const heading = document.createElement("h4");
        heading.textContent = prompt.input_type + " Prompt";

        const input = document.createElement("p");
        input.textContent = "Input: " + prompt.user_input;

        const generated = document.createElement("p");
        generated.textContent =
            "Generated Prompt: " + prompt.generated_prompt;

        const details = document.createElement("small");
        details.textContent =
            "Category: " + (prompt.category || "General") +
            " | Length: " + (prompt.prompt_length || "N/A") +
            " | Date: " + prompt.created_at;

        card.append(heading, input, generated, details);

        historyContent.appendChild(card);

    });
}

// Switch history tabs
historyTabs.forEach(tab => {

    tab.addEventListener("click", () => {

        historyTabs.forEach(item =>
            item.classList.remove("active")
        );

        tab.classList.add("active");

        selectedHistoryType = tab.dataset.type;

        displaySelectedHistory();

    });

});

// Refresh history
refreshHistoryBtn.addEventListener("click", loadPromptHistory);