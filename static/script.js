function showSection(type) {
  document.getElementById("imageSection").style.display = type === "image" ? "block" : "none";
  document.getElementById("compareContainer").style.display = "none";
}
document.getElementById("openImage").onclick = () => showSection("image");
document.getElementById("openVideo").onclick = () => showSection("video");
showSection("image");

const fileInput = document.getElementById("imageFile");
const previewImg = document.getElementById("previewImg");

fileInput.addEventListener("change", () => {
  const file = fileInput.files[0];
  if (!file) return;
  previewImg.src = URL.createObjectURL(file);
  previewImg.style.display = "block";
});

function upscaleImage() {
  const file = fileInput.files[0];
  if (!file) return alert("Select an image first!");

  const model = document.getElementById("imageModel").value;
  const faceEnhance = document.getElementById("imageFace").checked;
  const highDetail = document.getElementById("imageHighDetail").checked;
  const denoise = document.getElementById("imageDenoise").checked;
  const scale = Number(document.getElementById("imageScale").value);

  let progressBar = document.getElementById("progressBar");
  let progressFill = document.getElementById("progressFill");

  progressBar.style.display = "block";
  progressFill.style.width = "0%";

  let fakeProgress = 0;
  let interval = setInterval(() => {
    fakeProgress += 2;
    progressFill.style.width = fakeProgress + "%";
    if (fakeProgress >= 95) clearInterval(interval);
  }, 120);

  let faceEngine = "";
  if (faceEnhance) faceEngine = highDetail ? "codeformer" : "gfpgan";

  let formData = new FormData();
  formData.append("file", file);
  formData.append("model", model);
  formData.append("face_enhance", faceEnhance.toString());
  formData.append("high_detail", highDetail.toString());
  formData.append("face_engine", faceEngine);
  formData.append("denoise", denoise.toString());
  formData.append("scale", scale);

  // ⭐ Automatically adjusts for Local & LAN access
  const backendURL = `http://${window.location.hostname}:7860/upscale/image`;

  fetch(backendURL, { method: "POST", body: formData })
    .then(r => {
      if (!r.ok) throw new Error("Upscale failed: " + r.status);
      return r.blob();
    })
    .then(data => {
      clearInterval(interval);
      progressFill.style.width = "100%";

      const url = URL.createObjectURL(data);

      document.getElementById("compareContainer").style.display = "flex";
      document.getElementById("beforeImg").src = URL.createObjectURL(file);
      document.getElementById("afterImg").src = url;

      document.getElementById("downloadImageBtn").style.display = "inline-block";
      document.getElementById("fullscreenBtn").style.display = "inline-block";

      document.getElementById("downloadImageBtn").onclick = () => {
        const a = document.createElement("a");
        a.href = url;
        a.download = "upscaled.png";
        a.click();
      };

      document.getElementById("fullscreenBtn").onclick = () =>
        fullscreenCompare(url, URL.createObjectURL(file));
    })
    .catch(err => {
      clearInterval(interval);
      progressBar.style.display = "none";
      alert("Upscale error: " + err.message);
    });
}

document.getElementById("slider").addEventListener("input", e => {
  document.getElementById("afterImg").style.clipPath = `inset(0 0 0 ${e.target.value}%)`;
});

function fullscreenCompare(afterSrc, beforeSrc) {
  const container = document.createElement("div");
  container.className = "fs-container";

  container.innerHTML = `
    <div class="fs-wrapper" id="fsWrapper">
      <img id="fs-before" src="${beforeSrc}" class="fs-img">
      <img id="fs-after" src="${afterSrc}" class="fs-img" style="clip-path: inset(0 0 0 50%);">
    </div>
    <input type="range" id="fs-slider" min="0" max="100" value="50" class="fs-range">
  `;

  document.body.appendChild(container);
  container.requestFullscreen();

  document.getElementById("fs-slider").addEventListener("input", e => {
    document.getElementById("fs-after").style.clipPath = `inset(0 0 0 ${e.target.value}%)`;
  });

  const wrapper = document.getElementById("fsWrapper");
  const afterImg = document.getElementById("fs-after");
  const beforeImg = document.getElementById("fs-before");

  let scale = 1, posX = 0, posY = 0, dragging = false, startX, startY;

  wrapper.addEventListener("wheel", e => {
    e.preventDefault();
    scale = Math.min(Math.max(1, scale + (e.deltaY > 0 ? -0.1 : 0.1)), 5);
    applyTransform();
  });

  wrapper.addEventListener("mousedown", e => {
    if (scale <= 1) return;
    dragging = true;
    startX = e.clientX - posX;
    startY = e.clientY - posY;
  });

  wrapper.addEventListener("mousemove", e => {
    if (!dragging) return;
    posX = e.clientX - startX;
    posY = e.clientY - startY;
    applyTransform();
  });

  wrapper.addEventListener("mouseup", () => dragging = false);
  wrapper.addEventListener("mouseleave", () => dragging = false);

  function applyTransform() {
    afterImg.style.transform = `scale(${scale}) translate(${posX}px, ${posY}px)`;
    beforeImg.style.transform = `scale(${scale}) translate(${posX}px, ${posY}px)`;
  }

  document.addEventListener("fullscreenchange", () => {
    if (!document.fullscreenElement) container.remove();
  });
}
