console.log("Running API MODEL");

const input = document.getElementById("message-input");
const sendButton = document.getElementById("send-button");
const chatMessages = document.getElementById("chat-messages");
const newChatButton = document.getElementById("new-conversation-button");

const welcomeScreen = document.getElementById("welcome-screen");
const quickActions = document.getElementById("quick-actions");

let activeConversationId = null;
let isSending = false;
let isCreatingConversation = false;

function addMessage(text, role) {
  const row = document.createElement("div");

  row.className = role === "user" ? "chat chat-end" : "chat chat-start";

  const bubble = document.createElement("div");

  bubble.className =
    role === "user"
      ? "chat-bubble bg-forest text-white"
      : "chat-bubble bg-white text-slate-800 border border-slate-200";

  bubble.textContent = text;

  row.appendChild(bubble);
  chatMessages.appendChild(row);

  chatMessages.scrollTo({
    top: chatMessages.scrollHeight,
    behavior: "smooth",
  });
}

function showWelcomeScreen() {
  if (welcomeScreen) {
    welcomeScreen.classList.remove("hidden");
  }

  if (quickActions) {
    quickActions.classList.remove("hidden");
  }
}

function hideWelcomeScreen() {
  if (welcomeScreen) {
    welcomeScreen.classList.add("hidden");
  }

  if (quickActions) {
    quickActions.classList.add("hidden");
  }
}

async function createNewConversation() {
  if (isCreatingConversation) return;

  isCreatingConversation = true;
  newChatButton.disabled = true;

  try {
    const response = await fetch("/api/conversations", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({}),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Could not create a new conversation.");
    }

    // Activate the newly created Neon conversation.

    await loadConversationList();
    highlightActiveConversation();
    // Clear only the visible messages, not the database.
    chatMessages.replaceChildren();
    input.value = "";

    // Reset the CAVI AI welcome interface.
    showWelcomeScreen();

    input.focus();
  } catch (error) {
    addMessage(error.message, "bot");
  } finally {
    isCreatingConversation = false;
    newChatButton.disabled = false;
  }
}

async function sendMessage() {
  const message = input.value.trim();

  if (!message || isSending || isCreatingConversation) return;

  if (!activeConversationId) {
    addMessage("Your conversation is not ready yet. Please try again.", "bot");
    return;
  }

  isSending = true;
  sendButton.disabled = true;

  hideWelcomeScreen();
  input.value = "";

  addMessage(message, "user");

  const oldButtonContent = sendButton.innerHTML;
  sendButton.textContent = "Thinking...";

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        conversation_id: activeConversationId,
        message: message,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Could not get a response from CAVI AI.");
    }

    if (data.replies && data.replies.length > 0) {
      data.replies.forEach((reply) => addMessage(reply, "bot"));
    } else {
      addMessage(
        "CAVI AI received your message but returned no text reply.",
        "bot",
      );
    }
  } catch (error) {
    addMessage(error.message, "bot");
  } finally {
    isSending = false;
    sendButton.disabled = false;
    sendButton.innerHTML = oldButtonContent;
    input.focus();
    try {
      await loadConversationList();
    } catch (error) {
      console.error("Could not refresh conversation history:", error);
    }
  }
}

// New chat button
newChatButton.addEventListener("click", createNewConversation);

// Send button
sendButton.addEventListener("click", sendMessage);

// Press Enter to send
input.addEventListener("keydown", (event) => {
  if (event.key === "Enter") {
    event.preventDefault();
    sendMessage();
  }
});

// Suggested investment questions
document.querySelectorAll(".most-ask").forEach((card) => {
  card.addEventListener("click", () => {
    const question = card.querySelector("p.text-xs")?.textContent.trim();

    if (!question || isSending || isCreatingConversation) return;

    input.value = question;
    sendMessage();
  });
});

// Create the first conversation automatically.

