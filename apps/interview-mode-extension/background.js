// Mutes every tab except the calls while interview mode is on.
// scripts/interview-mode runs as the native messaging host and sends {active: true|false}.
// This extension answers {applied: true|false} once the tabs are in that state.
const HOST = "com.islomar.interview_mode";
const RECONNECT_MS = 5000;
const CALL_HOSTS = [
  "meet.google.com",
  "teams.microsoft.com",
  "teams.live.com",
  "teams.cloud.microsoft",
  "zoom.us",
];

let active = false;
let pending = Promise.resolve();

// One change at a time, so a tab event never runs halfway through a mode change.
function enqueue(task) {
  pending = pending.then(task).catch((error) => console.error("[interview-mode]", error));
  return pending;
}

function isCall(url) {
  try {
    const { protocol, hostname } = new URL(url);
    return protocol === "https:" && CALL_HOSTS.some((host) => hostname === host || hostname.endsWith(`.${host}`));
  } catch {
    return false;
  }
}

function isMutedByUs(tab) {
  return Boolean(tab.mutedInfo?.muted && tab.mutedInfo.extensionId === chrome.runtime.id);
}

// Tabs the user unmuted during this interview. Session storage outlives the service worker, not Chrome.
async function getKeptTabs() {
  return (await chrome.storage.session.get({ keptTabs: [] })).keptTabs;
}

async function keepSound(tabId) {
  const keptTabs = await getKeptTabs();
  if (!keptTabs.includes(tabId)) await chrome.storage.session.set({ keptTabs: [...keptTabs, tabId] });
}

async function setMuted(tabId, muted) {
  try {
    await chrome.tabs.update(tabId, { muted });
  } catch (error) {
    // The tab can close between the query and the update
    if (await chrome.tabs.get(tabId).catch(() => null)) throw error;
  }
}

async function updateTab(tab, keptTabs) {
  const mustBeSilent = active && !isCall(tab.url) && !keptTabs.includes(tab.id);
  if (mustBeSilent && !tab.mutedInfo?.muted) await setMuted(tab.id, true);
  if (!mustBeSilent && isMutedByUs(tab)) await setMuted(tab.id, false);
}

async function applyMode(newActive) {
  active = newActive;
  if (!active) await chrome.storage.session.remove("keptTabs");
  const keptTabs = await getKeptTabs();
  const results = await Promise.allSettled((await chrome.tabs.query({})).map((tab) => updateTab(tab, keptTabs)));
  const failure = results.find((result) => result.status === "rejected");
  if (failure) throw failure.reason;
}

async function refreshTab(tabId) {
  if (!active) return;
  const tab = await chrome.tabs.get(tabId).catch(() => null);
  if (tab) await updateTab(tab, await getKeptTabs());
}

function connect() {
  const port = chrome.runtime.connectNative(HOST);
  port.onMessage.addListener((message) =>
    enqueue(async () => {
      await applyMode(message.active);
      port.postMessage({ applied: message.active });
    }),
  );
  port.onDisconnect.addListener(() => {
    console.warn("[interview-mode] host disconnected:", chrome.runtime.lastError?.message);
    setTimeout(connect, RECONNECT_MS);
  });
}

chrome.tabs.onCreated.addListener((tab) => enqueue(() => refreshTab(tab.id)));

chrome.tabs.onUpdated.addListener((tabId, changes) => {
  const { mutedInfo } = changes;
  if (mutedInfo && !mutedInfo.muted && mutedInfo.extensionId !== chrome.runtime.id) {
    enqueue(async () => {
      if (active) await keepSound(tabId);
    });
  } else if (changes.url || changes.audible) {
    enqueue(() => refreshTab(tabId));
  }
});

// A click on the toolbar icon gives the current tab its sound back.
chrome.action.onClicked.addListener((tab) =>
  enqueue(async () => {
    if (!active) return;
    await keepSound(tab.id);
    await refreshTab(tab.id);
  }),
);

// Wakes the service worker when Chrome starts. The connection then keeps it alive.
chrome.runtime.onStartup.addListener(() => {});
connect();
