# CampusFeed UI Design Direction

**Prepared:** 8 December 2026  
**Updated:** 15 December 2026
**Status:** Working visual direction for mentor review  
**Scope:** Design inspiration only. No third-party template code, assets, logos, data, or component libraries have been copied or installed.

## Interface polish · 15 December

The current interface uses solid forest green `#0F3D3A`, cream `#F5DABF`, and bordo `#6C151E` for primary actions. Local sans-serif typography, clear heading sizes, modest corner radii and a small number of surfaces keep the screens readable. Borders separate related content where useful. Decorative gradients, glows, glass effects, uppercase eyebrows, repeated pills and fictional preview notices have been removed.

The sign-in page retains the supplied campus photograph and ATC logo. The student feed uses a desktop navigation column and context panel, with bottom navigation on phones. The directory, profile and staff workspace share the same controls and type hierarchy. Search and filters apply to loaded notices. Saved notice IDs remain in the current browser per account.

Controls use short colour and border transitions. Notices and feedback appear with a brief fade and small movement. Reduced-motion preferences disable these effects and smooth editor scrolling. The UI avoids pointer-following effects, bouncing controls and decorative scroll animations.

The current data model supports news and adverts. Comments, followed clubs, server-side bookmarks, priority and media publishing remain future work. Neural audience suggestions are planned and have yet to be implemented.

## Purpose

CampusFeed needs to feel like a credible college information service, not a generic startup landing page or a default admin dashboard. Students will mostly use it on phones to read notices. Staff will mainly use a larger screen to compose, target, review, and publish notices. The two roles have different jobs, so their screens should share a visual identity but use different layouts.

This document records the visual references reviewed, what we took from each, what we are deliberately avoiding, and how the ideas fit the current Angular project. The actual notice feed and staff workspace are still future implementation phases; this is a visual foundation, not a claim that those workflows are already built.

## Chosen direction

Use an **editorial student noticeboard** for the student experience and an **institutional service catalogue/workspace** for staff.

- Student screens prioritize readable notice titles, source/department, publication time, audience eligibility, expiry/urgency, and a simple reading order.
- Staff screens prioritize the task sequence: draft notice → receive AI audience suggestions → review or edit the labels → publish → see the saved status.
- The same CampusFeed colors, type, focus treatment, and status language carry across both experiences.
- Exact backend audience rules remain authoritative. AI suggestions must be visibly presented as suggestions for staff review.

### Selected layout reference: Burman University website

Of the three images the student shared on 9 December, the Burman University website is the closest match to CampusFeed's college setting. Its academic navigation and programme list make institutional information easy to scan, while the editorial panels provide a clear heading/body hierarchy. We will adapt those ideas to a phone-first stream of actual notices; we will not copy its large building hero, testimonial, or university branding.

### Selected palette reference: burgundy, green, cream

The first image explicitly labels this palette as burgundy `#6C151E`, green `#0F3D3A`, and cream `#F5DABF`. This is the chosen color reference: deep green for primary controls and navigation, cream for limited warm surfaces, and burgundy for small high-priority or editorial accents. Text and large reading areas will use neutral ink and warm white so that the cream and burgundy do not compete with notice content.

### Account-screen reference: Nagual Creativo

The travel-agency registration image is not the main visual direction. Its dark, photo-led split form is too wide and image-dependent for CampusFeed's phone-first student forms. We can retain the useful idea of a clearly separated sign-in/registration task, without its travel image, social sign-in row, dark panel styling, or travel-specific copy.

### Secondary inspiration: Justinmind News editorial app

Justinmind's gallery contains a named **News editorial app** alongside mobile magazine, articles, e-learning, login, and dashboard examples. It remains a useful supporting reference for the student reading flow. We will borrow only broad information hierarchy and reading-flow ideas; we are not importing its prototype or visual assets. The e-learning and dashboard examples are secondary references for grouping academic information and staff task areas.

### Institutional inspiration: eGA

