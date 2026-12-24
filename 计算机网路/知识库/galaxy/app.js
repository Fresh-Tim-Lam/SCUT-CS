/* 计算机网络 · 知识星系 —— 前端交互（Cosmograph 3D + 教材精讲阅读器） */
(function () {
  'use strict';

  const $ = (sel) => document.querySelector(sel);
  const MASTER_KEY = 'cn_kb_mastered_v1';

  const state = {
    graph: null,
    nodes: [],
    nodeIndex: new Map(),     // node.id -> point index
    kps: [],                  // kp nodes
    kpByKpId: new Map(),      // kp_id -> node
    adjacency: new Map(),     // node.id -> [{id,type}]
    detailCache: new Map(),
    cosmograph: null,
    selectedChapter: null,
    activeKp: null,
    detailNode: null,
    activeTab: 'jj',
    mastered: new Set(loadMastered()),
    paused: false,
    ready: false,
    searchItems: [],
    searchCursor: -1,
  };

  function loadMastered() {
    try {
      const arr = JSON.parse(localStorage.getItem(MASTER_KEY) || '[]');
      return Array.isArray(arr) ? arr : [];
    } catch (e) { return []; }
  }
  function saveMastered() {
    try { localStorage.setItem(MASTER_KEY, JSON.stringify(Array.from(state.mastered))); } catch (e) {}
  }

  /* ================= 星空背景 ================= */
  function initStars() {
    const canvas = $('#stars');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let w = 0, h = 0, stars = [], t = 0;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);

    function build() {
      w = window.innerWidth; h = window.innerHeight;
      canvas.width = Math.floor(w * dpr); canvas.height = Math.floor(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const count = Math.min(420, Math.round((w * h) / 5200));
      stars = Array.from({ length: count }, () => {
        const hue = [200, 210, 220, 260, 280, 45][Math.floor(Math.random() * 6)];
        return {
          x: Math.random() * w, y: Math.random() * h,
          r: Math.random() * 1.25 + 0.25,
          base: Math.random() * 0.55 + 0.18,
          speed: Math.random() * 1.6 + 0.4,
          phase: Math.random() * Math.PI * 2,
          hue,
        };
      });
    }

    function draw() {
      ctx.clearRect(0, 0, w, h);
      t += 0.012;
      for (const s of stars) {
        const a = s.base + 0.22 * Math.sin(t * s.speed + s.phase);
        if (a <= 0.02) continue;
        ctx.beginPath();
        ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
        ctx.fillStyle = `hsla(${s.hue}, 90%, 86%, ${a})`;
        ctx.shadowBlur = s.r > 1 ? 8 : 0;
        ctx.shadowColor = `hsla(${s.hue}, 95%, 80%, ${a})`;
        ctx.fill();
      }
      ctx.shadowBlur = 0;
      requestAnimationFrame(draw);
    }

    build();
    draw();
    let resizeTimer = null;
    window.addEventListener('resize', () => {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(build, 160);
    });
  }

  /* ================= 数据加载 ================= */
  async function init() {
    initStars();
    bindUI();
    try {
      const res = await fetch('data/graph.json', { cache: 'no-store' });
      if (!res.ok) throw new Error('HTTP ' + res.status);
      const graph = await res.json();
      state.graph = graph;
      state.nodes = graph.nodes || [];
      state.nodes.forEach((n, i) => { n.idx = i; state.nodeIndex.set(n.id, i); });
      for (const n of state.nodes) {
        if (n.type === 'kp') { state.kps.push(n); state.kpByKpId.set(n.kp_id, n); }
      }
      for (const l of graph.links || []) {
        if (!state.adjacency.has(l.source)) state.adjacency.set(l.source, []);
        if (!state.adjacency.has(l.target)) state.adjacency.set(l.target, []);
        state.adjacency.get(l.source).push({ id: l.target, type: l.type });
        state.adjacency.get(l.target).push({ id: l.source, type: l.type });
      }
      renderSidebar();
      initGraph();
    } catch (err) {
      console.error(err);
      $('#loading').innerHTML = '<p style="color:#fca5a5">知识星系数据加载失败：' + escapeHtml(String(err.message || err)) +
        '</p><p style="font-size:11px;color:#64748b">请通过本地 HTTP 服务打开（运行「启动知识星系.bat」），不要直接双击 index.html</p>';
      window.__galaxyError = String(err && err.stack || err);
    }
  }

  /* ================= 3D 星图 ================= */
  function initGraph() {
    const graph = state.graph;
    const el = $('#graph');
    if (!window.Cosmograph) {
      throw new Error('Cosmograph 未加载');
    }
    // Cosmograph 的 Arrow 上传只接受标量列：剔除 tags/aliases/summary 等对象/数组字段
    const chTitleByNo = new Map((graph.chapters || []).map((c) => [c.no, c.title]));
    // 聚类字段 = 章节标题，用于显示每个章节星域的常驻名称（Cosmograph cluster labels）
    const clusterName = (chNo) => chTitleByNo.get(chNo) || ('ch' + chNo);
    const glowSize = (n) => n.type === 'chapter' ? 150 : (n.type === 'section' ? 84 : (n.importance === 3 ? 54 : (n.importance === 2 ? 42 : 30)));
    const glowFile = (n) => 'assets/stars/glow_' + String(n.color || '#7dd3fc').replace('#', '') + '.png';
    const pointsData = state.nodes.map((n) => ({
      id: n.id, idx: n.idx, type: n.type, kp_id: n.kp_id || '', title: n.title || '',
      label: n.type === 'chapter' ? '' : ((n.type === 'kp' && n.importance < 3) ? '' : (n.label || '')),
      chapter: n.chapter, section: n.section || '', cluster: clusterName(n.chapter),
      importance: n.importance || 0, color: n.color,
      // 星空发光点：用章节配色发光贴图作为节点，size 控制交互/光环范围，imageSize 控制光晕贴图大小
      image: glowFile(n), imageSize: glowSize(n),
      size: n.type === 'chapter' ? 48 : (n.type === 'section' ? 26 : (n.importance === 3 ? 18 : (n.importance === 2 ? 14 : 10))),
    }));
    const linksData = (graph.links || []).map((l) => {
      const isRelated = l.type === 'related';
      return {
        source: l.source, target: l.target, type: l.type || '',
        strength: l.strength == null ? (isRelated ? 0.55 : 0.12) : l.strength,
        width: l.width == null ? (isRelated ? 1.0 : 0.45) : l.width,
        color: l.color || 'rgba(148,163,184,0.2)',
      };
    });
    // 9 个章节星域的 3D 坐标（[0, 4096] 空间）：在屏幕平面错落排布 + z 轴景深，
    // 既让 9 个章节自然成团又相互分开，避免强制螺旋臂的不自然感。
    const SPACE_CENTER = 2048;
    const SPACE_R = 1340;
    const layout = [
      [-0.82, 0.56, -0.30], [-0.16, 0.84, 0.18], [0.46, 0.66, -0.42],
      [0.88, 0.20, 0.32], [0.58, -0.42, -0.28], [0.08, -0.82, 0.36],
      [-0.48, -0.70, -0.30], [-0.88, -0.12, 0.28], [-0.18, 0.06, 0.10],
    ];
    const clusterPositionsMap = {};
    for (let i = 0; i < 9; i++) {
      const p = layout[i];
      clusterPositionsMap[clusterName(i + 1)] = [
        SPACE_CENTER + p[0] * SPACE_R,
        SPACE_CENTER + p[1] * SPACE_R * 0.92,
        SPACE_CENTER + p[2] * SPACE_R,
      ];
    }
    const cfg = {
      points: pointsData,
      links: linksData,
      pointIdBy: 'id',
      pointIndexBy: 'idx',
      pointLabelBy: 'label',
      pointColorBy: 'color',
      pointColorStrategy: 'direct',
      pointColorByFn: (v) => v,
      pointSizeBy: 'size',
      pointSizeStrategy: 'direct',
      pointSizeByFn: (v) => v,
      linkSourceBy: 'source',
      linkTargetBy: 'target',
      linkColorBy: 'color',
      linkColorStrategy: 'direct',
      linkColorByFn: (v) => v,
      linkStrengthBy: 'strength',
      linkStrengthRange: [0.04, 0.7],
      linkWidthBy: 'width',
      linkWidthByFn: (v) => v,
      linkWidthStrategy: 'direct',
      linkOpacity: 0.78,
      curvedLinks: true,
      curvedLinkSegments: 6,
      curvedLinkWeight: 0.28,
      curvedLinkControlPointDistance: 0.3,
      pointClusterBy: 'cluster',
      clusterPositionsMap: clusterPositionsMap,
      spaceDimensions: 3,
      backgroundColor: '#050913',
      pointImageUrlBy: 'image',
      pointImageSizeBy: 'imageSize',
      pointDefaultStrokeWidth: 0,
      pointOpacity: 1,
      renderHoveredPointRing: true,
      hoveredPointRingColor: '#ffffff',
      focusedPointRingColor: '#7dd3fc',
      hoveredPointCursor: 'pointer',
      linkDefaultWidth: 0.55,
      simulationRepulsion: 2.8,
      simulationLinkSpring: 0.12,
      simulationLinkDistance: 70,
      simulationGravity: 0.04,
      simulationFriction: 0.82,
      simulationDecay: 1000,
      simulationCluster: 0.10,
      showLabelsFor: state.nodes.filter((n) => n.type === 'section').map((n) => n.id),
      simulationCollision: 0.45,
      simulationCollisionPadding: 0.2,
      showLabels: true,
      showTopLabels: true,
      showTopLabelsLimit: 30,
      showDynamicLabels: true,
      showDynamicLabelsLimit: 16,
      showClusterLabels: true,
      showClusterLabelsLimit: 12,
      clusterLabelFontSize: 14,
      scaleClusterLabels: false,
      clusterLabelClassName: 'galaxy-cluster-label',
      showFocusedPointLabel: true,
      showHoveredPointLabel: true,
      showUnselectedPointLabels: true,
      showLinkLabels: false,
      pointLabelFontSize: 12,
      pointLabelColor: '#e2ecff',
      pointLabelClassName: 'galaxy-label',
      hoveredPointLabelClassName: 'galaxy-label galaxy-label-hover',
      pointLabelPosition: 'above',
      labelMargin: 5,
      staticLabelWeight: 0.72,
      dynamicLabelWeight: 0.6,
      fitViewOnInit: true,
      fitViewDelay: 2200,
      fitViewPadding: 0.16,
      fitViewDuration: 1000,
      transitionDuration: 700,
      selectPointOnClick: true,
      focusPointOnClick: false,
      resetSelectionOnEmptyCanvasClick: true,
      enableDrag: true,
      enableZoom: true,
      showFPSMonitor: false,
      disableLogging: true,
      onClick: undefined,
      onPointClick: (index) => handlePointClick(index),
      onPointMouseOver: (index) => handleHoverStart(index),
      onPointMouseOut: () => handleHoverEnd(),
      onBackgroundClick: () => { /* 背景点击：保留详情，仅复位选中 */ },
      onSimulationEnd: () => { settleView(); },
    };

    try {
      state.cosmograph = new window.Cosmograph(el, cfg);
      window.__cosmograph = state.cosmograph;
      // 若 onSimulationEnd 未触发（低端设备 / 提前结束），兜底隐藏 loading
      setTimeout(() => settleView(), 5200);
      el.addEventListener('pointerdown', () => { state.userInteracted = true; }, { passive: true });
      el.addEventListener('wheel', () => { state.userInteracted = true; }, { passive: true });
      el.addEventListener('pointermove', (e) => {
        state.mouseX = e.clientX; state.mouseY = e.clientY;
        if (state.hoveredIndex !== null && state.hoveredIndex !== undefined) positionHoverUI();
      }, { passive: true });
      el.addEventListener('pointerleave', () => handleHoverEnd(), { passive: true });
    } catch (err) {
      console.error('Cosmograph init failed', err);
      $('#loading').innerHTML = '<p style="color:#fca5a5">3D 引擎初始化失败（需要支持 WebGL2 的浏览器）</p>';
      window.__galaxyError = String(err && err.stack || err);
    }
  }

  function markReady() {
    const loading = $('#loading');
    if (loading) loading.classList.add('done');
    document.body.setAttribute('data-ready', '1');
    state.ready = true;
    state.settled = true;
  }

  // 布局稳定后：收起加载层 + 自动取景到完整星图（用户已手动交互则不再抢夺镜头）
  function settleView() {
    const first = !state.settled;
    if (first) markReady();
    if (!state.cosmograph || state.userInteracted) return;
    // 星点贴图与力导向布局可能异步完成，分几次轻量取景，确保最终框住完整星系
    const delays = first ? [220, 1200, 2600, 4200] : [0];
    for (const delay of delays) {
      setTimeout(() => {
        if (!state.cosmograph || state.userInteracted) return;
        try { state.cosmograph.fitView(900, 0.18); } catch (e) {}
      }, delay);
    }
  }

  function handlePointClick(index) {
    const node = state.nodes[index];
    if (!node) return;
    handleHoverEnd();
    if (node.type === 'kp') {
      openKp(node.kp_id, { focus: false });
    } else if (node.type === 'section') {
      openSection(node);
    } else if (node.type === 'chapter') {
      openChapter(node);
    }
  }

  /* ================= 悬浮高亮（星点光晕 + 提示卡） ================= */
  function hexToRgba(hex, alpha) {
    let h = String(hex || '#7dd3fc').replace('#', '');
    if (h.length === 3) h = h.split('').map((c) => c + c).join('');
    const r = parseInt(h.slice(0, 2), 16) || 125;
    const g = parseInt(h.slice(2, 4), 16) || 211;
    const b = parseInt(h.slice(4, 6), 16) || 252;
    return `rgba(${r},${g},${b},${alpha})`;
  }

  function positionHoverUI() {
    if (state.hoveredIndex === null || state.hoveredIndex === undefined) return;
    const aura = $('#hover-aura'), tip = $('#hover-tip');
    const mx = state.mouseX != null ? state.mouseX : window.innerWidth / 2;
    const my = state.mouseY != null ? state.mouseY : window.innerHeight / 2;
    if (aura) { aura.style.left = mx + 'px'; aura.style.top = my + 'px'; }
    if (tip) {
      const tw = tip.offsetWidth || 280;
      const th = tip.offsetHeight || 110;
      const tx = Math.max(10, Math.min(mx + 18, window.innerWidth - tw - 12));
      const ty = Math.max(10, Math.min(my + 18, window.innerHeight - th - 12));
      tip.style.left = tx + 'px';
      tip.style.top = ty + 'px';
    }
  }

  function handleHoverStart(index) {
    const node = state.nodes[index];
    if (!node) return;
    state.hoveredIndex = index;
    const aura = $('#hover-aura'), tip = $('#hover-tip');
    if (!aura || !tip) return;
    const color = node.color || '#7dd3fc';
    const dia = node.type === 'chapter' ? 220 : (node.type === 'section' ? 126 : (node.importance === 3 ? 88 : (node.importance === 2 ? 68 : 52)));
    aura.style.width = dia + 'px';
    aura.style.height = dia + 'px';
    aura.style.marginLeft = (-dia / 2) + 'px';
    aura.style.marginTop = (-dia / 2) + 'px';
    aura.style.background = `radial-gradient(circle, rgba(255,255,255,.98) 0%, ${hexToRgba(color, 0.8)} 15%, ${hexToRgba(color, 0.32)} 40%, rgba(0,0,0,0) 70%)`;
    aura.classList.add('show');

    const imp = node.importance || 0;
    const stars = imp ? '★'.repeat(imp) + '☆'.repeat(Math.max(0, 3 - imp)) : '';
    const kicker = node.type === 'chapter' ? '章节星域' : node.type === 'section' ? '节 · 星座枢纽' : `知识点 · KP ${escapeHtml(node.kp_id)}`;
    const metaLine = node.type === 'kp'
      ? `${(node.tags || []).slice(0, 3).map(escapeHtml).join(' · ')}${stars ? ' · ' + stars : ''} · 点击查看精讲`
      : node.type === 'section' ? '点击查看本节知识点' : '点击查看本章目录';
    tip.innerHTML = `<div class="ht-kicker"><span class="ht-dot" style="background:${color};box-shadow:0 0 8px ${color}"></span>${kicker}</div>` +
      `<div class="ht-title">${escapeHtml(node.title)}</div>` +
      (node.summary ? `<div class="ht-sub">${escapeHtml(node.summary)}</div>` : '') +
      `<div class="ht-meta">${metaLine}</div>`;
    tip.classList.add('show');
    positionHoverUI();
  }

  function handleHoverEnd() {
    state.hoveredIndex = null;
    const aura = $('#hover-aura'), tip = $('#hover-tip');
    if (aura) aura.classList.remove('show');
    if (tip) tip.classList.remove('show');
  }

  /* ================= 侧栏 ================= */
  function renderSidebar() {
    const meta = state.graph.meta || {};
    $('#subtitle').textContent = `${meta.kps || state.kps.length} 个知识点 · ${meta.sections || 0} 节 · ${meta.chapters || 0} 章 · 本地 Markdown 驱动`;
    $('#chapter-summary').textContent = `${state.graph.chapters.length} 章`;

    // 章节列表
    const ul = $('#chapter-list');
    ul.innerHTML = '';
    for (const ch of state.graph.chapters) {
      const li = document.createElement('li');
      li.className = 'chapter-item';
      li.dataset.ch = String(ch.no);
      li.innerHTML = `<span class="c-dot" style="background:${ch.color};color:${ch.color}"></span>` +
        `<span class="c-name" title="${escapeHtml(ch.title)}">${escapeHtml(ch.title)}</span>` +
        `<span class="c-count" data-count="${ch.no}">${ch.kp_count} 点</span>`;
      li.addEventListener('click', () => focusChapter(ch.no));
      ul.appendChild(li);
    }
    updateProgress();
  }

  function updateProgress() {
    const total = state.kps.length;
    let done = 0;
    const perChapter = new Map();
    for (const k of state.kps) {
      const m = state.mastered.has(k.kp_id);
      if (m) { done++; perChapter.set(k.chapter, (perChapter.get(k.chapter) || 0) + 1); }
    }
    const pct = total ? Math.round(done / total * 100) : 0;
    $('#progress-text').textContent = `${done} / ${total} · ${pct}%`;
    $('#progress-fill').style.width = pct + '%';
    const list = document.querySelectorAll('#chapter-list .chapter-item');
    list.forEach((li) => {
      const no = Number(li.dataset.ch);
      const cnt = li.querySelector('.c-count');
      const ch = state.graph.chapters.find((c) => c.no === no);
      if (cnt && ch) {
        const d = perChapter.get(no) || 0;
        cnt.textContent = d ? `${d}/${ch.kp_count} 点` : `${ch.kp_count} 点`;
        if (d === ch.kp_count && ch.kp_count > 0) cnt.style.color = '#34d399';
      }
    });
  }

  function setChapterActive(chNo) {
    state.selectedChapter = chNo;
    document.querySelectorAll('#chapter-list .chapter-item').forEach((li) => {
      li.classList.toggle('active', chNo !== null && Number(li.dataset.ch) === chNo);
    });
    $('#btn-all-chapters').classList.toggle('active', chNo === null);
  }

  function focusChapter(chNo) {
    if (!state.cosmograph) return;
    setChapterActive(chNo);
    if (chNo === null) {
      try { state.cosmograph.unselectAllPoints(); state.cosmograph.fitView(900, 0.24); } catch (e) {}
      return;
    }
    const idxs = [];
    for (const n of state.nodes) {
      if (n.chapter === chNo) idxs.push(n.idx);
    }
    try {
      state.cosmograph.unselectAllPoints();
      state.cosmograph.selectPoints(idxs, false, false);
      state.cosmograph.fitViewByIndices(idxs, 950, 0.34);
    } catch (e) { console.warn(e); }
  }

  /* ================= 搜索 ================= */
  function doSearch(q) {
    const box = $('#search-results');
    const query = q.trim().toLowerCase();
    if (!query) {
      box.classList.remove('open'); box.innerHTML = '';
      state.searchItems = []; state.searchCursor = -1;
      return;
    }
    const terms = query.split(/\s+/).filter(Boolean);
    const scored = [];
    for (const node of state.kps) {
      const hayTitle = `${node.kp_id} ${node.title}`.toLowerCase();
      const hayTags = `${(node.tags || []).join(' ')} ${(node.aliases || []).join(' ')}`.toLowerCase();
      const haySummary = (node.summary || '').toLowerCase();
      let ok = true;
      for (const t of terms) {
        if (!hayTitle.includes(t) && !hayTags.includes(t) && !haySummary.includes(t)) { ok = false; break; }
      }
      if (!ok) continue;
      let score = (node.importance || 2) * 2;
      if (node.kp_id === query) score += 120;
      if (node.kp_id.startsWith(query)) score += 60;
      if (node.title.toLowerCase().includes(query)) score += 45;
      if (hayTags.includes(query)) score += 22;
      if (haySummary.includes(query)) score += 8;
      if (terms.every((t) => hayTitle.includes(t))) score += 30;
      scored.push({ node, score });
    }
    scored.sort((a, b) => b.score - a.score);
    state.searchItems = scored.slice(0, 16).map((s) => s.node);
    state.searchCursor = -1;
    if (!state.searchItems.length) {
      box.innerHTML = '<div class="search-empty">没有找到匹配的知识点，试试别的关键词</div>';
      box.classList.add('open');
      return;
    }
    const chMap = new Map(state.graph.chapters.map((c) => [c.no, c]));
    box.innerHTML = state.searchItems.map((node, i) => {
      const color = (chMap.get(node.chapter) || {}).color || '#7dd3fc';
      const best = (node.aliases && node.aliases.length) ? '别名：' + node.aliases.join(' / ') : ((node.tags || []).join(' · '));
      const rank = node.importance === 3 ? '★ 重点' : node.importance === 2 ? '☆ 常考' : '';
      return `<div class="search-item" data-i="${i}">` +
        `<span class="s-dot" style="background:${color};color:${color}"></span>` +
        `<div class="s-main"><div class="s-title">${escapeHtml(node.title)} ${rank ? `<span style="color:#fbbf24;font-size:10px">${rank}</span>` : ''}</div>` +
        `<div class="s-sub">${escapeHtml(best || node.summary || '')}</div></div></div>`;
    }).join('');
    box.querySelectorAll('.search-item').forEach((el) => {
      el.addEventListener('click', () => {
        const node = state.searchItems[Number(el.dataset.i)];
        selectSearchNode(node);
      });
    });
    box.classList.add('open');
  }

  function selectSearchNode(node) {
    if (!node) return;
    $('#search-results').classList.remove('open');
    openKp(node.kp_id, { focus: true });
  }

  function moveSearchCursor(delta) {
    if (!state.searchItems.length) return;
    state.searchCursor = (state.searchCursor + delta + state.searchItems.length) % state.searchItems.length;
    document.querySelectorAll('#search-results .search-item').forEach((el, i) => {
      el.classList.toggle('active', i === state.searchCursor);
    });
    const el = document.querySelector(`#search-results .search-item[data-i="${state.searchCursor}"]`);
    if (el) el.scrollIntoView({ block: 'nearest' });
  }

  /* ================= 详情面板 ================= */
  function showDetail() {
    const panel = $('#detail');
    panel.classList.add('open');
    panel.setAttribute('aria-hidden', 'false');
    $('#hint').style.opacity = '0';
  }
  function closeDetail() {
    const panel = $('#detail');
    panel.classList.remove('open');
    panel.setAttribute('aria-hidden', 'true');
    state.activeKp = null;
    state.detailNode = null;
    $('#hint').style.opacity = '';
    $('#detail-scroll').scrollTop = 0;
  }

  async function loadKpDetail(kpId) {
    if (state.detailCache.has(kpId)) return state.detailCache.get(kpId);
    const res = await fetch(`data/kps/${encodeURIComponent(kpId)}.json`, { cache: 'no-store' });
    if (!res.ok) throw new Error('加载知识点失败: ' + kpId);
    const data = await res.json();
    state.detailCache.set(kpId, data);
    return data;
  }

  function chapterOf(no) { return state.graph.chapters.find((c) => c.no === no); }
  function sectionOf(id) { return (state.graph.sections || []).find((s) => s.id === id); }

  async function openKp(kpId, opts) {
    const node = state.kpByKpId.get(kpId);
    if (!node) return;
    opts = opts || {};
    state.activeKp = kpId;
    state.detailNode = node;
    state.currentDetail = null;
    state.tabRendered = {};
    showDetail();

    // 立即渲染头部（避免等待请求造成空白）
    renderKpHeader(node);
    $('#detail-tabs').classList.remove('hidden');
    $('#pane-overview').classList.add('hidden');
    state.activeTab = 'jj';
    setActiveTab('jj');
    $('#pane-jj').innerHTML = '<p class="loading-md">正在展开精讲…</p>';
    $('#pane-yw').innerHTML = '';
    $('#pane-yw').classList.add('hidden');
    $('#pane-jj').classList.remove('hidden');
    $('#detail-scroll').scrollTop = 0;

    let detail;
    try {
      detail = await loadKpDetail(kpId);
    } catch (err) {
      $('#pane-jj').innerHTML = `<p style="color:#fca5a5">加载失败：${escapeHtml(String(err.message || err))}</p>`;
      return;
    }
    if (state.activeKp !== kpId) return; // 用户已切换

    $('#detail-chars').textContent = `${formatNum(detail.chars || ((detail.yuanwen || '').length + (detail.jingjiang || '').length))} 字`;
    state.currentDetail = detail;
    renderMd($('#pane-jj'), detail.jingjiang || '（暂无结构化精讲，请在维护台中补充后保存）');
    state.tabRendered = { jj: true, yw: false };

    if (opts.focus) focusNode(node);
  }

  function renderKpHeader(node) {
    const ch = chapterOf(node.chapter);
    const sec = sectionOf(node.section);
    const crumbs = [];
    crumbs.push(`<span class="crumb-part" data-open-chapter="${node.chapter}">${escapeHtml(ch ? ch.title : '第' + node.chapter + '章')}</span>`);
    if (sec) crumbs.push(`<span class="crumb-part" data-open-section="${escapeHtml(sec.id)}">${escapeHtml(sec.title)}</span>`);
    $('#detail-crumb').innerHTML = crumbs.join(' <span style="opacity:.5">/</span> ');
    bindCrumbClicks();
    $('#detail-title').textContent = node.title;

    const imp = node.importance || 2;
    const stars = '★'.repeat(imp) + '☆'.repeat(Math.max(0, 3 - imp));
    const impLabel = imp === 3 ? '重点' : imp === 2 ? '常考' : '了解';
    $('#detail-meta').innerHTML = `<span class="stars" title="重要度">${stars}</span>` +
      `<span class="chip">${impLabel}</span>` +
      `<span class="chip">KP ${escapeHtml(node.kp_id)}</span>` +
      `<label class="master-toggle" title="标记已掌握"><input type="checkbox" id="master-check" ${state.mastered.has(node.kp_id) ? 'checked' : ''}> 已掌握</label>`;
    const cb = $('#master-check');
    if (cb) {
      cb.addEventListener('change', () => {
        if (cb.checked) state.mastered.add(node.kp_id); else state.mastered.delete(node.kp_id);
        saveMastered();
        updateProgress();
      });
    }

    const tagHtml = [];
    (node.tags || []).forEach((t) => tagHtml.push(`<span class="tag">${escapeHtml(t)}</span>`));
    (node.aliases || []).forEach((a) => tagHtml.push(`<span class="tag alias">${escapeHtml(a)}</span>`));
    $('#detail-tags').innerHTML = tagHtml.join('');
    $('#detail-summary').innerHTML = `<strong style="color:#bae6fd">摘要</strong>　${escapeHtml(node.summary || '')}`;
    $('#detail-exam').innerHTML = node.exam ? `<strong>考点</strong>　${escapeHtml(node.exam)}` : '';

    const links = (node.links || []).filter((id) => state.kpByKpId.has(id));
    if (links.length) {
      $('#detail-links').innerHTML = `<span class="related-label">关联知识点</span>` + links.map((id) => {
        const target = state.kpByKpId.get(id);
        return `<button class="rel-chip" data-kp="${escapeHtml(id)}" title="${escapeHtml(target.title)}">${escapeHtml(id)} ${escapeHtml(shortTitle(target.title))}</button>`;
      }).join('');
      $('#detail-links').querySelectorAll('.rel-chip').forEach((b) => {
        b.addEventListener('click', () => {
          const id = b.dataset.kp;
          openKp(id, { focus: true });
        });
      });
    } else {
      $('#detail-links').innerHTML = '';
    }
  }

  function shortTitle(t) {
    const s = String(t || '').replace(/^\d+(\.\d+)*\s*/, '');
    return s.length > 14 ? s.slice(0, 14) + '…' : s;
  }

  function bindCrumbClicks() {
    $('#detail-crumb').querySelectorAll('[data-open-chapter]').forEach((el) => {
      el.addEventListener('click', () => {
        const ch = Number(el.dataset.openChapter);
        const node = state.graph.nodes.find((n) => n.type === 'chapter' && n.chapter === ch);
        if (node) openChapter(node);
      });
    });
    $('#detail-crumb').querySelectorAll('[data-open-section]').forEach((el) => {
      el.addEventListener('click', () => {
        const node = state.graph.nodes.find((n) => n.type === 'section' && n.section === el.dataset.openSection);
        if (node) openSection(node);
      });
    });
  }

  function setActiveTab(tab) {
    state.activeTab = tab;
    document.querySelectorAll('#detail-tabs .tab').forEach((b) => {
      b.classList.toggle('active', b.dataset.tab === tab);
    });
    $('#pane-jj').classList.toggle('hidden', tab !== 'jj');
    $('#pane-yw').classList.toggle('hidden', tab !== 'yw');
  }

  function ensureTabRendered(tab) {
    if (!state.currentDetail) return;
    if (state.tabRendered && state.tabRendered[tab]) return;
    if (!state.tabRendered) state.tabRendered = {};
    if (tab === 'yw') {
      renderMd($('#pane-yw'), state.currentDetail.yuanwen || '（暂无教材原文）');
    } else if (tab === 'jj') {
      renderMd($('#pane-jj'), state.currentDetail.jingjiang || '（暂无结构化精讲）');
    }
    state.tabRendered[tab] = true;
  }

  function openSection(node) {
    state.activeKp = null;
    state.detailNode = node;
    state.currentDetail = null;
    showDetail();
    const ch = chapterOf(node.chapter);
    $('#detail-crumb').innerHTML = `<span class="crumb-part" data-open-chapter="${node.chapter}">${escapeHtml(ch ? ch.title : '')}</span> <span style="opacity:.5">/</span> 节`;
    bindCrumbClicks();
    $('#detail-title').textContent = node.title;
    const kpNodes = state.kps.filter((k) => k.section === node.section);
    $('#detail-meta').innerHTML = `<span class="chip">共 ${kpNodes.length} 个知识点</span>`;
    $('#detail-tags').innerHTML = '';
    $('#detail-summary').innerHTML = node.summary ? `<strong style="color:#bae6fd">节导语</strong>　${escapeHtml(node.summary)}` : '选择下方知识点进入精讲。';
    $('#detail-exam').innerHTML = '';
    $('#detail-links').innerHTML = '';
    $('#detail-tabs').classList.add('hidden');
    $('#pane-jj').classList.add('hidden');
    $('#pane-yw').classList.add('hidden');
    const ov = $('#pane-overview');
    ov.classList.remove('hidden');
    const cards = kpNodes.map((k) => kpCardHtml(k)).join('');
    const secInfo = sectionOf(node.section);
    const pre = secInfo && secInfo.preamble;
    ov.innerHTML = `<div id="overview-intro" class="overview-intro md"></div>` +
      `<div class="ov-label">${kpNodes.length} 个知识点</div><div class="kp-cards">${cards}</div>`;
    const intro = ov.querySelector('#overview-intro');
    if (pre) {
      renderMd(intro, pre);
    } else {
      intro.textContent = node.summary || '选择下方知识点进入精讲。';
    }
    bindKpCards(ov);
    $('#detail-scroll').scrollTop = 0;
  }

  function openChapter(node) {
    state.activeKp = null;
    state.detailNode = node;
    state.currentDetail = null;
    showDetail();
    const ch = chapterOf(node.chapter);
    $('#detail-crumb').innerHTML = '章节星域';
    $('#detail-title').textContent = ch ? ch.title : node.title;
    const secs = (state.graph.sections || []).filter((s) => s.chapter === node.chapter);
    const kpNodes = state.kps.filter((k) => k.chapter === node.chapter);
    $('#detail-meta').innerHTML = `<span class="chip">${secs.length} 节</span><span class="chip">${kpNodes.length} 个知识点</span>`;
    $('#detail-tags').innerHTML = '';
    $('#detail-summary').innerHTML = `本章共 ${secs.length} 节、${kpNodes.length} 个知识点。点击小节或知识点进入阅读。`;
    $('#detail-exam').innerHTML = '';
    $('#detail-links').innerHTML = '';
    $('#detail-tabs').classList.add('hidden');
    $('#pane-jj').classList.add('hidden');
    $('#pane-yw').classList.add('hidden');
    const ov = $('#pane-overview');
    ov.classList.remove('hidden');
    let html = '';
    if (ch) {
      html += `<div style="margin-bottom:14px"><button class="rel-chip" data-focus-chapter="${ch.no}">◎ 在星图中聚焦本章</button></div>`;
    }
    for (const s of secs) {
      const skps = kpNodes.filter((k) => k.section === s.id);
      html += `<div class="sec-block"><h3>${escapeHtml(s.title)}</h3><div class="kp-cards">${skps.map(kpCardHtml).join('')}</div></div>`;
    }
    ov.innerHTML = html;
    bindKpCards(ov);
    const fb = ov.querySelector('[data-focus-chapter]');
    if (fb) fb.addEventListener('click', () => focusChapter(Number(fb.dataset.focusChapter)));
    $('#detail-scroll').scrollTop = 0;
  }

  function kpCardHtml(k) {
    const ch = chapterOf(k.chapter);
    const color = ch ? ch.color : '#7dd3fc';
    const imp = k.importance || 2;
    const stars = '★'.repeat(imp) + '☆'.repeat(Math.max(0, 3 - imp));
    return `<div class="kp-card" data-kp="${escapeHtml(k.kp_id)}">` +
      `<div class="kc-title"><span class="c-dot" style="width:7px;height:7px;border-radius:50%;background:${color};box-shadow:0 0 8px ${color}"></span>` +
      `${escapeHtml(k.title)} <span style="color:#fbbf24;font-size:11px;letter-spacing:1px">${stars}</span></div>` +
      `<div class="kc-sum">${escapeHtml(k.summary || '')}</div></div>`;
  }

  function bindKpCards(root) {
    root.querySelectorAll('.kp-card').forEach((el) => {
      el.addEventListener('click', () => openKp(el.dataset.kp, { focus: true }));
    });
  }

  function focusNode(node) {
    if (!state.cosmograph || !node) return;
    const idx = state.nodeIndex.get(node.id);
    if (idx === undefined) return;
    try {
      state.cosmograph.selectPoint(idx, false, true);
      state.cosmograph.fitViewByIndices(connectedIndices(idx), 900, 0.56);
    } catch (e) {
      try { state.cosmograph.zoomToPoint(idx, 800, 2.6, true); } catch (e2) {}
    }
  }

  function connectedIndices(idx) {
    const node = state.nodes[idx];
    const out = new Set([idx]);
    const adj = state.adjacency.get(node.id) || [];
    for (const a of adj) {
      const j = state.nodeIndex.get(a.id);
      if (j !== undefined) out.add(j);
    }
    return Array.from(out);
  }

  /* ================= Markdown 渲染 ================= */
  function mdToHtml(md) {
    const lib = window.marked;
    const parser = typeof lib === 'function' ? lib : (lib && typeof lib.parse === 'function' ? lib.parse.bind(lib) : null);
    if (!parser) return escapeHtml(md).replace(/\n/g, '<br>');
    try {
      return parser(md, { gfm: true, breaks: false });
    } catch (e) {
      console.warn('marked parse error', e);
      return escapeHtml(md).replace(/\n/g, '<br>');
    }
  }

  function renderMd(el, md) {
    el.innerHTML = mdToHtml(md || '');
    // 表格横向滚动包裹
    el.querySelectorAll('table').forEach((t) => {
      if (t.parentElement && !t.parentElement.classList.contains('table-wrap')) {
        const w = document.createElement('div');
        w.className = 'table-wrap';
        t.parentNode.insertBefore(w, t);
        w.appendChild(t);
      }
    });
    // 图片点击放大
    el.querySelectorAll('img').forEach((img) => {
      img.loading = 'lazy';
      if (!img.getAttribute('alt')) img.setAttribute('alt', '插图');
      img.addEventListener('click', () => openLightbox(img.getAttribute('src'), img.getAttribute('alt') || ''));
    });
    // 外链新窗口
    el.querySelectorAll('a').forEach((a) => {
      const href = a.getAttribute('href') || '';
      if (/^https?:\/\//i.test(href)) { a.target = '_blank'; a.rel = 'noopener noreferrer'; }
    });
    // 数学公式
    if (typeof window.renderMathInElement === 'function') {
      try {
        window.renderMathInElement(el, {
          delimiters: [
            { left: '$$', right: '$$', display: true },
            { left: '$', right: '$', display: false },
            { left: '\\[', right: '\\]', display: true },
            { left: '\\(', right: '\\)', display: false },
          ],
          throwOnError: false,
          strict: 'ignore',
        });
      } catch (e) { console.warn('katex render error', e); }
    }
  }

  function openLightbox(src, alt) {
    if (!src) return;
    const lb = $('#lightbox');
    const img = $('#lightbox-img');
    img.src = src; img.alt = alt || '';
    lb.hidden = false;
  }
  function closeLightbox() {
    const lb = $('#lightbox');
    lb.hidden = true;
    $('#lightbox-img').src = '';
  }

  /* ================= 事件绑定 ================= */
  function bindUI() {
    // 详情关闭 / 点击遮罩
    $('#detail-close').addEventListener('click', closeDetail);
    $('#lightbox').addEventListener('click', (e) => {
      if (e.target.id !== 'lightbox-img') closeLightbox();
    });
    $('#lightbox-close').addEventListener('click', closeLightbox);

    // 详情 Tab
    document.querySelectorAll('#detail-tabs .tab').forEach((btn) => {
      btn.addEventListener('click', () => {
        const tab = btn.dataset.tab;
        setActiveTab(tab);
        ensureTabRendered(tab);
      });
    });

    // 搜索
    const input = $('#search');
    const clear = $('#search-clear');
    let t = null;
    input.addEventListener('input', () => {
      clear.classList.toggle('show', input.value.length > 0);
      clearTimeout(t);
      t = setTimeout(() => doSearch(input.value), 90);
    });
    input.addEventListener('focus', () => { if (input.value.trim()) doSearch(input.value); });
    input.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown') { e.preventDefault(); moveSearchCursor(1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); moveSearchCursor(-1); }
      else if (e.key === 'Enter') {
        e.preventDefault();
        const node = state.searchItems[state.searchCursor >= 0 ? state.searchCursor : 0];
        if (node) selectSearchNode(node);
      } else if (e.key === 'Escape') {
        $('#search-results').classList.remove('open');
        input.blur();
      }
    });
    clear.addEventListener('click', () => {
      input.value = '';
      clear.classList.remove('show');
      doSearch('');
      input.focus();
    });
    document.addEventListener('click', (e) => {
      if (!e.target.closest('.search-wrap')) $('#search-results').classList.remove('open');
    });

    // 章节过滤 / 重置
    $('#btn-all-chapters').addEventListener('click', () => focusChapter(null));
    $('#btn-fit').addEventListener('click', () => focusChapter(null));
    $('#btn-sidebar').addEventListener('click', () => {
      const sb = $('#sidebar');
      sb.classList.toggle('hidden');
      $('#btn-sidebar').classList.toggle('active', !sb.classList.contains('hidden'));
    });
    $('#btn-sidebar').classList.add('active');
    if (window.innerWidth <= 860) {
      $('#sidebar').classList.add('hidden');
      $('#btn-sidebar').classList.remove('active');
    }

    // 重新布局
    $('#btn-relayout').addEventListener('click', () => {
      if (!state.cosmograph) return;
      try {
        state.cosmograph.unselectAllPoints();
        state.cosmograph.start(1);
        setTimeout(() => { try { state.cosmograph.fitView(1000, 0.24); } catch (e) {} }, 2400);
      } catch (e) {}
    });

    // 暂停 / 继续
    $('#btn-pause').addEventListener('click', () => {
      if (!state.cosmograph) return;
      state.paused = !state.paused;
      try {
        if (state.paused) state.cosmograph.pause(); else state.cosmograph.unpause();
      } catch (e) {}
      const b = $('#btn-pause');
      b.textContent = state.paused ? '▶ 继续' : '⏸ 暂停';
      b.classList.toggle('active', state.paused);
    });

    // 键盘
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        if (!$('#lightbox').hidden) { closeLightbox(); return; }
        if ($('#search-results').classList.contains('open')) { $('#search-results').classList.remove('open'); return; }
        if ($('#detail').classList.contains('open')) closeDetail();
      }
      if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        input.focus(); input.select();
      }
    });
  }

  function escapeHtml(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }
  function formatNum(n) {
    n = Number(n) || 0;
    return n >= 1000 ? (n / 1000).toFixed(1) + 'k' : String(n);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
