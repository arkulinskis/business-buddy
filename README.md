# Business Buddy

A free knowledge base for people who want to open a small, one- or two-person business in **Montréal**: a barber shop,
a bakery, a cleaning service, a food truck, a home daycare… For each kind of business it explains the permits, the
borough, the taxes, the real costs, the money maths, and the advanced tricks, with links to the official sources.
Members turn a guide into a private launch plan (checklist, notes, budget, opening date). Built on [Anvil](https://anvil.works).

- **App repo:** github.com/arkulinskis/business-buddy (branch `master`). Anvil pulls `master`.
- **Live:** https://businessbuddy.yourupskill.com
- **Content checked:** October 2026 (`BB.updated` in `web/pages/_kb_core.html`). Fees and rules change every year.

## What it does

**For everyone (no account needed):**
- **Guides** (`#library`, `#guide/<slug>`): 30 businesses in 6 categories (food & drink, beauty & wellness, home & trades,
  kids/pets/learning, shops, services & creative). Search across guides, topics and the glossary at once (accents and
  French words work), category chips, filters (can start at home, under $10k, no trade licence), sorting (most read,
  cheapest, fastest, A–Z). Each guide: at a glance (startup cost range, time to open, difficulty, home possible),
  permit cards (who issues it, cost, when, official page), what's special about that trade, one-time and monthly cost
  tables with "money to open safely", the money maths, tips, "going deeper" (advanced), pitfalls, a roadmap preview,
  official sources, related Basics, print, save, "was this helpful?" and "Report outdated info".
- **The Basics** (`#basics`, `#topic/<slug>`): 21 topics in 6 stages (before you start, make it official, your place,
  money & taxes, rules for your trade, people & customers): the launch roadmap, testing an idea, structures, registering
  (NEQ), French-language rules, GST/QST, banking & books, income tax for the self-employed, pricing & cash flow,
  financing, zoning & the certificate of occupancy, working from home, commercial leases, renovation/sign/terrace
  permits, MAPAQ food permits, construction licences (RBQ/CMEQ/CMMTQ), insurance, hiring, partners, consumer
  protection, Law 25, marketing. Each has the basics and an "Advanced: going deeper" part.
- **Tools** (`#tools/<tool>`): permit finder (questions → the permits and registrations that apply, with why), break-even,
  GST/QST calculator, $30,000 small-supplier tracker, hourly rate, "which structure?" quiz. Each page below has its own address:
- **My permit path** (`#path`): business type, borough and a few answers give the permits in the order you can ask for them,
  with the borough's own fee, the waiting time (or "the official page gives no waiting time"), who, what to have ready, the
  official link and its check date. Rules in `client_code/path_rules.py`, facts and sources in `client_code/official.py`.
- **Can I open here?** (`#here`, was `#tools/lease`): up to three spaces, 9 questions, a verdict, what to say in French, print.
- **Letters in French** (`#letters`): ten letters with fill-in fields; nothing typed is sent anywhere.
- **Deadline reminders** (`#dates`): dates from the business's own facts, what each depends on, a calendar file. No emails.
- **First-year cash plan** (`#cash`): twelve months, three cases, every formula shown; the example is labelled invented.
- **Opening poster** (`#poster`), **Sources and check dates** (`#sources`), **People who can help** (`#desk`), **Shop opening stories** (`#stories`).
- **Glossary** (`#glossary`): 42 French ⇄ English terms from the forms and counters, filterable.
- **Crawlable guide pages** (`/guides`, `/guides/<slug>`): every guide as plain server-rendered HTML for search engines
  and link previews (permits, costs, the money, tips, pitfalls, roadmap, sources, the check date; canonical, Open Graph
  and JSON-LD tags; works without JavaScript at 390 px), with buttons into the app and a **Share** button
  (`navigator.share` or copy). The in-app guide has a Share button too, which shares the `/guides/<slug>` address.
- A landing page, sign-up, feedback form, Privacy & Terms (with a "general information, not advice" clause).

**Languages:** English, French and Spanish (`client_code/lang.py` lists the pages that are fully translated; the others stay in
English and say so at the top). The texts are in `theme/assets/bb-fr.js` and `bb-es.js`; `python tools/i18n.py --list fr` shows
missing lines and `tools/check.py` fails on them. Not yet read by a native speaker.

**One-time price:** `server_code/lifetime_config.py` ($19, off until the App Secret `stripe_secret_key` is set). Permits, fees,
deadlines, sources and the lease check are never paid; accounts made before the sale starts keep everything.

**For members:**
- **Dashboard** (`#home`): plans with a progress ring, opening countdown, budget and the next 3 steps; saved pages; the
  tax calendar; popular guides; how many people are building a plan.
- **Launch plans** (`#plan/new/<guide>`, `#plan/<id>`): the universal 6-phase Montréal checklist filtered for the
  business (premises / home / food tasks) plus the guide's own tasks; tick steps (confetti when a phase is done), a note
  on any step, a budget sheet pre-filled with the guide's typical costs, details (name, borough, opening date, "I'll hire"
  adds the employer steps), delete. Up to 12 plans each; private.