async function initializeChat() {
  try {
    const conversations = await loadConversationList();

    if (conversations.length > 0) {
      // Reopen the most recently updated conversation.
      await openConversation(conversations[0].id);
    } else {
      // Create the first conversation only if none exist.
      await createNewConversation();
    }
  } catch (error) {
    console.error("Chat initialization failed:", error);
    addMessage(
      "Unable to load your chat history. Please check your connection.",
      "bot",
    );
  }
}

initializeChat();

const conversationList = document.getElementById("conversation-list");
const refreshConversationsButton = document.getElementById(
  "refresh-conversations",
);

const conversationMenu = document.getElementById("conversation-context-menu");

const renameConversationButton = document.getElementById("rename-conversation");

const deleteConversationButton = document.getElementById("delete-conversation");

let selectedConversation = null;

// Show the menu at the mouse position.
function showConversationMenu(event, conversation) {
  event.preventDefault();

  selectedConversation = conversation;

  conversationMenu.classList.remove("hidden");

  const menuWidth = 176;
  const menuHeight = 100;

  const left = Math.max(
    8,
    Math.min(event.clientX, window.innerWidth - menuWidth - 8),
  );

  const top = Math.max(
    8,
    Math.min(event.clientY, window.innerHeight - menuHeight - 8),
  );

  conversationMenu.style.left = `${left}px`;
  conversationMenu.style.top = `${top}px`;
}

function hideConversationMenu() {
  conversationMenu.classList.add("hidden");
  selectedConversation = null;
}

// Close the menu when clicking elsewhere or pressing Escape.
document.addEventListener("click", (event) => {
  if (!conversationMenu.contains(event.target)) {
    hideConversationMenu();
  }
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    hideConversationMenu();
  }
});

window.addEventListener("scroll", hideConversationMenu, true);

// Load all conversations from Neon.
async function loadConversationList() {
  const response = await fetch("/api/conversations");
  const conversations = await response.json();

  if (!response.ok) {
    throw new Error(
      conversations.error || "Could not load conversation history.",
    );
  }

  conversationList.replaceChildren();

  if (conversations.length === 0) {
    const empty = document.createElement("p");
    empty.className = "text-xs text-slate-400 px-2 py-3";
    empty.textContent = "No previous conversations yet.";
    conversationList.appendChild(empty);

    return conversations;
  }

  conversations.forEach((conversation) => {
    const button = document.createElement("button");

    button.type = "button";
    button.dataset.conversationId = conversation.id;

    button.className =
      "w-full text-left px-3 py-2 rounded-lg text-xs " +
      "transition-colors hover:bg-slate-100";

    const title = document.createElement("div");
    title.className = "font-medium truncate";
    title.textContent = conversation.title || "New conversation";

    const date = document.createElement("div");
    date.className = "text-[10px] text-slate-400 mt-1";
    date.textContent = new Date(conversation.updated_at).toLocaleString();

    button.append(title, date);

    // Normal left-click opens the conversation.
    button.addEventListener("click", () => {
      openConversation(conversation.id);
    });

    // Right-click opens Rename / Delete.
    button.addEventListener("contextmenu", (event) => {
      showConversationMenu(event, conversation);
    });

    conversationList.appendChild(button);
  });

  highlightActiveConversation();

  return conversations;
}

// renaming

renameConversationButton.addEventListener("click", async () => {
  if (!selectedConversation) return;

  const conversation = selectedConversation;
  hideConversationMenu();

  const newTitle = prompt(
    "Enter a new conversation title:",
    conversation.title || "New conversation",
  );

  if (newTitle === null) return;

  const title = newTitle.trim();

  if (!title) {
    alert("The title cannot be empty.");
    return;
  }

  if (title.length > 100) {
    alert("The title must be 100 characters or fewer.");
    return;
  }

  try {
    const response = await fetch(
      `/api/conversations/${encodeURIComponent(conversation.id)}`,
      {
        method: "PATCH",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ title }),
      },
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Could not rename conversation.");
    }

    await loadConversationList();
  } catch (error) {
    alert(error.message);
  }
});

