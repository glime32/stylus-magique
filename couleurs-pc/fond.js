// theme.css est écrit par la commande « couleur » du PC. Il est relu quand Helium reprend la main
// ou change d'onglet : pas de minuteur qui tourne tout seul.
const lire = (f) => fetch(f, { cache: "no-store" }).then((r) => (r.ok ? r.text() : ""), () => "");

async function relire() {
  const manifeste = await lire("manifest.json");
  if (manifeste && JSON.parse(manifeste).version !== chrome.runtime.getManifest().version) return chrome.runtime.reload();

  const css = await lire("theme.css");
  const poses = await chrome.scripting.getRegisteredContentScripts({ ids: ["theme"] });
  const { vu = "" } = await chrome.storage.local.get("vu");
  if (css === vu && poses.length === (css ? 1 : 0)) return;

  if (poses.length) await chrome.scripting.unregisterContentScripts({ ids: ["theme"] });
  if (css) {
    await chrome.scripting.registerContentScripts([{
      id: "theme", matches: ["http://*/*", "https://*/*", "file:///*"], css: ["theme.css"],
      allFrames: true, matchOriginAsFallback: true, runAt: "document_start",
    }]);
    for (const { id } of await chrome.tabs.query({ discarded: false })) {
      chrome.scripting.insertCSS({ target: { tabId: id, allFrames: true }, css }).catch(() => {});
    }
  }
  await chrome.storage.local.set({ vu: css });
}

let file = Promise.resolve();
const demander = () => { file = file.then(relire).catch((e) => console.error(e)); };

chrome.windows.onFocusChanged.addListener((fenetre) => {
  if (fenetre === chrome.windows.WINDOW_ID_NONE) return;
  demander();
  // la commande « couleur » finit parfois après le retour dans Helium
  for (const s of [3, 8, 20]) setTimeout(demander, s * 1000);
});
chrome.tabs.onActivated.addListener(demander);
chrome.runtime.onStartup.addListener(demander);
chrome.runtime.onInstalled.addListener(demander);
