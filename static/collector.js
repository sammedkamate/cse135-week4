// Generate unique session ID
function generateUniqueId() {
  return Math.random().toString(36).substring(2, 15);
}

let sessionId = generateUniqueId();

function getStaticInfo() {
  return {
    sessionId,
    timestamp: Date.now(),
    userAgent: navigator.userAgent || "",
    pageUrl: location.href,
  };
}

async function postJSON(path, payload) {
  const url = `${path}`;
  const body = JSON.stringify(payload);

  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body,
    });
    return { ok: res.ok, status: res.status };
  } catch (e) {
    return { ok: false, status: 0, error: e };
  }
}

function handleKeyEvent(e, type) {
  const event = {
    type,
    key: e.key,
    code: e.code,
    altKey: e.altKey,
    ctrlKey: e.ctrlKey,
    metaKey: e.metaKey,
    shiftKey: e.shiftKey,
    timestamp: Date.now(),
  };

  // Send event immediately
  postJSON("/events", { sessionId, event });

  console.log("Keyboard event captured");
}

async function newSession() {
  // Generate new session ID
  sessionId = generateUniqueId();

  // Initialize new session
  const staticInfo = getStaticInfo();
  await postJSON("/sessions", staticInfo);

  console.log("New collector sessionId:", sessionId);
}

async function init() {
  const staticInfo = getStaticInfo();
  await postJSON("/sessions", staticInfo);

  console.log("collector sessionId:", sessionId);

  // 2) Keyboard listeners
  window.addEventListener("keydown", (e) => handleKeyEvent(e, "keydown"), {
    passive: true,
  });
  window.addEventListener("keyup", (e) => handleKeyEvent(e, "keyup"), {
    passive: true,
  });
}

if (
  document.readyState === "complete" ||
  document.readyState === "interactive"
) {
  init();
} else {
  window.addEventListener("DOMContentLoaded", init);
}
