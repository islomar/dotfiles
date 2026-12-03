// Tests for apps/interview-mode-extension/background.js against a fake Chrome.
const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const SOURCE = fs.readFileSync(path.join(__dirname, "../apps/interview-mode-extension/background.js"), "utf8");
const OWN_ID = "own-extension";

function startExtension(urls) {
  const tabs = new Map();
  const listeners = {};
  const answers = [];
  const event = (name) => ({ addListener: (listener) => (listeners[name] = listener) });
  const storage = {};
  const addTab = (url, mutedInfo = { muted: false }) => {
    const tab = { id: tabs.size + 1, url, mutedInfo };
    tabs.set(tab.id, tab);
    return tab;
  };
  const chrome = {
    runtime: {
      id: OWN_ID,
      onStartup: event("startup"),
      connectNative: () => ({
        onMessage: event("message"),
        onDisconnect: event("disconnect"),
        postMessage: (message) => answers.push(message.applied),
      }),
    },
    storage: {
      session: {
        get: async (defaults) => ({ ...defaults, ...storage }),
        set: async (values) => void Object.assign(storage, values),
        remove: async (key) => void delete storage[key],
      },
    },
    action: { onClicked: event("click") },
    tabs: {
      onCreated: event("created"),
      onUpdated: event("updated"),
      query: async () => [...tabs.values()].map((tab) => ({ ...tab })),
      get: async (id) => ({ ...tabs.get(id) }),
      update: async (id, { muted }) => {
        tabs.get(id).mutedInfo = { muted, reason: "extension", extensionId: OWN_ID };
        listeners.updated(id, { mutedInfo: tabs.get(id).mutedInfo });
      },
    },
  };
  vm.runInNewContext(SOURCE, { chrome, console, URL, setTimeout });
  const settle = () => new Promise((resolve) => setTimeout(resolve, 10));
  urls.forEach((url) => addTab(url));
  return {
    answers,
    addTab,
    isMuted: (id) => tabs.get(id).mutedInfo.muted,
    setMode: async (active) => (listeners.message({ active }), settle()),
    open: async (url) => {
      const tab = addTab(url);
      listeners.created({ ...tab });
      await settle();
      return tab.id;
    },
    navigate: async (id, url) => {
      tabs.get(id).url = url;
      listeners.updated(id, { url });
      await settle();
    },
    unmuteByHand: async (id) => {
      tabs.get(id).mutedInfo = { muted: false, reason: "user" };
      listeners.updated(id, { mutedInfo: tabs.get(id).mutedInfo });
      await settle();
    },
    clickIcon: async (id) => (listeners.click({ ...tabs.get(id) }), settle()),
  };
}

test("mutes every tab except the calls", async () => {
  const calls = [
    "https://meet.google.com/abc-defg-hij",
    "https://teams.microsoft.com/v2/",
    "https://teams.live.com/meet/1",
    "https://teams.cloud.microsoft/",
    "https://app.zoom.us/wc/1/join",
    "https://us02web.zoom.us/wc/1/start",
  ];
  const others = ["https://web.whatsapp.com/", "https://zoom.us.example.com/", "https://notzoom.us/", "about:blank"];
  const browser = startExtension([...calls, ...others]);
  await browser.setMode(true);
  calls.forEach((url, index) => assert.equal(browser.isMuted(index + 1), false, url));
  others.forEach((url, index) => assert.equal(browser.isMuted(calls.length + index + 1), true, url));
  assert.deepEqual(browser.answers, [true]);
});

test("off unmutes only the tabs it muted", async () => {
  const browser = startExtension(["https://web.whatsapp.com/"]);
  const mutedByUser = browser.addTab("https://example.com/", { muted: true, reason: "user" });
  await browser.setMode(true);
  await browser.setMode(false);
  assert.equal(browser.isMuted(1), false);
  assert.equal(browser.isMuted(mutedByUser.id), true);
  assert.deepEqual(browser.answers, [true, false]);
});

test("mutes tabs opened during the interview, and only then", async () => {
  const browser = startExtension([]);
  assert.equal(browser.isMuted(await browser.open("https://example.com/")), false);
  await browser.setMode(true);
  assert.equal(browser.isMuted(await browser.open("https://example.com/")), true);
});

test("follows a tab that enters or leaves a call", async () => {
  const browser = startExtension(["about:blank"]);
  await browser.setMode(true);
  await browser.navigate(1, "https://meet.google.com/abc-defg-hij");
  assert.equal(browser.isMuted(1), false);
  await browser.navigate(1, "https://www.youtube.com/");
  assert.equal(browser.isMuted(1), true);
});

test("leaves alone a tab unmuted by hand, until the next interview", async () => {
  const browser = startExtension(["https://www.youtube.com/"]);
  await browser.setMode(true);
  await browser.unmuteByHand(1);
  await browser.navigate(1, "https://www.youtube.com/watch?v=1");
  assert.equal(browser.isMuted(1), false);
  await browser.setMode(false);
  await browser.setMode(true);
  assert.equal(browser.isMuted(1), true);
});

test("a click on the icon gives the tab its sound back", async () => {
  const browser = startExtension(["https://www.youtube.com/"]);
  await browser.setMode(true);
  await browser.clickIcon(1);
  await browser.navigate(1, "https://www.youtube.com/watch?v=1");
  assert.equal(browser.isMuted(1), false);
});
