# Version 6: Design Notes

Inspired by the Nexora UI (a group member's template work). This is
inspiration, not copying: no Nexora text, logos, photos, code, colours or
fonts were taken. Nexora's orange `#ff570a`, its Plus Jakarta Sans /
Space Grotesk fonts, its tilted collage cards, its GSAP animations and its
persona switcher are NOT in v6. What follows is what was learned from it,
and what v6 does differently.

## What Nexora does, in its own terms

Nexora is a warm, editorial, magazine-like interface. Its design language,
read from `public/css/styles.css`, `public/index.html` and the JS views:

- Warm paper canvas (`#faf7f2`) with white surfaces, warm hairline
  borders (`#e7dfd3`) and very soft shadows. Colour is restrained: one
  loud accent (orange) with a job, everything else ink and warm grey.
- Huge display type with very tight letter spacing (-0.035em to -0.045em),
  short stacked headline lines, and small-caps "eyebrow" labels
  (11px, bold, 0.1em letter spacing, uppercase) above every section.
- Numbered, labelled sections with a clear hierarchy: eyebrow, then a big
  heading, then the content. Sections are separated by generous space
  (40px+), not by boxes.
- Cards are quiet: white, hairline border, 16px radius, soft shadow, and
  on hover they lift a few pixels and the border picks up the accent
  colour. A small circle-arrow button fills with the accent on hover.
- Motion is calm and choreographed: headlines reveal line by line from a
  mask, text rises 22px, media rises 36px, sections fade in on scroll
  with a small stagger, and numbers count up and settle from a blur.
  Nothing pops or snaps.
- A horizontal "explore" strip puts the categories in one scannable row,
  and a dark navy metrics band gives the numbers a moment of contrast.
- Buttons are pills, inputs are soft with a coloured focus ring, and
  status is shown with small coloured pills.

## Borrowed principles (from Nexora, applied in our own way)

1. Warm paper, hairline borders, soft shadows. v6 uses its own warm
   paper (`#F8F4EB`) and warm hairlines, with ink text and one loud
   accent. The principle is "quiet surfaces, one loud colour".
2. Eyebrow labels and numbered sections. v6 labels every home section
   with a small-caps eyebrow and a serif number (01, 02, 03...), so the
   page reads like a magazine contents page.
3. Calm, staged motion. v6 keeps the slow 0.45s ease, the scroll reveal
   and the count-up stats, and adds a line-by-line headline reveal on
   load. No popping, no snapping.
4. A scannable category strip. v6 keeps the category pills, restyled as
   rectangular editorial links with an underline that grows on hover.
5. One dark band for contrast. v6 keeps a single ink-black proof band
   for the real job with a price, the way Nexora uses one dark metrics
   band. Everything else stays light.

## What is new in v6 (different from Nexora and from our v5)

- Serif display type. Headings are Georgia / Times New Roman serif,
  with an italic accent word in the hero headline. Nexora uses heavy
  grotesque sans; our v5 used system sans everywhere. The serif is the
  single biggest visual difference.
- Blue, not orange. The loud accent stays our blue `#2F6BFF` (from the
  Volta palette), so the brand is consistent with v4 and v5. No orange,
  no red, no lime, no pink.
- No external fonts or scripts. Nexora loads Google Fonts and GSAP from
  CDNs. v6 uses system font stacks only, so it works fully offline.
- The hero is a magazine feature spread, not Nexora's tilted collage
  and not our v5 two-column hero. The headline runs full width at the
  top, then the page splits into a text column and a framed video panel
  with a printed caption underneath. Shiran's own 10-second video is
  kept, exactly as supplied.
- Square, not round. Monograms, icon holders and buttons are square or
  nearly square (4px radius). Nexora is all pills and circles; v5 used
  16px radii and round icon circles. v6 tiles are white with a thin
  blue ring icon, not coloured tiles (v5) or coloured thumbs (Nexora).
- Three ways in, numbered. The three home cards are numbered 01, 02,
  03 with big serif numerals and hairline dividers, instead of v5's
  dark/light/dark cards.
- Stats as a fact strip. The numbers sit in a row divided by hairline
  rules, like a magazine fact box, instead of v5's five blue-topped
  cards.
- Dark mode is still ours. Premium charcoal `#17191F` / `#23272F`,
  sliding toggle, localStorage, OS preference fallback. Nexora has no
  dark mode at all.

## v6 palette and type

- Page: warm paper `#F8F4EB`; cards: white `#FFFFFF`; soft sections:
  warm grey `#F1EBDD`; ink: `#161513`; muted: `#5C564A`; hairline:
  `#E0D7C3`; loud accent: blue `#2F6BFF`, dark blue text `#1F54D6`.
- Dark mode: background `#17191F`, surfaces `#23272F`, text `#F4F6F8`,
  muted `#C4C9D1`, blue text `#8FB0FF`.
- Headings: Georgia, 'Times New Roman', serif. Body: system sans
  (-apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif).
- No em dashes anywhere. No Space Grotesk. No gradients. No fake
  testimonials. No emojis.

## What the screenshots show (9 Dec 2026, seen after the build)

Shiran sent 8 screenshots of Nexora running. These are the things the code
alone did not show, and what they teach us:

- The hero art is three overlapping tilted cards with abstract geometric
  illustrations (orange ring on blue, green shapes, pink mountains), not
  photos. The illustrations are the visual signature, and they are
  consistent: every project and service gets a small abstract illustrated
  thumb in the same style.
- The workspace is a full second product: a left sidebar (Dashboard,
  Projects, AI Services, Proposals with an orange count badge, Assignments,
  Payments, Reviews, Talent and Clients, Disputes, Reports and SQL), a
  persona switcher top right, and "DB Engine: SQLITE" in the footer.
  That sidebar is a big part of why it feels like a real product and not
  just a website. Our platform has no workspace/dashboard at all.
- The dashboard is personal and dense: "Welcome back, Elara." with the
  name in orange, five stat cards, "Projects You'll Love", an Active
  Proposals pipeline, a dark Revenue Snapshot card with a bar chart, and
  Current Assignments with a progress bar. It shows the user their own
  work, not just the marketplace.
- Nexora surfaces the database in the UI: the Proposals page has a note
  "Accepting a proposal calls sp_assign_freelancer + fires
  trg_assignment_after_insert", and the Payments table has Gross, Fee
  (UDF) and Net Payout columns. That is very good for a coursework demo:
  the markers can see the SQL objects working without opening Workbench.
- Status pills do a lot of work: Open (blue), In Progress (amber),
  Accepted (green), Rejected (red), Resolved, Investigating, Available,
  Busy, Unavailable. Every list reads at a glance.
- Honest weaknesses visible in the screenshots: almost every freelancer
  is rated 5.0, which reads as made up, and the "5.0 (1)" ratings sit
  next to $/hr prices that look like a template's sample data.
- None of the above was copied into v6. The lessons carried forward are:
  the sidebar workspace idea, showing SQL objects in the UI, and
  consistent illustrated thumbs, all still to be done in our own design
  if Shiran wants them.

## What was kept from v5 (unchanged)

All routes, login and sign-up, the AppUser table, the SQL Server T-SQL
script, seed data, demo accounts, 404 page, privacy, terms, thank-you
page, robots.txt, sitemap.xml, meta and Open Graph tags, favicon,
cookie banner, sticky mobile CTA, dark mode toggle, loading states,
form error states, compressed hero image, and the 10-second hero video.
