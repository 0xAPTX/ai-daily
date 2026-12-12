"use strict";

const EnterpriseRadar = (() => {
  let cached;
  let loadedAt = 0;

  async function load() {
    if (cached && Date.now() - loadedAt < 60000) return cached;
    const bootstrap = document.getElementById("snapshot");
    let data;
    if (bootstrap && !cached) {
      data = JSON.parse(bootstrap.textContent);
    } else {
      const response = await fetch("./data/radar.json", {cache: "no-cache"});
      if (!response.ok) throw new Error("Radar snapshot unavailable");
      data = await response.json();
    }
    if (!Array.isArray(data.current) || !Array.isArray(data.history) || !Array.isArray(data.radars) || !data.details) {
      throw new Error("Unsupported radar snapshot");
    }
    cached = data;
    loadedAt = Date.now();
    return cached;
  }

  function mount(container, data, params) {
    container.innerHTML = `<div class="radar-page">
      <section class="radar-intro" aria-labelledby="heading">
        <h1 id="heading">FDE 与企业 AI 落地</h1>
        <p>追踪企业智能体部署、评测验收和一线交付复盘。</p>
        <div class="radar-totals" id="totals"></div>
      </section>
      <section aria-labelledby="topics">
        <div class="radar-toolbar"><div id="filters" class="radar-filters" aria-label="关注面"></div>
          <label class="radar-search"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/></svg><input id="radar-search" type="search" placeholder="搜索话题、摘要或选题" aria-label="搜索话题"></label>
        </div>
        <div class="radar-section-heading"><h2 id="topics">近期话题</h2><p id="results" class="radar-results" aria-live="polite"></p></div>
        <div id="cards" class="radar-cards"></div>
      </section>
      <div class="radar-secondary">
        <section class="subpanel" aria-labelledby="history"><h2 id="history">14 天记录</h2><ul id="archive" class="radar-links"></ul></section>
        <section class="subpanel" aria-labelledby="references"><h2 id="references">公开案例资料</h2>
          <ul class="radar-links"><li><a href="https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents">Anthropic FDE 的智能体上线流程 ↗</a></li><li><a href="https://openai.com/index/morgan-stanley/">Morgan Stanley 的内部知识助手 ↗</a></li></ul>
        </section>
      </div>
      <dialog id="radar-topic" aria-labelledby="detail-title"><form method="dialog"><button class="radar-button">关闭</button></form><article id="radar-detail"></article></dialog>
    </div>`;
    const root = container.firstElementChild;
    const byId = id => root.querySelector(`#${id}`);
    const momentum = { new: "新起", rising: "升温", steady: "平稳", cooling: "降温" };
    const platform = { x: "X", tiktok: "TikTok", reddit: "Reddit", youtube: "YouTube" };
    const date = new Intl.DateTimeFormat("zh-CN", { month: "short", day: "numeric", timeZone: "Asia/Shanghai" });
    let filter = data.radars.some(radar => radar.id === "fde") ? "fde" : "";
    const search = byId("radar-search");
    const dialog = byId("radar-topic");

    function element(tag, text, className) {
      const node = document.createElement(tag);
      node.textContent = text;
      if (className) node.className = className;
      return node;
    }

    function topicLink(topic) {
      const link = element("a", topic.title);
      link.href = SiteRoutes.href("radar", {topic: topic.id});
      link.dataset.radarTopic = topic.id;
      return link;
    }

    function badges(topic) {
      const group = element("div", "", "radar-badges");
      group.append(element("span", momentum[topic.momentum] ?? "平稳", `radar-badge ${topic.momentum}`));
      if (topic.zhGap) group.append(element("span", "样本内未见中文帖", "radar-badge gap"));
      group.append(element("span", `热度 ${topic.score}`, "radar-badge"));
      return group;
    }

    function bars(values) {
      const chart = element("div", "", "radar-bars");
      if (!values.length) return chart;
      chart.setAttribute("role", "img");
      chart.setAttribute("aria-label", "热度变化，最新记录在右侧");
      const max = Math.max(1, ...values);
      for (const value of values) {
        const bar = element("span", "");
        bar.style.height = `${Math.max(3, 25 * value / max)}px`;
        bar.title = value.toFixed(1);
        chart.append(bar);
      }
      return chart;
    }

    function metric(value, label) {
      const item = element("span", "");
      item.append(element("b", String(value)), document.createTextNode(label));
      return item;
    }

    function render() {
      const needle = search.value.trim().toLocaleLowerCase();
      const includeRadar = topic => !filter || topic.radarId === filter;
      const selected = data.current.map(id => data.details[id].topic).filter(includeRadar);
      const topics = selected.filter(topic => `${topic.title} ${topic.summary} ${topic.angle}`.toLocaleLowerCase().includes(needle));
      byId("totals").replaceChildren(metric(selected.length, "个话题"), metric(selected.filter(topic => topic.momentum === "rising" || topic.momentum === "new").length, "个新起或升温"), metric(selected.reduce((count, topic) => count + topic.posts, 0), "条证据帖"));
      byId("results").textContent = topics.length ? `当前 ${topics.length} 个` : "没有匹配的话题";
      byId("cards").replaceChildren(...topics.map(topic => {
        const card = element("article", "", "radar-card");
        const top = element("div", "", "radar-card-top");
        const body = element("div", "", "radar-card-body");
        const heading = element("h3", "");
        heading.append(topicLink(topic));
        top.append(badges(topic), heading);
        body.append(element("p", `${topic.radarName} · ${topic.posts} 帖`, "radar-meta"), element("p", topic.summary));
        if (topic.angle) body.append(element("p", topic.angle, "radar-angle"));
        if (topic.spark?.length) body.append(bars(topic.spark));
        card.append(top, body);
        return card;
      }));
      const historical = data.history.map(id => data.details[id].topic).filter(includeRadar);
      byId("archive").replaceChildren(...historical.map(topic => {
        const item = element("li", "");
        item.append(element("time", date.format(topic.firstSeen), "radar-meta"), topicLink(topic));
        return item;
      }));
      if (!historical.length) byId("archive").append(element("li", "这段时间暂无记录。", "radar-meta"));
      for (const button of byId("filters").children) button.setAttribute("aria-pressed", String(button.dataset.radar === filter));
    }

    function sourceLink(post, label) {
      const url = safeURL(post.url);
      if (url === "#") return element("strong", label);
      const link = element("a", label);
      link.href = url;
      link.rel = "noopener noreferrer";
      return link;
    }

    function openTopic(key) {
      if (!key || !Object.hasOwn(data.details, key)) return;
      const { topic } = data.details[key];
      const posts = data.details[key].posts ?? [];
      const snaps = data.details[key].snaps ?? [];
      const heading = element("h2", topic.title);
      heading.id = "detail-title";
      const evidence = element("ul", "", "radar-evidence");
      for (const post of posts) {
        const item = element("li", "");
        const label = `${platform[post.platform] ?? post.platform} · @${post.author}`;
        item.append(sourceLink(post, label), element("p", post.text, "note"));
        evidence.append(item);
      }
      const button = element("button", "复制选题简报", "radar-button");
      const copyStatus = element("p", "", "radar-meta");
      copyStatus.setAttribute("role", "status");
      button.addEventListener("click", async () => {
        const lines = [data.demo ? "> 演示数据，以下话题和帖子为模拟样本。" : "", `# ${topic.title}`, topic.summary, topic.angle, ...posts.slice(0, 5).map(post => `${post.text}${post.url ? ` ${post.url}` : ""}`)];
        try {
          await navigator.clipboard.writeText(lines.filter(Boolean).join("\n\n"));
          copyStatus.textContent = "已复制";
        } catch {
          copyStatus.textContent = "浏览器未允许复制，可以选中内容手动复制。";
        }
      });
      byId("radar-detail").replaceChildren(heading, badges(topic), element("p", topic.summary), bars(snaps.map(snap => snap.heat)), element("p", topic.angle, "radar-angle"), button, copyStatus, element("h3", data.demo ? "模拟证据帖" : "证据帖"), evidence);
      if (!dialog.open) dialog.showModal();
    }

    for (const radar of [{ id: "", name: "全部" }, ...data.radars]) {
      const button = element("button", radar.name, "radar-filter");
      button.dataset.radar = radar.id;
      button.addEventListener("click", () => { filter = radar.id; render(); });
      byId("filters").append(button);
    }
    search.addEventListener("input", render);
    root.addEventListener("click", event => {
      const link = event.target.closest("[data-radar-topic]");
      if (!link || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      history.pushState(null, "", link.href);
      openTopic(link.dataset.radarTopic);
    });
    dialog.addEventListener("close", () => {
      if (dialog.isConnected && SiteRoutes.current().name === "radar") {
        history.replaceState(null, "", SiteRoutes.href("radar"));
      }
    });
    render();
    openTopic(params.get("topic"));
  }

  return {load, mount};
})();
