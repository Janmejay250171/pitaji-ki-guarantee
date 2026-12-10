# Pitaji Ki Guarantee — SBI Life IdeationX 3.0

> **"Pitaji ka bojh, ab SBI Life ka bharosa."**  
> An education loan cover that shields parents' pledged collateral during college and auto-converts into a lifelong retail term policy on the graduate's first salary day.

Built by **Team Aapka Jeevan Sathi — Army Institute of Technology (AIT), Pune** for **SBI Life IdeationX 3.0**.

---

## Product Architecture

### Stage 1 — In College (Group Credit-Life Loan Shield)
- **Point-of-Sale Attachment:** Bundled at SBI education loan sanction across 40,000+ branches with SBI as Master Policyholder (`~0.09% p.a.` / `~₹95/month` on a ₹12L loan).
- **100% Moratorium Protection:** Per RBI/SBI education loan rules (Course + 1-year moratorium), `0%` principal is repaid during college—parents remain exposed to `100%` of the loan (`₹12L–₹22L` mandatory collateral tier above `₹7.5L`). Stage 1 settles the full unpaid balance so family FDs and house papers remain untouched.
- **Parent Trust Loop:** Instant **Guarantee Shield Certificate** delivered to the co-signing parent via **WhatsApp & DigiLocker**.

### Stage 2 — First Salary Day (1-Tap Zero-Medical Retail Conversion)
- **Salary-Day Trigger:** When the graduate's first paycheck credits to their SBI Savings Account (`~age 22`), the reducing credit-life cover converts into an individual level-term policy.
- **Zero Fresh Medicals & Anti-Selection Cap:** Base guaranteed-issue conversion is capped at `1x` the sanctioned loan value (pre-priced at sanction), with an optional top-up slider up to `2x`.
- **Age-22 Actuarial Pricing & Tenure Choice:**
  - **30 Years (Till Age 52 — Default):** `₹11 / ₹1 Lakh / month` + `18% GST` (e.g., `₹132/mo` base, `₹156/mo` incl. GST for `₹12,00,000`)
  - **38 Years (Till Age 60 — Retirement):** `₹14 / ₹1 Lakh / month` + `18% GST`
- **Boardroom Unit Economics:** `~₹0` CAC (in-funnel loan acquisition), `0` medical underwriting drop-offs, `88%+` projected 13th-month persistency via e-NACH salary auto-debit, and `₹41,818–₹83,635+` 30-year retail LTV per converted policy.

---

## Tech Stack
- **Frontend:** React 18 + Vite + Tailwind CSS v3 + `lucide-react`
- **Deployment:** Static Site (`./dist`) ready for Render (`render.yaml` & `public/_redirects`)

---

## Local Development

```bash
npm install
npm run dev
```

Open `http://localhost:5173/` in your browser.

### Production Build Check

```bash
npm run build
npm run preview
```

---

## Render Static Site Deployment

This repository includes a preconfigured [`render.yaml`](./render.yaml) Blueprint and [`public/_redirects`](./public/_redirects):

- **Runtime:** `static`
- **Build Command:** `npm install && npm run build`
- **Publish Directory:** `./dist`
- **SPA Rewrite:** `/* -> /index.html`

Connect this GitHub repository in Render (`New +` -> `Blueprint` or `Static Site`) and deploy in one click.
