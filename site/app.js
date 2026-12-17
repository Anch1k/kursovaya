const input = document.querySelector("#photo-input");
const dropzone = document.querySelector("#dropzone");
const chooseButton = document.querySelector("#choose-button");
const clearButton = document.querySelector("#clear-button");
const prompt = document.querySelector("#drop-prompt");
const preview = document.querySelector("#preview");
const status = document.querySelector("#upload-status");
const result = document.querySelector("#result-content");
const camera = document.querySelector("#camera");
const shoot = document.querySelector("#shoot");
const desktop = ["localhost", "127.0.0.1"].includes(location.hostname);
const phone = document.querySelector("#phone");
phone.hidden = !desktop;
shoot.hidden = !matchMedia("(pointer: coarse)").matches && desktop;
if (!shoot.hidden) chooseButton.querySelector("span").textContent = "Из галереи";
shoot.onclick = () => camera.click();
camera.onchange = () => {
  chooseFile(camera.files[0]);
  camera.value = "";
};

phone.onclick = async () => {
  const codes = document.querySelector("#codes");
  codes.textContent = "Готовим QR-код…";
  document.querySelector("#connect").showModal();
  try {
    const entries = await (await fetch("/api/phones")).json();
    if (!entries.length) {
      codes.textContent = "Проверьте Wi-Fi и запустите сайт через run_site.bat.";
      return;
    }
    const select = document.createElement("select");
    select.setAttribute("aria-label", "Адрес ноутбука");
    entries.forEach(({ip}, i) => select.add(new Option(ip, i)));
    const img = new Image();
    img.alt = "QR-код для входа с телефона";
    select.onchange = () => img.src = "data:image/png;base64," + entries[select.value].qr;
    select.onchange();
    codes.replaceChildren(img, select);
    if (entries.length > 1) codes.append("Если сайт не открывается, выберите другой адрес.");
  } catch {
    codes.textContent = "Не удалось получить QR-код. Проверьте запуск сервера.";
  }
};

const maxBytes = 16 * 1024 * 1024;
let previewUrl = "";

function showStatus(message, isError = false) {
  status.textContent = message;
  status.classList.toggle("error", isError);
}

function chooseFile(file) {
  if (!file || chooseButton.disabled) return;
  input.value = "";
  if (!file.type.startsWith("image/") && !/\.hei[cf]$/i.test(file.name)) {
    showStatus("Выберите файл изображения.", true);
    return;
  }
  if (file.size > maxBytes) {
    showStatus("Файл больше 16 МБ. Уменьшите фото и попробуйте снова.", true);
    return;
  }

  if (previewUrl) URL.revokeObjectURL(previewUrl);
  previewUrl = URL.createObjectURL(file);
  preview.src = previewUrl;
  preview.hidden = false;
  prompt.hidden = true;
  clearButton.hidden = false;
  showStatus("");
  result.replaceChildren();
  const waiting = document.createElement("div");
  waiting.className = "empty-result";
  waiting.innerHTML = 'Анализ фото…';
  result.append(waiting);
  classify(file);
}

async function classify(file) {
  shoot.disabled = clearButton.disabled = chooseButton.disabled = true;
  try {
    const response = await fetch("/api/classify", {
      method: "POST",
      headers: { "X-Phone-Key": location.hash.slice(1), "Content-Type": file.type || "application/octet-stream" },
      body: file,
    });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || "Не удалось обработать фото.");
    if (payload.preview) preview.src = "data:image/jpeg;base64," + payload.preview;
    drawResult(payload);
    showStatus("");
  } catch (error) {
    showStatus(error.message || "Не удалось связаться с программой. Запустите её снова.", true);
    result.replaceChildren();
    const message = document.createElement("p");
    message.className = "result-message";
    message.textContent = error.message || "Не удалось обработать фото.";
    result.append(message);
  } finally {
    shoot.disabled = clearButton.disabled = chooseButton.disabled = false;
  }
}

function drawResult({ predictions, demo }) {
  result.replaceChildren();
  document.querySelector("main").classList.add("ready");
  const title = document.createElement("p");
  const same = predictions.every(p => p.scores[0].class === predictions[0].scores[0].class);
  if (predictions.length === 2) {
    title.textContent = same ? "✓ Ответы совпали" : "Модели выбрали разные номиналы";
    title.className = same ? "agree" : "error";
  } else {
    title.textContent = demo ? "Демо-модель" : "Доступна одна модель";
  }
  const cards = document.createElement("div");
  cards.className = "cards";
  for (const prediction of predictions) cards.append(modelCard(prediction));
  result.append(title, cards);
}

