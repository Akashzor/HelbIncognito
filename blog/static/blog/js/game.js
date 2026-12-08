// ---------------------------------------------------------------
// Chat client: polls the server for new messages and sends new ones
// without reloading the page.
// Expects #chat-box (with data-messages-url), #chat-form (with
// data-cooldown-seconds) and #chat-status in the page.
// ---------------------------------------------------------------

// Interval between two requests asking the server for new messages
const POLL_INTERVAL_MS = 1000;

// Interval between two ticks of the cooldown countdown
const COUNTDOWN_TICK_MS = 1000;

// How long a server error stays visible before the countdown comes back
const ERROR_DISPLAY_MS = 2000;

const chatBox = document.getElementById("chat-box");
const chatForm = document.getElementById("chat-form");
const chatStatus = document.getElementById("chat-status");

// Id of the last message displayed; sent to the server so it only returns newer ones
let lastMessageId = 0;

// Cooldown countdown state
let cooldownRemaining = 0;   // seconds left before the player can write again
let cooldownTimer = null;    // handle of the running countdown (null when none)

// Temporary error state: while true, the countdown must not overwrite the error
let isErrorDisplayed = false;
let errorTimer = null;

// Display a short status under the form (empty string clears it)
function setChatStatus(text) {
  chatStatus.textContent = text;
}

// Show the live countdown, or clear the status when the cooldown is over
function renderCooldownStatus() {
  setChatStatus(cooldownRemaining > 0 ? `Next message in ${cooldownRemaining}s` : "");
}

// Stop the cooldown countdown if one is running
function stopCooldownCountdown() {
  clearInterval(cooldownTimer);
  cooldownTimer = null;
  cooldownRemaining = 0;
}

// Start (or restart) the countdown from the given number of seconds
function startCooldownCountdown(seconds) {
  stopCooldownCountdown(); // never run two countdowns at once
  cooldownRemaining = seconds;
  renderCooldownStatus();

  cooldownTimer = setInterval(() => {
    cooldownRemaining -= 1;
    if (cooldownRemaining <= 0) stopCooldownCountdown();
    // While an error is displayed, keep counting silently in the background
    if (!isErrorDisplayed) renderCooldownStatus();
  }, COUNTDOWN_TICK_MS);
}

// Hide a temporary error immediately
function hideTemporaryError() {
  clearTimeout(errorTimer);
  isErrorDisplayed = false;
}

// Show an error for a short time, then go back to the live countdown
function showTemporaryError(text) {
  hideTemporaryError();
  isErrorDisplayed = true;
  setChatStatus(text);

  errorTimer = setTimeout(() => {
    isErrorDisplayed = false;
    renderCooldownStatus(); // shows the countdown as it is now, or clears the status
  }, ERROR_DISPLAY_MS);
}

// Ask the server for messages newer than lastMessageId and append them to the chat
async function fetchNewMessages() {
  const response = await fetch(`${chatBox.dataset.messagesUrl}?after=${lastMessageId}`);
  // Ignore temporary server errors: the next poll will try again
  if (!response.ok) return;

  const data = await response.json();
  data.messages.forEach((message) => {
    // Two requests can overlap (poll + send): skip messages already displayed
    if (message.id <= lastMessageId) return;

    const line = document.createElement("p");
    // textContent (not innerHTML) so that a message cannot inject HTML or scripts
    line.textContent = `[${message.created_at}] ${message.author} : ${message.content}`;
    chatBox.appendChild(line);
    lastMessageId = message.id;
  });

  if (data.messages.length > 0) {
    // Scroll the chat area (not the whole page) to the newest message
    chatBox.scrollTop = chatBox.scrollHeight;
  }
}

// Send a message with fetch instead of a classic form submit
chatForm.addEventListener("submit", async (event) => {
  // Prevent the browser from submitting the form and reloading the page
  event.preventDefault();

  const response = await fetch(chatForm.action, {
    method: "POST",
    body: new FormData(chatForm), // includes the hidden csrfmiddlewaretoken field
  });

  if (response.ok) {
    chatForm.reset();            // empty the input
    await fetchNewMessages();    // display the new message immediately

    // Accepted: show the game's cooldown as a live countdown
    hideTemporaryError();
    const cooldownSeconds = Number(chatForm.dataset.cooldownSeconds);
    if (cooldownSeconds > 0) startCooldownCountdown(cooldownSeconds);
    return;
  }

  const data = await response.json().catch(() => ({}));

  // Cooldown refusal: resynchronise the countdown with the server's remaining delay
  if (data.retry_after) startCooldownCountdown(data.retry_after);

  // In every refusal, show the server's explanation first, then return to the countdown
  showTemporaryError(data.error || "Message not sent.");
});

// Load the existing history right away, then keep polling
fetchNewMessages();
setInterval(fetchNewMessages, POLL_INTERVAL_MS);