document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("chat-form");
  if (!form) return;
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const question = document.getElementById("chat-question").value.trim();
    const output = document.getElementById("chat-answer");
    if (!question) return;
    output.textContent = "Thinking...";
    try {
      const response = await fetch("/ask", {
        method: "POST",
        headers: {"Content-Type": "application/x-www-form-urlencoded"},
        body: new URLSearchParams({object_id: form.dataset.objectId, question})
      });
      const data = await response.json();
      output.textContent = data.answer || "No answer was returned.";
    } catch (error) {
      output.textContent = "Could not connect. Please try again.";
    }
  });
});
