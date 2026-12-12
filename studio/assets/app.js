/* PuranOjas Studio - single page app. No internet libraries needed. */
(function () {
  'use strict';

  // ---------- state ----------
  let S = window.SNAPSHOT || {};
  let DB = null, MCP = null, ASSETS = null;
  const WINDSOR = 'Windsor.ai for Social Media';
  const QUERIES = {
    yt_channel: ['youtube', ['channel_title', 'subscriber_count', 'video_count', 'view_count']],
    yt_videos: ['youtube', ['video', 'video_title', 'published_at', 'video_view_count', 'video_like_count', 'video_comment_count', 'videourl'], 'last_30d'],
    yt_daily: ['youtube', ['date', 'views', 'engaged_views', 'estimated_minutes_watched', 'likes'], 'last_30d'],
    ig_account: ['instagram', ['username', 'followers_count', 'media_count']],
    ig_daily: ['instagram', ['date', 'views', 'reach', 'accounts_engaged', 'total_interactions'], 'last_30d'],
    ig_posts: ['instagram', ['date', 'media_id', 'media_caption', 'media_permalink', 'media_views', 'media_reach', 'media_shares', 'media_saved'], 'last_30d'],
    fb_page: ['facebook_organic', ['page_name', 'page_fans', 'page_follows']],
    th_profile: ['threads', ['profile_username', 'profile_followers_count']]
  };
  const LS_KEY = 'puranojas-content-v1';
  let C = window.CONTENT || { posts: [], used_topics: [], goals: {}, checklist: {}, settings: {} };
  let SERVER = false;
  try {
    const local = JSON.parse(localStorage.getItem(LS_KEY) || 'null');
    if (local && local._savedAt && (!C._savedAt || local._savedAt > C._savedAt)) C = local;
  } catch (e) { /* ignore */ }
  C.posts = C.posts || []; C.used_topics = C.used_topics || []; C.goals = C.goals || {};
  C.checklist = C.checklist || {}; C.settings = C.settings || {};

  const STATUSES = ['idea', 'script', 'voice', 'video', 'ready', 'scheduled', 'posted'];
  const TYPES = { reel: 'Reel / Short', story: 'Story poster', long: 'Long video (16:9)', poster: 'Feed poster' };
  const PLATFORMS = ['YouTube Shorts', 'YouTube', 'Instagram Reels', 'Instagram Story', 'Facebook Reels', 'Facebook Story', 'Threads', 'Snapchat Spotlight', 'Snapchat Story'];
  const PAGES = { home: 'Home', dashboard: 'Dashboard', schedule: 'Schedule', editor: 'Content editor', analysis: 'Analysis', growth: 'Growth', monetization: 'Monetization', topics: 'Topics', connections: 'Connections', settings: 'Settings' };

  // ---------- helpers ----------
  const $ = (s, el) => (el || document).querySelector(s);
  const $$ = (s, el) => Array.from((el || document).querySelectorAll(s));
  const esc = (v) => String(v == null ? '' : v).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const num = (v) => +v || 0;
  const fmt = (v) => Math.round(num(v)).toLocaleString('en-IN');
  const fmt1 = (v) => (Math.round(num(v) * 10) / 10).toLocaleString('en-IN');
  const short = (v) => { v = num(v); if (v >= 1e7) return (v / 1e7).toFixed(1).replace(/\.0$/, '') + ' Cr'; if (v >= 1e5) return (v / 1e5).toFixed(1).replace(/\.0$/, '') + ' L'; if (v >= 1e3) return (v / 1e3).toFixed(1).replace(/\.0$/, '') + 'K'; return fmt(v); };
  const safeUrl = (u) => /^https?:\/\//i.test(String(u || '')) ? String(u) : '';
  const first = (k, f) => num(((S[k] || [])[0] || {})[f]);
  const rows = (k) => Array.isArray(S[k]) ? S[k] : [];
  const pad = (n) => String(n).padStart(2, '0');
  const iso = (d) => d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
  const todayIso = () => iso(new Date());
  const pdate = (s) => { const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(s || ''); return m ? new Date(+m[1], +m[2] - 1, +m[3]) : null; };
  const nice = (s) => { const d = pdate(s); return d ? d.toLocaleDateString('en-IN', { day: '2-digit', month: 'short' }) : '—'; };
  const statusPill = (s) => `<span class="pill s-${esc(s || 'idea')}">${esc(s || 'idea')}</span>`;
  const uid = () => 'p-' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
  const cleanTitle = (t) => String(t || '').replace(/\s#\S.*$/, '').trim();
  function toast(msg, ms) { const t = $('#toast'); t.textContent = msg; t.hidden = false; clearTimeout(toast._t); toast._t = setTimeout(() => { t.hidden = true; }, ms || 2600); }

  // ---------- saving ----------
  async function persist(msg) {
    C._savedAt = new Date().toISOString();
    try { localStorage.setItem(LS_KEY, JSON.stringify(C)); } catch (e) { /* ignore */ }
    if (DB) {
      try { await DB.doc('studio/content').set(JSON.parse(JSON.stringify(C))); toast(msg || 'Saved'); }
      catch (e) { toast('Saved in this browser only (' + (e.message || e) + ')', 4000); }
    } else if (SERVER) {
      try {
        const r = await fetch('/api/save', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(C) });
        const j = await r.json();
        if (!j.ok) throw new Error(j.error || 'save failed');
        toast(msg || 'Saved');
      } catch (e) { toast('Saved in this browser only (server error: ' + e.message + ')', 4000); }
    } else toast((msg || 'Saved') + ' in this browser only.', 3000);
  }

  // ---------- charts (plain SVG) ----------
  function lineChart(el, data, series, opts) {
    opts = opts || {};
    const W = Math.max(300, el.clientWidth || 600), H = opts.h || 230, m = { t: 12, r: 18, b: 28, l: 48 };
    if (!data.length) { el.innerHTML = '<p class="muted">No data yet.</p>'; return; }
    const max = Math.max(1, ...data.flatMap((d) => series.map((s) => num(d[s.key]))));
    const x = (i) => m.l + (data.length === 1 ? (W - m.l - m.r) / 2 : i * (W - m.l - m.r) / (data.length - 1));
    const y = (v) => H - m.b - (num(v) / max) * (H - m.t - m.b);
    let g = '';
    for (let i = 0; i <= 4; i++) { const v = max * i / 4, yy = y(v); g += `<line x1="${m.l}" x2="${W - m.r}" y1="${yy}" y2="${yy}" stroke="#33285a"/><text x="${m.l - 6}" y="${yy + 4}" text-anchor="end">${short(v)}</text>`; }
    const step = Math.max(1, Math.ceil(data.length / Math.max(2, Math.floor(W / 90))));
    data.forEach((d, i) => { if (i % step === 0 || i === data.length - 1) { const anchor = i === 0 ? 'start' : (i === data.length - 1 ? 'end' : 'middle'); g += `<text x="${x(i)}" y="${H - 8}" text-anchor="${anchor}">${esc(opts.xlabel ? opts.xlabel(d) : nice(d.date))}</text>`; } });
    series.forEach((s) => {
      const p = data.map((d, i) => (i ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(d[s.key]).toFixed(1)).join(' ');
      g += `<path d="${p}" fill="none" stroke="${s.color}" stroke-width="2.2" stroke-linejoin="round"/>`;
      if (data.length < 40) data.forEach((d, i) => { g += `<circle cx="${x(i)}" cy="${y(d[s.key])}" r="2.6" fill="${s.color}"/>`; });
    });
    const legend = series.length > 1 ? `<div class="legend">${series.map((s) => `<span><i style="background:${s.color}"></i>${esc(s.label)}</span>`).join('')}</div>` : '';
    el.innerHTML = legend + `<div class="chart"><svg viewBox="0 0 ${W} ${H}" height="${H}" role="img" aria-label="${esc(opts.aria || 'Line chart')}">${g}<line class="cur" y1="${m.t}" y2="${H - m.b}" stroke="#e4af5a" opacity="0"/><rect x="${m.l}" y="${m.t}" width="${W - m.l - m.r}" height="${H - m.t - m.b}" fill="transparent"/></svg><div class="tip" hidden></div></div>`;
    const svg = $('svg', el), tip = $('.tip', el), cur = $('.cur', el), rect = $('rect', svg);
    rect.addEventListener('pointermove', (ev) => {
      const b = svg.getBoundingClientRect(); const px = (ev.clientX - b.left) * W / b.width;
      let i = data.length === 1 ? 0 : Math.round((px - m.l) / ((W - m.l - m.r) / (data.length - 1))); i = Math.max(0, Math.min(data.length - 1, i));
      const d = data[i]; cur.setAttribute('x1', x(i)); cur.setAttribute('x2', x(i)); cur.setAttribute('opacity', '.6');
      tip.hidden = false; tip.textContent = (opts.xlabel ? opts.xlabel(d) : nice(d.date)) + ' · ' + series.map((s) => s.label + ' ' + fmt(d[s.key])).join(' · ');
      const left = Math.min(Math.max(0, x(i) * b.width / W - 90), b.width - 230); tip.style.left = left + 'px'; tip.style.top = '0px';
    });
    rect.addEventListener('pointerleave', () => { tip.hidden = true; cur.setAttribute('opacity', '0'); });
  }

  function barList(items, valueKey, labelFn, color) {
    const max = Math.max(1, ...items.map((i) => num(i[valueKey])));
    return items.map((i) => `<div class="meter"><div class="row"><span class="grow ell">${labelFn(i)}</span><b>${fmt(i[valueKey])}</b></div><div class="bar"><i style="width:${Math.max(1, num(i[valueKey]) / max * 100)}%;${color ? 'background:' + color : ''}"></i></div></div>`).join('');
  }

  // ---------- derived numbers ----------
  function totals() {
    const igDaily = rows('ig_daily');
    const ytDaily = rows('yt_daily');
    return {
      ytSubs: first('yt_channel', 'subscriber_count'),
      ytViews: first('yt_channel', 'view_count'),
      ytVideos: first('yt_channel', 'video_count'),
      igFollowers: first('ig_account', 'followers_count'),
      fbFollows: first('fb_page', 'page_follows'),
      thFollowers: first('th_profile', 'profile_followers_count'),
      igViews30: igDaily.reduce((s, r) => s + num(r.views), 0),
      igReach30: igDaily.reduce((s, r) => s + num(r.reach), 0),
      igInter30: igDaily.reduce((s, r) => s + num(r.total_interactions), 0),
      ytViews30: ytDaily.reduce((s, r) => s + num(r.views), 0),
      ytHours30: ytDaily.reduce((s, r) => s + num(r.estimated_minutes_watched), 0) / 60
    };
  }
  const sortedPosts = () => C.posts.slice().sort((a, b) => ((a.date || '9') + (a.time || '')).localeCompare((b.date || '9') + (b.time || '')));

  // ---------- pages ----------
  const R = {};

  R.home = function (v) {
    const T = totals(), today = todayIso();
    const todays = sortedPosts().filter((p) => p.date === today);
    const upcoming = sortedPosts().filter((p) => p.date > today && p.status !== 'posted').slice(0, 6);
    const reelsToday = todays.filter((p) => p.type === 'reel').length, storiesToday = todays.filter((p) => p.type === 'story').length;
    const st = C.settings;
    const counts = STATUSES.map((s) => ({ s, n: C.posts.filter((p) => (p.status || 'idea') === s).length }));
    v.innerHTML = `
      <div class="hero"><h2>Namaste, ${esc(st.owner || 'Bhushan')} 🙏</h2>
      <p>Ancient Stories. Eternal Wisdom. Today's target is ${num(st.reels_per_day) || 3} reels and ${num(st.stories_per_day) || 2} story posters. Planned for today: ${reelsToday} of ${num(st.reels_per_day) || 3} reels, ${storiesToday} of ${num(st.stories_per_day) || 2} stories.</p></div>
      <div class="grid">
        ${kpi('YouTube subscribers', T.ytSubs, 'of 1,000 needed for ads')}
        ${kpi('Instagram followers', T.igFollowers, 'total now')}
        ${kpi('Instagram views', T.igViews30, 'last 30 days')}
        ${kpi('Posts in pipeline', C.posts.filter((p) => p.status !== 'posted').length, 'not yet posted')}
      </div>
      <div class="grid2">
        <div class="card"><h3>Today · ${nice(today)}</h3><p class="sub">What goes out today.</p>${todays.length ? todays.map(listItem).join('') : '<p class="muted">Nothing planned today. Click "+ New post" to add one.</p>'}</div>
        <div class="card"><h3>Coming up</h3><p class="sub">Next posts that aren't out yet.</p>${upcoming.length ? upcoming.map(listItem).join('') : '<p class="muted">Nothing scheduled ahead.</p>'}</div>
      </div>
      <div class="card"><h3>Pipeline</h3><p class="sub">Every post by stage: idea → script → voice → video → ready → scheduled → posted.</p>
        <div class="grid">${counts.map((c) => `<div><div class="muted small">${statusPill(c.s)}</div><div class="kpi"><div class="val">${c.n}</div></div></div>`).join('')}</div></div>`;
    bindItems(v);
  };

  function kpi(lab, val, foot) { return `<div class="card kpi"><div class="lab">${esc(lab)}</div><div class="val">${fmt(val)}</div><div class="foot">${esc(foot || '')}</div></div>`; }
  function listItem(p) {
    return `<div class="list-item" data-id="${esc(p.id)}" style="cursor:pointer"><div class="when">${nice(p.date)} ${esc(p.time || '')}</div><div class="grow"><div class="ell">${esc(p.title || '(untitled)')}</div><div class="plats">${(p.platforms || []).map((x) => logo(x, upOf(p, x))).join('')}</div></div>${statusPill(p.status)}</div>`;
  }
  function bindItems(v) { $$('[data-id]', v).forEach((el) => el.addEventListener('click', () => openEditor(el.dataset.id))); }

  R.dashboard = function (v) {
    const T = totals();
    const vids = rows('yt_videos').slice().sort((a, b) => num(b.video_view_count) - num(a.video_view_count));
    const reels = rows('ig_posts').slice().sort((a, b) => num(b.media_views) - num(a.media_views));
    v.innerHTML = `
      <div class="grid">
        ${kpi('YouTube subscribers', T.ytSubs, 'total now')}
        ${kpi('YouTube channel views', T.ytViews, 'all time')}
        ${kpi('Instagram followers', T.igFollowers, 'total now')}
        ${kpi('Instagram views', T.igViews30, 'last 30 days')}
        ${kpi('Facebook page follows', T.fbFollows, 'total now')}
        ${kpi('Threads followers', T.thFollowers, 'total now')}
      </div>
      <div class="card"><h3>Instagram daily views and reach</h3><p class="sub">Last 30 days. Point at a day for values.</p><div id="c-ig"></div></div>
      <div class="grid2">
        <div class="card"><h3>YouTube Shorts</h3><p class="sub">Published in the last 30 days, lifetime counts.</p><div class="tw"><table><thead><tr><th>Title</th><th class="n">Views</th><th class="n">Likes</th></tr></thead><tbody>
          ${vids.map((r) => `<tr><td>${safeUrl(r.videourl) ? `<a href="${esc(safeUrl(r.videourl))}" target="_blank" rel="noopener">${esc(cleanTitle(r.video_title))}</a>` : esc(cleanTitle(r.video_title))}</td><td class="n">${fmt(r.video_view_count)}</td><td class="n">${fmt(r.video_like_count)}</td></tr>`).join('') || '<tr><td colspan="3" class="muted">No videos in the last 30 days.</td></tr>'}
        </tbody></table></div></div>
        <div class="card"><h3>Instagram Reels</h3><p class="sub">Published in the last 30 days.</p><div class="tw"><table><thead><tr><th>Reel</th><th class="n">Views</th><th class="n">Reach</th><th class="n">Shares</th><th class="n">Saves</th></tr></thead><tbody>
          ${reels.map((r) => { const t = String(r.media_caption || '').split('\n')[0].slice(0, 70); const u = safeUrl(r.media_permalink); return `<tr><td>${u ? `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(t)}</a>` : esc(t)}</td><td class="n">${fmt(r.media_views)}</td><td class="n">${fmt(r.media_reach)}</td><td class="n">${fmt(r.media_shares)}</td><td class="n">${fmt(r.media_saved)}</td></tr>`; }).join('') || '<tr><td colspan="5" class="muted">No reels in the last 30 days.</td></tr>'}
        </tbody></table></div></div>
      </div>`;
    lineChart($('#c-ig', v), rows('ig_daily'), [{ key: 'views', label: 'Views', color: '#e4af5a' }, { key: 'reach', label: 'Reach', color: '#6f8bd8' }], { aria: 'Instagram daily views and reach' });
  };

  // ----- schedule -----
  let calMonth = null;
  R.schedule = function (v) {
    const now = new Date();
    if (!calMonth) calMonth = new Date(now.getFullYear(), now.getMonth(), 1);
    const y = calMonth.getFullYear(), mo = calMonth.getMonth();
    const start = new Date(y, mo, 1); const offset = (start.getDay() + 6) % 7; // Monday first
    const gridStart = new Date(y, mo, 1 - offset);
    const byDate = {}; C.posts.forEach((p) => { (byDate[p.date] = byDate[p.date] || []).push(p); });
    Object.values(byDate).forEach((a) => a.sort((p, q) => (p.time || '').localeCompare(q.time || '')));
    const st = C.settings, rpd = num(st.reels_per_day) || 3, spd = num(st.stories_per_day) || 2;
    let cells = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].map((d) => `<div class="dow">${d}</div>`).join('');
    for (let i = 0; i < 42; i++) {
      const d = new Date(gridStart.getFullYear(), gridStart.getMonth(), gridStart.getDate() + i); const k = iso(d);
      const ps = byDate[k] || []; const r = ps.filter((p) => p.type === 'reel').length, s = ps.filter((p) => p.type === 'story').length;
      const cls = ['day', d.getMonth() !== mo ? 'other' : '', k === todayIso() ? 'today' : ''].join(' ');
      const fillCls = r >= rpd && s >= spd ? 'ok' : (r || s ? 'warn' : 'muted');
      cells += `<div class="${cls}" data-date="${k}"><div class="dn"><span>${d.getDate()}</span><span class="fill ${fillCls}" title="Reels ${r}/${rpd} · Stories ${s}/${spd}">${r}/${rpd} · ${s}/${spd}</span></div>
        ${ps.slice(0, 5).map((p) => `<div class="chip t-${esc(p.type)} st-${esc(p.status)}" data-id="${esc(p.id)}" title="${esc((p.time || '') + ' ' + p.title)}">${(p.platforms || []).length && (p.platforms || []).every((x) => upOf(p, x) === 'uploaded') ? '<b class="ok">✓</b> ' : ((p.platforms || []).some((x) => upOf(p, x) === 'scheduled') ? '<b class="warn">⏱</b> ' : '')}${esc(p.time || '')} ${esc(p.title || '(untitled)')}</div>`).join('')}
        ${ps.length > 5 ? `<div class="muted small">+${ps.length - 5} more</div>` : ''}</div>`;
    }
    const monthPosts = sortedPosts().filter((p) => (p.date || '').startsWith(y + '-' + pad(mo + 1)));
    v.innerHTML = `
      <div class="card">
        <div class="cal-head"><button class="btn ghost small" id="prev">‹</button><h3>${calMonth.toLocaleDateString('en-IN', { month: 'long', year: 'numeric' })}</h3><button class="btn ghost small" id="today">Today</button><button class="btn ghost small" id="next">›</button></div>
        <p class="sub">Click a day to add a post, or a post to edit it. The corner shows reels / stories planned against your daily target (${rpd} reels, ${spd} stories).</p>
        <div class="cal">${cells}</div>
      </div>
      <div class="card"><h3>This month as a list</h3><p class="sub">${monthPosts.length} posts.</p>${monthPosts.map(listItem).join('') || '<p class="muted">Nothing this month yet.</p>'}</div>
      <div class="card"><h3>Best posting times (India)</h3><p class="sub">Starting slots. Your Analysis page will show what works best for your audience once more posts are live.</p>
        <table><thead><tr><th>Content</th><th>Slot</th></tr></thead><tbody>
        <tr><td>Reels / Shorts</td><td>7:30 PM weekdays · 8:30 PM Saturday · 1:00 PM second slot · 7:30 AM test slot</td></tr>
        <tr><td>Story posters</td><td>8:30 AM and 8:30 PM</td></tr>
        <tr><td>Long YouTube video</td><td>Saturday or Sunday, 10–11 AM</td></tr></tbody></table></div>`;
    $('#prev', v).onclick = () => { calMonth = new Date(y, mo - 1, 1); render(); };
    $('#next', v).onclick = () => { calMonth = new Date(y, mo + 1, 1); render(); };
    $('#today', v).onclick = () => { calMonth = new Date(now.getFullYear(), now.getMonth(), 1); render(); };
    $$('.day', v).forEach((el) => el.addEventListener('click', (ev) => { if (ev.target.closest('.chip')) return; openEditor(null, { date: el.dataset.date }); }));
    $$('.chip', v).forEach((el) => el.addEventListener('click', (ev) => { ev.stopPropagation(); openEditor(el.dataset.id); }));
    $$('.list-item', v).forEach((el) => el.addEventListener('click', () => openEditor(el.dataset.id)));
  };

  // ----- editor list -----
  let edFilter = { q: '', status: '', type: '', view: 'cards', when: 'upcoming' };
  const PLAT_META = {
    'YouTube Shorts': ['YT', '#ff3b3b', 'Shorts'], 'YouTube': ['YT', '#ff3b3b', 'Long'],
    'Instagram Reels': ['IG', '#d6249f', 'Reels'], 'Instagram Story': ['IG', '#d6249f', 'Story'],
    'Facebook Reels': ['FB', '#1877f2', 'Reels'], 'Facebook Story': ['FB', '#1877f2', 'Story'],
    'Threads': ['TH', '#9aa0a6', 'Post'], 'Snapchat Spotlight': ['SC', '#f7d417', 'Spotlight'], 'Snapchat Story': ['SC', '#f7d417', 'Story']
  };
  const UP = { none: ['○', 'Not started', 'muted'], scheduled: ['⏱', 'Scheduled, waiting to upload', 'warn'], uploaded: ['✓', 'Uploaded', 'ok'], failed: ['✕', 'Upload failed', 'bad'] };
  const upOf = (p, pl) => (p.upload && p.upload[pl]) || (p.status === 'posted' ? 'uploaded' : (p.status === 'scheduled' ? 'scheduled' : 'none'));
  function logo(pl, st, big) {
    const m = PLAT_META[pl] || [pl.slice(0, 2).toUpperCase(), '#888', ''], u = UP[st || 'none'];
    return `<span class="plat ${big ? 'big' : ''}" title="${esc(pl)}: ${esc(u[1])}"><span class="plogo" style="background:${m[1]}">${esc(m[0])}</span>${big ? `<span class="pname">${esc(pl)}</span>` : ''}<span class="pst ${u[2]}">${u[0]}</span></span>`;
  }
  const mediaUrl = (p) => p._localUrl || (p.media && p.media.url) || '';
  const mediaIsVideo = (p) => p._localUrl ? p._localType === 'video' : !!(p.media && /^video\//.test(p.media.type || ''));
  const coverUrl = (p) => (p.cover && p.cover.url) || p._localCover || '';
  function thumbTag(p) { const c = coverUrl(p); return c ? `<img src="${esc(c)}" alt="">` : mediaTag(p, false); }
  function mediaTag(p, controls) {
    const u = mediaUrl(p);
    if (!u) return `<div class="pv-empty"><span>${p.type === 'story' || p.type === 'poster' ? '🖼' : '▶'}</span><small>No preview yet</small></div>`;
    return mediaIsVideo(p) ? `<video src="${esc(u)}" ${controls ? 'controls' : 'muted'} playsinline preload="metadata"></video>` : `<img src="${esc(u)}" alt="">`;
  }

  R.editor = function (v) {
    const today = todayIso();
    const base = sortedPosts().filter((p) => (!edFilter.status || p.status === edFilter.status) && (!edFilter.type || p.type === edFilter.type) && (!edFilter.q || JSON.stringify(p).toLowerCase().includes(edFilter.q.toLowerCase())));
    const isPast = (p) => !!p.date && p.date < today;
    const pastCount = base.filter(isPast).length;
    let list = base.filter((p) => edFilter.when === 'all' || (edFilter.when === 'past' ? isPast(p) : !isPast(p)));
    if (edFilter.when === 'past') list = list.slice().reverse();
    const dayLabel = (k) => {
      const d = pdate(k); if (!d) return { main: 'No date', sub: '' };
      const diff = Math.round((d - pdate(today)) / 864e5);
      const rel = diff === 0 ? 'Today' : diff === 1 ? 'Tomorrow' : diff === -1 ? 'Yesterday' : (diff > 0 ? 'In ' + diff + ' days' : Math.abs(diff) + ' days ago');
      return { main: d.toLocaleDateString('en-IN', { weekday: 'long' }), sub: d.toLocaleDateString('en-IN', { day: 'numeric', month: 'long', year: 'numeric' }), rel, today: diff === 0, past: diff < 0 };
    };
    const card = (p) => {
      const pl = p.platforms || [];
      const done = pl.filter((x) => upOf(p, x) === 'uploaded').length;
      return `<div class="pcard">
        <button type="button" class="pthumb pview ${p.type === 'long' ? 'wide' : ''}" data-id="${esc(p.id)}" title="Open full preview">${thumbTag(p)}<span class="ptype">${esc(TYPES[p.type] || p.type || '')}</span>${mediaIsVideo(p) ? '<span class="pplay">▶</span>' : ''}<span class="pzoom">⤢ View</span></button>
        <div class="pbody">
          <div class="ptitle">${esc(p.title || '(untitled)')}</div>
          <div class="pwhen">📅 ${nice(p.date)} · ${esc(p.time || '--:--')} IST ${statusPill(p.status)}</div>
          <div class="plats">${pl.map((x) => logo(x, upOf(p, x))).join('') || '<span class="muted small">No platforms</span>'}</div>
          <div class="muted small">${pl.length ? `${done} of ${pl.length} uploaded` : ''}${p.ai_label ? ' · AI label on' : ' · <span class="bad">AI label off</span>'}</div>
        </div>
        <div class="pfoot"><button class="btn small ed" data-id="${esc(p.id)}">✎ Edit & schedule</button></div>
      </div>`;
    };
    const groups = []; list.forEach((p) => { const k = p.date || ''; const g = groups[groups.length - 1]; if (g && g.k === k) g.items.push(p); else groups.push({ k, items: [p] }); });
    const st = C.settings, rpd = num(st.reels_per_day) || 3, spd = num(st.stories_per_day) || 2;
    const cards = groups.map((g) => {
      const L = dayLabel(g.k), r = g.items.filter((p) => p.type === 'reel').length, sN = g.items.filter((p) => p.type === 'story').length;
      return `<section class="dgroup ${L.today ? 'is-today' : ''} ${L.past ? 'is-past' : ''}">
        <div class="dhead"><div class="dbig">${L.sub ? esc(String(pdate(g.k).getDate())) : '—'}</div><div class="grow"><div class="dname">${esc(L.main)}${L.rel ? ` <span class="drel">${esc(L.rel)}</span>` : ''}</div><div class="muted small">${esc(L.sub)}</div></div>
          <div class="dcount"><span class="${r >= rpd ? 'ok' : 'warn'}">${r}/${rpd} reels</span> · <span class="${sN >= spd ? 'ok' : 'warn'}">${sN}/${spd} stories</span></div>
          <button class="btn small ghost addday" data-date="${esc(g.k)}">+ Add</button></div>
        <div class="pgrid">${g.items.map(card).join('')}</div></section>`;
    }).join('');
    const table = `<div class="card tw"><table><thead><tr><th>When</th><th>Title</th><th>Uploads</th><th>Stage</th><th></th></tr></thead><tbody>
      ${list.map((p) => `<tr><td class="when">${nice(p.date)} ${esc(p.time || '')}</td><td>${esc(p.title || '(untitled)')}</td><td><div class="plats">${(p.platforms || []).map((x) => logo(x, upOf(p, x))).join('')}</div></td>
        <td><select class="st" data-id="${esc(p.id)}">${STATUSES.map((s) => `<option ${p.status === s ? 'selected' : ''}>${s}</option>`).join('')}</select></td>
        <td><button class="btn small ghost ed" data-id="${esc(p.id)}">Edit</button></td></tr>`).join('') || '<tr><td colspan="5" class="muted">No posts match.</td></tr>'}
      </tbody></table></div>`;
    v.innerHTML = `
      <div class="card">
        <div class="filters">
          <input id="f-q" placeholder="Search title, caption, tags…" value="${esc(edFilter.q)}">
          <select id="f-status"><option value="">All stages</option>${STATUSES.map((s) => `<option ${edFilter.status === s ? 'selected' : ''}>${s}</option>`).join('')}</select>
          <select id="f-type"><option value="">All types</option>${Object.entries(TYPES).map(([k, t]) => `<option value="${k}" ${edFilter.type === k ? 'selected' : ''}>${t}</option>`).join('')}</select>
          <select id="f-when"><option value="upcoming" ${edFilter.when === 'upcoming' ? 'selected' : ''}>Today & upcoming</option><option value="past" ${edFilter.when === 'past' ? 'selected' : ''}>Past days</option><option value="all" ${edFilter.when === 'all' ? 'selected' : ''}>All dates</option></select>
          <span class="seg"><button class="${edFilter.view === 'cards' ? 'on' : ''}" data-view="cards">Previews</button><button class="${edFilter.view === 'table' ? 'on' : ''}" data-view="table">Table</button></span>
          <span class="muted small">${list.length} of ${C.posts.length}</span>
        </div>
        <div class="legend-up">${Object.values(UP).map((u) => `<span><b class="${u[2]}">${u[0]}</b> ${u[1]}</span>`).join('')}</div>
      </div>
      ${edFilter.view === 'cards' ? (cards || `<div class="card muted">${edFilter.when === 'upcoming' ? 'Nothing planned from today on. Click "+ New post" to add one.' : 'No posts match.'}</div>`) : table}
      ${edFilter.when === 'upcoming' && pastCount ? `<button class="btn ghost showpast" id="show-past">▾ Show ${pastCount} post${pastCount > 1 ? 's' : ''} from past days</button>` : ''}
      ${edFilter.when !== 'upcoming' ? `<button class="btn ghost showpast" id="hide-past">▴ Back to today & upcoming</button>` : ''}`;
    const q = $('#f-q', v); q.oninput = () => { edFilter.q = q.value; clearTimeout(q._t); q._t = setTimeout(() => { render(); const n = $('#f-q'); n.focus(); n.setSelectionRange(n.value.length, n.value.length); }, 250); };
    $('#f-status', v).onchange = (e) => { edFilter.status = e.target.value; render(); };
    $('#f-type', v).onchange = (e) => { edFilter.type = e.target.value; render(); };
    $('#f-when', v).onchange = (e) => { edFilter.when = e.target.value; render(); };
    const sp = $('#show-past', v); if (sp) sp.onclick = () => { edFilter.when = 'all'; render(); };
    const hp = $('#hide-past', v); if (hp) hp.onclick = () => { edFilter.when = 'upcoming'; render(); window.scrollTo(0, 0); };
    $$('.addday', v).forEach((b) => b.onclick = () => openEditor(null, { date: b.dataset.date || todayIso() }));
    $$('.seg button', v).forEach((b) => b.onclick = () => { edFilter.view = b.dataset.view; render(); });
    $$('.ed', v).forEach((b) => b.onclick = () => openEditor(b.dataset.id));
    const order = list.map((p) => p.id);
    $$('.pview', v).forEach((b) => b.onclick = () => openViewer(b.dataset.id, order));
    $$('.st', v).forEach((s) => s.onchange = () => { const p = C.posts.find((x) => x.id === s.dataset.id); if (p) { p.status = s.value; persist('Stage updated'); } });
  };

  // ----- full preview viewer -----
  function openViewer(id, order) {
    const p = C.posts.find((x) => x.id === id); if (!p) return;
    order = order && order.length ? order : sortedPosts().map((x) => x.id);
    const idx = order.indexOf(id);
    const vw = $('#viewer'); $('#post-form').hidden = true; vw.hidden = false;
    $('#modal-title').textContent = 'Preview';
    const d = pdate(p.date);
    let countdown = '';
    if (d && p.time) { const [hh, mm] = p.time.split(':').map(Number); const diff = new Date(d.getFullYear(), d.getMonth(), d.getDate(), hh, mm) - new Date(); if (diff > 0) { const h = Math.floor(diff / 36e5), dd = Math.floor(h / 24); countdown = 'Goes out in ' + (dd ? dd + ' day' + (dd > 1 ? 's ' : ' ') : '') + (h % 24) + ' h'; } else countdown = 'Time has passed'; }
    const block = (label, text, mono) => text ? `<div class="vb"><div class="vb-h"><span>${esc(label)}</span><button type="button" class="btn small ghost cp" data-t="${esc(text)}">Copy</button></div><div class="vb-t ${mono ? 'mono' : ''}">${esc(text)}</div></div>` : '';
    const tagChips = String(p.tags || '').split(',').map((t) => t.trim()).filter(Boolean);
    const vid = mediaUrl(p) && mediaIsVideo(p) ? mediaUrl(p) : '';
    const img = coverUrl(p) || (mediaUrl(p) && !mediaIsVideo(p) ? mediaUrl(p) : '');
    const wide = p.type === 'long';
    vw.innerHTML = `
      <div class="vw">
        <div class="vw-media">
          ${vid ? `<div class="vm-box ${wide ? 'wide' : ''}"><div class="vm-lab">Video</div><video src="${esc(vid)}" controls playsinline preload="metadata" ${img ? `poster="${esc(img)}"` : ''}></video></div>` : ''}
          ${img ? `<div class="vm-box ${wide && !vid ? 'wide' : ''} ${vid ? 'small' : ''}"><div class="vm-lab">${p.type === 'story' ? 'Story poster' : 'Poster / thumbnail'}</div><img src="${esc(img)}" alt=""></div>` : ''}
          ${!vid && !img ? `<div class="vm-box ${wide ? 'wide' : ''}"><div class="pv-empty"><span>▶</span><small>No video or poster yet. Open Edit to upload.</small></div></div>` : ''}
          ${p.file ? `<div class="muted small">File: ${esc(p.file)}</div>` : ''}
        </div>
        <div class="vw-info">
          <div class="vw-title">${esc(p.title || '(untitled)')}</div>
          <div class="vw-meta">${statusPill(p.status)} <span class="pill s-idea">${esc(TYPES[p.type] || p.type || '')}</span> ${p.ai_label ? '<span class="pill s-posted">AI label on</span>' : '<span class="pill" style="background:#e3646a33;color:var(--bad)">AI label off</span>'}</div>
          <div class="vw-sched"><div class="dbig">${d ? d.getDate() : '—'}</div><div><b>${d ? esc(d.toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })) : 'No date'}</b><div class="muted small">${esc(p.time || '--:--')} IST · ${esc(countdown)}</div></div></div>
          <div class="vb"><div class="vb-h"><span>Upload status</span></div><div class="up-list">${(p.platforms || []).map((pl) => `<div class="up-row">${logo(pl, upOf(p, pl), true)}<span class="muted small">${esc(UP[upOf(p, pl)][1])}</span></div>`).join('') || '<span class="muted small">No platforms picked.</span>'}</div></div>
          ${p.topic ? `<div class="vb"><div class="vb-h"><span>Topic</span></div><div class="vb-t">${esc(p.topic)}</div></div>` : ''}
          ${block('YouTube title', p.yt_title)}
          ${block('YouTube description', p.yt_description)}
          ${block('Instagram / Facebook caption', p.caption)}
          ${block('Hashtags', p.hashtags)}
          ${tagChips.length ? `<div class="vb"><div class="vb-h"><span>YouTube tags (${tagChips.length} · ${String(p.tags).length}/500 characters)</span><button type="button" class="btn small ghost cp" data-t="${esc(p.tags)}">Copy</button></div><div class="chips">${tagChips.map((t) => `<span>${esc(t)}</span>`).join('')}</div></div>` : ''}
          ${block('Notes', p.notes)}
        </div>
      </div>
      <div class="form-actions vw-foot">
        <button type="button" class="btn ghost" id="vw-prev" ${idx <= 0 ? 'disabled' : ''}>‹ Previous</button>
        <button type="button" class="btn ghost" id="vw-next" ${idx < 0 || idx >= order.length - 1 ? 'disabled' : ''}>Next ›</button>
        <span class="grow"></span>
        <button type="button" class="btn ghost" id="vw-close">Close</button>
        <button type="button" class="btn" id="vw-edit">✎ Edit & schedule</button>
      </div>`;
    $$('.cp', vw).forEach((b) => b.onclick = async () => { try { await navigator.clipboard.writeText(b.dataset.t); b.textContent = 'Copied ✓'; } catch (e) { b.textContent = 'Select & copy'; } setTimeout(() => { b.textContent = 'Copy'; }, 1600); });
    $('#vw-close', vw).onclick = closeModal;
    $('#vw-edit', vw).onclick = () => openEditor(p.id);
    $('#vw-prev', vw).onclick = () => idx > 0 && openViewer(order[idx - 1], order);
    $('#vw-next', vw).onclick = () => idx < order.length - 1 && openViewer(order[idx + 1], order);
    $('#modal').hidden = false; $('#modal').scrollTop = 0;
  }

  // ----- post editor modal: preview on top, schedule + edit below -----
  function openEditor(id, preset) {
    const orig = id ? C.posts.find((x) => x.id === id) : null;
    if (id && !orig) return;
    const p = orig ? JSON.parse(JSON.stringify(orig)) : Object.assign({ id: uid(), title: '', type: 'reel', date: todayIso(), time: '19:30', status: 'idea', platforms: ['YouTube Shorts', 'Instagram Reels', 'Facebook Reels', 'Threads'], ai_label: true, upload: {} }, preset || {});
    if (orig && orig._localUrl) { p._localUrl = orig._localUrl; p._localType = orig._localType; }
    if (orig && orig._localCover) p._localCover = orig._localCover;
    p.upload = p.upload || {};
    const isNew = !orig;
    $('#viewer').hidden = true; $('#post-form').hidden = false;
    $('#modal-title').textContent = isNew ? 'New post' : 'Edit post';
    const f = $('#post-form');
    const field = (name, label, type, extra) => `<label class="f ${extra && extra.full ? 'full' : ''}">${label}<input name="${name}" type="${type || 'text'}" value="${esc(p[name] || '')}" ${extra && extra.max ? `maxlength="${extra.max}"` : ''}>${extra && extra.max ? `<span class="count" data-for="${name}"></span>` : ''}</label>`;
    const area = (name, label, max, rowsN) => `<label class="f full">${label}<textarea name="${name}" rows="${rowsN || 4}" ${max ? `maxlength="${max}"` : ''}>${esc(p[name] || '')}</textarea>${max ? `<span class="count" data-for="${name}"></span>` : ''}</label>`;
    f.innerHTML = `
      <div class="pv full">
        <div class="pv-left">
          <div class="pv-media ${p.type === 'long' ? 'wide' : ''}" id="pv-media">${mediaTag(p, true)}</div>
          <div class="pv-upl">
            <label class="btn small">⬆ Upload video<input type="file" id="pv-file" accept="video/*,image/*" hidden></label>
            ${mediaUrl(p) ? '<button type="button" class="btn small ghost" id="pv-clear">Remove</button>' : ''}
          </div>
          <div class="cov-row"><div class="cov-thumb" id="cov-thumb">${coverUrl(p) ? `<img src="${esc(coverUrl(p))}" alt="">` : '<span class="muted small">No cover</span>'}</div>
            <div><label class="btn small ghost">🖼 Upload cover / poster<input type="file" id="cov-file" accept="image/*" hidden></label><div class="muted small" id="cov-note">${p.cover && p.cover.name ? '<span class="ok">✓ ' + esc(p.cover.name) + '</span>' : 'Shown on the card and as video thumbnail'}</div></div></div>
          <div class="muted small" id="pv-note">${p.media && p.media.name ? 'Saved: ' + esc(p.media.name) : (p._localUrl ? 'Preview only, not saved (file over 32 MB). Upload the poster to keep a preview.' : 'Image or video up to 32 MB is saved with the post.')}</div>
        </div>
        <div class="pv-right">
          <div class="pv-acct"><span class="logo sm">ॐ</span><b>puranojas</b><span class="muted small">· preview</span></div>
          <div class="pv-title" id="pv-title"></div>
          <div class="pv-cap" id="pv-cap"></div>
          <div class="pv-sched">
            <div class="muted small">Schedule (IST)</div>
            <div class="pv-dt"><input name="date" type="date" value="${esc(p.date || '')}"><input name="time" type="time" value="${esc(p.time || '')}"></div>
            <div class="muted small" id="pv-count"></div>
          </div>
          <div class="muted small" style="margin-top:10px">Upload status on each platform</div>
          <div class="up-list" id="up-list"></div>
        </div>
      </div>
      <div class="full sec-h">Post details</div>
      ${field('title', 'Working title', 'text', { full: true })}
      <label class="f">Type<select name="type">${Object.entries(TYPES).map(([k, t]) => `<option value="${k}" ${p.type === k ? 'selected' : ''}>${t}</option>`).join('')}</select></label>
      <label class="f">Stage<select name="status">${STATUSES.map((s) => `<option ${p.status === s ? 'selected' : ''}>${s}</option>`).join('')}</select></label>
      <div class="f full"><span class="muted small">Platforms</span><div class="checks">${PLATFORMS.map((pl) => `<label><input type="checkbox" name="pf" value="${esc(pl)}" ${(p.platforms || []).includes(pl) ? 'checked' : ''}>${logo(pl, null)}${esc(pl)}</label>`).join('')}</div></div>
      ${field('topic', 'Topic (never repeat)', 'text', { full: true })}
      ${field('file', 'Video / poster file name', 'text', { full: true })}
      ${field('yt_title', 'YouTube title (max 100)', 'text', { full: true, max: 100 })}
      ${area('yt_description', 'YouTube description (5 hashtags at the end)', 5000, 6)}
      ${area('caption', 'Instagram / Facebook caption', 2200, 5)}
      ${field('hashtags', 'Hashtags', 'text', { full: true })}
      ${area('tags', 'YouTube tags, comma separated (max 500 characters)', 500, 3)}
      ${area('notes', 'Notes', 0, 3)}
      <div class="f full checks"><label><input type="checkbox" name="ai_label" ${p.ai_label ? 'checked' : ''}> AI-made label turned on at upload</label></div>
      <div class="form-actions">${isNew ? '' : '<button type="button" class="btn danger" id="del">Delete</button><button type="button" class="btn ghost" id="dup">Duplicate</button>'}<button type="button" class="btn ghost" id="cancel">Cancel</button><button type="submit" class="btn">Save</button></div>`;

    const val = (n) => (f.elements[n] ? f.elements[n].value : '');
    function updPreview() {
      $('#pv-title', f).textContent = val('yt_title') || val('title') || '(untitled)';
      $('#pv-cap', f).textContent = (val('caption') || val('yt_description') || 'Caption preview shows here.').slice(0, 280);
      const d = pdate(val('date')), t = val('time');
      let note = '';
      if (d && t) {
        const [hh, mm] = t.split(':').map(Number); const at = new Date(d.getFullYear(), d.getMonth(), d.getDate(), hh, mm);
        const diff = at - new Date();
        if (diff > 0) { const h = Math.floor(diff / 36e5), dd = Math.floor(h / 24); note = 'Goes out in ' + (dd ? dd + ' day' + (dd > 1 ? 's ' : ' ') : '') + (h % 24) + ' h'; }
        else note = 'This time has passed';
      }
      $('#pv-count', f).textContent = note;
      const pls = $$('input[name=pf]:checked', f).map((i) => i.value);
      $('#up-list', f).innerHTML = pls.map((pl) => `<div class="up-row">${logo(pl, p.upload[pl] || upOf(p, pl), true)}<select data-pl="${esc(pl)}">${Object.entries(UP).map(([k, u]) => `<option value="${k}" ${(p.upload[pl] || upOf(p, pl)) === k ? 'selected' : ''}>${u[0]} ${u[1]}</option>`).join('')}</select></div>`).join('') || '<p class="muted small">Pick platforms below.</p>';
      $$('#up-list select', f).forEach((sel) => sel.onchange = () => { p.upload[sel.dataset.pl] = sel.value; updPreview(); });
    }
    const counts = () => $$('.count', f).forEach((c) => { const inp = f.elements[c.dataset.for]; const max = +inp.getAttribute('maxlength'); c.textContent = inp.value.length + ' / ' + max; c.className = 'count ' + (inp.value.length > max * 0.95 ? 'warn' : 'muted'); });
    f.oninput = () => { counts(); updPreview(); };
    f.onchange = (e) => { if (e.target.name === 'pf' || e.target.name === 'type') { if (e.target.name === 'type') { p.type = e.target.value; $('#pv-media', f).classList.toggle('wide', p.type === 'long'); } updPreview(); } };
    counts(); updPreview();

    // media upload
    $('#pv-file', f).onchange = async (e) => {
      const file = e.target.files[0]; if (!file) return;
      const isVid = /^video\//.test(file.type);
      if (p._localUrl) { try { URL.revokeObjectURL(p._localUrl); } catch (er) { /* ignore */ } }
      p._localUrl = URL.createObjectURL(file); p._localType = isVid ? 'video' : 'image';
      $('#pv-media', f).innerHTML = mediaTag(p, true);
      if (!f.elements.file.value) f.elements.file.value = file.name;
      const note = $('#pv-note', f);
      if (!ASSETS) { note.textContent = 'Preview only, not saved (uploads work when this page runs inside Claude).'; return; }
      if (file.size > 32 * 1024 * 1024) { note.textContent = 'Preview only, not saved: file is over 32 MB. Upload the poster/thumbnail to keep a preview.'; return; }
      note.innerHTML = '<span class="warn">⏱ Uploading…</span>';
      try {
        const r = await ASSETS.upload(file);
        p.media = { id: r.id, url: r.url || ('/_blob/' + r.id), type: r.contentType || file.type, name: file.name };
        note.innerHTML = '<span class="ok">✓ Uploaded: ' + esc(file.name) + '</span>';
      } catch (er) { note.innerHTML = '<span class="bad">✕ Upload failed: ' + esc(er && er.message || er) + '</span>'; }
    };
    $('#cov-file', f).onchange = async (e) => {
      const file = e.target.files[0]; if (!file) return;
      if (p._localCover) { try { URL.revokeObjectURL(p._localCover); } catch (er) { /* ignore */ } }
      p._localCover = URL.createObjectURL(file);
      $('#cov-thumb', f).innerHTML = `<img src="${esc(p._localCover)}" alt="">`;
      const note = $('#cov-note', f);
      if (!ASSETS) { note.textContent = 'Preview only, not saved here.'; return; }
      if (file.size > 32 * 1024 * 1024) { note.textContent = 'Over 32 MB, not saved.'; return; }
      note.innerHTML = '<span class="warn">⏱ Uploading…</span>';
      try { const r = await ASSETS.upload(file); p.cover = { id: r.id, url: r.url || ('/_blob/' + r.id), type: r.contentType || file.type, name: file.name }; note.innerHTML = '<span class="ok">✓ Uploaded: ' + esc(file.name) + '</span>'; }
      catch (er) { note.innerHTML = '<span class="bad">✕ Upload failed: ' + esc(er && er.message || er) + '</span>'; }
    };
    const clr = $('#pv-clear', f);
    if (clr) clr.onclick = () => { delete p.media; delete p._localUrl; delete p._localType; $('#pv-media', f).innerHTML = mediaTag(p, true); clr.remove(); $('#pv-note', f).textContent = 'Preview removed. Save to keep this change.'; };

    f.onsubmit = (ev) => {
      ev.preventDefault();
      const fd = new FormData(f);
      ['title', 'type', 'status', 'date', 'time', 'topic', 'file', 'yt_title', 'yt_description', 'caption', 'hashtags', 'tags', 'notes'].forEach((k) => { p[k] = String(fd.get(k) || ''); });
      p.platforms = fd.getAll('pf').map(String); p.ai_label = !!fd.get('ai_label');
      p.platforms.forEach((pl) => { if (!p.upload[pl]) p.upload[pl] = upOf(p, pl); });
      Object.keys(p.upload).forEach((pl) => { if (!p.platforms.includes(pl)) delete p.upload[pl]; });
      if (p.platforms.length && p.platforms.every((pl) => p.upload[pl] === 'uploaded')) p.status = 'posted';
      const local = { u: p._localUrl, t: p._localType, c: p._localCover }; delete p._localUrl; delete p._localType; delete p._localCover;
      if (isNew) C.posts.push(p); else C.posts[C.posts.indexOf(orig)] = p;
      if (local.c && !p.cover) Object.defineProperty(p, '_localCover', { value: local.c, enumerable: false, writable: true, configurable: true });
      if (local.u && !p.media) { Object.defineProperty(p, '_localUrl', { value: local.u, enumerable: false, writable: true, configurable: true }); Object.defineProperty(p, '_localType', { value: local.t, enumerable: false, writable: true, configurable: true }); }
      if (p.topic && p.status === 'posted' && !C.used_topics.some((t) => t.toLowerCase() === p.topic.toLowerCase())) C.used_topics.push(p.topic);
      closeModal(); persist(isNew ? 'Post added' : 'Post saved'); render();
    };
    $('#cancel', f).onclick = closeModal;
    if (!isNew) {
      $('#del', f).onclick = (ev) => { const b = ev.currentTarget; if (!b.dataset.sure) { b.dataset.sure = '1'; b.textContent = 'Click again to delete'; return; } C.posts = C.posts.filter((x) => x.id !== orig.id); closeModal(); persist('Post deleted'); render(); };
      $('#dup', f).onclick = () => { const c = JSON.parse(JSON.stringify(orig)); c.id = uid(); c.title = orig.title + ' (copy)'; c.status = 'idea'; c.upload = {}; C.posts.push(c); closeModal(); persist('Duplicated'); render(); openEditor(c.id); };
    }
    const topicInput = f.elements.topic;
    topicInput.addEventListener('change', () => { const t = topicInput.value.trim().toLowerCase(); if (t && C.used_topics.some((u) => u.toLowerCase() === t)) toast('This topic was already used. Pick a new one.', 3500); });
    $('#modal').hidden = false; $('.modal').scrollTop = 0;
  }
  function closeModal() { $('#modal').hidden = true; const v = $('#viewer'); if (v) { $$('video', v).forEach((x) => x.pause()); v.innerHTML = ''; } }

  // ----- analysis -----
  R.analysis = function (v) {
    const vids = rows('yt_videos'), reels = rows('ig_posts');
    const ytAvg = vids.length ? vids.reduce((s, r) => s + num(r.video_view_count), 0) / vids.length : 0;
    const igAvg = reels.length ? reels.reduce((s, r) => s + num(r.media_views), 0) / reels.length : 0;
    const saves = reels.reduce((s, r) => s + num(r.media_saved), 0), shares = reels.reduce((s, r) => s + num(r.media_shares), 0), reach = reels.reduce((s, r) => s + num(r.media_reach), 0);
    const ytLikes = vids.reduce((s, r) => s + num(r.video_like_count), 0), ytViews = vids.reduce((s, r) => s + num(r.video_view_count), 0);
    // deity / theme performance
    const themes = { Krishna: /krishna/i, Shiva: /shiv|mahadev/i, Jagannath: /jagannath/i, Lakshmi: /lakshmi/i, Vishnu: /vishnu/i, Ram: /\bram\b|sita|ramayana/i, Hanuman: /hanuman/i };
    const th = Object.entries(themes).map(([name, re]) => {
      const yv = vids.filter((r) => re.test(r.video_title)).reduce((s, r) => s + num(r.video_view_count), 0);
      const iv = reels.filter((r) => re.test(r.media_caption)).reduce((s, r) => s + num(r.media_views), 0);
      return { name, views: yv + iv, yv, iv };
    }).filter((t) => t.views > 0).sort((a, b) => b.views - a.views);
    const hookQ = reels.filter((r) => /did you know|why/i.test(String(r.media_caption).split('\n')[0]));
    const all = vids.map((r) => ({ t: cleanTitle(r.video_title), v: num(r.video_view_count), p: 'YouTube' })).concat(reels.map((r) => ({ t: String(r.media_caption || '').split('\n')[0], v: num(r.media_views), p: 'Instagram' }))).sort((a, b) => b.v - a.v);
    v.innerHTML = `
      <div class="grid">
        ${kpi('Avg views per Short', ytAvg, 'YouTube, last 30 days')}
        ${kpi('Avg views per Reel', igAvg, 'Instagram, last 30 days')}
        <div class="card kpi"><div class="lab">Like rate on Shorts</div><div class="val">${ytViews ? fmt1(ytLikes / ytViews * 100) : '—'}%</div><div class="foot">likes ÷ views</div></div>
        <div class="card kpi"><div class="lab">Save + share rate on Reels</div><div class="val">${reach ? fmt1((saves + shares) / reach * 100) : '—'}%</div><div class="foot">${fmt(saves)} saves, ${fmt(shares)} shares ÷ reach</div></div>
      </div>
      <div class="grid2">
        <div class="card"><h3>Which deity or theme pulls views</h3><p class="sub">YouTube + Instagram views, matched by words in the title or caption.</p>${th.length ? barList(th, 'views', (t) => esc(t.name) + ` <span class="muted small">YT ${fmt(t.yv)} · IG ${fmt(t.iv)}</span>`) : '<p class="muted">Not enough posts yet.</p>'}</div>
        <div class="card"><h3>Top posts, all platforms</h3><p class="sub">Last 30 days.</p>${barList(all.slice(0, 8).map((a) => ({ ...a, value: a.v })), 'value', (a) => `<span class="muted small">${esc(a.p)}</span> ${esc(a.t)}`)}</div>
      </div>
      <div class="card"><h3>What the numbers say</h3><ul>
        <li>${th[0] ? `<b>${esc(th[0].name)}</b> stories lead with ${fmt(th[0].views)} views. Plan more of these, with a new angle each time.` : 'Post more to see which deities perform.'}</li>
        <li>${hookQ.length} of ${reels.length} reels open with a "Did you know…" or "Why…" question hook. Keep every hook a question or a shock fact in the first 2 seconds.</li>
        <li>Two YouTube Shorts got over 1,000 views while two got almost none on the same day. Upload time and the first frame matter: test the 7:30 PM slot against 1 PM.</li>
        <li>Comments are at 0 everywhere. End every video with one simple question viewers can answer in a word.</li>
      </ul></div>`;
  };

  // ----- growth -----
  R.growth = function (v) {
    const T = totals(), G = C.goals, hist = (S.history || []).slice().sort((a, b) => a.date.localeCompare(b.date));
    const goals = [
      ['YouTube subscribers', T.ytSubs, G.yt_subs || 1000, 'yt_subs'],
      ['Instagram followers', T.igFollowers, G.ig_followers || 10000, 'ig_followers'],
      ['Facebook page follows', T.fbFollows, G.fb_followers || 10000, 'fb_followers'],
      ['Threads followers', T.thFollowers, G.th_followers || 1000, 'th_followers']
    ];
    v.innerHTML = `
      <div class="card"><h3>Goals</h3><p class="sub">Edit a target and press Save goals.</p>
        ${goals.map(([lab, cur, goal, key]) => `<div class="meter"><div class="row"><span>${lab}</span><span><b>${fmt(cur)}</b> of <input class="goal" data-k="${key}" type="number" min="1" value="${goal}" style="width:110px;display:inline-block"></span></div><div class="bar"><i style="width:${Math.min(100, Math.max(cur > 0 ? 1 : 0, cur / goal * 100))}%"></i></div></div>`).join('')}
        <button class="btn small" id="save-goals">Save goals</button></div>
      <div class="card"><h3>Followers over time</h3><p class="sub">A point is added each time you press Refresh data (needs the server and your API key). ${hist.length} point${hist.length === 1 ? '' : 's'} so far.</p><div id="c-growth"></div></div>
      <div class="card"><h3>Growth plan</h3><ul>
        <li>Post 3 Shorts/Reels a day at the peak slots on the Schedule page, every day for 90 days.</li>
        <li>Cross-post every reel to Facebook Reels. Facebook can pay for Reels in India; Instagram doesn't.</li>
        <li>One 10–12 minute YouTube video a week builds the watch hours that YouTube ads need.</li>
        <li>Reply to every comment in the first hour. It tells the platforms the video is worth pushing.</li>
        <li>Pin a comment asking a one-word question, like "Jai Shri Ram or Har Har Mahadev?"</li>
      </ul></div>`;
    $('#save-goals', v).onclick = () => { $$('.goal', v).forEach((i) => { C.goals[i.dataset.k] = Math.max(1, num(i.value)); }); persist('Goals saved'); render(); };
    lineChart($('#c-growth', v), hist, [{ key: 'yt_subs', label: 'YouTube', color: '#e3646a' }, { key: 'ig_followers', label: 'Instagram', color: '#e4af5a' }, { key: 'fb_follows', label: 'Facebook', color: '#6f8bd8' }, { key: 'th_followers', label: 'Threads', color: '#5fc48a' }], { aria: 'Followers over time' });
  };

  // ----- monetization -----
  R.monetization = function (v) {
    const T = totals(), G = C.goals, ck = C.checklist;
    const meters = [
      ['Subscribers', T.ytSubs, G.yt_subs || 1000, 'Needed for every ad revenue route.'],
      ['Watch hours, last 30 days', T.ytHours30, G.yt_hours || 8000, 'Route 1 counts long-video hours over 365 days. This figure includes Shorts minutes, which YouTube does not count.'],
      ['YouTube views, last 30 days', T.ytViews30, G.yt_shorts_views || 20000000, 'Route 2 counts qualified Shorts views over 90 days.']
    ];
    const tasks = [
      ['adsense', 'Create a Google AdSense account and keep it ready to link in YouTube Studio → Earn'],
      ['weekly_long_video', 'Post one 10–12 minute YouTube video every week (watch hours)'],
      ['fb_pro_mode', 'Turn on Professional Mode on the PuranOjas Facebook page'],
      ['fb_monetization_form', 'Fill the Content Monetization interest form (Professional dashboard → Monetization)'],
      ['cross_post_fb', 'Cross-post every reel to Facebook Reels'],
      ['ai_label_every_upload', 'Turn on the AI-made label on every upload'],
      ['original_scripts', 'Every video has its own researched script and varied scenes (avoids "mass-produced" demonetization)']
    ];
    v.innerHTML = `
      <div class="card"><h3>YouTube Partner Program progress</h3><p class="sub">Targets are the rules for new channels from February 2027: 1,000 subscribers plus 8,000 watch hours in a year, or 20 million Shorts views in 90 days. Hours and views here cover only 30 days.</p>
        ${meters.map(([lab, cur, goal, note]) => `<div class="meter"><div class="row"><span>${lab}</span><span><b>${cur < 100 ? fmt1(cur) : fmt(cur)}</b> of ${short(goal)}</span></div><div class="bar"><i style="width:${Math.min(100, Math.max(cur > 0 ? 1 : 0, cur / goal * 100))}%"></i></div><div class="muted small">${note}</div></div>`).join('')}</div>
      <div class="card tw"><h3>How each platform pays</h3><table><thead><tr><th>Platform</th><th>Ad pay in India</th><th>What unlocks it</th></tr></thead><tbody>
        <tr><td>YouTube</td><td class="ok">Yes</td><td>1,000 subs + 8,000 watch hours (12 months) or 20M Shorts views (90 days), for new applicants from Feb 2027. Lower tier (fan funding, shopping) at 500 subs.</td></tr>
        <tr><td>Facebook</td><td class="ok">Yes</td><td>Content Monetization program: pays for Reels, Stories, photos and text posts. Apply through the in-app interest form.</td></tr>
        <tr><td>Instagram</td><td class="bad">No</td><td>No Reels ad share in India. Earn through brand deals, subscriptions and gifts.</td></tr>
        <tr><td>Snapchat</td><td class="warn">Invite only</td><td>50,000 followers and 15,000 view hours in 28 days (3,000 from Spotlight). Spotlight videos must be 30+ seconds.</td></tr>
        <tr><td>Threads</td><td class="bad">No</td><td>No ad revenue program. Use for reach.</td></tr>
      </tbody></table><p class="muted small">Rules as checked on 12 Dec 2026. Platforms change these often, so re-check before applying.</p></div>
      <div class="card"><h3>Checklist</h3><div class="tasks">${tasks.map(([k, t]) => `<label><input type="checkbox" data-k="${k}" ${ck[k] ? 'checked' : ''}><span>${esc(t)}</span></label>`).join('')}</div></div>`;
    $$('.tasks input', v).forEach((i) => i.onchange = () => { C.checklist[i.dataset.k] = i.checked; persist('Checklist saved'); });
  };

  // ----- topics -----
  R.topics = function (v) {
    const planned = C.posts.filter((p) => p.topic && p.status !== 'posted').map((p) => p.topic);
    v.innerHTML = `
      <div class="grid2">
        <div class="card"><h3>Used topics (${C.used_topics.length})</h3><p class="sub">Never repeat these. A topic is added here when its post is marked "posted".</p>
          <div class="filters" style="margin-bottom:10px"><input id="new-topic" placeholder="Add a used topic"><button class="btn small" id="add-topic">Add</button></div>
          ${C.used_topics.map((t, i) => `<div class="list-item"><div class="grow">${esc(t)}</div><button class="btn small ghost rm" data-i="${i}">Remove</button></div>`).join('') || '<p class="muted">None yet.</p>'}</div>
        <div class="card"><h3>Planned, not yet posted</h3><p class="sub">Topics on posts that are still in the pipeline.</p>${planned.map((t) => `<div class="list-item">${esc(t)}</div>`).join('') || '<p class="muted">None.</p>'}
          <h3 style="margin-top:18px">Check a new idea</h3><input id="check-topic" placeholder="Type a topic to check"><p id="check-res" class="small muted"></p></div>
      </div>`;
    $('#add-topic', v).onclick = () => { const t = $('#new-topic', v).value.trim(); if (!t) return; if (C.used_topics.some((u) => u.toLowerCase() === t.toLowerCase())) return toast('Already in the list'); C.used_topics.push(t); persist('Topic added'); render(); };
    $$('.rm', v).forEach((b) => b.onclick = () => { C.used_topics.splice(+b.dataset.i, 1); persist('Topic removed'); render(); });
    const ct = $('#check-topic', v), res = $('#check-res', v);
    ct.oninput = () => {
      const words = ct.value.toLowerCase().split(/\W+/).filter((w) => w.length > 3);
      if (!words.length) { res.textContent = ''; return; }
      const hits = C.used_topics.concat(planned).filter((t) => words.some((w) => t.toLowerCase().includes(w)));
      res.innerHTML = hits.length ? '<span class="warn">Similar to: </span>' + hits.map(esc).join(' · ') : '<span class="ok">Looks new.</span>';
    };
  };

  // ----- connections -----
  R.connections = function (v) {
    const ok = (s) => `<span class="ok">● ${s}</span>`, warn = (s) => `<span class="warn">● ${s}</span>`, bad = (s) => `<span class="bad">● ${s}</span>`;
    v.innerHTML = `
      <div class="card tw"><h3>Platforms</h3><p class="sub">Status as checked from Claude on 12 Dec 2026 through Windsor.ai.</p><table><thead><tr><th>Platform</th><th>Account</th><th>Status</th><th>Automation can</th></tr></thead><tbody>
        <tr><td>YouTube</td><td>PuranOjas</td><td>${ok('Connected')}</td><td>Upload and schedule Shorts and long videos (needs a public video link)</td></tr>
        <tr><td>Instagram</td><td>@puranojas</td><td>${ok('Connected')}</td><td>Publish Reels with the AI label (posts immediately)</td></tr>
        <tr><td>Facebook</td><td>PuranOjas page</td><td>${ok('Connected')}</td><td>Publish Reels and stories</td></tr>
        <tr><td>Threads</td><td>@puranojas</td><td>${ok('Connected')}</td><td>Text and image posts</td></tr>
        <tr><td>Snapchat</td><td>—</td><td>${bad('No connector')}</td><td>Upload by hand</td></tr>
        <tr><td>ElevenLabs</td><td>Viraj voice</td><td>${ok('Connected')}</td><td>Hindi voiceover, Starter plan credits</td></tr>
        <tr><td>Buffer</td><td>—</td><td>${warn('No channels')}</td><td>Optional scheduler</td></tr>
      </tbody></table></div>
      <div class="card"><h3>This website's data link</h3>
        <p>${DB ? ok('Edits saved in Claude') : ''} ${MCP ? ok('Live refresh through your Windsor.ai connector') : ''}</p>
        <p>Local server: ${SERVER ? ok('Running') : '<span class="muted">not used</span>'} &nbsp; Windsor.ai API key: ${SERVER ? (window._hasKey ? ok('Set') : warn('Not set')) : '<span class="muted">—</span>'}</p>
        <p class="muted">Numbers last updated: <b>${S.fetched_at ? new Date(S.fetched_at).toLocaleString('en-IN') : 'never'}</b> (${esc(S.source || '')}).</p>
        <p class="muted small">To refresh numbers from this website: start <code>server.py</code>, put your Windsor.ai API key in <code>config.json</code>, then press "Refresh data". Your Windsor.ai trial only returns the last 30 days.</p></div>`;
  };

  // ----- settings -----
  R.settings = function (v) {
    const st = C.settings;
    v.innerHTML = `
      <div class="card"><h3>Channel settings</h3><form class="form" id="set-form">
        <label class="f">Your name<input name="owner" value="${esc(st.owner || 'Bhushan')}"></label>
        <label class="f">Channel<input name="channel" value="${esc(st.channel || 'PuranOjas')}"></label>
        <label class="f">Reels per day<input name="reels_per_day" type="number" min="0" value="${esc(st.reels_per_day || 3)}"></label>
        <label class="f">Story posters per day<input name="stories_per_day" type="number" min="0" value="${esc(st.stories_per_day || 2)}"></label>
        <label class="f">Long videos per week<input name="long_per_week" type="number" min="0" value="${esc(st.long_per_week || 1)}"></label>
        <div class="form-actions"><button class="btn" type="submit">Save settings</button></div></form></div>
      <div class="card"><h3>Backup</h3><p class="sub">Download everything you've entered, or load a backup.</p>
        <div class="filters"><button class="btn ghost" id="exp">Download backup (.json)</button><label class="btn ghost" style="display:inline-block">Load backup<input type="file" id="imp" accept=".json" hidden></label></div>
        <p class="muted small">With the server running, every save also writes <code>data/content.js</code> and keeps the last 50 versions in <code>data/backups</code>.</p></div>`;
    $('#set-form', v).onsubmit = (e) => { e.preventDefault(); const fd = new FormData(e.target); ['owner', 'channel'].forEach((k) => { st[k] = String(fd.get(k)); }); ['reels_per_day', 'stories_per_day', 'long_per_week'].forEach((k) => { st[k] = num(fd.get(k)); }); persist('Settings saved'); render(); };
    $('#exp', v).onclick = async () => { if (window._dl) { try { await window._dl.save({ filename: 'puranojas-backup-' + todayIso() + '.json', data: JSON.stringify(C, null, 1) }); toast('Backup saved'); } catch (e) { toast('Download cancelled'); } return; } const b = new Blob([JSON.stringify(C, null, 1)], { type: 'application/json' }); const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'puranojas-backup-' + todayIso() + '.json'; document.body.appendChild(a); a.click(); a.remove(); };
    $('#imp', v).onchange = (e) => { const file = e.target.files[0]; if (!file) return; file.text().then((t) => { const d = JSON.parse(t); if (!d || !Array.isArray(d.posts)) throw new Error('Not a PuranOjas backup'); C = d; persist('Backup loaded'); render(); }).catch((err) => toast('Could not load: ' + err.message, 4000)); };
  };

  // ---------- router ----------
  function render() {
    const page = (location.hash || '#home').slice(1);
    const key = R[page] ? page : 'home';
    $('#page-title').textContent = PAGES[key];
    $$('#nav a').forEach((a) => a.classList.toggle('active', a.dataset.page === key));
    const v = $('#view');
    try { R[key](v); } catch (e) { v.innerHTML = '<div class="card bad">Something went wrong on this page: ' + esc(e.message) + '</div>'; console.error(e); }
    $('#side').classList.remove('open');
  }
  window.addEventListener('hashchange', () => { window.scrollTo(0, 0); render(); });
  let rT; window.addEventListener('resize', () => { clearTimeout(rT); rT = setTimeout(render, 200); });

  $('#menu').onclick = () => $('#side').classList.toggle('open');
  $('#btn-new').onclick = () => openEditor(null);
  $('#modal-close').onclick = closeModal;
  $('#modal').addEventListener('click', (e) => { if (e.target.id === 'modal') closeModal(); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') closeModal(); });
  async function refreshViaMcp() {
    toast('Refreshing from Windsor.ai… this can take a minute.', 90000);
    const next = Object.assign({}, S), failed = [];
    for (const [name, q] of Object.entries(QUERIES)) {
      const input = { connector: q[0], fields: q[1], reasoning: 'PuranOjas Studio refresh' };
      if (q[2]) input.date_preset = q[2];
      try {
        const res = await MCP.callTool(WINDSOR, 'get_data', input);
        let p = res && res.payload !== undefined ? res.payload : res;
        if (p && Array.isArray(p.content) && p.content[0] && typeof p.content[0].text === 'string') p = p.content[0].text;
        if (typeof p === 'string') p = JSON.parse(p);
        const data = Array.isArray(p) ? p : (p && Array.isArray(p.data) ? p.data : null);
        if (!data) throw new Error('no rows');
        next[name] = data;
      } catch (e) { failed.push(name); console.warn(name, e); }
    }
    if (failed.length === Object.keys(QUERIES).length) { toast('Refresh failed. Allow the Windsor.ai connector for this page when asked, then try again.', 6000); return; }
    const t = todayIso();
    const f1 = (k, f) => num(((next[k] || [])[0] || {})[f]);
    const hist = (next.history || []).filter((h) => h.date !== t);
    hist.push({ date: t, yt_subs: f1('yt_channel', 'subscriber_count'), yt_views: f1('yt_channel', 'view_count'), ig_followers: f1('ig_account', 'followers_count'), fb_follows: f1('fb_page', 'page_follows'), th_followers: f1('th_profile', 'profile_followers_count') });
    next.history = hist.slice(-400); next.fetched_at = new Date().toISOString(); next.source = 'Windsor.ai (live)';
    S = next;
    if (DB) { try { await DB.doc('studio/snapshot').set(JSON.parse(JSON.stringify(S))); } catch (e) { console.warn(e); } }
    updateFetched();
    toast(failed.length ? 'Refreshed. These parts failed: ' + failed.join(', ') : 'Numbers refreshed', 4000);
    render();
  }
  $('#btn-refresh').onclick = async () => {
    if (MCP) return refreshViaMcp();
    if (!SERVER) return toast('Start server.py first (double-click "Start PuranOjas Studio.bat").', 4000);
    toast('Refreshing from Windsor.ai… this can take a minute.', 60000);
    try {
      const r = await fetch('/api/refresh', { method: 'POST' }); const j = await r.json();
      if (!j.ok) throw new Error(j.error || Object.values(j.errors || {})[0] || 'refresh failed');
      toast(Object.keys(j.errors || {}).length ? 'Refreshed, but some parts failed: ' + Object.keys(j.errors).join(', ') : 'Numbers refreshed. Reloading…', 3000);
      setTimeout(() => location.reload(), 900);
    } catch (e) { toast('Refresh failed: ' + e.message, 6000); }
  };
  function updateFetched() { $('#fetched').textContent = S.fetched_at ? 'Numbers from ' + new Date(S.fetched_at).toLocaleString('en-IN', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' }) : 'No numbers yet'; }
  updateFetched();

  async function detect() {
    if (location.protocol.startsWith('http')) {
      try { const r = await fetch('/api/ping'); const j = await r.json(); SERVER = !!j.ok; window._hasKey = !!j.has_key; } catch (e) { SERVER = false; }
    }
    const b = $('#mode-badge'); b.textContent = SERVER ? 'Server running' : 'Offline mode'; b.classList.toggle('on', SERVER);
    render();
    if (window.claude && typeof window.claude.use === 'function') {
      claude.use('mcp').then((m) => { MCP = m; if (m) { window._live = true; setBadge(); } }).catch(() => {});
      claude.use('downloads').then((d) => { window._dl = d; }).catch(() => {});
      claude.use('assets').then((a) => { ASSETS = a; }).catch(() => {});
      claude.use('db').then(async (db) => {
        if (!db) return;
        DB = db; setBadge();
        try {
          const [cs, ss] = await Promise.all([db.doc('studio/content').get(), db.doc('studio/snapshot').get()]);
          if (cs.exists) { const d = cs.data(); if (d && Array.isArray(d.posts)) C = JSON.parse(JSON.stringify(d)); }
          if (ss.exists) { const d = ss.data(); if (d) S = JSON.parse(JSON.stringify(d)); }
          updateFetched(); render();
        } catch (e) { console.warn(e); }
      }).catch(() => {});
    }
  }
  function setBadge() { const b = $('#mode-badge'); if (DB || MCP) { b.textContent = 'Saved in Claude' + (MCP ? ' · live data' : ''); b.classList.add('on'); } }
  render(); detect();
})();
