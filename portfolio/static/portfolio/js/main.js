(() => {
  "use strict";

  const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- Sticky Header & Mobile Drawer ---------- */
  const siteHeader = document.getElementById("siteHeader");
  const menuToggle = document.getElementById("menuToggle");
  const navMenu = document.getElementById("navMenu");
  const navLinks = Array.from(document.querySelectorAll(".nav-link"));

  const closeMenu = () => {
    if (!navMenu || !menuToggle) return;
    navMenu.classList.remove("is-open");
    menuToggle.setAttribute("aria-expanded", "false");
  };

  if (menuToggle && navMenu) {
    menuToggle.addEventListener("click", () => {
      const nextOpen = !navMenu.classList.contains("is-open");
      navMenu.classList.toggle("is-open", nextOpen);
      menuToggle.setAttribute("aria-expanded", String(nextOpen));
    });

    navLinks.forEach((link) => {
      link.addEventListener("click", closeMenu);
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") closeMenu();
    });
  }

  /* ---------- Scroll Spy & Subtle Hero Parallax ---------- */
  const portraitFrame = document.getElementById("portraitFrame");
  const orbitTiles = Array.from(document.querySelectorAll(".orbit-tile"));
  const sections = navLinks
    .map((link) => document.getElementById(link.dataset.section))
    .filter(Boolean);

  let ticking = false;
  const updateOnScroll = () => {
    const scrollY = window.scrollY;
    if (siteHeader) {
      siteHeader.classList.toggle("is-scrolled", scrollY > 36);
    }

    if (!prefersReducedMotion && portraitFrame && scrollY < window.innerHeight * 1.2) {
      const progress = Math.min(scrollY / 600, 1);
      portraitFrame.style.setProperty("--hero-shift", `${(progress * -18).toFixed(1)}px`);
      portraitFrame.style.setProperty("--hero-scale", `${(1 + progress * 0.035).toFixed(3)}`);
      orbitTiles.forEach((tile) => {
        const depth = Number(tile.dataset.depth || 16);
        tile.style.transform = `translate3d(0, ${(progress * depth).toFixed(1)}px, 0)`;
      });
    }

    // Active section highlight
    const probeY = scrollY + window.innerHeight * 0.34;
    let activeId = sections[0]?.id || "top";
    for (const sec of sections) {
      if (sec.offsetTop <= probeY) {
        activeId = sec.id;
      }
    }
    navLinks.forEach((link) => {
      link.classList.toggle("is-active", link.dataset.section === activeId);
    });

    ticking = false;
  };

  window.addEventListener(
    "scroll",
    () => {
      if (!ticking) {
        window.requestAnimationFrame(updateOnScroll);
        ticking = true;
      }
    },
    { passive: true }
  );
  updateOnScroll();

  /* ---------- Scroll Reveal Observer ---------- */
  const revealNodes = document.querySelectorAll("[data-reveal]");
  if ("IntersectionObserver" in window && !prefersReducedMotion) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.14, rootMargin: "0px 0px -40px 0px" }
    );
    revealNodes.forEach((node) => observer.observe(node));
  } else {
    revealNodes.forEach((node) => node.classList.add("is-visible"));
  }

  /* ---------- Copy-to-Clipboard Chips ---------- */
  const copyToast = document.getElementById("copyToast");
  let toastTimer = null;

  const showToast = (text) => {
    if (!copyToast) return;
    copyToast.textContent = text;
    copyToast.classList.add("is-visible");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => {
      copyToast.classList.remove("is-visible");
    }, 2300);
  };

  document.querySelectorAll("[data-copy]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const value = btn.dataset.copy;
      if (!value) return;
      try {
        await navigator.clipboard.writeText(value);
        showToast(`Copied "${value}" to clipboard`);
      } catch {
        showToast(value);
      }
    });
  });

  /* ---------- Interactive Hobbies Switcher ---------- */
  const hobbyTabs = Array.from(document.querySelectorAll(".hobby-tab"));
  const hobbyPanels = Array.from(document.querySelectorAll("[data-hobby-panel]"));

  hobbyTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const targetId = tab.dataset.hobby;
      hobbyTabs.forEach((t) => {
        const active = t === tab;
        t.classList.toggle("is-active", active);
        t.setAttribute("aria-selected", String(active));
      });
      hobbyPanels.forEach((panel) => {
        panel.classList.toggle("is-active", panel.dataset.hobbyPanel === targetId);
      });
    });
  });

  /* ---------- Interactive Project Modal ---------- */
  const projectDialog = document.getElementById("projectDialog");
  const dialogTitle = document.getElementById("dialogTitle");
  const dialogMeta = document.getElementById("dialogMeta");
  const dialogDesc = document.getElementById("dialogDesc");
  const dialogTags = document.getElementById("dialogTags");
  const dialogClose = document.getElementById("dialogClose");

  if (projectDialog) {
    document.querySelectorAll(".project-card").forEach((card) => {
      card.addEventListener("click", () => {
        dialogTitle.textContent = card.dataset.title || "";
        dialogMeta.textContent = `${card.dataset.year || ""} · ${card.dataset.category || ""}`;
        dialogDesc.textContent = card.dataset.description || "";
        dialogTags.innerHTML = "";
        (card.dataset.tech || "")
          .split(",")
          .map((t) => t.trim())
          .filter(Boolean)
          .forEach((tech) => {
            const chip = document.createElement("span");
            chip.className = "tag-chip";
            chip.textContent = tech;
            dialogTags.appendChild(chip);
          });
        projectDialog.showModal();
      });
    });

    if (dialogClose) {
      dialogClose.addEventListener("click", () => projectDialog.close());
    }

    projectDialog.addEventListener("click", (event) => {
      if (event.target === projectDialog) {
        projectDialog.close();
      }
    });
  }

  /* ---------- Toolkit Filter & Active Tool Inspector ---------- */
  const filterBtns = Array.from(document.querySelectorAll(".filter-btn"));
  const toolCards = Array.from(document.querySelectorAll(".tool-card"));
  const inspectorName = document.getElementById("inspectorName");
  const inspectorNote = document.getElementById("inspectorNote");

  const selectTool = (card) => {
    toolCards.forEach((c) => c.classList.remove("is-selected"));
    card.classList.add("is-selected");
    if (inspectorName) inspectorName.textContent = card.dataset.toolName || "";
    if (inspectorNote) inspectorNote.textContent = card.dataset.toolNote || "";
  };

  toolCards.forEach((card) => {
    card.addEventListener("click", () => selectTool(card));
    card.addEventListener("mouseenter", () => selectTool(card));
  });

  filterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const filter = btn.dataset.filter;
      filterBtns.forEach((b) => b.classList.toggle("is-active", b === btn));

      let firstVisible = null;
      toolCards.forEach((card) => {
        const show = filter === "all" || card.dataset.category === filter;
        card.classList.toggle("is-hidden", !show);
        if (show && !firstVisible) firstVisible = card;
      });
      if (firstVisible) selectTool(firstVisible);
    });
  });

  /* ---------- Django-Powered Contact Form ---------- */
  const contactForm = document.getElementById("contactForm");
  const submitBtn = document.getElementById("submitBtn");
  const formStatus = document.getElementById("formStatus");

  const getCsrfToken = () => {
    const input = contactForm?.querySelector('input[name="csrfmiddlewaretoken"]');
    if (input?.value) return input.value;
    const match = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
    return match ? decodeURIComponent(match[1]) : "";
  };

  const clearFieldErrors = () => {
    contactForm?.querySelectorAll(".field-error").forEach((el) => {
      el.textContent = "";
    });
  };

  if (contactForm) {
    contactForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      clearFieldErrors();
      if (formStatus) {
        formStatus.textContent = "";
        formStatus.classList.remove("is-error");
      }

      const formData = new FormData(contactForm);
      const name = String(formData.get("name") || "").trim();
      const email = String(formData.get("email") || "").trim();
      const message = String(formData.get("message") || "").trim();

      let hasClientError = false;
      if (name.length < 2) {
        const err = contactForm.querySelector('[data-error-for="name"]');
        if (err) err.textContent = "Please enter your name.";
        hasClientError = true;
      }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
        const err = contactForm.querySelector('[data-error-for="email"]');
        if (err) err.textContent = "Please enter a valid email address.";
        hasClientError = true;
      }
      if (message.length < 10) {
        const err = contactForm.querySelector('[data-error-for="message"]');
        if (err) err.textContent = "Please write at least 10 characters.";
        hasClientError = true;
      }
      if (hasClientError) return;

      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.classList.add("is-loading");
      }

      try {
        const response = await fetch(contactForm.action, {
          method: "POST",
          headers: {
            "X-Requested-With": "XMLHttpRequest",
            "Accept": "application/json",
            "X-CSRFToken": getCsrfToken(),
          },
          body: formData,
        });
        const data = await response.json();

        if (response.ok && data.ok) {
          contactForm.reset();
          if (formStatus) {
            formStatus.textContent = data.message;
            formStatus.classList.remove("is-error");
          }
        } else {
          if (data.errors) {
            Object.entries(data.errors).forEach(([field, msgs]) => {
              const target = contactForm.querySelector(`[data-error-for="${field}"]`);
              if (target && Array.isArray(msgs) && msgs.length) {
                target.textContent = msgs[0];
              }
            });
          }
          if (formStatus) {
            formStatus.textContent = data.message || "Unable to send message.";
            formStatus.classList.add("is-error");
          }
        }
      } catch {
        if (formStatus) {
          formStatus.textContent = "Network error while sending. Please try again.";
          formStatus.classList.add("is-error");
        }
      } finally {
        if (submitBtn) {
          submitBtn.disabled = false;
          submitBtn.classList.remove("is-loading");
        }
      }
    });
  }
})();
