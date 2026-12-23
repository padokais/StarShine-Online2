// Le monde : le planisphère enroulé sur une sphère, centré sur le personnage.
// On le fait tourner en le faisant glisser, et on zoome (molette, pincement, boutons)
// pour passer de la vue du monde à celle de la région.
(function () {
  "use strict";
  const RAD = Math.PI / 180;
  const ZOOM_MIN = 1, ZOOM_MAX = 12;
  // Conservés d'un déplacement à l'autre (la carte est remplacée à chaque pas).
  const etat = { zoom: 4, texture: null, source: null, tl: 0, th: 0 };

  function demarrer(figure) {
    const donnees = JSON.parse(document.getElementById("monde-donnees").textContent);
    const canvas = figure.querySelector("canvas");
    const ctx = canvas.getContext("2d");
    const taille = canvas.width, r = taille / 2 - 2;
    const sortie = ctx.createImageData(taille, taille);
    let lon0 = donnees.lon * RAD, lat0 = donnees.lat * RAD;
    // Même rotation que la vue principale, pour que les deux se lisent dans le même sens.
    const rc = Math.cos(donnees.rotation), rs = Math.sin(donnees.rotation);

    function projeter(lat, lon) {
      const la = lat, lo = lon - lon0, sl0 = Math.sin(lat0), cl0 = Math.cos(lat0);
      const x = Math.cos(la) * Math.sin(lo);
      const y = Math.sin(la) * cl0 - Math.cos(la) * Math.cos(lo) * sl0;
      const z = Math.sin(la) * sl0 + Math.cos(la) * Math.cos(lo) * cl0;
      const X = x * rc + y * rs, Y = -x * rs + y * rc;
      return [r + X * r * etat.zoom, r - Y * r * etat.zoom, z];
    }

    function dessiner() {
      const texture = etat.texture;
      if (!texture) return;
      const tl = etat.tl, th = etat.th, k = etat.zoom;
      const sl0 = Math.sin(lat0), cl0 = Math.cos(lat0), d = sortie.data;
      for (let j = 0; j < taille; j++) {
        const Y = (r - j) / r / k;
        for (let i = 0; i < taille; i++) {
          const X = (i - r) / r / k, o = (j * taille + i) * 4;
          const x = X * rc - Y * rs, y = X * rs + Y * rc, q = x * x + y * y;
          if (q > 1) { d[o + 3] = 0; continue; }
          const z = Math.sqrt(1 - q);
          const lat = Math.asin(y * cl0 + z * sl0);
          const lon = lon0 + Math.atan2(x, z * cl0 - y * sl0);
          const u = Math.floor((((lon / (2 * Math.PI) + 0.5) % 1) + 1) % 1 * tl);
          const v = Math.min(th - 1, Math.floor((0.5 - lat / Math.PI) * th));
          const s = (v * tl + u) * 4, lumiere = 0.55 + 0.45 * z;
          d[o] = texture[s] * lumiere; d[o + 1] = texture[s + 1] * lumiere; d[o + 2] = texture[s + 2] * lumiere;
          d[o + 3] = 255;
        }
      }
      ctx.putImageData(sortie, 0, 0);

      // Champ de vision : un cercle autour du personnage.
      const la0 = donnees.lat * RAD, lo0 = donnees.lon * RAD, a = donnees.rayon_vue;
      ctx.beginPath();
      let visible = false;
      for (let t = 0; t <= 48; t++) {
        const cap = t / 48 * 2 * Math.PI;
        const la = Math.asin(Math.sin(la0) * Math.cos(a) + Math.cos(la0) * Math.sin(a) * Math.cos(cap));
        const lo = lo0 + Math.atan2(Math.sin(cap) * Math.sin(a) * Math.cos(la0), Math.cos(a) - Math.sin(la0) * Math.sin(la));
        const [px, py, pz] = projeter(la, lo);
        if (pz > 0) visible = true;
        t === 0 ? ctx.moveTo(px, py) : ctx.lineTo(px, py);
      }
      if (visible) { ctx.lineWidth = 2; ctx.strokeStyle = "#fff"; ctx.stroke(); }

      const marquer = (lat, lon, couleur, rayon) => {
        const [px, py, pz] = projeter(lat * RAD, lon * RAD);
        if (pz <= 0) return;
        ctx.beginPath();
        ctx.arc(px, py, rayon, 0, 2 * Math.PI);
        ctx.fillStyle = couleur; ctx.fill();
        ctx.lineWidth = 2; ctx.strokeStyle = "#fff"; ctx.stroke();
      };
      donnees.capitales.forEach(c => marquer(c.lat, c.lon, c.couleur, 7));
      marquer(donnees.lat, donnees.lon, "#c8461c", 5);
    }

    let prevu = false;
    const redessiner = () => {
      if (prevu) return;
      prevu = true;
      requestAnimationFrame(() => { prevu = false; dessiner(); });
    };
    const zoomer = f => { etat.zoom = Math.max(ZOOM_MIN, Math.min(ZOOM_MAX, etat.zoom * f)); redessiner(); };

    const source = figure.dataset.image;
    if (etat.source !== source) {
      const image = new Image();
      image.onload = () => {
        const tampon = document.createElement("canvas");
        etat.tl = tampon.width = image.width; etat.th = tampon.height = image.height;
        const c = tampon.getContext("2d");
        c.drawImage(image, 0, 0);
        etat.texture = c.getImageData(0, 0, etat.tl, etat.th).data;
        etat.source = source;
        dessiner();
      };
      image.src = source;
    } else {
      dessiner();
    }

    // Glisser pour tourner, pincer pour zoomer.
    const pointeurs = new Map();
    let ecart = null;
    canvas.addEventListener("pointerdown", e => { pointeurs.set(e.pointerId, [e.clientX, e.clientY]); canvas.setPointerCapture(e.pointerId); });
    const lacher = e => { pointeurs.delete(e.pointerId); ecart = null; };
    canvas.addEventListener("pointerup", lacher);
    canvas.addEventListener("pointercancel", lacher);
    canvas.addEventListener("pointermove", e => {
      if (!pointeurs.has(e.pointerId)) return;
      const avant = pointeurs.get(e.pointerId);
      pointeurs.set(e.pointerId, [e.clientX, e.clientY]);
      if (pointeurs.size === 2) {
        const [p1, p2] = [...pointeurs.values()];
        const nouvel = Math.hypot(p1[0] - p2[0], p1[1] - p2[1]);
        if (ecart) zoomer(nouvel / ecart);
        ecart = nouvel;
        return;
      }
      const echelle = Math.PI / canvas.getBoundingClientRect().width / etat.zoom;
      const dX = e.clientX - avant[0], dY = -(e.clientY - avant[1]);
      const dx = dX * rc - dY * rs, dy = dX * rs + dY * rc;
      lon0 -= dx * echelle;
      lat0 = Math.max(-1.5, Math.min(1.5, lat0 - dy * echelle));
      redessiner();
    });
    canvas.addEventListener("wheel", e => { e.preventDefault(); zoomer(e.deltaY < 0 ? 1.25 : 0.8); }, { passive: false });
    figure.querySelectorAll("[data-zoom]").forEach(b => b.addEventListener("click", () => zoomer(parseFloat(b.dataset.zoom))));
    figure.querySelector("[data-recentrer]").addEventListener("click", () => {
      lon0 = donnees.lon * RAD; lat0 = donnees.lat * RAD; redessiner();
    });
  }

  function chercher(racine) {
    const figure = (racine || document).querySelector("figure.monde");
    if (figure) demarrer(figure);
  }
  document.addEventListener("DOMContentLoaded", () => chercher());
  document.addEventListener("htmx:afterSettle", () => chercher());
})();
