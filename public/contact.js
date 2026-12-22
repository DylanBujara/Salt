/* SeaSurge contact page: sends the form to /api/contact. */
(() => {
  "use strict";
  const form = document.getElementById("contact-form");
  const topic = new URLSearchParams(location.search).get("topic");
  if ([...form.topic.options].some((o) => o.value === topic)) form.topic.value = topic;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const msg = form.querySelector(".form-msg"), btn = form.querySelector("button[type=submit]");
    const get = (k) => form.elements[k].value.trim();
    const stop = (text, field) => { msg.textContent = text; form.elements[field].focus(); };
    msg.textContent = "";
    if (!get("name")) return stop("Please add your name.", "name");
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(get("email"))) return stop("Please enter a valid email address.", "email");
    if (get("message").length < 5) return stop("Please write a short message.", "message");

    btn.disabled = true; btn.textContent = "Sending…";
    try {
      const res = await fetch("/api/contact", {
        method: "POST",
        headers: { "content-type": "application/json", accept: "application/json" },
        body: JSON.stringify({ name: get("name"), email: get("email"), topic: get("topic"), message: get("message"), company: get("company") }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok || !data.ok) throw new Error(data.error);
      const done = document.querySelector(".contact-done");
      done.querySelector("[data-contact-name]").textContent = get("name").split(/\s+/)[0];
      done.querySelector("[data-contact-email]").textContent = get("email");
      form.hidden = true; done.hidden = false; done.focus({ preventScroll: true });
      done.scrollIntoView({ block: "center" });
    } catch (err) {
      msg.textContent = err instanceof TypeError || !err.message ? "We couldn't send that. Please check your connection and try again." : err.message;
      btn.disabled = false; btn.textContent = "Send message";
    }
  });
})();
