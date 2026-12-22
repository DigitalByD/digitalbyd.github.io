const rsvpForm = document.getElementById("rsvp-form");
const formStatus = document.getElementById("form-status");

if (rsvpForm && formStatus) {
  rsvpForm.addEventListener("submit", (event) => {
    event.preventDefault();

    formStatus.textContent =
      "Mulțumim! Confirmarea a fost înregistrată. Abia așteptăm să sărbătorim împreună.";
    formStatus.classList.add("is-success");

    rsvpForm.reset();
  });
}
