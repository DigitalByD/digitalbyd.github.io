/* DigitalByD – shared behaviour for the demo invitations.
   Every RSVP form on a demo page is answered locally: nothing is sent,
   the visitor simply sees how the confirmation feels for a guest. */
(function () {
    "use strict";

    function overlay(form) {
        var answer = "";
        Array.prototype.forEach.call(form.elements, function (el) {
            var key = (el.name || "") + " " + (el.id || "");
            if (!/prezent|particip|attend/i.test(key)) return;
            if (el.type === "radio" && !el.checked) return;
            if (el.value) answer = el.value;
        });
        var no = /(^|\s)nu(\s|$)|nu pot|din p[aă]cate/i.test(answer);

        var wrap = document.createElement("div");
        wrap.setAttribute("role", "dialog");
        wrap.setAttribute("aria-modal", "true");
        wrap.style.cssText = "position:fixed;inset:0;z-index:99999;display:flex;align-items:center;justify-content:center;padding:24px;background:rgba(20,16,14,.55);opacity:0;transition:opacity .25s ease;font-family:system-ui,-apple-system,'Segoe UI',sans-serif";
        wrap.innerHTML =
            '<div style="max-width:340px;width:100%;background:#FFFDF9;color:#1F1A17;border-radius:22px;padding:30px 24px 24px;text-align:center;box-shadow:0 30px 60px -20px rgba(0,0,0,.45);transform:translateY(10px);transition:transform .3s ease">' +
            '<div style="width:54px;height:54px;margin:0 auto 14px;border-radius:50%;background:#A0656E;display:flex;align-items:center;justify-content:center">' +
            '<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg></div>' +
            '<div style="font-family:Georgia,\'Times New Roman\',serif;font-size:24px;line-height:1.15">' +
            (no ? "Mulțumim că ne-ați anunțat" : "Mulțumim! Confirmarea a fost trimisă") + "</div>" +
            '<p style="margin:10px 0 0;font-size:14px;line-height:1.55;color:#5D534C">' +
            (no ? "Ne pare rău că nu veți putea ajunge. Vă purtăm în gând." : "Abia așteptăm să sărbătorim împreună!") + "</p>" +
            '<p style="margin:16px 0 0;padding-top:14px;border-top:1px solid #E8DFD4;font-size:12px;line-height:1.5;color:#8A7F77">Aceasta este o invitație demonstrativă. Așa vede un invitat confirmarea, după ce trimite formularul.</p>' +
            '<button type="button" style="margin-top:18px;width:100%;padding:13px;border:0;border-radius:999px;background:#1F1A17;color:#FBF8F3;font:600 14px system-ui,sans-serif;cursor:pointer">Închide</button></div>';
        document.body.appendChild(wrap);
        var card = wrap.firstChild;
        requestAnimationFrame(function () { wrap.style.opacity = "1"; card.style.transform = "none"; });
        function close() { wrap.style.opacity = "0"; setTimeout(function () { wrap.remove(); }, 250); }
        wrap.addEventListener("click", function (e) { if (e.target === wrap || e.target.closest("button")) close(); });
        card.querySelector("button").focus();
    }

    window.addEventListener("submit", function (event) {
        var form = event.target;
        if (!form || form.tagName !== "FORM") return;
        event.preventDefault();
        event.stopImmediatePropagation();
        if (form.reportValidity && !form.reportValidity()) return;
        overlay(form);
        form.reset();
        form.dispatchEvent(new Event("change", { bubbles: true }));
    }, true);
})();
