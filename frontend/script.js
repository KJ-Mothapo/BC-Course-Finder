let chatHistory = JSON.parse(localStorage.getItem("chat")) || [];

// Load previous messages
window.onload = function () {
    let chatbox = document.getElementById("chatbox");

    chatHistory.forEach(chat => {
        chatbox.innerHTML += `<div class="message user">${chat.user}</div>`;
        chatbox.innerHTML += `<div class="message bot">${chat.bot}</div>`;
    });
};

async function sendMessage() {

    let input = document.getElementById("question");
    let message = input.value;
    let chatbox = document.getElementById("chatbox");

    if (message.trim() === "") return;

    // Show user message immediately
    chatbox.innerHTML += `<div class="message user">${message}</div>`;
    input.value = "";

    // Show loading
    let loadingMsg = document.createElement("div");
    loadingMsg.className = "message bot";
    loadingMsg.innerText = "Typing...";
    chatbox.appendChild(loadingMsg);

    try {
        let response = await fetch("https://bc-coursefinder-api1.onrender.com", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({ message: message })
        });

        let data = await response.json();

        // Remove loading
        chatbox.removeChild(loadingMsg);

        // Show AI reply
        chatbox.innerHTML += `<div class="message bot">${data.reply}</div>`;

        // Save to history
        chatHistory.push({ user: message, bot: data.reply });
        localStorage.setItem("chat", JSON.stringify(chatHistory));

    } catch (error) {
        chatbox.removeChild(loadingMsg);
        chatbox.innerHTML += `<div class="message bot">❌ Error connecting</div>`;
    }

    // Auto scroll
    chatbox.scrollTop = chatbox.scrollHeight;
}
