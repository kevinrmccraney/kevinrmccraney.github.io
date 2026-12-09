// The tl;dr button controls content visibility; individual items are not disclosures.
function tldr() {
    const button = document.getElementById("tldr-btn");
    if (!button) return;
    const summaryMode = button.textContent.trim() === "tl;dr";
    document.querySelectorAll(".tldr-extra").forEach((section) => {
        section.hidden = summaryMode;
    });
    button.textContent = summaryMode ? "tell me more" : "tl;dr";
}
