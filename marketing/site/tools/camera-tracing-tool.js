(function () {
  'use strict';
  function $(id) { return document.getElementById('lt-' + id); }
  var stage = $('stage'), video = $('video'), img = $('img'), status = $('status'), lock = $('lock'), stop = $('stop'), full = $('full');
  var stream = null, url = null, wake = null, x = 0, y = 0, locked = false, on = false, points = {}, start = null, starting = 0;
  var ranges = [$('op'), $('size'), $('rot'), $('flip')];

  function say(text) { status.textContent = text; }
  function draw() {
    img.style.opacity = $('op').value / 100;
    img.style.transform = 'translate(-50%,-50%) translate(' + x + 'px,' + y + 'px) rotate(' + $('rot').value + 'deg) scale(' +
      ($('flip').checked ? -1 : 1) * $('size').value / 100 + ',' + $('size').value / 100 + ')';
  }
  function setLock(v) {
    locked = v;
    lock.textContent = v ? 'Unlock' : 'Lock';
    lock.setAttribute('aria-pressed', String(v));
    $('close').disabled = v;
    ranges.forEach(function (r) { r.disabled = v; });
    points = {}; start = null;
  }
  function keepAwake() {
    if (on && navigator.wakeLock && document.visibilityState === 'visible') {
      navigator.wakeLock.request('screen').then(function (w) { if (on) { wake = w; } else { w.release(); } }, function () {});
    }
  }
  function endCamera() {
    starting++;
    if (stream) { stream.getTracks().forEach(function (t) { t.stop(); }); stream = null; }
    video.srcObject = null;
  }
  function begin() { on = true; stop.disabled = false; lock.hidden = false; keepAwake(); }
  function setFull(v) {
    stage.classList.toggle('full', v);
    document.body.style.overflow = v ? 'hidden' : '';
    if (v && !locked) { say('Drag the picture into place, then tap Lock.'); }
  }
  function halt() {
    endCamera(); on = false; stop.disabled = true; setLock(false); lock.hidden = true;
    stage.classList.remove('box'); setFull(false);
    if (wake) { wake.release(); wake = null; }
    say('Stopped. The camera is off.');
  }

  $('file').addEventListener('change', function () {
    var f = this.files[0];
    if (!f) { return; }
    if (url) { URL.revokeObjectURL(url); }
    url = URL.createObjectURL(f);
    img.onload = function () { img.hidden = false; draw(); say(on ? 'Move the picture into place, then tap Lock.' : 'Picture ready. Start the camera, or use the lightbox.'); };
    img.onerror = function () { img.hidden = true; say("This browser can't open that picture. Try a JPG or PNG."); };
    img.src = url;
  });
  $('cam').addEventListener('click', function () {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) { say("This browser can't use the camera here. Try Safari or Chrome, or use the lightbox."); return; }
    endCamera();
    var turn = starting;
    say('Waiting for you to allow the camera.');
    navigator.mediaDevices.getUserMedia({ audio: false, video: { facingMode: { ideal: 'environment' }, width: { ideal: 1920 }, height: { ideal: 1080 } } }).then(function (s) {
      if (turn !== starting) { s.getTracks().forEach(function (t) { t.stop(); }); return; }
      stream = s; stage.classList.remove('box'); video.srcObject = s;
      var p = video.play(); if (p) { p.catch(function () {}); }
      begin(); say(img.hidden ? 'Camera on. Now choose a picture.' : 'Move the picture into place, then tap Lock.');
    }, function (e) {
      if (turn !== starting) { return; }
      say(e.name === 'NotAllowedError' ? 'The camera is blocked. Allow it in your browser settings, or use the lightbox.' : "The camera didn't start. Close other apps that use it and try again.");
    });
  });
  $('box').addEventListener('click', function () {
    if (img.hidden) { say('Choose a picture first.'); return; }
    endCamera(); stage.classList.add('box'); $('op').value = 100; draw(); begin();
    say('Turn your screen brightness up, lay thin paper on the screen and tap Lock before you trace.');
  });
  stop.addEventListener('click', halt);
  lock.addEventListener('click', function () { setLock(!locked); say(locked ? 'Locked. Touches no longer move the picture.' : 'Unlocked. Drag to move, pinch to resize.'); });
  full.addEventListener('click', function () {
    if (!on) { say('Start the camera or the lightbox first.'); return; }
    setFull(true);
    history.pushState({ lt: 1 }, '');
  });
  $('close').addEventListener('click', function () { if (locked) { return; } history.back(); });
  window.addEventListener('popstate', function () { setFull(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && stage.classList.contains('full')) { history.back(); } });
  $('reset').addEventListener('click', function () { if (locked) { say('Tap Unlock first.'); return; } x = y = 0; $('size').value = 100; $('rot').value = 0; $('flip').checked = false; draw(); });
  ranges.forEach(function (r) { r.addEventListener('input', draw); });

  function spread() {
    var k = Object.keys(points), a = points[k[0]], b = points[k[1]];
    return { d: Math.hypot(a.x - b.x, a.y - b.y), a: Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI };
  }
  stage.addEventListener('pointerdown', function (e) {
    if (locked || e.target.tagName === 'BUTTON' || img.hidden) { return; }
    points[e.pointerId] = { x: e.clientX, y: e.clientY };
    if (stage.setPointerCapture) { stage.setPointerCapture(e.pointerId); }
    if (Object.keys(points).length === 2) { start = spread(); start.size = +$('size').value; start.rot = +$('rot').value; }
  });
  stage.addEventListener('pointermove', function (e) {
    var p = points[e.pointerId], n = Object.keys(points).length;
    if (!p || locked) { return; }
    x += (e.clientX - p.x) / n; y += (e.clientY - p.y) / n;
    p.x = e.clientX; p.y = e.clientY;
    if (n === 2 && start) {
      var s = spread(), r = start.rot + s.a - start.a;
      $('size').value = start.size * s.d / Math.max(start.d, 1);
      $('rot').value = ((r + 540) % 360) - 180;
    }
    draw();
  });
  function lift(e) { delete points[e.pointerId]; start = null; }
  stage.addEventListener('pointerup', lift);
  stage.addEventListener('pointercancel', lift);
  document.addEventListener('visibilitychange', keepAwake);
  window.addEventListener('pagehide', endCamera);
})();