The eGA systems catalogue is organized as a searchable list of named services. The Government ICT Services Portal shows a more task-oriented pattern: users can look for services/products, request or renew a service, and track a request. That gives us a useful staff-side principle: organize around tasks and clear service descriptions instead of decorating the screen with generic metric cards.

We will not reproduce eGA's identity, national emblems, exact layouts, or colors. CampusFeed needs its own college identity. eGA is a reference for clear institutional communication and service structure.

## Reference review

| Source | What we reviewed | Useful ideas for CampusFeed | Limits and decision |
| --- | --- | --- | --- |
| [eGA systems catalogue](https://www.ega.go.tz/products/systems) | Official catalogue of public systems with search and links to individual services. | Clear names, search/findability, recognizable service descriptions, and institutional tone. | It is a service directory, not a student news feed. Use its information architecture as a staff-side reference, not its whole layout. |
| [eGA Government ICT Services Portal demo](https://gispdemo.gov.go.tz/) and [eGA's GISP article](https://ega.go.tz/news/mfumo-wa-gisp-wasaidia-kuongeza-ufanisi-wa-miradi-ya-tehama-serikalini) | Portal description and an eGA image showing service actions and category areas. | Group staff tools by task; explain what a service does; provide clear next actions and status tracking. | Metrics/status figures only belong when backed by real system data. Do not add decorative dashboard totals. |
| [Justinmind design templates](https://www.justinmind.com/design-templates) | News editorial app, e-learning, articles, mobile magazine, login, and dashboard template listings. | Editorial reading hierarchy for the student feed; task-oriented page patterns for staff. | The individual cloud prototype previews could not be read here. The named gallery entries are references, not verified component specs. |
| [Uizard web app templates](https://uizard.io/templates/web-app-templates/) | Web-app examples include Material Design, dashboards, ecommerce, and other app categories. | Useful comparison for form density and app navigation. | General-purpose templates can look like a stock SaaS product if left untouched. We will not adopt a full Uizard theme. |
| [Figma Community website templates](https://www.figma.com/community/website-templates?resource_type=files) | The user-provided gallery route was checked; the browsing tool could not read its community results. | Figma can be used later if the student selects a specific editable reference or college brand file. | No individual Figma template was selected because the actual result set was not inspectable here. |
| [Dribbble web-app tag](https://dribbble.com/tags/webapp) | A broad collection of individual web-app design shots, including dashboards and AI/SaaS concepts. | Useful for visual ideas such as compact mobile navigation and clear reading states. | Shots are often isolated screens, not complete tested flows. Avoid copying fashionable gradients, decorative metrics, or inconsistent parts. |
| [Pinterest UI-template search](https://www.pinterest.com/search/pins/?q=UI%20templates&rs=typed) | The exact search page was not readable through the browsing tool; an image search showed a mixed set, including irrelevant app concepts. | Could support later mood-board review if the student shares specific pins they like. | Search results are broad and mixed. We have not treated an arbitrary pin as a chosen design reference. |
| [ThemeForest Angular search](https://themeforest.net/search/angular) | Search listings include Angular admin products such as Skote, Modernize, Minia and others, spanning Angular 14 through Angular 22 listings and different UI stacks. | Useful to compare staff-side navigation and density. Always check framework version and responsive states when evaluating a real candidate. | Most results are admin dashboards; several are paid and version-specific. We are not buying, installing, or copying one. |
| [Creative Tim Angular templates](https://www.creative-tim.com/templates/angular) | Angular admin themes including Material Dashboard, Paper Dashboard, and Bootstrap-based products. | Useful reference for consistent form, table, and navigation patterns. | Some visible products target older Angular/Bootstrap versions. A stock theme risks the generic dashboard look, so we are not adopting one. |
| [AngularTemplates catalogue](https://angulartemplates.com/) | A large directory described as 197+ free/premium themes, with many Angular admin dashboards such as Modernize, MaterialPro, Spike, and ngx-admin. | Helps identify Angular-specific conventions if staff screens later need a denser workspace. | It is a directory of products rather than a single design system; many entries are admin-first. Inspiration only. |
| Student-provided: Burman University Website - Research & Design.jpeg | University website with academic navigation, programme list, editorial feature sections, and institutional footer. | Primary layout reference for college navigation and academic information hierarchy. | Adapt the hierarchy to a phone-first notice feed. Do not copy the university's identity, content, large hero, or testimonial. |
| Student-provided: 1108941108282913784.jpeg | Burgundy `#6C151E`, green `#0F3D3A`, cream `#F5DABF` palette. | Primary color reference for CampusFeed's own green/cream palette with restrained burgundy accents. | Keep neutral reading surfaces and contrast in mind; this is inspiration, not an official college palette. |
| Student-provided: Nagual Creativo.jpeg | Dark, photo-led split registration/sign-in screen for a travel agency, using Raleway and an orange accent. | Only the idea of presenting sign-in and registration as distinct account tasks. | Not suitable as the overall design: it is travel-specific, image-dependent, and desktop split-screen oriented. |

## CampusFeed visual rules

These are draft tokens, to be checked with the mentor and adjusted if the college has a brand guide.

| Token | Current direction | Use |
| --- | --- | --- |
| Primary | Deep green `#0F3D3A` | Main actions, links, section markers, selected state. |
| Accent | Burgundy `#6C151E` | Small high-priority or editorial accents; do not use it for every button or message. |
| Warm surface | Cream `#F5DABF` | Limited warm panels or section backgrounds; keep long notice text on neutral surfaces. |
| Neutral surface | Warm white `#FFFEFA` | Reading and form surfaces. Use selectively. |
| Text | Ink `#202822` | Headings and primary body text. |
| Muted text | `#59645B` | Supporting details and timestamps. |
| Divider | `#D5D9D0` | Grouping and row boundaries instead of repeated shadows. |
| Display type | Georgia / Times | Notice and section headings for an editorial voice inspired by the university reference. |
| Interface type | Trebuchet MS / Arial | Controls and body copy, chosen for readable local fallback without fetching a remote font. |

This selection replaces the earlier provisional campus-green/clay palette. The Angular UI now applies the selected palette and layout as its first implementation. Treat these colors as a working palette, not an official school identity; the mentor may confirm or adjust them.

## Anti-vibe-coded checklist

Apply these checks to new screens and review existing ones during UI changes.

- No purple/indigo-blue gradients, glowing blobs, glass panels, or gradient borders.
- No emoji used as interface icons. Use a text label or a meaningful, consistent icon only when it improves recognition.
- No stock centered hero + two CTAs + three feature cards + pricing + CTA layout. CampusFeed opens with campus information and the relevant user task.
- Do not turn every row, field, or text group into a rounded card. Prefer editorial spacing, clear sections, and dividers; use a contained surface only when it has a purpose.
- Avoid default-looking repeated radii, shadows, and identical spacing. Establish compact label/detail groups and wider section breaks.
- No generic startup claims, invented testimonials, made-up usage statistics, or placeholder names. Use verified campus data or clearly mark a teaching example as an example.
- Use a deliberate type hierarchy. Avoid shipping one default UI font at one weight and size everywhere.
- Do not add a chart or four KPI tiles merely because the user is on a dashboard. Staff needs are notice tasks and publish status, not made-up analytics.
- Restrict the palette to campus green, warm neutrals, text, dividers, and meaningful status colors. Keep color meaning consistent.
- Motion should explain a state change. Respect reduced-motion settings. Avoid hover scaling, bouncing, or scroll-triggered reveals.
- Build real empty, loading, offline, validation, and error states with plain next-step guidance.
- Keep forms keyboard accessible, label every control, show invalid fields clearly, and show when a submission is in progress.
- Design for narrow phones first, then add tablet, laptop, and wide-screen layouts. Keep tap targets usable and prevent horizontal overflow at every width.
- Make the language and examples college-specific: VETA/Diploma/Degree, canonical level labels, department, hostel/non-hostel, and all-student notices.
- Follow user tasks rather than mirroring tables in the database. Students read and find notices; staff draft, target, review, and publish them.
- Reuse shared typography, color, input, button, and status tokens rather than creating near-duplicate page styles.

## Applying this to the current project

### Changes made in this design pass

- Removed the second pair of large home-page calls to action; account actions remain in the navigation.
- Reframed the top section as a student noticeboard explanation rather than a generic product hero.
- Replaced invented sample announcement headlines with explicit audience-rule examples: one restricted combination and one all-student case. They demonstrate logic and are not represented as published news.
- Added a short, clearly bounded explanation of AI's role: suggest audience fields for staff to review; backend rules enforce delivery.
- Applied the selected palette: deep green masthead, primary controls and footer; burgundy feature panel and divider; cream academic directory and form surfaces; warm white reading areas.
- Applied an editorial heading hierarchy with Georgia headings and Trebuchet MS/Arial interface text.
- The layout adapts across phone, tablet, laptop, and wide desktop widths: the smallest screens get compact gutters and a two-row navigation; tablet widths keep the audience and directory sections stacked; larger desktops place those sections side by side; very wide displays get a wider page canvas.
- Registration and profile fields use one column on phones and two balanced columns on wider screens. The sign-in form stays in one column. Long department names and audience text can wrap without forcing horizontal scrolling.
- Kept catalogue rows connected to live metadata and preserved loading, error, empty, and refresh states. Account forms remain available and use the same visual system.
- No third-party assets, logos, fonts, or template code were imported.
- Kept the page free of gradients, emoji, glass effects, stock icon bubbles, and decorative motion.
- Kept catalogue rows and study-level groups tied to live metadata rather than invented profile counts.
- Added reduced-motion handling and preserved visible keyboard focus styles, mobile-first breakpoints, and large touch controls.

### What stays for the next phase

- Replace the public foundation screen with the authenticated, data-backed student feed after the feed endpoint exists. The feed must show only notices returned as eligible by the backend.
- Add readable notice detail and status treatment (published time, expiry, urgency, source, and audience label) using actual notice records.
- Build staff authoring as a sequence, not a generic analytics dashboard: content fields, AI suggestions with confidence, review/edit controls, publish action, then a real status/confirmation.
- Add a small-screen staff layout even though staff commonly publish from computers.
- Use real campus notice examples supplied or approved by the college. Until then, mark all demo examples explicitly.
- Confirm campus brand colors, naming, and logo with the mentor before final styling.

## Review questions

1. Does the college have an official color palette, logo, or typography requirement?
2. Should student feed navigation group by notice type, or should all notices appear in one chronological list with simple filters?
3. What information must every notice display (publisher/department, published date, expiry, contact, urgency)?
4. Can the mentor provide real but safe sample notices for our local demo dataset?

## Source links

- eGA systems: <https://www.ega.go.tz/products/systems>
- eGA Government ICT Services Portal: <https://gispdemo.gov.go.tz/>
- eGA GISP article: <https://ega.go.tz/news/mfumo-wa-gisp-wasaidia-kuongeza-ufanisi-wa-miradi-ya-tehama-serikalini>
- Justinmind design templates: <https://www.justinmind.com/design-templates>
- Uizard web app templates: <https://uizard.io/templates/web-app-templates/>
- Figma Community website templates: <https://www.figma.com/community/website-templates?resource_type=files>
- Dribbble web-app inspiration: <https://dribbble.com/tags/webapp>
- Pinterest UI-template search: <https://www.pinterest.com/search/pins/?q=UI%20templates&rs=typed>
- ThemeForest Angular search: <https://themeforest.net/search/angular>
- Creative Tim Angular templates: <https://www.creative-tim.com/templates/angular>
- AngularTemplates: <https://angulartemplates.com/>
