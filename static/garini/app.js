const form = document.querySelector("[data-recorder]");
if (form) {
  const button = form.querySelector("[data-mic]");
  const status = form.querySelector("[role=status]");
  const preview = form.querySelector("audio");
  const input = form.querySelector("input[type=file]");
  let recorder, ticker, previewUrl;
  button.addEventListener("click", async () => {
    if (recorder?.state === "recording") { recorder.stop(); return; }
    button.disabled = true;
    let stream;
    try {
      const mime = ["audio/webm","audio/ogg"].find(m => window.MediaRecorder?.isTypeSupported(m));
      if (!mime || !navigator.mediaDevices) throw new Error();
      stream = await navigator.mediaDevices.getUserMedia({audio:true});
      recorder = new MediaRecorder(stream, {mimeType:mime, audioBitsPerSecond:64000});
      const parts = [];
      recorder.ondataavailable = e => parts.push(e.data);
      recorder.onstop = () => {
        clearInterval(ticker);
        stream.getTracks().forEach(track => track.stop());
        button.textContent = "Recommencer l’enregistrement";
        const file = new File(parts, "recitation." + (mime.includes("ogg") ? "ogg" : "webm"), {type:mime});
        const transfer = new DataTransfer();
        transfer.items.add(file);
        input.files = transfer.files;
        if (previewUrl) URL.revokeObjectURL(previewUrl);
        preview.src = previewUrl = URL.createObjectURL(file);
        preview.hidden = false;
        status.textContent = "Ta récitation est prête. Écoute-la avant de l’envoyer.";
      };
      recorder.start();
      const start = Date.now();
      button.textContent = "Arrêter l’enregistrement";
      status.textContent = "Microphone actif · 0 s";
      ticker = setInterval(() => {
        const elapsed = Math.floor((Date.now()-start)/1000);
        status.textContent = "Microphone actif · " + elapsed + " s";
        if (elapsed >= 300 && recorder.state === "recording") recorder.stop();
      }, 500);
    } catch {
      stream?.getTracks().forEach(track => track.stop());
      status.textContent = "Le microphone est indisponible. Autorise son utilisation ou choisis un fichier audio.";
    } finally { button.disabled = false; }
  });
}
document.querySelectorAll("form[method=post]").forEach(el => el.addEventListener("submit", () => {
  el.setAttribute("aria-busy","true");
}));
