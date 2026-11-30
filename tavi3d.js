// Remi 3D Make: modelin verdiği ```model3d JSON'unu (kutu/silindir/küre/koni/simit parçaları) three.js ile çizer, STL indirir.
// Model çıktısı kod olarak çalıştırılmaz; yalnız sayılar ve renkler okunur. Birim mm, Z yukarı.
import * as THREE from './vendor/three.module.js';
import {OrbitControls} from './vendor/OrbitControls.js';
import {STLExporter} from './vendor/STLExporter.js';

const RENK = /^#[0-9a-f]{6}$/i;
const sayi = (v, d, en, ust) => { v = Number(v); return Number.isFinite(v) ? Math.min(ust, Math.max(en, v)) : d; };
const uclu = (a, d, en, ust) => [0, 1, 2].map(i => sayi(Array.isArray(a) ? a[i] : undefined, d[i], en, ust));
const BIRIM = {
  box: new THREE.BoxGeometry(1, 1, 1),
  cylinder: new THREE.CylinderGeometry(.5, .5, 1, 56).rotateX(Math.PI / 2),
  cone: new THREE.ConeGeometry(.5, 1, 56).rotateX(Math.PI / 2),
  sphere: new THREE.SphereGeometry(.5, 48, 28),
};

export function grup(veri) {
  const g = new THREE.Group();
  (Array.isArray(veri?.parts) ? veri.parts : []).slice(0, 60).forEach(p => {
    const sekil = String(p?.shape || 'box').toLowerCase(), olcu = uclu(p?.size, [10, 10, 10], .1, 1000);
    let geo = BIRIM[sekil] || BIRIM.box, olcek = olcu;
    if (sekil === 'torus') {       // [dış çap, dış çap, kalınlık]
      const boru = Math.max(.05, olcu[2] / 2);
      geo = new THREE.TorusGeometry(Math.max(boru * 1.05, Math.max(olcu[0], olcu[1]) / 2 - boru), boru, 28, 72);
      olcek = [1, 1, 1];
    }
    const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({color: RENK.test(p?.color) ? p.color : '#d9d9de', roughness: .55, metalness: .05}));
    m.scale.set(...olcek);
    m.position.set(...uclu(p?.pos, [0, 0, 0], -2000, 2000));
    m.rotation.set(...uclu(p?.rot, [0, 0, 0], -360, 360).map(x => x * Math.PI / 180));
    g.add(m);
  });
  return g;
}

function sahne(veri, izgara) {
  const sc = new THREE.Scene();
  sc.add(new THREE.HemisphereLight(0xffffff, 0xc4c8d2, 2.1));
  const isik = new THREE.DirectionalLight(0xffffff, 2.3); isik.position.set(1, -1.6, 2.2); sc.add(isik);
  const g = grup(veri); sc.add(g);
  const kutu = new THREE.Box3().setFromObject(g), olcu = new THREE.Vector3(), orta = new THREE.Vector3();
  if (kutu.isEmpty()) kutu.set(new THREE.Vector3(-5, -5, 0), new THREE.Vector3(5, 5, 10));
  kutu.getSize(olcu); kutu.getCenter(orta);
  const enBuyuk = Math.max(olcu.x, olcu.y, olcu.z, 1);
  if (izgara) {
    const boy = Math.max(100, Math.ceil(enBuyuk * 1.8 / 20) * 20);
    const iz = new THREE.GridHelper(boy, boy / 10, 0xcfd0d6, 0xe7e7ea);
    iz.rotation.x = Math.PI / 2; iz.position.set(orta.x, orta.y, Math.min(0, kutu.min.z)); sc.add(iz);
  }
  const kamera = new THREE.PerspectiveCamera(35, 1, .1, 50000); kamera.up.set(0, 0, 1);
  const uzak = enBuyuk * 2.3 + 10;
  kamera.position.set(orta.x + uzak * .75, orta.y - uzak, orta.z + uzak * .65); kamera.lookAt(orta);
  return {sc, g, kamera, orta, olcu};
}

function cizici(kap) {
  const r = new THREE.WebGLRenderer({antialias: true, alpha: true, preserveDrawingBuffer: true});
  r.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  r.setClearColor(0x000000, 0);
  kap.append(r.domElement);
  return r;
}

// Şablon kartı için tek kare: çizip resme çevirir, WebGL bağlamını bırakır (çok kart = çok bağlam olmasın)
export function mini(kap, veri) {
  const w = kap.clientWidth || 240, h = kap.clientHeight || 160;
  const {sc, kamera} = sahne(veri, false), r = cizici(kap);
  r.setSize(w, h); kamera.aspect = w / h; kamera.updateProjectionMatrix(); r.render(sc, kamera);
  const img = new Image(); img.alt = ''; img.src = r.domElement.toDataURL('image/png');
  r.domElement.remove(); r.dispose(); r.forceContextLoss();
  kap.append(img);
}

export function goster(kap, veri) {
  const {sc, g, kamera, orta, olcu} = sahne(veri, true), r = cizici(kap);
  const kontrol = new OrbitControls(kamera, r.domElement);
  kontrol.target.copy(orta); kontrol.enableDamping = true; kontrol.autoRotate = true; kontrol.autoRotateSpeed = 1.4;
  kontrol.addEventListener('start', () => { kontrol.autoRotate = false; kap.dispatchEvent(new Event('tavi3d-durdu')); });
  const boyutla = () => { const w = kap.clientWidth, h = kap.clientHeight; if (!w || !h) return; r.setSize(w, h); kamera.aspect = w / h; kamera.updateProjectionMatrix(); };
  new ResizeObserver(boyutla).observe(kap); boyutla();
  let gorunur = true;
  new IntersectionObserver(k => { gorunur = k[0].isIntersecting; }).observe(kap);
  (function kare() {
    if (!r.domElement.isConnected) { r.dispose(); return; }      // mesaj silindi / sohbet değişti
    if (gorunur && !document.hidden) { kontrol.update(); r.render(sc, kamera); }
    requestAnimationFrame(kare);
  })();
  return {
    olcu: [olcu.x, olcu.y, olcu.z].map(v => Math.round(v)),
    donder(acik) { kontrol.autoRotate = acik; },
    stl(ad) {
      const veri = new STLExporter().parse(g, {binary: true});
      const a = Object.assign(document.createElement('a'), {href: URL.createObjectURL(new Blob([veri], {type: 'model/stl'})),
        download: (String(ad || 'remi-model').replace(/[^\p{L}\p{N} _-]/gu, '').trim() || 'remi-model') + '.stl'});
      document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    },
  };
}

window.tavi3d = {goster, mini};
dispatchEvent(new Event('tavi3d-hazir'));
