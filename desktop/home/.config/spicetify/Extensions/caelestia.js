// Keeps Spotify's colors the same as the desktop. caelestia-colors writes caelestia.css.
(() => {
  const style = document.createElement("style");
  style.id = "caelestia-colors";
  let last = "";
  const update = async () => {
    try {
      const reply = await fetch(`/caelestia.css?${Date.now()}`, { cache: "no-store" });
      const css = await reply.text();
      if (reply.ok && css.startsWith(":root") && css !== last) {
        style.textContent = last = css;
        document.head.append(style); // stay after Spotify's own styles
      }
    } catch {
      // The file is missing until caelestia-colors has run
    }
  };
  update();
  setInterval(update, 2000);
})();
