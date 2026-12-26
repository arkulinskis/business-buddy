/* bb-shop.js: the little Montréal shopfront (three.js through ND.stage). It opens part by part from real answers.
   BBShop.mount(el, state) -> handle {set(state), dispose()}; el.__shopPick = function (part) for clicks on a part
   state = { type: guide slug, name: text on the sign, sign, permit, food, neq, lights, terrace, open: booleans, wantsFood, wantsSign }
   Parts: "sign" (the board), "permit" (papers in the window), "lights", "door", "terrace". Every part has a normal button
   beside the scene in the page; the canvas is decoration for screen readers. Colours follow light and dark. */
(function () {
  'use strict';
  var KIND = { bakery: 'loaves', cafe: 'cups', 'food-truck': 'truck', 'home-food': 'pots', catering: 'pots', 'barber-shop': 'pole', 'beauty-studio': 'bottles', 'tattoo-studio': 'bottles',
    'massage-therapy': 'stones', 'personal-training': 'weights', cleaning: 'bucket', 'handyman-renovation': 'tools', painting: 'cans', 'landscaping-snow': 'plants', moving: 'boxes',
    electrician: 'tools', 'dog-walking': 'dog', 'pet-grooming': 'dog', 'home-daycare': 'blocks', tutoring: 'books', depanneur: 'tins', florist: 'flowers', 'thrift-store': 'dress',
    'online-shop': 'boxes', 'bike-repair': 'bike', photography: 'camera', 'freelance-studio': 'books', bookkeeping: 'books', 'auto-repair': 'tires', alterations: 'dress' };
  var SIGN = { bakery: 'BOULANGERIE', cafe: 'CAFÉ', 'food-truck': 'CUISINE DE RUE', 'home-food': 'PLATS MAISON', catering: 'TRAITEUR', 'barber-shop': 'BARBIER', 'beauty-studio': 'ESTHÉTIQUE',
    'tattoo-studio': 'TATOUAGE', 'massage-therapy': 'MASSOTHÉRAPIE', 'personal-training': 'ENTRAÎNEMENT', cleaning: 'MÉNAGE', 'handyman-renovation': 'RÉNOVATION', painting: 'PEINTURE',
    'landscaping-snow': 'PAYSAGEMENT', moving: 'DÉMÉNAGEMENT', electrician: 'ÉLECTRICITÉ', 'dog-walking': 'PROMENADE', 'pet-grooming': 'TOILETTAGE', 'home-daycare': 'GARDERIE', tutoring: 'TUTORAT',
    depanneur: 'DÉPANNEUR', florist: 'FLEURS', 'thrift-store': 'FRIPERIE', 'online-shop': 'BOUTIQUE', 'bike-repair': 'VÉLOS', photography: 'PHOTO', 'freelance-studio': 'STUDIO', bookkeeping: 'COMPTABILITÉ',
    'auto-repair': 'GARAGE', alterations: 'COUTURE' };
  function dark() { var t = document.documentElement.getAttribute('data-theme'); return t === 'dark' || (t !== 'light' && matchMedia('(prefers-color-scheme: dark)').matches); }

  function build(ctx, box) {
    var T = ctx.THREE, scene = ctx.scene, night = dark(), root = new T.Group(), S = {}, now = { open: 0, lights: 0, sign: 0, permit: 0, food: 0, terrace: 0 };
    scene.add(root);
    ctx.renderer.shadowMap.enabled = !ctx.small; ctx.renderer.shadowMap.type = T.PCFSoftShadowMap;
    scene.add(new T.HemisphereLight(night ? 0x9fb4e6 : 0xffffff, night ? 0x1a1a24 : 0xb9a58c, night ? 1.25 : 1.7));
    var sun = new T.DirectionalLight(night ? 0xaec4ff : 0xfff1dc, night ? 1.1 : 2.4); sun.position.set(-5, 9, 8); sun.castShadow = !ctx.small;
    sun.shadow.mapSize.set(1024, 1024); sun.shadow.camera.left = -6; sun.shadow.camera.right = 6; sun.shadow.camera.top = 7; sun.shadow.camera.bottom = -3; sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.03; scene.add(sun);
    var glow = new T.PointLight(0xffc67a, 0, 7, 1.6); glow.position.set(-1.2, 1.5, 0.9); root.add(glow);
    var M = {};
    function mat(c, o) { var k = c + JSON.stringify(o || {}); if (!M[k]) M[k] = new T.MeshStandardMaterial(Object.assign({ color: c, roughness: .82 }, o || {})); return M[k]; }
    function mesh(g, m, x, y, z, p) { var o = new T.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; (p || root).add(o); return o; }
    function bx(w, h, d, m, x, y, z, p) { return mesh(new T.BoxGeometry(w, h, d), m, x, y, z, p); }
    function cyl(r1, r2, h, m, x, y, z, p, n) { return mesh(new T.CylinderGeometry(r1, r2, h, n || 18), m, x, y, z, p); }
    function canvas(w, h, fn) { var c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), w, h); var t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t; }

    // brick: one texture for the whole wall
    var brick = canvas(512, 512, function (g) {
      g.fillStyle = '#c9b9a6'; g.fillRect(0, 0, 512, 512);
      var tones = ['#a4482f', '#9a4029', '#ae5236', '#94392a', '#a94c33'], n = 0;
      for (var y = 0; y < 16; y++) for (var x = -1; x < 8; x++) { g.fillStyle = tones[(n++ * 7 + y * 3) % 5]; g.fillRect(x * 64 + (y % 2 ? 32 : 0) + 2, y * 32 + 2, 60, 28); }
    });
    brick.wrapS = brick.wrapT = T.RepeatWrapping;
    function wall(w, h, d, x, y, z) {
      var t = brick.clone(); t.needsUpdate = true; t.repeat.set(w / 1.7, h / 1.7); return bx(w, h, d, new T.MeshStandardMaterial({ map: t, roughness: .92 }), x, y, z);
    }
    var stone = mat(0xd8d2c6), iron = mat(0x23272e, { roughness: .5, metalness: .35 }), frame = mat(0x1d3d63, { roughness: .55 }), wood = mat(0x8a5a37), cream = mat(0xf3ecdf);
    // ground
    bx(9.4, .16, 3.4, mat(night ? 0x5f636b : 0xc4c2bc), 0, -.08, 1.35);
    bx(9.4, .1, 1.5, mat(night ? 0x2b2e34 : 0x6b6e73), 0, -.15, 3.75);
    bx(9.4, .13, .14, stone, 0, -.05, 3.02);
    // building: walls around the shop window and the door
    wall(2.6 - 2.35 + .1, 2.7, .3, -2.55, 1.35, 0); wall(2.0, .45, .3, -1.32, .225, 0); wall(3.4, .75, .3, -.72, 2.33, 0); wall(.22, 2.7, .3, -.23, 1.35, 0); wall(1.75, 2.7, .3, 1.86, 1.35, 0);
    wall(5.46, 2.35, .3, 0, 3.87, 0); bx(5.4, 5.05, .1, mat(0x5a4a42), 0, 2.52, -2.3); bx(.2, 5.05, 2.2, mat(0x7d3a28), -2.6, 2.52, -1.2); bx(.2, 5.05, 2.2, mat(0x7d3a28), 2.62, 2.52, -1.2);
    bx(5.5, .12, .5, stone, 0, 2.74, .05);
    bx(5.8, .34, .62, frame, 0, 5.2, .08); bx(6, .1, .8, cream, 0, 5.4, .1);
    var dent = new T.InstancedMesh(new T.BoxGeometry(.13, .16, .16), cream, 18), m4 = new T.Matrix4();
    for (var i = 0; i < 18; i++) dent.setMatrixAt(i, m4.makeTranslation(-2.7 + i * .317, 4.96, .28)); root.add(dent);
    // the inside of the shop
    var inside = new T.MeshStandardMaterial({ color: night ? 0x4b4038 : 0xe9dcc6, roughness: 1, emissive: 0xffb760, emissiveIntensity: 0 });
    bx(3.9, 2.5, .08, inside, -.7, 1.25, -1.5); bx(3.9, .06, 1.6, mat(0x8b6b4c), -.7, .04, -.75); bx(2, .08, .62, wood, -1.32, .5, -.2);
    var lamps = [-1.85, -.9].map(function (x) { cyl(.012, .012, .5, iron, x, 2.2, -.3); return mesh(new T.SphereGeometry(.11, 16, 12), new T.MeshStandardMaterial({ color: 0xfff1d6, emissive: 0xffc05a, emissiveIntensity: 0 }), x, 1.9, -.3); });
    var glass = new T.MeshStandardMaterial({ color: night ? 0x9db7da : 0xdcecf7, transparent: true, opacity: .2, roughness: .08, metalness: .2 });
    var pane = bx(1.98, 1.5, .02, glass, -1.33, 1.2, .1); pane.castShadow = false;
    bx(2.1, .08, .16, frame, -1.33, 1.97, .1); bx(2.1, .1, .22, frame, -1.33, .44, .12); bx(.07, 1.55, .14, frame, -2.35, 1.2, .1); bx(.07, 1.55, .14, frame, -.32, 1.2, .1);
    // upstairs: windows, door and balcony
    var lit = new T.MeshStandardMaterial({ color: night ? 0xffd48a : 0x8fb0cc, emissive: night ? 0xffb14d : 0x000000, emissiveIntensity: night ? .7 : 0, roughness: .25 });
    [-1.95, -.65].forEach(function (x) { bx(.86, 1.3, .1, cream, x, 3.85, .13); bx(.72, 1.14, .06, lit, x, 3.85, .19); bx(.72, .05, .08, cream, x, 3.85, .2); bx(1, .1, .24, stone, x, 3.15, .16); });
    bx(.86, 1.75, .1, cream, 1.7, 3.68, .13); bx(.7, 1.6, .07, mat(0x7a2c2c), 1.7, 3.64, .18); bx(.42, .6, .02, lit, 1.7, 4, .23);
    bx(1.7, .1, 1, iron, 1.7, 2.82, .62);
    // the outside staircase: it curves from the sidewalk to the balcony
    var N = 13, step = new T.InstancedMesh(new T.BoxGeometry(.86, .05, .3), wood, N), post = new T.InstancedMesh(new T.CylinderGeometry(.016, .016, .62, 6), iron, N * 2 + 12), q = new T.Quaternion(), up = new T.Vector3(0, 1, 0), P = [], k = 0;
    step.castShadow = post.castShadow = true;
    for (i = 0; i < N; i++) {
      var f = i / (N - 1), a = (1 - f) * .75, cx = 1.7 + Math.pow(1 - f, 2) * .62, y = .18 + f * 2.5, z = 2.62 - f * 1.55; q.setFromAxisAngle(up, a);
      step.setMatrixAt(i, m4.compose(new T.Vector3(cx, y, z), q, new T.Vector3(1, 1, 1)));
      [-1, 1].forEach(function (s) { var v = new T.Vector3(cx + Math.cos(a) * .42 * s, y + .33, z - Math.sin(a) * .42 * s); post.setMatrixAt(k++, m4.makeTranslation(v.x, v.y, v.z)); (P[s < 0 ? 0 : 1] = P[s < 0 ? 0 : 1] || []).push(v.setY(y + .64)); });
    }
    for (i = 0; i < 12; i++) post.setMatrixAt(k++, m4.makeTranslation(.86 + (i < 6 ? i * .09 : 1.68), 3.16, i < 6 ? 1.1 : .2 + (i - 6) * .17));
    root.add(step, post);
    P.forEach(function (pts) { mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts), 30, .026, 6), iron, 0, 0, 0); mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(function (v) { return v.clone().setY(v.y - .7); })), 30, .04, 6), iron, 0, 0, 0); });
    bx(.05, .05, .92, iron, 2.54, 3.48, .62); bx(.48, .05, .05, iron, 1.1, 3.48, 1.1);
    // awning
    var stripes = canvas(256, 32, function (g) { for (var s = 0; s < 8; s++) { g.fillStyle = s % 2 ? '#f7f3ea' : '#0f62fe'; g.fillRect(s * 32, 0, 32, 32); } });
    var awm = new T.MeshStandardMaterial({ map: stripes, roughness: .8, side: T.DoubleSide }), aw = bx(3.3, .04, 1.02, awm, -.78, 2.1, .6); aw.rotation.x = .36;
    var val = bx(3.3, .18, .03, awm, -.78, 1.84, 1.08); val.castShadow = false;
    // sign board
    var sign = new T.Group(); sign.position.set(-.78, 2.53, .24); root.add(sign);
    var signFace = new T.MeshStandardMaterial({ color: 0xffffff, roughness: .6 }), board = bx(3.1, .34, .1, mat(0x14233a), 0, 0, 0, sign), face = mesh(new T.PlaneGeometry(3.04, .3), signFace, 0, 0, .055, sign); face.castShadow = false;
    // door: turns on its left edge
    var door = new T.Group(); door.position.set(-.1, 0, .06); root.add(door);
    bx(1.06, .1, .2, frame, .42, 2.03, .02).position.x = .42 - .02;
    var leaf = new T.Group(); door.add(leaf);
    bx(.94, 1.96, .06, mat(0x1d3d63, { roughness: .5 }), .49, 1, 0, leaf); bx(.66, 1.1, .07, glass, .49, 1.25, .002, leaf); bx(.7, 1.14, .062, mat(0x101a28), .49, 1.25, -.002, leaf).castShadow = false; mesh(new T.SphereGeometry(.045, 12, 10), mat(0xd6a94a, { metalness: .6, roughness: .3 }), .87, .95, .07, leaf);
    var hang = new T.MeshStandardMaterial({ roughness: .7 }), tag = mesh(new T.PlaneGeometry(.54, .27), hang, .49, 1.38, .055, leaf); tag.castShadow = false;
    function hangText(open) { if (hang.map) hang.map.dispose(); hang.map = canvas(256, 128, function (g, w, h) { g.fillStyle = open ? '#198038' : '#b3202a'; g.fillRect(0, 0, w, h); g.strokeStyle = '#fff'; g.lineWidth = 6; g.strokeRect(9, 9, w - 18, h - 18); g.fillStyle = '#fff'; g.font = '700 56px "IBM Plex Sans", Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(open ? 'Ouvert' : 'Fermé', w / 2, h / 2 + 4); }); hang.needsUpdate = true; }
    // papers in the window: the permits
    function paper(x, color) { var t = canvas(96, 128, function (g) { g.fillStyle = '#fffdf6'; g.fillRect(0, 0, 96, 128); g.fillStyle = color; g.fillRect(10, 10, 76, 16); g.fillStyle = '#9a9a94'; for (var r = 0; r < 6; r++) g.fillRect(10, 38 + r * 12, r % 3 === 2 ? 44 : 76, 4); g.beginPath(); g.fillStyle = color; g.arc(72, 110, 9, 0, 7); g.fill(); }); var o = mesh(new T.PlaneGeometry(.34, .46), new T.MeshStandardMaterial({ map: t, color: 0xd8d8d8, roughness: .9 }), x, 1.4, .13); o.castShadow = false; return o; }
    var papers = { permit: paper(-2.08, '#0f62fe'), food: paper(-1.68, '#198038') };
    // terrace
    var ter = new T.Group(); ter.position.set(-2.1, 0, 2.05); root.add(ter);
    cyl(.38, .38, .04, cream, 0, .74, 0, ter, 24); cyl(.03, .03, .74, iron, 0, .37, 0, ter); cyl(.22, .24, .03, iron, 0, .015, 0, ter);
    [-.68, .68].forEach(function (x) { bx(.36, .04, .36, frame, x, .45, 0, ter); bx(.04, .44, .36, frame, x + (x < 0 ? -.17 : .17), .68, 0, ter); [-.14, .14].forEach(function (z) { bx(.035, .45, .035, iron, x - .12, .22, z, ter); bx(.035, .45, .035, iron, x + .12, .22, z, ter); }); });
    [-.1, .12].forEach(function (x) { cyl(.055, .04, .09, mat(0xffffff), x, .8, .05, ter); });
    // street things
    var tree = new T.Group(); tree.position.set(-3.45, 0, 1.5); root.add(tree); cyl(.07, .1, 1.7, wood, 0, .85, 0, tree);
    [[0, 2.2, 0, .72], [.42, 1.95, .1, .5], [-.4, 1.9, -.1, .52]].forEach(function (b) { mesh(new T.IcosahedronGeometry(b[3], 1), mat(night ? 0x2f5b43 : 0x5f9a5b, { flatShading: true }), b[0], b[1], b[2], tree); });
    var post2 = new T.Group(); post2.position.set(3.8, 0, 2.5); root.add(post2); cyl(.05, .07, 3.1, iron, 0, 1.55, 0, post2); mesh(new T.SphereGeometry(.17, 16, 12), new T.MeshStandardMaterial({ color: 0xfff3d6, emissive: 0xffc05a, emissiveIntensity: night ? 1.6 : 0 }), 0, 3.2, 0, post2);

    // what stands in the window
    var goods = new T.Group(); root.add(goods);
    function clearGoods() { goods.children.slice().forEach(function (o) { goods.remove(o); o.traverse(function (x) { if (x.geometry) x.geometry.dispose(); }); }); }
    var C = [0xe0693e, 0x2a7f6f, 0xf0b43c, 0x3f6fc4, 0xa83b62, 0x7a9c3b];
    function row(n, fn) { for (var j = 0; j < n; j++) fn(-2.1 + j * (1.56 / Math.max(1, n - 1)), j); }
    var make = {
      loaves: function () { row(5, function (x, j) { var b = mesh(new T.CapsuleGeometry(.1, .22, 6, 12), mat(j % 2 ? 0xc98645 : 0xb56f33), x, .64, -.1, goods); b.rotation.z = 1.57; b.rotation.y = .5; mesh(new T.SphereGeometry(.13, 14, 10), mat(0xd99a55), x, .64, -.36, goods).scale.y = .7; }); },
      cups: function () { row(5, function (x, j) { cyl(.1, .07, .17, mat(C[j]), x, .63, -.1, goods); cyl(.09, .09, .01, mat(0x4a2c1a), x, .715, -.1, goods); cyl(.14, .1, .02, mat(0xffffff), x, .55, -.1, goods); }); bx(.7, .5, .3, mat(0xb7bcc4, { metalness: .7, roughness: .3 }), -1.32, .8, -.42, goods); },
      pots: function () { row(3, function (x, j) { cyl(.2, .2, .24, mat(j === 1 ? 0xb8432f : 0xb7bcc4, { metalness: .4, roughness: .35 }), x, .67, -.2, goods); cyl(.21, .21, .03, mat(0x30343a), x, .81, -.2, goods); mesh(new T.SphereGeometry(.035, 10, 8), iron, x, .85, -.2, goods); }); },
      pole: function () { var t = canvas(64, 128, function (g) { g.fillStyle = '#fff'; g.fillRect(0, 0, 64, 128); for (var s = -2; s < 6; s++) { g.strokeStyle = s % 2 ? '#b3202a' : '#0f62fe'; g.lineWidth = 12; g.beginPath(); g.moveTo(0, s * 32 + 32); g.lineTo(64, s * 32); g.stroke(); } }); mesh(new T.CylinderGeometry(.1, .1, .8, 20), new T.MeshStandardMaterial({ map: t }), -.42, 1.45, .32, goods); bx(.5, .1, .4, mat(0x7a2c2c), -1.6, .74, -.25, goods); bx(.5, .5, .1, mat(0x7a2c2c), -1.6, 1.02, -.45, goods); cyl(.05, .05, .2, iron, -1.6, .62, -.25, goods); row(3, function (x, j) { if (j) cyl(.05, .05, .24, mat(C[j + 1]), x + .1, .67, 0, goods); }); },
      bottles: function () { row(7, function (x, j) { cyl(.06, .06, .2 + (j % 3) * .07, mat(C[j % 6], { roughness: .3 }), x, .66 + (j % 3) * .035, -.1, goods); cyl(.025, .03, .07, iron, x, .8 + (j % 3) * .07, -.1, goods); }); },
      stones: function () { row(3, function (x) { [.16, .13, .09].forEach(function (r, l) { mesh(new T.SphereGeometry(r, 16, 10), mat(0x565b63), x, .6 + l * .11, -.2, goods).scale.y = .45; }); }); row(4, function (x) { cyl(.05, .05, .13, cream, x + .12, .6, .02, goods); mesh(new T.SphereGeometry(.022, 8, 8), new T.MeshStandardMaterial({ color: 0xffc05a, emissive: 0xff9a2a, emissiveIntensity: 1 }), x + .12, .69, .02, goods); }); },
      weights: function () { row(3, function (x, j) { var g = new T.Group(); g.position.set(x, .68, -.15); goods.add(g); var b = cyl(.025, .025, .42, mat(0xb7bcc4, { metalness: .7, roughness: .3 }), 0, 0, 0, g); b.rotation.z = 1.57; [-.17, .17].forEach(function (d) { var w = cyl(.14, .14, .08, mat(C[j]), d, 0, 0, g); w.rotation.z = 1.57; }); }); },
      bucket: function () { cyl(.2, .15, .32, mat(0x3f6fc4), -1.9, .7, -.2, goods); var h = cyl(.02, .02, 1.2, wood, -1.55, 1.1, -.3, goods); h.rotation.z = -.2; bx(.34, .07, .12, mat(0xf0b43c), -1.67, .55, -.3, goods); row(4, function (x, j) { if (j > 1) { cyl(.07, .07, .25, mat(C[j]), x, .67, -.1, goods); bx(.1, .06, .05, cream, x, .84, -.1, goods); } }); },
      tools: function () { bx(.6, .28, .3, mat(0xb8432f), -1.8, .68, -.2, goods); bx(.4, .04, .05, iron, -1.8, .9, -.2, goods); var h = cyl(.025, .025, .45, wood, -1.1, .8, -.2, goods); h.rotation.z = .4; bx(.24, .1, .1, mat(0x8d939c, { metalness: .6 }), -1.19, 1.02, -.2, goods).rotation.z = .4; cyl(.12, .12, .1, mat(0xf0b43c), -.7, .6, -.1, goods); mesh(new T.SphereGeometry(.13, 14, 10), new T.MeshStandardMaterial({ color: 0xfff3d6, emissive: 0xffc05a, emissiveIntensity: .8 }), -.7, .8, -.1, goods); },
      cans: function () { row(5, function (x, j) { cyl(.13, .13, .24, mat(0xc9ced6, { metalness: .5, roughness: .35 }), x, .66, -.15, goods); cyl(.12, .12, .02, mat(C[j]), x, .79, -.15, goods); }); },
      plants: function () { row(4, function (x, j) { cyl(.12, .09, .18, mat(0xb5603a), x, .63, -.15, goods); mesh(new T.IcosahedronGeometry(.17, 1), mat([0x4b8a4d, 0x6aa84f, 0x2f7d5a, 0x7da33c][j], { flatShading: true }), x, .86, -.15, goods); }); },
      boxes: function () { [[-1.95, .7, .34], [-1.5, .66, .26], [-1.05, .72, .38], [-1.9, 1.03, .24], [-.65, .64, .22]].forEach(function (b) { bx(b[2], b[2], b[2], mat(0xc79a63), b[0], b[1], -.2, goods); bx(b[2] + .005, b[2] + .005, .05, mat(0xe9d3ad), b[0], b[1], -.2, goods); }); },
      dog: function () { var d = new T.Group(); d.position.set(-1.35, .54, -.15); goods.add(d); var f = mat(0xc98645); bx(.42, .22, .2, f, 0, .3, 0, d); bx(.2, .2, .2, f, .27, .5, 0, d); bx(.12, .1, .12, f, .41, .46, 0, d); bx(.05, .14, .06, mat(0x7a4a24), .22, .62, .1, d); bx(.05, .14, .06, mat(0x7a4a24), .22, .62, -.1, d); [[-.16, .07], [-.16, -.07], [.15, .07], [.15, -.07]].forEach(function (l) { bx(.07, .22, .07, f, l[0], .1, l[1], d); }); bx(.2, .05, .05, f, -.28, .42, 0, d).rotation.z = -.6; mesh(new T.SphereGeometry(.025, 8, 8), iron, .48, .5, 0, d); row(2, function (x, j) { cyl(.14, .16, .09, mat(C[j + 3]), j ? -.6 : -2, .59, -.05, goods); }); },
      blocks: function () { [[-1.9, .64], [-1.64, .64], [-1.77, .88], [-1, .64], [-.72, .64]].forEach(function (b, j) { bx(.23, .23, .23, mat(C[j]), b[0], b[1], -.15, goods); }); mesh(new T.SphereGeometry(.16, 16, 12), mat(0x3f6fc4), -1.33, .7, -.05, goods); },
      books: function () { row(9, function (x, j) { bx(.1, .34 + (j % 3) * .07, .26, mat(C[j % 6]), x - .02, .71 + (j % 3) * .035, -.2, goods); }); bx(.5, .03, .32, mat(0xb7bcc4), -1.3, .57, .02, goods); },
      tins: function () { for (var l = 0; l < 3; l++) row(7 - l, function (x, j) { cyl(.085, .085, .2, mat(C[(j + l) % 6], { roughness: .4 }), x + l * .11 * (1 - 2 * j / (6 - l)), .65 + l * .205, -.18, goods, 14); }); },
      flowers: function () { row(5, function (x, j) { cyl(.11, .08, .24, mat(0x8d9aa5, { metalness: .3 }), x, .66, -.15, goods); [0, 1, 2, 3].forEach(function (n) { var h = .95 + (n % 2) * .1, dx = (n - 1.5) * .07; cyl(.008, .008, .3, mat(0x4b8a4d), x + dx, h - .13, -.15, goods, 5); mesh(new T.IcosahedronGeometry(.065, 0), mat([0xe0527a, 0xf0b43c, 0xffffff, 0x9a5fc7, 0xe0693e][j], { flatShading: true }), x + dx, h, -.15 + (n % 2) * .06, goods); }); }); },
      dress: function () { row(3, function (x, j) { cyl(.02, .02, .55, iron, x, .8, -.2, goods); cyl(.09, .24, .5, mat(C[j * 2]), x, 1.05, -.2, goods); cyl(.13, .09, .22, mat(C[j * 2]), x, 1.4, -.2, goods); mesh(new T.SphereGeometry(.05, 10, 8), wood, x, 1.56, -.2, goods); }); },
      bike: function () { var g = new T.Group(); g.position.set(-1.33, .9, -.1); goods.add(g); [-.4, .4].forEach(function (x) { mesh(new T.TorusGeometry(.3, .028, 8, 30), iron, x, 0, 0, g); mesh(new T.TorusGeometry(.03, .02, 6, 12), cream, x, 0, 0, g); }); function bar(x1, y1, x2, y2) { var dx = x2 - x1, dy = y2 - y1, b = cyl(.022, .022, Math.hypot(dx, dy), mat(0xe0693e), (x1 + x2) / 2, (y1 + y2) / 2, 0, g); b.rotation.z = Math.atan2(dy, dx) - 1.57; } bar(-.4, 0, -.15, .36); bar(-.15, .36, .28, .36); bar(-.4, 0, -.02, -.02); bar(-.02, -.02, .28, .36); bar(-.02, -.02, -.17, .42); bar(.4, 0, .27, .46); bx(.18, .05, .09, iron, -.18, .45, 0, g); bx(.05, .04, .34, iron, .27, .48, 0, g); },
      camera: function () { bx(.52, .32, .2, mat(0x2b2f36), -1.4, .9, -.1, goods); cyl(.13, .13, .2, iron, -1.4, .9, .06, goods).rotation.x = 1.57; cyl(.1, .1, .01, glass, -1.4, .9, .17, goods).rotation.x = 1.57; bx(.16, .08, .16, mat(0x2b2f36), -1.4, 1.1, -.1, goods); [-.14, 0, .14].forEach(function (a) { cyl(.015, .015, .32, wood, -1.4 + a, .66, -.1, goods).rotation.z = a * 1.6; }); [-2, -.7].forEach(function (x, j) { bx(.36, .44, .03, mat(C[j + 2]), x, .8, -.3, goods); bx(.42, .5, .02, cream, x, .8, -.32, goods); }); },
      tires: function () { row(4, function (x, j) { var t = mesh(new T.TorusGeometry(.18, .075, 12, 26), mat(0x24272c), x, .78, -.15, goods); t.rotation.y = .5; mesh(new T.CylinderGeometry(.1, .1, .05, 16), mat(0xb7bcc4, { metalness: .6, roughness: .3 }), x, .78, -.15, goods).rotation.set(1.57, 0, .5); }); },
      truck: function () { make.pots(); var g = new T.Group(); g.position.set(1.5, 0, 3.35); g.scale.setScalar(.72); goods.add(g); bx(2.1, 1.15, .95, mat(0xf0b43c), 0, .9, 0, g); bx(.65, .8, .9, mat(0xe0693e), 1.36, .72, 0, g); bx(.4, .34, .92, glass, 1.44, .92, 0, g); bx(1.2, .5, .03, mat(0x3a2a1c), -.2, 1.05, .48, g); bx(1.35, .05, .4, awm, -.2, 1.42, .66, g).rotation.x = .3; bx(1.3, .05, .22, cream, -.2, .76, .58, g); [-.65, 1.2].forEach(function (x) { [-.42, .42].forEach(function (z) { cyl(.22, .22, .14, mat(0x24272c), x, .22, z, g).rotation.x = 1.57; }); }); }
    };
    // a click on a part does the same as its button in the page
    [['sign', sign], ['permit', papers.permit], ['permit', papers.food], ['door', door], ['terrace', ter], ['lights', pane]].forEach(function (p) { p[1].traverse(function (o) { o.userData.part = p[0]; }); ctx.pickables.push(p[1]); });

    var lastOpen = null, signKey = '';
    function apply(s) {
      var kind = KIND[s.type] || 'books';
      if (kind !== S.kind) { clearGoods(); make[kind](); }
      S = Object.assign({}, s, { kind: kind });
      var words = (s.name || SIGN[s.type] || 'BOUTIQUE').toUpperCase();
      if (words !== signKey) {
        signKey = words; if (signFace.map) signFace.map.dispose();
        signFace.map = canvas(1024, 120, function (g, w, h) { g.fillStyle = '#14233a'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffe9c2'; var z = 84; do { g.font = '700 ' + z + 'px "IBM Plex Sans", Arial'; z -= 4; } while (g.measureText(words).width > w - 60 && z > 20); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(words, w / 2, h / 2 + 5); });
        signFace.needsUpdate = true;
      }
      if (s.open !== lastOpen) { lastOpen = s.open; hangText(!!s.open); }
    }
    apply(box.state);
    box.apply = apply;
    var px = 0, tx = 0;
    if (!ctx.still) box.move = function (e) { var r = ctx.el.getBoundingClientRect(); tx = ((e.clientX - r.left) / r.width - .5) * .34; };
    if (box.move) ctx.el.addEventListener('pointermove', box.move);
    function near(k, to, dt) { now[k] += (to - now[k]) * (ctx.still ? 1 : 1 - Math.exp(-dt * 5)); return now[k]; }
    return {
      frame: function (t, dt) {
        var o = near('open', S.open ? 1 : 0, dt), l = near('lights', S.lights ? 1 : 0, dt), s = near('sign', S.sign ? 1 : 0, dt), p = near('permit', S.permit ? 1 : 0, dt), f = near('food', S.food && S.wantsFood ? 1 : 0, dt), a = near('terrace', S.terrace ? 1 : 0, dt);
        leaf.rotation.y = -1.25 * o; glow.intensity = l * (night ? 14 : 7); inside.emissiveIntensity = l * (night ? .55 : .28); lamps.forEach(function (x) { x.material.emissiveIntensity = l * 1.6; });
        sign.visible = s > .02; sign.scale.y = Math.max(.02, s); papers.permit.visible = p > .02; papers.permit.scale.setScalar(Math.max(.02, p)); papers.food.visible = f > .02; papers.food.scale.setScalar(Math.max(.02, f));
        ter.visible = a > .02; ter.scale.setScalar(Math.max(.02, a));
        px += (tx - px) * Math.min(1, dt * 3); root.rotation.y = ctx.still ? .2 : .2 + px + Math.sin(t * .35) * .035;
      },
      pick: function (o) { while (o && !o.userData.part) o = o.parent; if (o && ctx.el.__shopPick) ctx.el.__shopPick(o.userData.part); },
      resize: function (w, h) { var r = w / h, c = ctx.camera, need = r < 1.25 ? 1.25 / r : 1; c.position.set(-.6 * need, 3 + (need - 1) * 1.2, 13.6 * need); c.lookAt(-.2, 2.5, 0); },
      dispose: function () { if (box.move) ctx.el.removeEventListener('pointermove', box.move); }
    };
  }

  window.BBShop = {
    SIGN: SIGN,
    signText: function (type) { return SIGN[type] || 'BOUTIQUE'; },
    mount: function (el, state) {
      state = typeof state === 'string' ? JSON.parse(state) : state;
      var box = { state: state }, h = null, mo;
      function go() { box.apply = null; h = window.ND.stage(el, { fov: 30, camera: [0, 3, 12.6], look: [0, 2.4, 0], build: function (ctx) { return build(ctx, box); } }); }
      if (window.ND) go(); else window.addEventListener('DOMContentLoaded', go, { once: true });
      mo = new MutationObserver(function () { if (el.isConnected) { if (h) h.dispose(); go(); } else mo.disconnect(); });
      mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
      return {
        set: function (s) { box.state = typeof s === 'string' ? JSON.parse(s) : s; if (box.apply) { box.apply(box.state); if (h) h.redraw(); } },
        dispose: function () { mo.disconnect(); if (h) h.dispose(); }
      };
    }
  };
})();
