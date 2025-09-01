document.addEventListener("DOMContentLoaded", () => {
  const askBtn = document.getElementById("askBtn");
  const questionInput = document.getElementById("question");
  const answerBox = document.getElementById("answerBox");
  const answer = document.getElementById("answer");

  askBtn.addEventListener("click", async () => {
    const question = questionInput.value.trim();
    if (!question) {
      alert("Please type your health question first!");
      return;
    }

    askBtn.textContent = "Thinking...";
    askBtn.disabled = true;

    try {
      const res = await fetch("/ask", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({question})
      });
      const data = await res.json();
      answer.textContent = data.answer;
      answerBox.classList.remove("hidden");
    } catch (err) {
      answer.textContent = "Error connecting to My Daktari 😢";
      answerBox.classList.remove("hidden");
    }

    askBtn.textContent = "Ask";
    askBtn.disabled = false;
  });
});
