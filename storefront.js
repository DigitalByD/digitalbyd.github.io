(function() {
    const CART_KEY = "digitalbyd-cart";
    const ORDER_KEY = "digitalbyd-last-order";
    const FORMSPREE_ENDPOINT = "https://formspree.io/f/mvkkqonk";

    function escapeHtml(value) {
        return String(value == null ? "" : value).replace(/[&<>"']/g, function(ch) {
            return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch];
        });
    }

    function loadCart() {
        try {
            const cart = JSON.parse(localStorage.getItem(CART_KEY));
            return Array.isArray(cart) ? cart.filter(function(item) {
                return item && item.key && Number(item.quantity) > 0;
            }) : [];
        } catch (error) {
            return [];
        }
    }

    function saveCart(cart) {
        try {
            localStorage.setItem(CART_KEY, JSON.stringify(cart));
        } catch (error) {
            // Storage can be unavailable (private mode); the cart then lives only for this page.
        }
        renderCartBadges();
    }

    function formatPrice(value) {
        return new Intl.NumberFormat("ro-RO", {
            style: "currency",
            currency: "RON",
            maximumFractionDigits: 0
        }).format(value);
    }

    async function sendFormspree(form, formData) {
        const response = await fetch(form.action || FORMSPREE_ENDPOINT, {
            method: "POST",
            headers: {
                "Accept": "application/json"
            },
            body: formData || new FormData(form)
        });

        let result = null;
        try {
            result = await response.json();
        } catch (error) {
            // A successful non-JSON response is still a successful submission.
        }

        if (!response.ok) {
            const formErrors = result && Array.isArray(result.errors)
                ? result.errors.map(function(item) { return item.message; }).filter(Boolean).join(" ")
                : "";
            throw new Error(formErrors || "Trimiterea nu a fost acceptată.");
        }

        return result;
    }

    function getCartCount() {
        return loadCart().reduce(function(total, item) {
            return total + item.quantity;
        }, 0);
    }

    function getCartTotal() {
        return loadCart().reduce(function(total, item) {
            return total + (item.price * item.quantity);
        }, 0);
    }

    function showToast(message) {
        let toast = document.getElementById("cartToast");

        if (!toast) {
            toast = document.createElement("div");
            toast.id = "cartToast";
            toast.className = "cart-toast";
            document.body.appendChild(toast);
        }

        toast.textContent = message;
        toast.classList.add("show");

        window.clearTimeout(showToast.timeoutId);
        showToast.timeoutId = window.setTimeout(function() {
            toast.classList.remove("show");
        }, 2200);
    }

    function renderCartBadges() {
        const count = getCartCount();

        document.querySelectorAll("[data-cart-count]").forEach(function(node) {
            node.textContent = count;
            node.classList.toggle("is-empty", count === 0);
        });
    }

    function addItem(item) {
        const cart = loadCart();
        const key = item.key || item.id;
        const existing = cart.find(function(entry) {
            return entry.key === key;
        });

        if (existing) {
            existing.quantity += item.quantity || 1;
        } else {
            cart.push({
                id: item.id,
                key: key,
                name: item.name,
                category: item.category || "",
                price: Number(item.price) || 0,
                quantity: item.quantity || 1,
                image: item.image || "",
                note: item.note || ""
            });
        }

        saveCart(cart);
        showToast(item.name + " a fost adăugat în coș");
    }

    function addSimpleProduct(button) {
        const card = button.closest("[data-product-id]");

        if (!card) {
            return;
        }

        addItem({
            id: card.dataset.productId,
            key: card.dataset.productId,
            name: card.dataset.productName,
            category: card.dataset.productCategory,
            price: Number(card.dataset.productPrice),
            image: card.dataset.productImage || "",
            note: card.dataset.productNote || ""
        });
    }

    function addConfiguredProduct(button) {
        const chooser = button.closest(".package-chooser");
        const select = chooser ? chooser.querySelector(".package-select") : null;

        if (!chooser || !select) {
            return;
        }

        const option = select.options[select.selectedIndex];
        const packageName = option.dataset.package || option.textContent;

        addItem({
            id: chooser.dataset.id,
            key: chooser.dataset.id + ":" + packageName,
            name: chooser.dataset.model + " - " + packageName,
            category: chooser.dataset.category,
            price: Number(option.value),
            image: chooser.dataset.image || "",
            note: option.dataset.note || ""
        });
    }

    function removeItem(key) {
        const cart = loadCart().filter(function(item) {
            return item.key !== key;
        });

        saveCart(cart);
        renderCartPage();
    }

    function changeQuantity(key, delta) {
        const cart = loadCart();
        const item = cart.find(function(entry) {
            return entry.key === key;
        });

        if (!item) {
            return;
        }

        item.quantity += delta;

        if (item.quantity <= 0) {
            removeItem(key);
            return;
        }

        saveCart(cart);
        renderCartPage();
    }

    function clearCart() {
        saveCart([]);
        renderCartPage();
    }

    function buildOrderSummary(cart) {
        return cart.map(function(item) {
            const note = item.note ? " | " + item.note : "";
            return item.quantity + " x " + item.name + " - " + formatPrice(item.price) + note;
        }).join("\n");
    }

    function renderCartPage() {
        const itemsHost = document.querySelector("[data-cart-items]");
        const emptyHost = document.querySelector("[data-cart-empty]");
        const totalHost = document.querySelector("[data-cart-total]");
        const subtotalHost = document.querySelector("[data-cart-subtotal]");
        const countHost = document.querySelector("[data-cart-items-count]");
        const submitButton = document.querySelector("[data-cart-submit]");
        const clearButton = document.querySelector("[data-clear-cart]");
        const cart = loadCart();

        if (!itemsHost) {
            return;
        }

        if (clearButton) {
            clearButton.disabled = cart.length === 0;
        }

        if (!cart.length) {
            itemsHost.innerHTML = "";
            if (emptyHost) {
                emptyHost.style.display = "block";
            }
            if (totalHost) {
                totalHost.textContent = formatPrice(0);
            }
            if (subtotalHost) {
                subtotalHost.textContent = formatPrice(0);
            }
            if (countHost) {
                countHost.textContent = "0 produse";
            }
            if (submitButton) {
                submitButton.disabled = true;
            }
            return;
        }

        if (emptyHost) {
            emptyHost.style.display = "none";
        }

        itemsHost.innerHTML = cart.map(function(item) {
            const key = escapeHtml(item.key);
            return [
                '<article class="cart-item' + (item.image ? "" : " cart-item-no-image") + '">',
                item.image
                    ? '<img class="cart-item-image" src="' + escapeHtml(item.image) + '" alt="' + escapeHtml(item.name) + '" loading="lazy">'
                    : '<span class="cart-item-image cart-item-placeholder" aria-hidden="true">' + escapeHtml((item.name || "D").charAt(0)) + "</span>",
                '<div class="cart-item-body">',
                '<div class="cart-item-head">',
                '<div>',
                '<span class="cart-item-category">' + escapeHtml(item.category) + "</span>",
                "<h3>" + escapeHtml(item.name) + "</h3>",
                item.note ? '<p class="cart-item-note">' + escapeHtml(item.note) + "</p>" : "",
                "</div>",
                '<strong class="cart-item-price">' + formatPrice(item.price) + "</strong>",
                "</div>",
                '<div class="cart-item-actions">',
                '<div class="cart-qty">',
                '<button type="button" data-cart-action="decrease" data-cart-key="' + key + '" aria-label="Scade cantitatea pentru ' + escapeHtml(item.name) + '">−</button>',
                '<span aria-live="polite">' + Number(item.quantity) + "</span>",
                '<button type="button" data-cart-action="increase" data-cart-key="' + key + '" aria-label="Crește cantitatea pentru ' + escapeHtml(item.name) + '">+</button>',
                "</div>",
                '<button class="text-button" type="button" data-cart-action="remove" data-cart-key="' + key + '">Șterge</button>',
                "</div>",
                "</div>",
                "</article>"
            ].join("");
        }).join("");

        if (totalHost) {
            totalHost.textContent = formatPrice(getCartTotal());
        }
        if (subtotalHost) {
            subtotalHost.textContent = formatPrice(getCartTotal());
        }
        if (countHost) {
            countHost.textContent = getCartCount() + " produse";
        }
        if (submitButton) {
            submitButton.disabled = false;
        }
    }

    function bindCartActions() {
        const itemsHost = document.querySelector("[data-cart-items]");
        if (!itemsHost) return;

        itemsHost.addEventListener("click", function(event) {
            const button = event.target.closest("[data-cart-action]");
            if (!button) return;
            const key = button.dataset.cartKey;
            const action = button.dataset.cartAction;
            if (action === "increase") changeQuantity(key, 1);
            if (action === "decrease") changeQuantity(key, -1);
            if (action === "remove") removeItem(key);
        });
    }

    function bindCheckoutForm() {
        const form = document.querySelector("[data-checkout-form]");

        if (!form) {
            return;
        }

        const checkoutNote = form.querySelector(".dd-checkout-note");
        const openedFromFile = window.location.protocol === "file:";
        if (checkoutNote && openedFromFile) {
            checkoutNote.textContent = "Pentru trimiterea comenzii, deschide site-ul prin Live Server sau prin adresa lui publică, nu direct din fișierul HTML.";
            checkoutNote.classList.add("is-local-warning");
            checkoutNote.setAttribute("role", "status");
        }

        form.addEventListener("submit", async function(event) {
            const cart = loadCart();

            if (!cart.length) {
                event.preventDefault();
                showToast("Coșul este gol");
                return;
            }

            if (window.location.protocol === "file:") {
                event.preventDefault();
                if (checkoutNote) {
                    checkoutNote.textContent = "Nu se poate trimite dintr-un fișier deschis direct. Folosește Live Server sau adresa publică a site-ului.";
                }
                return;
            }

            event.preventDefault();

            const summary = buildOrderSummary(cart);
            const total = getCartTotal();
            const nameField = form.querySelector('input[name="name"]');
            const emailField = form.querySelector('input[name="email"]');
            const phoneField = form.querySelector('input[name="phone"]');
            const eventTypeField = form.querySelector('select[name="event-type"]');
            const eventDateField = form.querySelector('input[name="event-date"]');
            const notesField = form.querySelector('textarea[name="message"]');
            const submitButton = form.querySelector("[data-cart-submit]");
            const successPanel = document.querySelector("[data-checkout-success]");

            form.querySelector('textarea[name="order-summary"]').value = summary;
            form.querySelector('input[name="order-total"]').value = formatPrice(total);
            form.querySelector('input[name="order-count"]').value = String(getCartCount());
            const formData = new FormData(form);

            localStorage.setItem(ORDER_KEY, JSON.stringify({
                items: cart,
                total: total,
                customer: {
                    name: nameField ? nameField.value : "",
                    email: emailField ? emailField.value : "",
                    phone: phoneField ? phoneField.value : "",
                    eventType: eventTypeField ? eventTypeField.value : "",
                    eventDate: eventDateField ? eventDateField.value : "",
                    notes: notesField ? notesField.value : ""
                }
            }));

            const originalButtonContent = submitButton ? submitButton.innerHTML : "";
            if (submitButton) {
                submitButton.disabled = true;
                submitButton.setAttribute("aria-busy", "true");
                submitButton.innerHTML = "Se trimite comanda…";
            }
            if (checkoutNote) checkoutNote.classList.remove("is-error");

            const successCopy = successPanel
                ? successPanel.querySelector("[data-checkout-success-copy]")
                : null;
            if (successPanel) {
                form.hidden = true;
                successPanel.hidden = false;
                if (successCopy) {
                    successCopy.textContent = "Comanda ta se trimite acum. Te vom contacta în următoarele 1–2 zile pe email sau telefon pentru confirmare și detaliile personalizării.";
                }
                successPanel.focus({ preventScroll: true });
                successPanel.scrollIntoView({ block: "center" });
            } else if (checkoutNote) {
                checkoutNote.textContent = "Comanda ta se trimite acum. Te vom contacta în următoarele 1–2 zile.";
                checkoutNote.setAttribute("role", "status");
            }

            try {
                await sendFormspree(form, formData);

                saveCart([]);
                renderCartPage();

                if (successPanel) {
                    if (successCopy) {
                        successCopy.textContent = "Comanda ta a fost trimisă. Te vom contacta în următoarele 1–2 zile pe email sau telefon pentru confirmare și detaliile personalizării.";
                    }
                }
            } catch (error) {
                if (successPanel) successPanel.hidden = true;
                form.hidden = false;
                if (submitButton) {
                    submitButton.disabled = false;
                    submitButton.removeAttribute("aria-busy");
                    submitButton.innerHTML = originalButtonContent;
                }
                if (checkoutNote) {
                    checkoutNote.textContent = "Nu am putut confirma trimiterea. Verifică conexiunea și încearcă din nou sau contactează-ne direct.";
                    checkoutNote.classList.add("is-error");
                    checkoutNote.setAttribute("role", "alert");
                }
            }
        });
    }

    function bindEmailForms() {
        document.querySelectorAll("form[data-email-form]").forEach(function(form) {
            const resultPanel = form.nextElementSibling && form.nextElementSibling.matches("[data-email-result]")
                ? form.nextElementSibling
                : null;
            const submitButton = form.querySelector('button[type="submit"]');
            const originalButtonContent = submitButton ? submitButton.innerHTML : "";

            form.addEventListener("submit", async function(event) {
                event.preventDefault();

                if (window.location.protocol === "file:") {
                    if (resultPanel) {
                        resultPanel.hidden = false;
                        resultPanel.classList.add("is-error");
                        resultPanel.textContent = "Pentru a trimite mesajul, deschide site-ul prin Live Server sau prin adresa lui publică, nu direct din fișierul HTML.";
                    }
                    return;
                }

                const formData = new FormData(form);
                if (submitButton) {
                    submitButton.disabled = true;
                    submitButton.setAttribute("aria-busy", "true");
                    submitButton.textContent = "Se trimite…";
                }

                if (resultPanel) {
                    resultPanel.hidden = false;
                    resultPanel.classList.remove("is-error");
                    resultPanel.textContent = "Mulțumim! Cererea ta se trimite acum. Revenim în cel mai scurt timp.";
                    form.hidden = true;
                }

                try {
                    await sendFormspree(form, formData);
                    if (resultPanel) {
                        resultPanel.textContent = "Cererea ta a fost trimisă cu succes. Te vom contacta în cel mai scurt timp.";
                    }
                } catch (error) {
                    if (resultPanel) {
                        resultPanel.hidden = false;
                        resultPanel.classList.add("is-error");
                        resultPanel.textContent = "Nu am putut confirma trimiterea. Verifică datele și conexiunea, apoi încearcă din nou.";
                    }
                    form.hidden = false;
                    if (submitButton) {
                        submitButton.disabled = false;
                        submitButton.removeAttribute("aria-busy");
                        submitButton.innerHTML = originalButtonContent;
                    }
                }
            });
        });
    }

    function renderPaymentPage() {
        const host = document.querySelector("[data-payment-summary]");
        const totalHost = document.querySelector("[data-payment-total]");
        const paymentCopy = document.querySelector("[data-payment-copy]");
        const paymentStatus = document.querySelector("[data-payment-status]");

        if (!host) {
            return;
        }

        const raw = localStorage.getItem(ORDER_KEY);

        if (!raw) {
            host.innerHTML = '<p class="payment-empty">Nu există încă o comandă trimisă din coș.</p>';
            if (totalHost) {
                totalHost.textContent = formatPrice(0);
            }
            if (paymentCopy) {
                paymentCopy.textContent = "După trimiterea comenzii, aici apar mesajul de confirmare și pașii următori.";
            }
            if (paymentStatus) {
                paymentStatus.textContent = "Trimite mai întâi comanda din coș pentru a putea continua.";
            }
            return;
        }

        let order = {};
        try {
            order = JSON.parse(raw) || {};
        } catch (error) {
            order = {};
        }

        if (totalHost) {
            totalHost.textContent = formatPrice(order.total || 0);
        }

        host.innerHTML = (order.items || []).map(function(item) {
            return [
                '<div class="payment-line">',
                "<strong>" + escapeHtml(item.name) + "</strong>",
                "<span>" + item.quantity + " x " + formatPrice(item.price) + "</span>",
                "</div>"
            ].join("");
        }).join("");

        const customerName = document.querySelector("[data-payment-name]");
        const customerEmail = document.querySelector("[data-payment-email]");
        const customerPhone = document.querySelector("[data-payment-phone]");
        const customerEvent = document.querySelector("[data-payment-event]");

        if (customerName) {
            customerName.textContent = order.customer && order.customer.name ? order.customer.name : "-";
        }
        if (customerEmail) {
            customerEmail.textContent = order.customer && order.customer.email ? order.customer.email : "-";
        }
        if (customerPhone) {
            customerPhone.textContent = order.customer && order.customer.phone ? order.customer.phone : "-";
        }
        if (customerEvent) {
            customerEvent.textContent = order.customer && order.customer.eventDate ? order.customer.eventType + " | " + order.customer.eventDate : (order.customer && order.customer.eventType ? order.customer.eventType : "-");
        }

        if (paymentCopy) {
            paymentCopy.textContent = "Îți mulțumim pentru comandă. În următoarele 1–2 zile te vom contacta pentru plată și pentru stabilirea tuturor detaliilor finale.";
        }
        if (paymentStatus) {
            paymentStatus.textContent = "Vei primi telefonic sau pe email toate informațiile despre plată și despre pașii următori.";
        }
    }

    document.addEventListener("DOMContentLoaded", function() {
        renderCartBadges();
        renderCartPage();
        bindCartActions();
        bindCheckoutForm();
        bindEmailForms();
        renderPaymentPage();
    });

    window.DigitalByDStore = {
        addItem: addItem,
        addSimpleProduct: addSimpleProduct,
        addConfiguredProduct: addConfiguredProduct,
        changeQuantity: changeQuantity,
        removeItem: removeItem,
        clearCart: clearCart,
        formatPrice: formatPrice,
        getCartCount: getCartCount,
        getCartTotal: getCartTotal
    };
})();
