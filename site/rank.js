'use strict';
const GrowthRank = (() => {
  const tiers = {all:'全部', small:'1 万以下', mid:'1–10 万', large:'10–100 万'};
  const sorts = {gained:'净涨粉', pct:'涨幅', followers:'粉丝数'};
  const batch = 30;

  async function load(){
    const response = await fetch('./data/rank.json', {cache:'no-cache'});
    if(!response.ok) throw new Error('Rank unavailable');
    const snapshot = await response.json();
    if(!snapshot.rise?.length) throw new Error('No ranking');
    return snapshot;
  }

  function trend(values){
    if(values.length < 2) return '—';
    const min = Math.min(...values), span = Math.max(...values) - min || 1;
    const points = values.map((v,i) => [2 + i*108/(values.length-1), 31 - (v-min)*27/span]
      .map(n => n.toFixed(1)).join(','));
    const end = points.at(-1).split(',')[1];
    const label = '最近 '+values.length+' 个记录点，粉丝数 '+num(values[0])+' 至 '+num(values.at(-1));
    return `<svg viewBox="0 0 112 36" role="img" aria-label="${label}"><title>${label}</title>
      <polygon points="2,35 ${points.join(' ')} 110,35" stroke="none" fill="currentColor" opacity=".09"/>
      <polyline points="${points.join(' ')}"/><circle cx="110" cy="${end}" r="2" fill="currentColor" stroke="none"/></svg>`;
  }

  function row(item, position){
    const {name, username, avatar, followers, gained, pct, approx, spark, title, summary, summaryAt} = item;
    const image = avatar ? `<img loading="lazy" alt="" referrerpolicy="no-referrer" src="https://wqu.guru${e(avatar)}">` : '';
    const prefix = approx ? '≈' : '';
    const rate = prefix + (pct > 0 ? '+' : '') + pct.toFixed(1) + '%';
    return `<details class="rank-entry">
      <summary class="rank-grid">
        <span class="rank-position" data-place="${position}">${position}</span>
        <span class="rank-user">
          <span class="rank-avatar" aria-hidden="true">${e(Array.from(name)[0])}${image}</span>
          <span class="rank-identity"><strong>${e(name)}</strong><small>@${e(username)}</small></span>
        </span>
        <span class="rank-story">${e(title || '')}</span>
        <span class="rank-trend">${trend(spark)}</span>
        <span class="rank-total">${num(followers)}</span>
        <span class="rank-gain">${prefix}+${num(gained)}<small>${rate}</small></span>
        <span class="rank-rate">${rate}</span>
        <svg class="rank-arrow" viewBox="0 0 20 20" aria-hidden="true"><path d="m5 8 5 5 5-5"/></svg>
      </summary>
      <div class="rank-detail">
        <div><div class="rank-facts">当前粉丝 ${num(followers)} · 净涨粉 ${prefix}+${num(gained)} · 涨幅 ${rate}</div>
        ${summary ? `<p>${e(summary)}</p><small>${e(summaryAt)} · wqu.guru 生成的内容摘要，仅供参考</small>` : ''}
        ${approx ? '<p>≈ 表示按日榜加总的估算值，可能未扣除全部掉粉。</p>' : ''}</div>
        <a aria-label="查看 @${e(username)} 的 X 主页" href="https://x.com/${encodeURIComponent(username)}" target="_blank" rel="noopener noreferrer">@${e(username)} ↗</a>
      </div>
    </details>`;
  }

  function mount(root, snapshot, params){
    const {rise, windowStart, windowEnd, days} = snapshot;
    let tier = Object.hasOwn(tiers,params.get('tier')) ? params.get('tier') : 'all';
    let sort = Object.hasOwn(sorts,params.get('sort')) ? params.get('sort') : 'gained';
    let limit = batch;
    const stale = Date.now() - Date.parse(windowEnd+'T00:00:00Z') >= 3*86400000;
    const filters = Object.entries(tiers).map(([id,label]) =>
      `<button data-tier="${id}" aria-pressed="${tier===id}">${label}<span>${id==='all'?rise.length:rise.filter(r=>r.tier===id).length}</span></button>`).join('');
    root.innerHTML = `<section class="rank-page">
      <header class="rank-heading">
        <div><h1>X 涨粉榜</h1><p>中文创作者 · 7 天净增至少 1,000，粉丝少于 100 万。</p></div>
        <div class="rank-dates"><b>${e(windowStart)} 至 ${e(windowEnd)} · UTC</b>
          <p>数据来自 <a href="https://wqu.guru/newshub/rank" target="_blank" rel="noopener noreferrer">wqu.guru ↗</a> · Tutti</p></div>
      </header>
      ${stale || days<7 ? `<p class="notice">${stale?'最新数据暂未同步，当前展示上次发布的榜单。':''}${days<7?'本期仅有 '+num(days)+' 天日榜记录。':''}</p>` : ''}
      <div class="rank-tools">
        <div class="rank-filters" role="group" aria-label="按粉丝数筛选">${filters}</div>
        <label class="rank-search"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10" cy="10" r="6.5"/><path d="m15 15 5 5"/></svg>
          <input type="search" placeholder="搜索昵称或 @账号" aria-label="搜索昵称或账号"></label>
        <select aria-label="降序排列">${Object.entries(sorts).map(([id,name])=>`<option value="${id}" ${sort===id?'selected':''}>${name} ↓</option>`).join('')}</select>
      </div>
      <div class="rank-board">
        <div class="rank-grid rank-columns"><span>排名</span><span>创作者</span><span class="rank-story">近期内容</span>
          <span class="rank-trend">粉丝趋势</span><span class="rank-total" data-sort="followers">粉丝数</span>
          <span class="rank-gain" data-sort="gained">净涨粉</span><span class="rank-rate" data-sort="pct">涨幅</span></div>
        <div class="rank-list"></div>
      </div>
      <div class="rank-bottom"><span role="status"></span><button class="quiet-button" hidden>加载更多 ↓</button></div>
      <p class="method-note">净涨粉为期末粉丝数减去统计期前一天的粉丝数。≈ 表示按日榜加总的估算值，可能偏高。趋势图显示最近最多 30 天的粉丝记录。数据仅覆盖来源收录的账号。</p>
    </section>`;

    const page = root.querySelector('.rank-page');
    const list = page.querySelector('.rank-list');
    const more = page.querySelector('.rank-bottom button');
    const search = page.querySelector('input');
    const buttons = page.querySelectorAll('[data-tier]');
    list.addEventListener('error', event => {
      if(event.target.tagName==='IMG') event.target.remove();
    }, true);

    function render(append=false){
      if(!append) limit=batch;
      const q = search.value.trim().replace(/^@/,'').toLowerCase();
      const ranked = rise.filter(item=>tier==='all'||item.tier===tier)
        .sort((a,b)=>b[sort]-a[sort] || b.gained-a.gained);
      const matches = ranked.map((item,i)=>({item,position:i+1}))
        .filter(({item})=>!q || (item.name+' '+item.username).toLowerCase().includes(q));
      const html = matches.slice(append?limit-batch:0,limit).map(({item,position})=>row(item,position)).join('');
      if(append) list.insertAdjacentHTML('beforeend',html);
      else list.innerHTML=html || '<p class="empty">没有匹配的创作者，请更换分档或搜索词。</p>';
      page.querySelector('[role=status]').textContent = `已显示 ${Math.min(limit,matches.length)} / ${matches.length} 位创作者`;
      more.hidden=limit>=matches.length;
      for(const column of page.querySelectorAll('[data-sort]')){
        column.classList.toggle('sorted',column.dataset.sort===sort);
      }
    }
    for(const button of buttons) button.addEventListener('click',()=>{
      tier=button.dataset.tier;
      for(const other of buttons) other.setAttribute('aria-pressed',String(other===button));
      render();
    });
    page.querySelector('select').addEventListener('change',event=>{sort=event.target.value;render();});
    search.addEventListener('input',()=>render());
    more.addEventListener('click',()=>{limit+=batch;render(true);});
    render();
  }
  return {load,mount};
})();
