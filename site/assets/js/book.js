(() => {
  const status = document.createElement("p");
  status.className = "visually-hidden";
  status.setAttribute("role", "status");
  document.body.append(status);

  const copyText = async (text) => {
    if (navigator.clipboard && window.isSecureContext) {
      try {
        await navigator.clipboard.writeText(text);
        return;
      } catch {
        // Embedded or permission-restricted pages refuse the Clipboard API.
      }
    }
    const area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.append(area);
    area.select();
    const copied = document.execCommand("copy");
    area.remove();
    if (!copied) {
      throw new Error("copy command was refused");
    }
  };

  const selectContents = (node) => {
    const range = document.createRange();
    range.selectNodeContents(node);
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
  };

  for (const block of document.querySelectorAll("figure.code:not(.output)")) {
    const caption = block.querySelector("figcaption");
    const code = block.querySelector("pre code");
    if (!caption || !code) {
      continue;
    }
    const button = document.createElement("button");
    button.type = "button";
    button.className = "copy-button";
    button.textContent = "Copy";
    button.addEventListener("click", async () => {
      try {
        await copyText(code.textContent);
        button.textContent = "Copied";
        status.textContent = "Code copied to the clipboard.";
      } catch {
        selectContents(code);
        button.textContent = "Selected: press Ctrl+C";
        status.textContent = "Code selected. Press Control and C to copy it.";
      }
      window.setTimeout(() => {
        button.textContent = "Copy";
        status.textContent = "";
      }, 2000);
    });
    caption.append(button);
  }

  const TAB_KEY = "multiome-guide-tab";
  const groups = [...document.querySelectorAll(".code-tabs")];
  let panelCount = 0;

  const choose = (name, remember) => {
    for (const group of groups) {
      const tabs = [...group.querySelectorAll('[role="tab"]')];
      if (!tabs.some((tab) => tab.dataset.tab === name)) {
        continue;
      }
      for (const tab of tabs) {
        const selected = tab.dataset.tab === name;
        tab.setAttribute("aria-selected", String(selected));
        tab.tabIndex = selected ? 0 : -1;
        document.getElementById(tab.getAttribute("aria-controls")).hidden = !selected;
      }
    }
    if (remember) {
      try {
        localStorage.setItem(TAB_KEY, name);
      } catch {
        // Storage can be disabled; the choice then lasts for this page only.
      }
    }
  };

  for (const group of groups) {
    const panels = [...group.querySelectorAll(":scope > figure.code[data-tab]")];
    if (panels.length < 2) {
      continue;
    }
    const list = document.createElement("div");
    list.className = "tab-list";
    list.setAttribute("role", "tablist");
    list.setAttribute("aria-label", group.dataset.label || "Choose a version");
    for (const panel of panels) {
      panel.id = panel.id || `tab-panel-${++panelCount}`;
      panel.setAttribute("role", "tabpanel");
      const tab = document.createElement("button");
      tab.type = "button";
      tab.className = "tab";
      tab.setAttribute("role", "tab");
      tab.setAttribute("aria-controls", panel.id);
      tab.dataset.tab = panel.dataset.tab;
      tab.textContent = panel.dataset.tab;
      tab.addEventListener("click", () => choose(tab.dataset.tab, true));
      tab.addEventListener("keydown", (event) => {
        if (event.key !== "ArrowRight" && event.key !== "ArrowLeft") {
          return;
        }
        const tabs = [...list.children];
        const step = event.key === "ArrowRight" ? 1 : -1;
        const next = tabs[(tabs.indexOf(tab) + step + tabs.length) % tabs.length];
        choose(next.dataset.tab, true);
        next.focus();
      });
      list.append(tab);
    }
    group.prepend(list);
    group.classList.add("tabs-ready");
  }

  if (groups.length) {
    let saved = null;
    try {
      saved = localStorage.getItem(TAB_KEY);
    } catch {
      saved = null;
    }
    const first = document.querySelector('.code-tabs [role="tab"]');
    const exists = saved && document.querySelector(`.code-tabs [role="tab"][data-tab="${CSS.escape(saved)}"]`);
    if (first) {
      choose(exists ? saved : first.dataset.tab, false);
    }
  }

  const sidebar = document.querySelector(".sidebar");
  const toc = document.getElementById("toc");
  if (sidebar && toc) {
    const expandAll = toc.hasAttribute("data-expand-all");
    for (const chapter of toc.querySelectorAll(".toc-chapter")) {
      const row = chapter.querySelector(".toc-row");
      const list = chapter.querySelector(".subchapters");
      const link = row && row.querySelector("a");
      if (!link || !list || !list.children.length) {
        continue;
      }
      const number = link.querySelector(".num")?.textContent ?? "";
      const toggle = document.createElement("button");
      toggle.type = "button";
      toggle.className = "toc-toggle";
      toggle.setAttribute("aria-controls", list.id);
      const kind = chapter.hasAttribute("data-appendix") ? "appendix" : "chapter";
      toggle.setAttribute("aria-label", `Sections of ${kind} ${number}`);
      const setOpen = (open) => {
        toggle.setAttribute("aria-expanded", String(open));
        list.hidden = !open;
      };
      toggle.addEventListener("click", () => {
        setOpen(toggle.getAttribute("aria-expanded") !== "true");
      });
      setOpen(expandAll || link.getAttribute("aria-current") === "page");
      row.append(toggle);
    }

    const narrow = window.matchMedia("(max-width: 960px)");
    const menu = document.createElement("button");
    menu.type = "button";
    menu.className = "toc-menu";
    menu.setAttribute("aria-controls", "toc");
    const setMenu = (open) => {
      menu.setAttribute("aria-expanded", String(open));
      menu.textContent = open ? "Hide contents" : "Contents";
      sidebar.classList.toggle("toc-collapsed", !open);
    };
    menu.addEventListener("click", () => {
      setMenu(menu.getAttribute("aria-expanded") !== "true");
    });
    toc.addEventListener("click", (event) => {
      if (narrow.matches && event.target.closest("a")) {
        setMenu(false);
      }
    });
    narrow.addEventListener("change", (event) => setMenu(!event.matches));
    toc.before(menu);
    setMenu(!narrow.matches);

    const current = toc.querySelector('.toc-row > a[aria-current="page"]');
    const sectionLinks = current
      ? [...current.closest(".toc-chapter").querySelectorAll('.subchapters a[href^="#"]')]
      : [];
    const sections = sectionLinks
      .map((link) => [link, document.getElementById(link.getAttribute("href").slice(1))])
      .filter(([, heading]) => heading);
    if (sections.length) {
      let scheduled = false;
      const highlight = () => {
        scheduled = false;
        const line = window.innerHeight * 0.3;
        let active = null;
        for (const [link, heading] of sections) {
          if (heading.getBoundingClientRect().top <= line) {
            active = link;
          }
        }
        for (const [link] of sections) {
          link.classList.toggle("is-active", link === active);
        }
      };
      window.addEventListener("scroll", () => {
        if (!scheduled) {
          scheduled = true;
          window.requestAnimationFrame(highlight);
        }
      }, { passive: true });
      highlight();
    }
  }
})();