deleteConversationButton.addEventListener("click", async () => {
  if (!selectedConversation) return;

  const conversation = selectedConversation;
  hideConversationMenu();

  const confirmed = confirm(
    `Delete "${conversation.title}"?\n\nThis will permanently delete this conversation and its saved messages.`,
  );

  if (!confirmed) return;

  try {
    const response = await fetch(
      `/api/conversations/${encodeURIComponent(conversation.id)}`,
      { method: "DELETE" },
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Could not delete conversation.");
    }

    const deletingActiveConversation = conversation.id === activeConversationId;

    if (deletingActiveConversation) {
      activeConversationId = null;
      chatMessages.replaceChildren();
      input.value = "";
    }

    const conversations = await loadConversationList();

    if (deletingActiveConversation) {
      if (conversations.length > 0) {
        // Reopen the most recently updated remaining conversation.
        await openConversation(conversations[0].id);
      } else {
        // Create a fresh chat if none remain.
        await createNewConversation();
      }
    }
  } catch (error) {
    alert(error.message);
  }
});

// Load all saved conversations from Neon through Flask.
// async function loadConversationList() {
//   const response = await fetch("/api/conversations");
//   const conversations = await response.json();

//   if (!response.ok) {
//     throw new Error(
//       conversations.error || "Could not load conversation history."
//     );
//   }

//   conversationList.replaceChildren();

//   if (conversations.length === 0) {
//     const empty = document.createElement("p");
//     empty.className = "text-xs text-slate-400 px-2 py-3";
//     empty.textContent = "No previous conversations yet.";
//     conversationList.appendChild(empty);
//     return conversations;
//   }

//   conversations.forEach(conversation => {
//     const button = document.createElement("button");

//     button.type = "button";
//     button.dataset.conversationId = conversation.id;

//     button.className =
//       "w-full text-left px-3 py-2 rounded-lg text-xs " +
//       "transition-colors hover:bg-slate-100";

//     const title = document.createElement("div");
//     title.className = "font-medium truncate";
//     title.textContent = conversation.title || "New conversation";

//     const date = document.createElement("div");
//     date.className = "text-[10px] text-slate-400 mt-1";
//     date.textContent = new Date(
//       conversation.updated_at
//     ).toLocaleString();

//     button.append(title, date);

//     button.addEventListener("click", () => {
//       openConversation(conversation.id);
//     });

//     conversationList.appendChild(button);
//   });

//   highlightActiveConversation();

//   return conversations;
// }

// Highlight the selected conversation in the sidebar.
function highlightActiveConversation() {
  conversationList
    .querySelectorAll("button[data-conversation-id]")
    .forEach((button) => {
      const isActive = button.dataset.conversationId === activeConversationId;

      button.classList.toggle("bg-[#e3ebe3]", isActive);
      button.classList.toggle("text-[#2d4d3a]", isActive);
    });
}

// Load the saved messages for a selected conversation.
async function openConversation(conversationId) {
  if (isSending || isCreatingConversation) return;

  try {
    const response = await fetch(
      `/api/conversations/${encodeURIComponent(conversationId)}/messages`,
    );

    const messages = await response.json();

    if (!response.ok) {
      throw new Error(messages.error || "Could not load this conversation.");
    }

    activeConversationId = conversationId;

    chatMessages.replaceChildren();

    messages.forEach((message) => {
      addMessage(message.content, message.role === "user" ? "user" : "bot");
    });

    // Hide the welcome screen if this chat has messages.
    if (messages.length > 0) {
      hideWelcomeScreen();
    } else {
      showWelcomeScreen();
    }

    highlightActiveConversation();
  } catch (error) {
    alert(error.message);
  }
}

// Refresh history manually.
refreshConversationsButton.addEventListener("click", async () => {
  try {
    await loadConversationList();
  } catch (error) {
    alert(error.message);
  }
});
