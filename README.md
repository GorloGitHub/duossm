# Duo SSM · site de prezentare

Landing page static pentru **Duo SSM** (CONCEPT DUO SSM CONSULTING SRL), consultanță SSM și PSI în București și Ilfov.
HTML + CSS + puțin JavaScript. Fără framework-uri, fără cookie-uri, fără resurse de la terți.

```
index.html               pagina principală
confidentialitate.html   politica de confidențialitate (GDPR)
assets/css/style.css     stiluri și CULORILE brandului
assets/js/config.js      DATELE DE CONTACT (singurul loc de editat)
assets/js/main.js        completează datele, formularul, datele structurate
src/worker.js            Worker Cloudflare: trimite formularul pe email prin Resend
assets/img/              logo.svg, logo-alb.svg, favicon.svg, og-image.png, apple-touch-icon.png
assets/fonts/            fontul Manrope, găzduit local (licență OFL)
vercel.json, robots.txt, sitemap.xml   configurare Vercel / SEO
wrangler.jsonc, .assetsignore, _headers   configurare Cloudflare
404.html                 pagina pentru linkuri greșite
```

## 1. Ce placeholdere ai de înlocuit

Toate sunt în **`assets/js/config.js`**. Le schimbi o dată și apar peste tot (butoane, linkuri de apel și WhatsApp, footer, politica de confidențialitate, datele pentru Google):

| Placeholder | Ce pui | Exemplu |
|---|---|---|
| `telefon` | completat: 0775 237 838 | |
| `whatsapp` | completat: 0775 237 838 | |
| `email` | completat: office@duossm.ro | |
| `cui` | completat: 28588955 | |

Numerele le poți scrie cum vrei (`0722 123 456`); linkurile `tel:` și `wa.me` sunt făcute automat în format +40.

În HTML placeholderele apar și ca text de rezervă (de exemplu `[TELEFON]`), pentru cazul rar în care JavaScript e oprit. Dacă vrei să fie corecte și acolo, fă un „Find & Replace” pe `index.html` și `confidentialitate.html`.

**De verificat în politica de confidențialitate:** am propus păstrarea cererilor „cel mult 12 luni de la ultima discuție”. Schimbă perioada în `confidentialitate.html` dacă lucrați altfel.

**Clienți afișați:** lista de nume e în `index.html`, în secțiunea „De ce Duo SSM” (`<ul class="clients-list">`). Pune doar firme care și-au dat acordul.

## 2. Formularul de contact (Resend, prin Cloudflare)

Formularul trimite datele la `/api/contact`, adică la Worker-ul din `src/worker.js`. Worker-ul trimite mesajul pe email la office@duossm.ro prin [Resend](https://resend.com), care e gratuit până la 3.000 de emailuri pe lună și 100 pe zi. Cheia API nu stă în cod: o pui tu ca secret în Cloudflare.

**O singură dată, în Resend:**
1. Fă-ți cont pe [resend.com](https://resend.com).
2. **Domains → Add Domain**, scrie `duossm.ro`.
3. Alege **Sign in to Cloudflare** (adaugă singur înregistrările DNS) sau adaugă-le manual în Cloudflare → DNS: un MX și un TXT pe numele `send` și un TXT pe `resend._domainkey`, cu Proxy pe **DNS only**. Nu activa **Receiving**: emailul tău office@duossm.ro rămâne exact cum e, pentru că înregistrările Resend sunt doar pe subdomenii.
4. Așteaptă până domeniul apare **Verified**.
5. **API Keys → Create API Key**, cu permisiunea **Sending access** și domeniul `duossm.ro`. Copiază cheia (începe cu `re_`).

**O singură dată, în Cloudflare:**
1. **Workers & Pages → duossm → Settings → Variables and Secrets → Add**.
2. Type **Secret**, Name `RESEND_API_KEY`, Value: cheia copiată din Resend. **Save** (sau **Deploy**).
3. Trimite un mesaj de test din formularul de pe site. Trebuie să ajungă în office@duossm.ro.

Opțional, tot acolo: `MAIL_TO` dacă vrei ca cererile să ajungă la altă adresă, `MAIL_FROM` pentru alt expeditor (implicit `Formular Duo SSM <formular@duossm.ro>`).

Dacă trimiterea nu merge (de exemplu, cheia lipsește), formularul deschide aplicația de email a vizitatorului, cu mesajul gata completat către office@duossm.ro. Ce s-a întâmplat vezi în Cloudflare, la **duossm → Observability → Logs**.

## 3. Culorile și logo-ul

Culorile sunt variabile CSS, la începutul lui **`assets/css/style.css`**:

```css
--navy:   #0f2b4c;  /* albastru de bază */
--navy-2: #163d68;  /* albastru secundar */
--navy-3: #081a2f;  /* footer */
--accent: #ffb81c;  /* galben de siguranță */
```

Logo-ul din pagină (header și footer) folosește aceleași variabile, deci se schimbă odată cu ele. Fișierele separate din `assets/img/` (`logo.svg`, `logo-alb.svg`, `favicon.svg`) au culorile scrise direct: dacă schimbi paleta, înlocuiește în ele `#0f2b4c` și `#ffb81c` cu noile valori. `og-image.png` (imaginea la distribuire pe Facebook / WhatsApp) și `apple-touch-icon.png` trebuie refăcute separat.

## 4. Deploy pe Vercel

1. Intră pe [vercel.com](https://vercel.com) și autentifică-te cu contul de GitHub.
2. **Add New → Project**, alege repo-ul `duossm` și apasă **Import**.
3. La **Framework Preset** alege **Other**. Lasă goale Build Command și Output Directory.
4. Apasă **Deploy**. În câteva secunde primești o adresă `*.vercel.app`.
5. Domeniul: în proiect, **Settings → Domains → Add**, scrie `duossm.ro` (și `www.duossm.ro`). Vercel îți arată înregistrările DNS de pus la registrarul domeniului.

De acum, fiecare modificare urcată pe ramura `main` se publică automat.

## 4b. Alternativ: deploy pe Cloudflare

Repo-ul are deja `wrangler.jsonc`, deci merge direct și pe Cloudflare Workers:

1. În Cloudflare: **Workers & Pages → Create → Import a repository**, alege `duossm`.
2. Lasă **Build command** gol și **Deploy command** `npx wrangler deploy`.
3. Fiecare modificare urcată pe `main` se publică automat.

Fișierele care nu trebuie să apară pe site (README, configurări) sunt excluse în `.assetsignore`. Header-ele de securitate și cache sunt în `_headers`.

## 5. După publicare

- În [Google Search Console](https://search.google.com/search-console) adaugă `duossm.ro` și trimite `https://duossm.ro/sitemap.xml`.
- Verifică datele structurate cu [Rich Results Test](https://search.google.com/test/rich-results).
- Creează un profil Google Business pentru București / Ilfov: ajută mult la căutările locale.

## Test local

Deschide un terminal în folder și rulează `python3 -m http.server 8000`, apoi intră pe `http://localhost:8000`. (Căile încep cu `/`, deci deschiderea directă a fișierului din browser nu încarcă stilurile.)
