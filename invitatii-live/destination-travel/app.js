const rsvpForm = document.getElementById("rsvp-form");
const formStatus = document.getElementById("form-status");

if (rsvpForm && formStatus) {
  rsvpForm.addEventListener("submit", (event) => {
    event.preventDefault();

    formStatus.textContent =
      "Mulțumim! Răspunsul tău a fost înregistrat. Revenim cu toate detaliile pentru această călătorie frumoasă.";
    formStatus.classList.add("is-success");

    rsvpForm.reset();
  });
}
