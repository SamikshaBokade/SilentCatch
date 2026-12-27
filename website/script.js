const config = window.SILENTCATCH_CONFIG || {};

document.querySelectorAll("[data-config-url]").forEach((link) => {
  const url = config[link.dataset.configUrl];
  if (url) {
    link.href = url;
  }
});

const codeExplanation = document.querySelector("#code-explanation");

function showCodeExplanation(line) {
  document.querySelectorAll(".code-line").forEach((item) => {
    item.classList.toggle("active", item === line);
  });
  codeExplanation.textContent = line.dataset.explanation;
}

document.querySelectorAll(".code-line").forEach((line) => {
  line.addEventListener("pointerenter", () => showCodeExplanation(line));
  line.addEventListener("focus", () => showCodeExplanation(line));
  line.addEventListener("click", () => showCodeExplanation(line));
});

const reduceMotion = window.matchMedia(
  "(prefers-reduced-motion: reduce)",
).matches;
const heroVisual = document.querySelector(".hero-visual");
const codeWindow = document.querySelector("#code-window");

function resetCodeWindowTilt() {
  codeWindow.style.transform = "";
}

if (!reduceMotion) {
  heroVisual.addEventListener("pointermove", (event) => {
    const rect = heroVisual.getBoundingClientRect();
    const x = (event.clientX - rect.left) / rect.width - 0.5;
    const y = (event.clientY - rect.top) / rect.height - 0.5;
    codeWindow.style.transform =
      `perspective(900px) rotateX(${(-y * 7).toFixed(2)}deg) ` +
      `rotateY(${(x * 9).toFixed(2)}deg)`;
  });
  heroVisual.addEventListener("pointerleave", resetCodeWindowTilt);
}

function enableStaticFallback() {
  document.documentElement.classList.add("static-3d");
}

function startThreeScene() {
  if (!window.THREE || reduceMotion) {
    enableStaticFallback();
    return;
  }

  const canvas = document.querySelector("#three-canvas");
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({
      canvas,
      alpha: true,
      antialias: true,
    });
  } catch {
    enableStaticFallback();
    return;
  }

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(45, 1, 0.1, 100);
  camera.position.z = 5;

  const group = new THREE.Group();
  const limeMaterial = new THREE.MeshBasicMaterial({
    color: 0xb6ff3c,
    wireframe: true,
    transparent: true,
    opacity: 0.38,
  });
  const violetMaterial = new THREE.MeshBasicMaterial({
    color: 0xa78bfa,
    wireframe: true,
    transparent: true,
    opacity: 0.28,
  });

  const limeShape = new THREE.Mesh(
    new THREE.IcosahedronGeometry(1.15, 1),
    limeMaterial,
  );
  limeShape.position.set(1.7, 0.8, -1);
  group.add(limeShape);

  const violetShape = new THREE.Mesh(
    new THREE.TorusGeometry(0.72, 0.12, 10, 48),
    violetMaterial,
  );
  violetShape.position.set(-1.6, -0.7, -0.5);
  group.add(violetShape);
  scene.add(group);

  function resize() {
    const rect = heroVisual.getBoundingClientRect();
    renderer.setSize(rect.width, rect.height, false);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    camera.aspect = rect.width / rect.height;
    camera.updateProjectionMatrix();
  }

  function animate(time) {
    const seconds = time * 0.00018;
    limeShape.rotation.x = seconds * 0.7;
    limeShape.rotation.y = seconds;
    violetShape.rotation.x = seconds * 0.5;
    violetShape.rotation.z = seconds * 0.8;
    group.position.y = Math.sin(seconds * 2) * 0.08;
    renderer.render(scene, camera);
    requestAnimationFrame(animate);
  }

  window.addEventListener("resize", resize);
  resize();
  requestAnimationFrame(animate);
}

startThreeScene();
