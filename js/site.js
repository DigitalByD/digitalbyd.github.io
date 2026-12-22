/* DigitalByD — site interactions: navigation, catalog filters, preview modal,
   contact prefill and scroll reveals. The cart itself lives in storefront.js. */
(function () {
    "use strict";

    var root = document.documentElement;
    var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if ("IntersectionObserver" in window && !reduceMotion) {
        root.classList.add("js-reveal");
    }

    function ready(fn) {
        if (document.readyState === "loading") {
            document.addEventListener("DOMContentLoaded", fn);
        } else {
            fn();
        }
    }

    function formatLei(value) {
        return value + " lei";
    }

    /* ------------------------------------------------------------ header */
    function initHeader() {
        var header = document.querySelector("[data-header]");
        var toggle = document.querySelector("[data-menu-toggle]");
        var nav = document.getElementById("mainNav");

        if (header) {
            var onScroll = function () {
                header.classList.toggle("is-scrolled", window.scrollY > 8);
            };
            onScroll();
            window.addEventListener("scroll", onScroll, { passive: true });
        }

        if (!toggle || !nav) return;

        function setOpen(open) {
            if (open && header) {
                nav.style.top = Math.max(header.getBoundingClientRect().bottom, 0) + "px";
            }
            document.body.classList.toggle("menu-open", open);
            toggle.setAttribute("aria-expanded", String(open));
            toggle.setAttribute("aria-label", open ? "Închide meniul" : "Deschide meniul");
        }

        toggle.addEventListener("click", function () {
            setOpen(!document.body.classList.contains("menu-open"));
        });

        nav.addEventListener("click", function (event) {
            if (event.target.closest("a")) setOpen(false);
        });

        document.addEventListener("keydown", function (event) {
            if (event.key === "Escape" && document.body.classList.contains("menu-open")) {
                setOpen(false);
                toggle.focus();
            }
        });

        window.addEventListener("resize", function () {
            if (window.innerWidth > 1080) setOpen(false);
        });
    }

    /* ----------------------------------------------------------- reveal */
    function initReveal() {
        if (!root.classList.contains("js-reveal")) return;
        var items = Array.prototype.slice.call(document.querySelectorAll("[data-reveal], .product-card, .plan-card"));
        items.forEach(function (el) {
            el.setAttribute("data-reveal", "");
            var parent = el.parentElement;
            if (!parent) return;
            var siblings = Array.prototype.filter.call(parent.children, function (c) {
                return c.hasAttribute("data-reveal") || c.classList.contains("product-card") || c.classList.contains("plan-card");
            });
            var i = siblings.indexOf(el);
            if (i > 0) el.style.setProperty("--d", Math.min(i, 4) * 80 + "ms");
        });

        var observer = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add("is-in");
                    observer.unobserve(entry.target);
                }
            });
        }, { rootMargin: "0px 0px -6% 0px", threshold: 0.06 });

        items.forEach(function (el) { observer.observe(el); });
        window.revealNow = function (scope) {
            (scope || document).querySelectorAll("[data-reveal]").forEach(function (el) {
                el.classList.add("is-in");
            });
        };
    }

    /* ---------------------------------------------------------- catalog */
    function initCatalog() {
        var catalog = document.querySelector("[data-catalog]");
        if (!catalog) return;

        var tabs = Array.prototype.slice.call(document.querySelectorAll("[data-filter]"));
        var sections = Array.prototype.slice.call(catalog.querySelectorAll("[data-cat]"));
        var bar = document.querySelector("[data-tabs-bar]");
        var legacy = {};
        try { legacy = JSON.parse(catalog.getAttribute("data-legacy") || "{}"); } catch (err) { legacy = {}; }

        function apply(filter, scroll) {
            var valid = filter === "all" || filter === "extra" || sections.some(function (s) { return s.dataset.cat === filter; });
            if (!valid) filter = "all";

            sections.forEach(function (section) {
                var show = filter === "all" ||
                    section.dataset.cat === filter ||
                    (filter === "extra" && section.hasAttribute("data-extra"));
                section.hidden = !show;
            });

            tabs.forEach(function (tab) {
                var active = tab.dataset.filter === filter ||
                    (filter === "extra" && tab.dataset.filter === "qr");
                tab.classList.toggle("is-active", active);
                tab.setAttribute("aria-pressed", String(active));
                if (active && tab.scrollIntoView && bar) {
                    var strip = tab.parentElement;
                    strip.scrollTo({ left: tab.offsetLeft - 20, behavior: reduceMotion ? "auto" : "smooth" });
                }
            });

            document.querySelectorAll("[data-nav]").forEach(function (link) {
                var key = link.getAttribute("data-nav");
                var match = key === filter || (key === "extra" && ["qr", "save-the-date", "planner", "extra"].indexOf(filter) > -1);
                if (match) link.setAttribute("aria-current", "page");
                else link.removeAttribute("aria-current");
            });

            if (window.revealNow) window.revealNow(catalog);

            if (scroll) {
                var header = document.querySelector("[data-header]");
                var offset = (header ? header.offsetHeight : 0) + (bar ? bar.offsetHeight : 0) - 24;
                var top = catalog.getBoundingClientRect().top + window.scrollY - offset;
                window.scrollTo({ top: Math.max(top, 0), behavior: reduceMotion ? "auto" : "smooth" });
            }
        }

        function fromHash() {
            var hash = decodeURIComponent(window.location.hash.replace("#", ""));
            if (legacy[hash] === "@contact") {
                window.location.replace("contact.html");
                return;
            }
            var filter = legacy[hash] || hash || "all";
            apply(filter, !!hash);
        }

        tabs.forEach(function (tab) {
            tab.addEventListener("click", function () {
                var filter = tab.dataset.filter;
                var url = filter === "all" ? window.location.pathname : "#" + filter;
                history.replaceState(null, "", url);
                apply(filter, true);
            });
        });

        window.addEventListener("hashchange", fromHash);
        fromHash();
    }

    /* ---------------------------------------------------------- preview */
    function initPreview() {
        var modal = document.getElementById("preview");
        var catalog = window.DD_CATALOG;
        if (!modal || !catalog) return;

        var q = function (sel) { return modal.querySelector(sel); };
        var dialog = q(".preview-dialog");
        var frame = q("[data-preview-frame]");
        var image = q("[data-preview-image]");
        var screen = q("[data-preview-screen]");
        var media = q("[data-preview-media]");
        var hint = q("[data-preview-hint]");
        var title = q("[data-preview-title]");
        var cat = q("[data-preview-category]");
        var desc = q("[data-preview-desc]");
        var pkgWrap = q("[data-preview-packages]");
        var options = q("[data-preview-options]");
        var includes = q("[data-preview-includes]");
        var price = q("[data-preview-price]");
        var addBtn = q("[data-preview-add]");
        var added = q("[data-preview-added]");
        var detailsWrap = q("[data-preview-details-wrap]");
        var details = q("[data-preview-details]");

        var shareWa = q("[data-share-wa]");
        var shareCopy = q("[data-share-copy]");
        var shareCopyLabel = q("[data-share-copy-label]");

        var current = null;
        var currentKey = null;
        var lastFocus = null;

        function shareUrl() {
            return "https://digitalbyd.com/shop.html?model=" + encodeURIComponent(currentKey);
        }

        function updateShare() {
            if (!shareWa) return;
            var text = "Uite ce invitație digitală am găsit: " + current.name + " ✨ " + shareUrl();
            if (!/^Invita/.test(current.category || "")) text = "Uite ce am găsit pe DigitalByD: " + current.name + " ✨ " + shareUrl();
            shareWa.href = "https://wa.me/?text=" + encodeURIComponent(text);
            shareCopyLabel.textContent = "Copiază linkul";
        }

        function selectedPackage() {
            var checked = options.querySelector("input:checked");
            if (!checked || !current || !current.packages) return null;
            return current.packages[Number(checked.value)];
        }

        function updatePrice() {
            added.hidden = true;
            addBtn.hidden = false;
            if (current.packages) {
                var pkg = selectedPackage();
                price.textContent = pkg ? formatLei(pkg.price) : "";
            } else {
                price.textContent = formatLei(current.price) + (current.unit ? " / " + current.unit : "");
            }
        }

        // The invitation is laid out at a real phone width (390px) and scaled to the mock-up.
        function fitFrame() {
            if (frame.hidden || !screen.clientWidth) return;
            var scale = screen.clientWidth / 390;
            frame.style.transform = "scale(" + scale + ")";
            frame.style.height = Math.ceil(screen.clientHeight / scale) + "px";
        }
        window.addEventListener("resize", fitFrame);

        // Hide the invitation's own scrollbar so it sits flush in the phone mock-up.
        frame.addEventListener("load", function () {
            try {
                var doc = frame.contentDocument;
                if (!doc || !doc.head || doc.getElementById("dd-frame-style")) return;
                var st = doc.createElement("style");
                st.id = "dd-frame-style";
                st.textContent = "html{scrollbar-width:none}html::-webkit-scrollbar,body::-webkit-scrollbar{display:none;width:0;height:0}";
                doc.head.appendChild(st);
            } catch (err) { /* cross-origin page: leave it as it is */ }
            fitFrame();
        });

        function textEl(tag, text) {
            var el = document.createElement(tag);
            el.textContent = text;
            return el;
        }

        function open(key) {
            var item = catalog[key];
            if (!item) return;
            current = item;
            currentKey = key;
            lastFocus = document.activeElement;

            cat.textContent = item.category;
            title.textContent = item.name;
            desc.textContent = item.description;

            // Media
            var hasPage = !!item.page;
            var hasImage = !!item.image;
            media.hidden = !hasPage && !hasImage;
            modal.classList.toggle("is-text-only", !hasPage && !hasImage);
            modal.classList.toggle("is-image", !hasPage && hasImage);
            frame.hidden = !hasPage;
            image.hidden = hasPage || !hasImage;
            hint.hidden = !hasPage;
            if (hasPage) {
                frame.title = item.name + " — previzualizare completă";
                frame.src = item.page;
                requestAnimationFrame(fitFrame);
            } else {
                frame.src = "about:blank";
            }
            if (!hasPage && hasImage) {
                image.src = item.image;
                image.alt = item.name;
            } else {
                image.removeAttribute("src");
            }
            screen.scrollTop = 0;

            // Packages
            options.innerHTML = "";
            pkgWrap.hidden = !item.packages;
            if (item.packages) {
                item.packages.forEach(function (pkg, i) {
                    var label = document.createElement("label");
                    label.className = "package-option";
                    var input = document.createElement("input");
                    input.type = "radio";
                    input.name = "preview-package";
                    input.value = String(i);
                    if (pkg.name === item.defaultPackage) input.checked = true;
                    input.addEventListener("change", updatePrice);
                    var body = document.createElement("span");
                    body.className = "package-option-body";
                    var head = document.createElement("span");
                    head.className = "package-option-head";
                    head.appendChild(textEl("strong", pkg.name));
                    head.appendChild(textEl("em", formatLei(pkg.price)));
                    body.appendChild(head);
                    body.appendChild(textEl("small", pkg.note));
                    label.appendChild(input);
                    label.appendChild(body);
                    options.appendChild(label);
                });
                if (!options.querySelector("input:checked")) options.querySelector("input").checked = true;
            }

            includes.innerHTML = "";
            includes.hidden = !item.includes;
            (item.includes || []).forEach(function (line) {
                includes.appendChild(textEl("li", line));
            });

            details.innerHTML = "";
            detailsWrap.hidden = !item.details;
            detailsWrap.open = false;
            (item.details || []).forEach(function (line) {
                details.appendChild(textEl("p", line));
            });

            updatePrice();
            updateShare();

            modal.hidden = false;
            document.body.classList.add("modal-open");
            requestAnimationFrame(function () {
                modal.classList.add("is-open");
                fitFrame();
                dialog.scrollTop = 0;
                q(".preview-close").focus();
            });
        }

        function close() {
            if (modal.hidden) return;
            modal.classList.remove("is-open");
            document.body.classList.remove("modal-open");
            frame.src = "about:blank";
            setTimeout(function () { modal.hidden = true; }, reduceMotion ? 0 : 220);
            if (lastFocus && lastFocus.focus) lastFocus.focus();
        }

        addBtn.addEventListener("click", function () {
            if (!current || !window.DigitalByDStore) return;
            if (current.packages) {
                var pkg = selectedPackage();
                if (!pkg) return;
                window.DigitalByDStore.addItem({
                    id: current.id,
                    key: current.id + ":" + pkg.name,
                    name: current.name + " - " + pkg.name,
                    category: current.cartCategory,
                    price: pkg.price,
                    image: current.image || "",
                    note: pkg.note
                });
            } else {
                window.DigitalByDStore.addItem({
                    id: current.id,
                    key: current.id,
                    name: current.cartName,
                    category: current.cartCategory,
                    price: current.price,
                    image: current.image || "",
                    note: current.cartNote
                });
            }
            // The inline confirmation replaces the global toast inside the dialog.
            var toast = document.getElementById("cartToast");
            if (toast) toast.classList.remove("show");
            addBtn.hidden = true;
            added.hidden = false;
            var link = added.querySelector("a");
            if (link) link.focus();
        });

        modal.addEventListener("click", function (event) {
            if (event.target.closest("[data-preview-close]")) close();
        });

        if (shareCopy) {
            shareCopy.addEventListener("click", function () {
                var url = shareUrl();
                var done = function () { shareCopyLabel.textContent = "Link copiat ✓"; };
                if (navigator.clipboard && window.isSecureContext) {
                    navigator.clipboard.writeText(url).then(done, function () { window.prompt("Copiază linkul:", url); });
                } else {
                    window.prompt("Copiază linkul:", url);
                }
            });
        }

        document.addEventListener("keydown", function (event) {
            if (modal.hidden) return;
            if (event.key === "Escape") {
                close();
            } else if (event.key === "Tab") {
                var focusable = Array.prototype.filter.call(
                    dialog.querySelectorAll("button, a[href], input, select, textarea, summary, iframe, [tabindex]:not([tabindex='-1'])"),
                    function (el) { return !el.hidden && el.offsetParent !== null; }
                );
                if (!focusable.length) return;
                var first = focusable[0];
                var last = focusable[focusable.length - 1];
                if (event.shiftKey && document.activeElement === first) {
                    event.preventDefault();
                    last.focus();
                } else if (!event.shiftKey && document.activeElement === last) {
                    event.preventDefault();
                    first.focus();
                }
            }
        });

        document.addEventListener("click", function (event) {
            var trigger = event.target.closest("[data-preview]");
            if (trigger) {
                event.preventDefault();
                open(trigger.getAttribute("data-preview"));
            }
        });

        window.openPreview = open;

        // Shared links: shop.html?model=elegant opens that model directly.
        var model = new URLSearchParams(window.location.search).get("model");
        if (model && catalog[model]) setTimeout(function () { open(model); }, 150);
    }

    /* ---------------------------------------------------------- contact */
    function initContact() {
        var form = document.querySelector("[data-contact-form]");
        if (!form) return;
        var params = new URLSearchParams(window.location.search);
        var product = params.get("produs");
        var interest = form.querySelector("[data-contact-interest]");
        var message = form.querySelector("[data-contact-message]");
        if (product && message && !message.value) {
            message.value = "Bună! Mă interesează: " + product + ".\nDetalii despre eveniment: ";
        }
        var tip = params.get("tip");
        if (tip && interest) {
            Array.prototype.forEach.call(interest.options, function (opt) {
                if (opt.value === tip) interest.value = tip;
            });
        }
    }

    ready(function () {
        initHeader();
        initReveal();
        initCatalog();
        initPreview();
        initContact();
    });
})();
