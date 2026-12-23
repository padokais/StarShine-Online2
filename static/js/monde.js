// Vue du monde : le planisphère enroulé sur une sphère, qu'on fait tourner à la souris ou au doigt.
(function () {
  "use strict";
  const RAD = Math.PI / 180;

  function demarrer(details) {
    if (details.dataset.pret) return;
    details.dataset.pret = "1";
    const donnees = JSON.parse(document.getElementById("monde-donnees").textContent);
    const canvas = details.querySelector("canvas");
    const ctx = canvas.getContext("2d");
    const taille = canvas.width, r = taille / 2 - 2;
    const image = new Image();
    let texture = null, tl = 0, th = 0;
    // Orientation : la position du joueur au centre au départ.
    let lon0 = donnees.lon * RAD, lat0 = donnees.lat * RAD;
    const sortie = ctx.createImageData(taille, taille);

    function dessiner() {
      if (!texture) return;
      const sl0 = Math.sin(lat0), cl0 = Math.cos(lat0);
      const d = sortie.data;
      for (let j = 0; j < taille; j++) {
        const y = (r - j) / r;
        for (let i = 0; i < taille; i++) {
          const x = (i - r) / r, k = (j * taille + i) * 4;
          const q = x * x + y * y;
          if (q > 1) { d[k + 3] = 0; continue; }
          const z = Math.sqrt(1 - q);
          // Point vu (x, y, z) ramené dans le repère du globe.
          const lat = Math.asin(y * cl0 + z * sl0);
          const lon = lon0 + Math.atan2(x, z * cl0 - y * sl0);
          let u = Math.floor(((lon / (2 * Math.PI) + 0.5) % 1 + 1) % 1 * tl);
          let v = Math.floor((0.5 - lat / Math.PI) * th);
          if (v >= th) v = th - 1;
          const s = (v * tl + u) * 4, lumiere = 0.55 + 0.45 * z;
          d[k] = texture[s] * lumiere; d[k + 1] = texture[s + 1] * lumiere; d[k + 2] = texture[s + 2] * lumiere;
          d[k + 3] = 255;
        }
      }
      ctx.putImageData(sortie, 0, 0);
      const marquer = (lat, lon, couleur, rayon) => {
        const la = lat * RAD, lo = lon * RAD - lon0;
        const x = Math.cos(la) * Math.sin(lo);
        const y = Math.sin(la) * cl0 - Math.cos(la) * Math.cos(lo) * sl0;
        const z = Math.sin(la) * sl0 + Math.cos(la) * Math.cos(lo) * cl0;
        if (z <= 0) return;
        ctx.beginPath();
        ctx.arc(r + x * r, r - y * r, rayon, 0, 2 * Math.PI);
        ctx.fillStyle = couleur; ctx.fill();
        ctx.lineWidth = 2; ctx.strokeStyle = "#fff"; ctx.stroke();
      };
      donnees.capitales.forEach(c => marquer(c.lat, c.lon, c.couleur, 7));
      marquer(donnees.lat, donnees.lon, "#c8461c", 6);
    }

    image.onload = () => {
      const tampon = document.createElement("canvas");
      tl = tampon.width = image.width; th = tampon.height = image.height;
      const c = tampon.getContext("2d");
      c.drawImage(image, 0, 0);
      texture = c.getImageData(0, 0, tl, th).data;
      dessiner();
    };
    image.src = details.dataset.image;

    let depart = null, prevu = false;
    canvas.addEventListener("pointerdown", e => { depart = [e.clientX, e.clientY]; canvas.setPointerCapture(e.pointerId); });
    canvas.addEventListener("pointerup", () => { depart = null; });
    canvas.addEventListener("pointermove", e => {
      if (!depart) return;
      const echelle = Math.PI / canvas.getBoundingClientRect().width;
      lon0 -= (e.clientX - depart[0]) * echelle;
      lat0 = Math.max(-1.5, Math.min(1.5, lat0 + (e.clientY - depart[1]) * echelle));
      depart = [e.clientX, e.clientY];
      if (!prevu) { prevu = true; requestAnimationFrame(() => { prevu = false; dessiner(); }); }
    });
  }

  document.addEventListener("toggle", e => {
    if (e.target.matches && e.target.matches("details.monde") && e.target.open) demarrer(e.target);
  }, true);
})();
