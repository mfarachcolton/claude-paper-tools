// ==UserScript==
// @name         dblp bridge
// @namespace    farach.dblp-bridge
// @version      1.2
// @description  Lets a local helper (Claude Code) fetch dblp.org pages through this already-verified browser session
// @match        https://dblp.org/*
// @noframes
// @grant        GM_xmlhttpRequest
// @connect      127.0.0.1
// @run-at       document-idle
// ==/UserScript==

(function () {
  'use strict';
  const BROKER = 'http://127.0.0.1:8765';
  const MIN_GAP_MS = 1500; // be polite to dblp between requests
  const FETCH_MS = 45000;  // give up on a page that never arrives, or this tab blocks all others (it holds the lock)

  // Still on the Anubis interstitial: it will redirect to the real page, and we run again there.
  if (/Making sure you(?:'|&#39;|\u2019)re not a bot/i.test(document.title)) return;

  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const gm = (opts) =>
    new Promise((resolve, reject) =>
      GM_xmlhttpRequest({ timeout: 30000, ...opts, onload: resolve, onerror: reject, ontimeout: reject, onabort: reject }));
  // Safari sometimes never settles a request in a background tab, whatever its own timeout says.
  const within = (ms, promise) => Promise.race([promise, sleep(ms).then(() => { throw new Error('no answer in ' + ms + ' ms'); })]);

  const dot = document.createElement('div');
  dot.style.cssText = 'position:fixed;right:6px;bottom:6px;width:9px;height:9px;border-radius:50%;' +
    'z-index:2147483647;pointer-events:none;opacity:.7;background:#999';
  dot.title = 'dblp bridge';
  document.documentElement.appendChild(dot);
  const badge = (state) => { dot.style.background = state === 'ok' ? '#2a9d3a' : state === 'busy' ? '#e0a100' : '#c33'; };

  async function handle(job) {
    let status, body = '', retryAfter = '';
    try {
      if (new URL(job.url).origin !== location.origin) throw new Error('refused: not ' + location.origin);
      const resp = await within(FETCH_MS, fetch(job.url, { credentials: 'same-origin' }));
      body = await within(FETCH_MS, resp.text());
      status = String(resp.status);
      retryAfter = resp.headers.get('Retry-After') || '';
      if (/Making sure you(?:'|&#39;|\u2019)re not a bot/i.test(body.slice(0, 2000))) status = 'challenge';
    } catch (e) {
      status = 'error';
      body = String(e);
    }
    await within(35000, gm({
      method: 'POST',
      url: `${BROKER}/result?id=${encodeURIComponent(job.id)}&status=${status}&retry_after=${encodeURIComponent(retryAfter)}`,
      data: body,
      headers: { 'Content-Type': 'text/plain;charset=utf-8' },
    }));
    if (status === 'challenge') location.reload(); // re-solve Anubis; broker re-queues the job
  }

  async function loop() {
    let backoff = 1000;
    for (;;) {
      let r;
      try {
        r = await within(35000, gm({ method: 'GET', url: BROKER + '/next', timeout: 30000 }));
        badge('ok');
        backoff = 1000;
      } catch (e) {
        badge('down');
        await sleep(backoff);
        backoff = Math.min(backoff * 2, 5000);
        continue;
      }
      if (r.status !== 200) continue; // 204: nothing queued, poll again
      try {
        badge('busy');
        await handle(JSON.parse(r.responseText));
      } catch (e) { /* broker will re-lease the job */ }
      await sleep(MIN_GAP_MS);
    }
  }

  // One polling tab at a time, even if several dblp tabs are open.
  if (navigator.locks) navigator.locks.request('dblp-bridge', loop); else loop();
})();
