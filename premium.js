/* DigitalByD — premium interactions: scroll reveals and header state.
   Loaded in <head>; content stays visible if this script never runs. */
(function () {
    "use strict";

    var root = document.documentElement;
    var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    if (!("IntersectionObserver" in window) || reduceMotion) {
        return;
    }

    root.classList.add("dd-js");

    // Elements on pages that do not carry data-reveal in their markup.
    var AUTO_REVEAL = [
        ".dd-shop .dd-section-top",
        ".dd-shop .price-card",
        ".dd-shop .product-card-premium",
        ".dd-shop .custom-request-section > *"
    ].join(",");

    function init() {
        document.querySelectorAll(AUTO_REVEAL).forEach(function (el) {
            el.setAttribute("data-reveal", "");
        });

        var items = Array.prototype.slice.call(document.querySelectorAll("[data-reveal]"));

        // Stagger siblings that appear together in a grid.
        items.forEach(function (el) {
            var parent = el.parentElement;
            if (!parent) return;
            var siblings = Array.prototype.filter.call(parent.children, function (child) {
                return child.hasAttribute("data-reveal");
            });
            var index = siblings.indexOf(el);
            if (siblings.length > 1 && index > 0) {
                el.style.setProperty("--reveal-delay", Math.min(index, 5) * 90 + "ms");
            }
        });

        var observer = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add("is-revealed");
                    observer.unobserve(entry.target);
                }
            });
        }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });

        items.forEach(function (el) {
            observer.observe(el);
        });

        // Anything already above the fold (e.g. after an anchor jump) shows at once.
        window.setTimeout(function () {
            items.forEach(function (el) {
                if (el.getBoundingClientRect().top < window.innerHeight) {
                    el.classList.add("is-revealed");
                }
            });
        }, 60);

        var header = document.querySelector(".dd-header");
        if (header) {
            var update = function () {
                header.classList.toggle("is-scrolled", window.scrollY > 12);
            };
            update();
            window.addEventListener("scroll", update, { passive: true });
        }
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", init);
    } else {
        init();
    }
})();
