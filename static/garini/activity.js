(() => {
  const script = document.currentScript;
  const endpoint = script.dataset.endpoint;
  const token = document.querySelector("[name=csrfmiddlewaretoken]")?.value;
  if (!endpoint || !token) return;
  let last = "";
  let queue = Promise.resolve();
  const signal = () => {
    const state = document.hidden || !document.hasFocus() ? "hidden" : "visible";
    if (state === last) return;
    last = state;
    queue = queue.then(() => fetch(endpoint, {
      method: "POST", credentials: "same-origin", keepalive: true,
      body: new URLSearchParams({signal: state, csrfmiddlewaretoken: token}),
    })).catch(() => {});
  };
  document.addEventListener("visibilitychange", signal);
  window.addEventListener("blur", signal);
  window.addEventListener("focus", signal);
  signal();
})();