- **Save** any guide or topic to the dashboard.
- **Share with an advisor** (on a plan): a read-only link (`#shared/<token>`) for a PME MTL or Futurpreneur advisor.
  The link page shows the checklist with ticks disabled, the guide, borough and opening date, the notes only if the
  owner switches them on, and the owner's first name only (never an email or the budget). The dialog shows how often
  the link was opened; **Stop sharing** turns it off at once.

**For admins** (`#admin`; your admin email (App Secret `admin_emails`) becomes an admin on first sign-in):
- **Overview:** people, admins, new feedback, launch plans, helpful votes.
- **Partners** (hidden from visitors until one is ticked to show), **Stories** (publish only what a real owner sent), and the
  oldest source checks; an admin confirms a source on `#sources` and only that moves its date.
- **Content:** every guide and topic with views, % helpful and plans built on it (what to update first).
- **Feedback inbox** (incl. outdated-info reports), **Users**, **Demo data** (4 fictional founders with plans, votes and
  page views so the statistics aren't empty; remove or reload).

## Setting it up in Anvil (once)

1. In the Anvil editor: **Create app → Clone from GitHub**, and paste `https://github.com/arkulinskis/business-buddy`.
2. **Users** service: email + password and "Continue with Google", sign-up allowed (already set in `anvil.yaml`; check it).
3. Open the app in the editor. If it shows a **Schema Mismatch** alert, choose **"The schema of the source code is correct"** so Anvil creates the tables.
4. **Run** it and sign up with **your admin email** (App Secret `admin_emails`) straight away (that account becomes the admin).
5. **Publish** (Publish → public URL, or your own domain).

<!-- libraries:start -->
## Libraries and outside services

What this project uses besides its own code. Generated by `APP_MAKER/tools/libraries.py`; to change it, edit `APP_MAKER/libraries/catalog.py` and re-run the script.

| Name | How it gets in | Used here for |
|---|---|---|
| [YouTube embeds](https://developers.google.com/youtube/player_parameters) | Outside web service | Plays a YouTube video inside the page (the privacy-friendlier youtube-nocookie address). |
| [Google Fonts](https://fonts.google.com) | Loaded from a CDN | Fraunces, Inter |

**Built into the browser:** Web Share, localStorage, Clipboard.

**Anvil platform:** Anvil, Anvil Data Tables, Anvil Email, Anvil JS bridge (anvil.js), Anvil Secrets, Anvil Users, Anvil Google service, Anvil HTTP, Anvil timezones (anvil.tz).

**Build and test tools (not shipped):** axe-core, Node.js, Headless Chrome (DevTools Protocol), PyYAML.

<!-- libraries:end -->

## Working on it

See `.claude/skills/businessbuddy/SKILL.md`. In short:

```
python -I tools/check.py --ui                    # syntax, server tests, headless UI tests → ALL CHECKS PASSED
python -I tools/preview/devserver.py 8765        # the app on in-memory data: http://localhost:8765/  (?as=ana#home, ?as=admin#admin)
python tools/deploy.py                           # dry run (needs PyYAML, so no -I)
python tools/deploy.py --push "Message"          # deploy: commit + push to GitHub, Anvil pulls it
```

## Project layout

```
web/            the interface: core.js/core.css (shared engine + design tokens), app.js (header, footer), pages/*.html
web/pages/_kb_* the knowledge base content: _kb_core (phases, checklist tasks, permits, glossary), _kb_topics (Basics),
                _kb_guides_1..3 (the 30 business guides), _kb_ui (helpers, icons, cards, search, plan builder, illustration)
client_code/    Main.py (the only Anvil form: bridge to the server, sign-in), legal.py
server_code/    common.py, Accounts.py, Feedback.py, Admin.py, DemoData.py, legal_server.py,
                Library.py (views, votes, bookmarks), Plans.py (launch plans, dashboard)
assets/         icon.svg (a striped-awning shopfront) + generated PNG icons
tools/          sync_to_anvil.py (settings + table schema), deploy.py, check.py, preview/ (dev server, UI tests, screenshots), testing/
```