function modelCard(data) {
  const card = document.createElement("article");
  card.className = "glass";
  card.innerHTML = `
    <div class="row"><h3></h3><span class="time"></span></div>
    <div class="row">
      <div class="pred"></div>
      <div class="meter">
        <div class="ring">
          <svg viewBox="0 0 100 100" fill="none" stroke-width="6" aria-hidden="true">
            <circle cx="50" cy="50" r="45" stroke="#ffffff16"/>
            <circle cx="50" cy="50" r="45" pathLength="100" stroke="#bd9aff" stroke-linecap="round"/>
          </svg>
          <span></span>
        </div>
        <small>Уверенность</small>
      </div>
    </div>
    <details><summary>Все оценки</summary></details>`;
  card.querySelector("h3").textContent = data.model;
  card.querySelector(".time").textContent = data.ms.toLocaleString("ru") + " мс";
  card.querySelector(".pred").textContent = data.label;
  card.querySelector(".ring span").textContent = (data.score * 100).toFixed(1).replace(".", ",") + "%";
  card.querySelector("circle:last-child").setAttribute("stroke-dasharray", data.score * 100 + " 100");
  if (data.uncertain) {
    const warning = document.createElement("small");
    warning.className = "error";
    warning.textContent = "Низкая уверенность. Попробуйте снять ближе и без бликов.";
    card.querySelector("details").before(warning);
  }
  const list = document.createElement("ul");
  list.className = "score-list";
  for (const item of data.scores) {
    const row = document.createElement("li");
    const head = document.createElement("div");
    head.className = "score-head";
    const label = document.createElement("span");
    label.textContent = item.label;
    const value = document.createElement("span");
    value.textContent = `${(item.score * 100).toFixed(1).replace(".", ",")}%`;
    head.append(label, value);
    const track = document.createElement("div");
    track.className = "score-track";
    const bar = document.createElement("span");
    bar.style.setProperty("--score", `${item.score * 100}%`);
    track.append(bar);
    row.append(head, track);
    list.append(row);
  }
  card.querySelector("details").append(list);
  return card;
}

chooseButton.addEventListener("click", () => input.click());
dropzone.addEventListener("click", () => chooseButton.click());
input.addEventListener("change", () => chooseFile(input.files?.[0]));
for (const eventName of ["dragenter", "dragover"]) {
  dropzone.addEventListener(eventName, (event) => {
    event.preventDefault();
    dropzone.classList.add("is-over");
  });
}
for (const eventName of ["dragleave", "drop"]) {
  dropzone.addEventListener(eventName, (event) => {
    event.preventDefault();
    dropzone.classList.remove("is-over");
  });
}
dropzone.addEventListener("drop", (event) => chooseFile(event.dataTransfer.files?.[0]));
clearButton.addEventListener("click", () => {
  if (previewUrl) URL.revokeObjectURL(previewUrl);
  previewUrl = "";
  preview.removeAttribute("src");
  preview.hidden = true;
  prompt.hidden = false;
  input.value = "";
  document.querySelector("main").classList.remove("ready");
  clearButton.hidden = true;
  result.replaceChildren();
  showStatus("");
});

document.querySelector("#help").onclick = () => document.querySelector("dialog").showModal();

const waves = document.querySelector(".waves");
for (let i = 0; i < 44; i++) {
  const t = i / 43;
  const line = document.createElementNS(waves.namespaceURI, "path");
  line.setAttribute("d", `M-10 ${115 + 275*t}
    C310 ${510 - 315*t} 365 ${125 + 455*t} 730 318
    S1070 ${-55 + 370*t} 1450 ${325 - 225*t}`);
  line.setAttribute("stroke", "#a483f5");
  line.setAttribute("opacity", 0.12 + 0.25*t);
  line.setAttribute("fill", "none");
  waves.append(line);
}

const edge = document.querySelector("#edge");
for (let i = 16; i > 0; i--) {
  const rim = document.createElementNS(edge.namespaceURI, "circle");
  rim.setAttribute("r", "73");
  rim.setAttribute("cx", -i);
  rim.setAttribute("fill", "#50388a");
  rim.setAttribute("stroke", "#b799ff");
  rim.setAttribute("stroke-dasharray", "2 3");
  edge.append(rim);
}
