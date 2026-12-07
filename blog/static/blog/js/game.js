// Interval between two requests asking the server for new messages
const POLL_INTERVAL_MS = 1000;

const chatBox = document.getElementById("chat-box");
let lastMessageId = 0;

async function fetchNewMessages() {
  const response = await fetch(`${chatBox.dataset.messagesUrl}?after=${lastMessageId}`);
  if (!response.ok) return;

  const data = await response.json();
  data.messages.forEach((message) => {
    const line = document.createElement("p");
    // textContent (not innerHTML) so that a message cannot inject HTML or scripts
    line.textContent = `[${message.created_at}] ${message.author} : ${message.content}`;
    chatBox.appendChild(line);
    lastMessageId = message.id;
  });
}

fetchNewMessages();
setInterval(fetchNewMessages, POLL_INTERVAL_MS);