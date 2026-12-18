(function () {
  "use strict";
  var C = window.DUO || {};
  var isSet = function (v) { return typeof v === "string" && v.trim() !== "" && v.indexOf("[") === -1; };

  // 0722 123 456 -> 40722123456 (format internațional, fără +)
  var intl = function (v) {
    var d = String(v || "").replace(/\D/g, "");
    if (d.indexOf("00") === 0) d = d.slice(2);
    else if (d.charAt(0) === "0") d = "40" + d.slice(1);
    return d;
  };

  var links = {
    tel: isSet(C.telefon) ? "tel:+" + intl(C.telefon) : "#contact",
    wa: isSet(C.whatsapp)
      ? "https://wa.me/" + intl(C.whatsapp) + "?text=" + encodeURIComponent("Bună ziua! Aș dori o ofertă pentru servicii SSM/PSI.")
      : "#contact",
    mail: isSet(C.email) ? "mailto:" + C.email : "#contact"
  };

  // Texte: <span data-c="telefon">[TELEFON]</span>
  document.querySelectorAll("[data-c]").forEach(function (el) {
    var v = C[el.getAttribute("data-c")];
    if (typeof v === "string" && v) el.textContent = v;
  });
  // Linkuri: <a data-href="tel|wa|mail">
  document.querySelectorAll("[data-href]").forEach(function (el) {
    var h = links[el.getAttribute("data-href")];
    if (!h) return;
    el.setAttribute("href", h);
    if (el.getAttribute("data-href") === "wa" && h.indexOf("http") === 0) {
      el.setAttribute("target", "_blank");
      el.setAttribute("rel", "noopener");
    }
  });

  // Date structurate LocalBusiness (doar pe pagina principală)
  if (document.body.hasAttribute("data-ld")) {
    var ld = {
      "@context": "https://schema.org",
      "@type": "ProfessionalService",
      "@id": "https://duossm.ro/#firma",
      name: "Duo SSM",
      legalName: "CONCEPT DUO SSM CONSULTING SRL",
      url: "https://duossm.ro/",
      logo: "https://duossm.ro/assets/img/logo.svg",
      image: "https://duossm.ro/assets/img/og-image.png",
      description: "Consultanță SSM și PSI pentru firme din București și Ilfov: evaluarea riscurilor, instruiri, documentație și sprijin la controalele ITM și ISU.",
      telephone: isSet(C.telefon) ? "+" + intl(C.telefon) : C.telefon,
      email: C.email,
      taxID: C.cui,
      address: { "@type": "PostalAddress", streetAddress: C.adresa, addressLocality: "București", addressCountry: "RO" },
      areaServed: [
        { "@type": "City", name: "București" },
        { "@type": "AdministrativeArea", name: "Județul Ilfov" }
      ],
      knowsAbout: [
        "Securitate și sănătate în muncă (SSM)",
        "Prevenirea și stingerea incendiilor (PSI)",
        "Evaluarea riscurilor de accidentare și îmbolnăvire profesională",
        "Cercetarea accidentelor de muncă"
      ]
    };
    var s = document.createElement("script");
    s.type = "application/ld+json";
    s.textContent = JSON.stringify(ld);
    document.head.appendChild(s);
  }

  // Formular de contact
  var form = document.getElementById("form-oferta");
  if (!form) return;
  var status = document.getElementById("form-status");
  var say = function (msg, kind) { status.textContent = msg; status.className = "status " + (kind || ""); };

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var f = form.elements;
    if (f._gotcha && f._gotcha.value) return; // spam
    if (!f.nume.value.trim() || !f.telefon.value.trim()) {
      say("Completează numele și telefonul, ca să te putem suna.", "err");
      (f.nume.value.trim() ? f.telefon : f.nume).focus();
      return;
    }
    if (!f.acord.checked) {
      say("Bifează acordul pentru prelucrarea datelor, apoi trimite din nou.", "err");
      f.acord.focus();
      return;
    }

    var mailtoFallback = function () {
      if (!isSet(C.email)) {
        say("Formularul nu este încă configurat. Te rugăm să ne suni.", "err");
        return;
      }
      var body = "Nume: " + f.nume.value + "\nFirmă: " + f.firma.value + "\nTelefon: " + f.telefon.value + "\n\n" + f.mesaj.value;
      var subject = "Cerere ofertă SSM/PSI" + (f.firma.value ? " - " + f.firma.value : "");
      window.location.href = "mailto:" + C.email + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
      say("Am deschis aplicația ta de email cu mesajul completat. Apasă Trimite de acolo.", "ok");
    };

    if (!isSet(C.formspree)) { mailtoFallback(); return; }

    var btn = form.querySelector("button[type=submit]");
    btn.disabled = true;
    say("Se trimite…");
    fetch(C.formspree, { method: "POST", body: new FormData(form), headers: { Accept: "application/json" } })
      .then(function (r) {
        if (!r.ok) throw new Error(r.status);
        form.reset();
        say("Mulțumim! Am primit cererea și te sunăm în curând.", "ok");
      })
      .catch(function () {
        say("Nu am putut trimite formularul. Încercăm prin email…", "err");
        mailtoFallback();
      })
      .then(function () { btn.disabled = false; });
  });
})();
