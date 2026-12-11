# UI Design & Frontend Quality Standard
## A practical design system and implementation guide for AI coding agents

> **Primary objective:** Build interfaces that feel intentionally art-directed, product-specific, polished, and genuinely useful, not like generic AI-generated templates.
>
> This document is a project-level standard. Read it before creating or modifying UI. Treat it as an ongoing quality bar, not a one-time prompt.

---

## 1. Core directive

Do not produce the first familiar layout that comes to mind. First understand the product, its users, the task they need to complete, and the visual character the interface should communicate.

Every interface must have:

1. **A clear visual direction**: a deliberate design concept, not a random collection of trendy effects.
2. **Strong hierarchy**: users should immediately understand what matters and what to do next.
3. **Distinctive composition**: layouts should be designed around the content, not assembled from the same navbar + centered hero + three cards + logo strip template.
4. **Purposeful detail**: typography, spacing, borders, shadows, imagery, icons, and motion should support the product's identity.
5. **Real usability**: responsive behavior, accessibility, meaningful states, and working interactions are mandatory.
6. **A refinement pass**: inspect the result, identify generic or weak areas, and improve them before declaring the work complete.

A visually impressive page that is confusing or unusable is not good UI. A functional page that looks like an untouched starter template is not finished UI.

## 2. Anti-AI-slop rules

Vibecoded UI fails in the same predictable ways: every surface glows, every label has an emoji, spacing is whatever the model typed that day, and the copy shouts. Avoid these defaults unless the product genuinely calls for them.

**Visual tells**
- Generic purple/blue gradients on a white background, or hue-to-hue gradients on surfaces.
- Glow, colored shadows, neon borders, radial color washes, and gradient text.
- Excessive glassmorphism and blur.
- Decorative blobs, orbs, nebulas, floating cubes, glowing grids, holographic brains or robots, sparkles, and abstract shapes with no purpose.
- Overuse of pill-shaped buttons, badges, and rounded containers.
- Too many borders, shadows, nested cards, and boxed sections.
- Rainbow bars inside a single chart series.
- Stat cards padded with sparklines, mini bars, or icons just to fill space.

**Composition tells**
- The same centered hero headline, subtitle, two buttons, and floating dashboard mockup.
- Repeated rows of identical rounded cards for every kind of content.
- Every section having the same two-column layout or the same card grid.
- Huge headings that consume the viewport without communicating useful information.
- A dashboard where every number is equally prominent and every panel competes for attention.
- Mobile layouts that merely shrink desktop content.

**Content and copy tells**
- Fake metrics, fake testimonials, fake logos, fake activity, or invented product capabilities.
- Emoji used as icons or as decoration in labels and titles ("Welcome back! 👋", "New ✨").
- Greeting headlines, exclamation marks in interface text, and ALL-CAPS tracked labels everywhere.
- Hype words such as "supercharge", "seamless", "unlock", "magic", "revolutionize", "game-changing", and "AI-powered" on everything.
- Placeholder copy such as "Revolutionary solutions", "Unlock your potential", "Seamless experience", or any marketing filler.
- Placeholder data such as `[X]` or `123,456`.

**Motion and type tells**
- Pulsing, pinging, shimmering, floating, or breathing elements that do not represent a live state.
- Arbitrary animations that delay reading or make controls harder to use.
- `transition-all`, bouncy springs, and hover scaling on cards.
- Bold 700-900 weight headings everywhere.
- Animation applied to everything because a library makes it easy.

**Slop versus craft.** Slop spreads color and effects over the chrome: backgrounds, buttons, borders, and labels. Craft keeps the chrome quiet and puts the richness into one or two moments of content that people remember, such as a carefully drawn chart, a rendered object from the product's world, or a well-composed hero visual.

**Do not swap one trend for another.** Removing glow and then adding grain, noise, neon, glass, or bento grids as decoration is not an improvement.

**Rule:** If a design choice could be copied unchanged into almost any SaaS product, question whether it is specific enough. Template check: if you swapped the product name for another product's, would the screen still fit? If yes, push the direction harder in the copy, the visual, and the signature detail.

Do not interpret "avoid AI-like UI" as "make everything unusual." Clarity, restraint, consistency, and strong information architecture are more valuable than novelty for its own sake.

## 3. Design before implementation

Before writing components, briefly establish the design direction.

### 3.1 Understand the product

Identify:

- Product type: dashboard, SaaS, portfolio, ecommerce, admin panel, landing page, internal tool, student project, etc.
- Primary audience and their technical familiarity.
- The main user task on each screen.
- The most important content and actions.
- Existing design constraints: brand colors, logo, typography, framework, component library, and established patterns.

Do not invent brand facts, product features, user statistics, or content. If information is missing, use sensible neutral assumptions and keep them easy to change.

### 3.2 Write the direction brief

Before touching the design, write five short lines. Derive them from what the product does and who it is for, never from what is trending.

- **Product.** What it does and for whom, in one plain sentence.
- **Character.** Two or three concrete words, such as "calm, exact, a little warm" or "fast, technical, playful". The words clean, modern, sleek, minimal, and premium are not allowed here, because they describe every template.
- **World.** The place or material the product naturally belongs to. A note app lives near paper and ink, a monitoring tool near instruments and night shifts, a travel app near maps and window light. The world sets the tint of the neutrals, the accent, and the visuals.
- **Moments.** One or two places where the screen gets rich color, material, and detail, chosen from what the product actually shows: a chart whose colors each mean a series, a rendered object, an image from the product's world. Write what they are.
- **Signature.** One small detail only this product would have, used consistently: a live status dot for a monitoring tool, keycaps for a developer tool, a route line for a delivery app. One detail, not five.

If the product already has a real brand (logo file, color, or a typeface that is not slop), keep it and build the direction around it. A violet-to-blue gradient, sparkles, and glow are slop even when they sit in the logo, unless the user says they are the brand.

### 3.3 Choose a visual archetype

Pick one coherent archetype as a starting point, then make it specific with the brief above:

- **Editorial:** expressive typography, asymmetric grids, strong image composition, generous whitespace.
- **Technical / developer tool:** precise spacing, dense but readable information, restrained color, clear data hierarchy.
- **Refined product:** confident typography, controlled contrast, careful surfaces and transitions.
- **Playful / creative:** expressive color, unusual composition, lively but controlled interactions.
- **Utility / operations:** fast scanning, compact layouts, clear status colors, high information density.
- **Minimal:** fewer elements, strong type scale, excellent spacing, subtle detail.
- **Interactive / experiential:** motion and interaction are part of the concept (storytelling, showcases, product tours). Everything still has to stay readable and usable.

Do not blindly copy a reference website. Extract the underlying design principle and adapt it to the product.

### 3.4 Establish design tokens

Define or reuse shared tokens before styling many screens:

- Background and surface colors.
- Primary, secondary, accent, and semantic colors.
- Text colors and muted text.
- Border and divider colors.
- Typography families, sizes, weights, and line heights.
- Spacing scale (multiples of 4px).
- Content widths and layout breakpoints.
- Border radii.
- Shadow levels.
- Motion durations and easing.

Use CSS variables or the project's existing token system. Avoid scattering arbitrary hex values, spacing values, and radii throughout components.

Example token structure (adapt values to the actual brand):

```css
:root {
  --background: ...;
  --foreground: ...;
  --surface: ...;
  --surface-muted: ...;
  --primary: ...;
  --accent: ...;
  --border: ...;
  --muted: ...;

  --font-display: ...;
  --font-body: ...;

  --space-1: ...;
  --space-2: ...;
  --space-3: ...;
  --space-4: ...;

  --radius-sm: ...;
  --radius-md: ...;
  --radius-lg: ...;

  --ease-out: ...;
  --duration-fast: ...;
  --duration-base: ...;
}
```

Do not use the example ellipses literally. Set real values that match the project's visual direction.

## 4. Layout and composition

### 4.1 Create hierarchy intentionally

- Give each page one clear primary focus.
- Make the most important action visually obvious.
- Use size, weight, contrast, spacing, and position to establish hierarchy.
- Group related information and separate unrelated information.
- Keep supporting content visually subordinate.
- Use whitespace to create rhythm, not as a substitute for content.
- Align elements to a consistent grid.
- Use readable line lengths for long-form text.
- Each screen gets one bright, polished element that carries the color and craft. Everything around it stays quiet so it reads instantly.

### 4.2 Avoid repetitive composition

Do not force every section into cards. Consider alternatives:

- Open editorial sections.
- Split layouts.
- Asymmetric grids.
- Full-bleed media.
- Side navigation with a focused work area.
- Tables for comparable structured data.
- Timelines for chronological information.
- Lists for scannable records.
- Tabs for related views.
- Accordions for secondary details.
- Bento grids only when the content genuinely has varied importance or shape.

Use card containers when they establish meaningful grouping, interaction, or separation, not as a default wrapper. Cards of equal width side by side, each with the same kind of content, read as a template. Give grids a rhythm, such as three or four compact stats above one wide chart, or a wide chart beside a narrow list.

### 4.3 Use appropriate density

- Marketing pages can use more whitespace and larger visual elements.
- Operational dashboards should prioritize scanning and task completion.
- Data-heavy pages should remain compact without becoming cramped.
- Forms should make labels, instructions, validation, and progress easy to understand.
- Mobile interfaces should prioritize the primary task and progressively reveal secondary details.

### 4.4 Responsive design

Design for narrow screens as a real layout, not an afterthought.

- Test small phones, large phones, tablets, laptops, and wide screens.
- Prevent horizontal overflow.
- Reflow grids and navigation intentionally.
- Make touch targets comfortably usable.
- Keep important actions reachable.
- Do not hide essential content merely to preserve a desktop composition.
- Check long labels, empty states, tables, dialogs, and navigation on mobile.
- Use responsive typography and spacing rather than fixed desktop dimensions.
- Simplify or disable heavy motion on small or low-power devices.
- A dense preview should get simpler on mobile (fewer rows and columns) instead of being zoomed down. Keep text in it at 11px or larger.

### 4.5 Spacing system

- Everything sits on a 4px grid: margins, paddings, gaps, and fixed heights are multiples of 4. A 2px step is fine for nudges inside small controls.
- Same thing, same size. All rows in a list share one height and one gap. All cards in a row share one padding.
- Space shows grouping. Space inside a group is smaller than space between groups.
- Things line up. Icons sit in one column, labels start on one line, numbers align right in one column. No stray translates or odd margins to fake alignment.
- Padding follows density: compact panels and sidebars around 16, cards 20 to 24, page edges 24 to 32.
- Navigation is the densest part of an app. Rows are 32 to 36 tall with 2 to 4 between them. A section label sits closer to its own items than to the section above (for example 24 above, 8 below). Measure the sidebar after a spacing pass, since it is where spacing breaks most often.
- Replace one-off values that break the rhythm (`mt-[13px]`, `py-[11px]`) with steps from the scale.

### 4.6 Finishing details

- **Nested radius.** An inner radius equals the outer radius minus the padding between them, never less than 4. Typical ranges: controls 8 to 10, cards 12 to 16, panels 14 to 20. Not everything is a pill.
- **Quiet meta.** Counts and meta become quiet muted text (often mono) instead of glowing pills. Keyboard shortcuts become small keycaps.
- **Charts.** Muted grid, muted mono labels, no glow. Pick the chart type for the data: a trend is a line, a comparison is bars, a share is one stacked bar or a list with bars, a single goal is a progress bar.
- **Chart hierarchy.** One main chart is clearly the biggest thing on the screen and drawn with care. Anything else that shows data is smaller and different in kind (a ranked list with thin bars, a short table), never a second chart of the same size.
- **One accent per chart.** The thing that matters (current month, tracked line, plan that grew) gets the accent. Everything else sits in neutral steps. Use several hues only when the chart must tell series apart, and even then one leads and the rest are quiet. If a chart is placeholder noise, replace it with data that tells something real.
- **Stat cards are numbers.** A label, a big figure, and a change with what it compares to ("+12% vs last month"). No sparklines or icons added to fill space. A card may hold a real-looking object only when it is the thing its number counts (a receipt next to paid revenue).
- **Active state** is a small surface step with a hairline highlight, not a gradient with a glow.
- **Hover and focus states** exist, stay inside the palette, and include a visible focus ring for keyboard users.
- **Logo** is the product name in the main typeface plus a simple mark if there is one. No gradient wordmark and no sparkle tile. Never rename the product.
- **Signature detail** from the direction brief appears where it belongs and nowhere else.

## 5. Typography

Typography is a major part of the visual identity. Do not rely on browser defaults or use one font size for everything.

- Choose type for the character in the direction brief. Keep the project's font when it is part of a real brand. A default nobody chose (such as Inter) may be swapped when another family fits the character better.
- Use one family for the interface, plus at most one partner: a mono for figures and meta, or a display face for large headlines.
- Establish a consistent type scale with a few sizes.
- Default to two weights (400 and 500), with 600 for rare emphasis. Avoid 700 to 900 headings. A display face chosen on purpose for an editorial direction can break this rule.
- Hierarchy comes from size and color first, not from weight.
- Use sentence case. Labels like "NAVIGATION" or "PAID THIS MONTH" with wide tracking become "Navigation" and "Paid this month".
- Small text never gets negative letter spacing. Tight tracking is only for large display text.
- Keep paragraph line lengths comfortable and set line height by context (dense UI text and editorial copy need different treatment).
- Use `tabular-nums` and one number format across the screen. If one figure is `$48,210`, the next is not `$124,860.40`.
- No italic for emphasis.
- Ensure muted text still has sufficient contrast.

Possible font directions (choose based on product identity, not trend alone): Inter, Geist, Manrope, DM Sans, Plus Jakarta Sans, IBM Plex Sans, Space Grotesk, Sora, Instrument Serif, Fraunces, or a suitable system font. Check availability and licensing before adding fonts.

## 6. Color, surfaces, and depth

- Build from one neutral ramp, tinted toward the world in the direction brief. Background, raised surfaces, borders, and text all come from that ramp.
- In apps and dashboards, surfaces stay neutral (graphite or close to grey) because people look at them for hours and the content should carry the color. If a background reads as orange, brown, blue, or green, it has gone too far. The world shows in the accent, charts, and moments. Landing pages can tint surfaces further.
- Use three text roles: primary, secondary, muted. Not ten slightly different shades.
- In the chrome, use one accent, used rarely: the primary action, the selection, or the one number that matters. If the brand has a real color, it becomes the accent and leaves the surfaces.
- The "moments" from the direction brief are the exception. Inside them color can be rich (several hues in a chart, a rendered object with real materials) as long as each color means something.
- Text on the accent reaches 4.5:1 contrast. If it does not, darken the accent or use dark text on it. The accent used as text on a light surface needs the same contrast.
- On dark themes the primary button can be an off-white from the ramp with dark text, with the accent living in a smaller place like the selection.
- Semantic colors carry meaning only (green for good, red for error) and are toned down to sit inside the palette. Do not communicate status through color alone.
- Borders are quiet hairlines: the text color of the ramp at roughly 6 to 10% opacity.
- On dark themes, depth comes from surface steps and hairlines, not shadows. On light themes, shadows are neutral, soft, and small.
- A gradient is allowed only as a small tone shift inside one neutral (an active row going from one dark grey to a slightly darker grey). Never from one hue to another.
- Avoid low-contrast gray-on-gray interfaces.
- Make light and dark themes feel intentionally designed if both are supported.

## 7. Components and reference libraries

Use the project's existing stack first. Inspect installed dependencies, conventions, aliases, and components before adding new packages.

### 7.1 shadcn/ui: reliable product foundations

Reference: https://ui.shadcn.com/

Use shadcn/ui for accessible, composable foundations such as:

- Buttons, inputs, labels, selects, checkboxes, switches.
- Dialogs, drawers, popovers, tooltips, dropdown menus.
- Tabs, accordions, navigation, command menus.
- Tables, calendars, charts, forms, and feedback states.
- Consistent theming and reusable primitives.

Guidelines:

- Treat shadcn/ui as a foundation, not a finished visual identity.
- Customize tokens, variants, spacing, typography, and composition to fit the product.
- Prefer semantic variants over one-off styling.
- Preserve keyboard behavior and accessibility.
- Read the current component documentation and API before using unfamiliar components.
- Use the official registry and review third-party registry code before installing it.
- Do not replace a working component system just to follow a trend.

### 7.2 21st.dev: component and design inspiration

Reference: https://21st.dev/

Use it to explore:

- Hero sections and navigation.
- Cards, grids, and interactive components.
- AI chat interfaces and product widgets.
- Backgrounds, shaders, and visual treatments.
- Themes and complete page patterns.

Guidelines:

- Search for a component that solves the actual design problem.
- Evaluate its visual fit, code quality, accessibility, responsiveness, and dependencies.
- Adapt it to the project's design tokens.
- Do not paste several unrelated components into one page.
- Treat community components as external code: inspect before installing.

### 7.3 React Bits: expressive motion and visual components

Reference: https://www.reactbits.dev/

Use it for selected:

- Text animations.
- Background effects.
- Interactive components.
- Micro-interactions.
- Motion-driven visual elements.

Guidelines:

- Choose effects that reinforce the product's identity or communicate state.
- Prefer a few strong moments over motion everywhere.
- Check the component's framework, CSS/Tailwind requirements, and installation instructions.
- Tune every available parameter to the design instead of accepting defaults.
- Ensure effects do not obstruct text, controls, or performance.

### 7.4 Magic UI: polished landing-page effects

Reference: https://magicui.design/

Useful component families include:

- Bento grids and marquees.
- Animated beams and borders.
- Text reveals, blur-fade, and word transitions.
- Interactive buttons and cards.
- Background patterns, particles, and light effects.
- Device mockups and visual demonstrations.

Guidelines:

- Use Magic UI selectively, especially for marketing and presentation surfaces.
- Keep one dominant visual effect per major section.
- Do not combine multiple attention-grabbing effects in the same viewport.
- Avoid decorative animation in dense operational screens.
- Check current installation instructions and dependencies.

### 7.5 Motion: interaction and animation system (React-first)

Reference: https://motion.dev/

Use Motion for React when it is appropriate for:

- Enter and exit transitions.
- Hover, tap, and drag gestures.
- Layout transitions.
- Scroll-triggered and scroll-linked animation.
- Staggered content reveals.
- Shared layout and presence transitions.

Guidelines:

- Motion must communicate hierarchy, feedback, continuity, or affordance.
- Keep durations short for routine interface feedback.
- Use spring motion when it feels natural, not as a default for everything.
- Animate transform and opacity where possible; avoid expensive layout animation when a cheaper alternative works.
- Avoid animating large lists or entire pages unnecessarily.
- Respect `prefers-reduced-motion` and Motion's reduced-motion support.
- Ensure content remains understandable if animation is disabled.
- Do not delay essential interactions behind decorative sequences.

### 7.6 Impeccable: design critique and refinement

Reference: https://impeccable.style/

Use its workflow and vocabulary to guide design work:

- `shape`: turn a product idea into a concrete design direction.
- `audit`: identify implementation and design problems.
- `critique`: find what makes an interface feel weak or generic.
- `layout`: improve composition and hierarchy.
- `typeset`: refine typography.
- `colorize`: improve color use.
- `animate`: add purposeful motion.
- `bolder` / `overdrive`: explore a stronger visual direction when appropriate.
- `quieter` / `distill`: remove clutter and simplify.
- `adapt`: improve responsive behavior.
- `clarify`: make actions and information easier to understand.
- `harden`: handle edge cases and failure states.
- `polish`: finish details.
- `document`: record the design system for future work.

If Impeccable is installed in the coding environment, use its actual supported commands and workflows. Do not pretend it is installed or invent command results. If it is not installed, apply the same critique-and-refinement principles manually.

### 7.7 Anime.js: timeline, SVG, and scroll-driven animation (framework-agnostic)

Reference: https://animejs.com/ (docs: https://animejs.com/documentation)

Anime.js is a lightweight JavaScript animation engine. It works on DOM elements, CSS properties, SVG, and plain JS objects, with or without a framework. Use it when a project needs choreographed, timeline-based, or SVG-heavy animation, or when the stack is plain HTML/CSS/JS, PHP, Flask templates, Electron, or Tauri, where a React-only library would not fit.

Good uses:

- Orchestrated multi-step timelines, such as a hero sequence or product walkthrough.
- Staggered reveals across lists, grids, or split text.
- SVG animation: path drawing, shape morphing, motion along a path.
- Scroll-linked or scroll-triggered sequences.
- Draggable and spring-like interactive elements.
- Animating numbers, counters, and arbitrary object values.
- Animated diagrams or illustrations that explain how the product works.

Guidelines:

- Check which version is installed or being added. Anime.js v4 uses modular imports and a different API from v3. Do not mix v3 and v4 syntax.
- In v4, import only what is needed, for example: `import { animate, createTimeline, stagger, onScroll, createScope } from 'animejs'`. Verify exact export names against the current documentation before use.
- Prefer animating `transform` and `opacity`. Avoid animating layout properties such as `width`, `height`, `top`, and `left` on large or frequently updated elements.
- Use timelines for sequences instead of chaining delays by hand.
- Use `stagger` for lists, but keep the total sequence short enough that content is readable quickly.
- Create the animation in a lifecycle-safe way. In React, Vue, Svelte, and similar frameworks, create animations inside effects or mount hooks, scope them (for example with `createScope`), and revert or clean them up on unmount to avoid leaks and duplicate animations in strict mode.
- Do not start animations before the elements exist. Set the initial hidden state with CSS or the animation's initial values so content does not flash before animating.
- Make sure content is still visible and usable if JavaScript fails or animation is disabled.
- Respect reduced motion:

```js
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

if (reduceMotion) {
  // Show final state immediately: no sequence, no looping.
} else {
  // Run the animation.
}
```

- Do not use infinite loops for decoration. Loop only when the animation communicates a real ongoing state, such as loading.
- Pause or skip offscreen animations when possible.

Selection rule against duplication: see section 8.1. Do not add Anime.js to a React project that already uses Motion unless there is a clear need Motion cannot cover cleanly, such as complex SVG path work or a long multi-element timeline.

### 7.8 Manus: AI agent for prototyping and generating full dynamic sites

Reference: https://manus.im/

Manus is an autonomous AI agent platform, not a UI component library. It can plan and carry out multi-step tasks, including researching a topic and generating or deploying a working website or web app from a prompt. Treat it as a prototyping and exploration tool whose output feeds into this project, not as the source of truth.

Good uses:

- Quickly exploring alternative layouts, structures, or flows for a dynamic site before committing to one.
- Generating a first draft of a multi-page or interactive site to critique and then rebuild properly in the project's stack.
- Producing reference implementations of interactive behavior (scroll stories, product tours, interactive demos) to learn from.
- Research-backed content structure for a page when real source material is provided.

Guidelines:

- Only use or cite Manus if the user has access to it or it is integrated into the environment. Do not claim to have run it, deployed with it, or seen its output unless that actually happened. Do not invent results.
- Treat generated code as untrusted external code: inspect structure, dependencies, accessibility, performance, and licensing before adopting any of it.
- Never paste generated output wholesale into the project. Reconcile it with the project's framework, design tokens, component library, and conventions first.
- Generated sites tend to default to generic layouts. Apply Sections 2 and 4 critically to anything it produces.
- Do not let generated content introduce fake metrics, testimonials, logos, or features. Replace them with real content or neutral placeholders.
- Do not send secrets, private data, credentials, or unreleased business information to any external agent unless the user has explicitly approved it.
- If Manus is not available, do the same exploration manually: sketch two or three directions, pick one, and justify it.

### 7.9 unslop: audit and redesign of AI-looking UI

Reference: https://github.com/heydamir/unslop (by Damir Sokolovsky, @heydamir, CC BY 4.0)

unslop is an agent skill for Claude Code and Codex that audits an existing screen for AI-slop tells, sets a direction from the product, and fixes the screen in ordered passes. It works on React, Vue, Svelte, Tailwind, and plain HTML/CSS, and can start from only a live URL by saving a snapshot of the page. Its principles are built into Sections 2 to 6, 10, 12, and 14 of this document.

Guidelines:

- If the unslop skill is installed in the environment, use it for "unslop / polish / clean up / redesign this screen" requests, and still follow this standard for everything else. In Claude Code it is invoked as `/unslop`, in Codex as `$unslop`.
- Its snapshot and story-video scripts need Playwright and ffmpeg. Do not claim to have run them unless they actually ran.
- If it is not installed, follow Section 10 manually. Do not pretend it ran.
- Keep the credit to its author in any copy or adaptation (see Section 21).

## 8. Component and library selection rules

Before building a custom component:

1. Check whether the project already has an equivalent.
2. Check the official component library.
3. Search the reference libraries for a suitable pattern.
4. Inspect the source and dependencies.
5. Confirm accessibility, responsiveness, and compatibility.
6. Adapt the component to the product's tokens and interaction model.

Prefer a small, consistent component vocabulary over a large collection of unrelated visual patterns.

Do not add a library for one tiny effect if CSS or an existing dependency can handle it cleanly. Avoid duplicate animation libraries and overlapping component systems.

### 8.1 Choosing an animation approach

Pick the lightest option that does the job, and use one primary animation library per project.

| Need | Preferred approach |
|---|---|
| Hover, focus, simple fades and slides | Plain CSS transitions |
| Simple one-off keyframes | CSS `@keyframes` |
| React enter/exit, layout, gestures, shared layout | Motion |
| Ready-made animated React effects or backgrounds | React Bits or Magic UI (selectively) |
| Non-React stack (plain HTML/JS, PHP, Flask, Electron, Tauri) | Anime.js, or CSS if sufficient |
| Complex multi-step timelines | Anime.js or Motion, whichever the project already uses |
| SVG path drawing, morphing, motion along a path | Anime.js |
| Scroll-linked sequences | Motion (React) or Anime.js (framework-agnostic) |
| Dense operational UI | Minimal CSS feedback only |

If the project already has an animation library, use it. Do not introduce a second one without a stated reason.

## 9. Dynamic and interactive websites

Use this section when the request is for a "dynamic", "interactive", "animated", or "immersive" site, such as a showcase, product tour, portfolio, or storytelling page.

"Dynamic" means the interface responds meaningfully to the user, data, scroll position, or state. It does not mean everything moves.

### 9.1 Principles

- **Anchor each motion to a purpose:** guide attention, reveal structure, show cause and effect, confirm an action, or tell a story in sequence.
- **Pick one signature moment per page,** such as a hero sequence, a scroll story, or an interactive diagram. Keep the rest calm.
- **Design the static state first.** The page must read well and be usable with no animation, then motion enhances it.
- **Content first:** text and primary actions must be readable and clickable without waiting for an intro.
- **Sequence with hierarchy:** the most important element animates or appears first, and supporting elements follow.
- **Keep interaction latency low.** Feedback should feel immediate (see Section 12 timing).
- **Make state changes visible:** loading, success, error, filtering, sorting, and navigation should show what changed.

### 9.2 Common dynamic patterns (use only where they fit)

- Scroll-driven storytelling with a pinned visual and changing copy.
- Interactive diagrams or explainers that respond to hover, click, or scroll.
- Filterable or sortable collections with animated reordering.
- Animated data transitions in charts and counters (only when the data matters).
- Page or route transitions that preserve context.
- Cursor- or pointer-aware effects (desktop only, never required to use the page).
- Step-by-step product walkthroughs with real states.

### 9.3 Performance and robustness

- Animate `transform` and `opacity`. Avoid animating layout-affecting properties on many elements.
- Limit the number of simultaneously animating elements.
- Throttle or use `IntersectionObserver` for scroll-triggered work. Do not run heavy work in raw scroll handlers.
- Lazy-load heavy canvases, 3D, video, and large assets. Provide poster images or fallbacks.
- Avoid layout shift during and after animation. Reserve space for animated content.
- Test on a throttled CPU and a real mobile device where possible.
- Pause or stop animations when the tab is hidden or the element is offscreen.
- Provide a static fallback when JavaScript or WebGL is unavailable.
- Never block navigation, form input, or scrolling for the sake of an animation. No scroll hijacking.

### 9.4 Accessibility for dynamic pages

- Honor `prefers-reduced-motion` everywhere: replace movement with instant or fade-only changes, and remove looping and parallax.
- Do not auto-play moving content for more than a few seconds without a way to pause or stop it.
- Keep focus order logical when content appears, moves, or is revealed.
- Announce important dynamic updates (for example with `aria-live`) when they are not otherwise perceivable.
- Do not rely on hover, cursor position, or gesture alone for essential functionality.
- Avoid flashing content.

## 10. Auditing and redesigning existing UI

Use this section when asked to polish, clean up, unslop, or redesign an existing screen, or when a UI shows the tells from Section 2. The job is to fix the craft and keep the product: features, content, and section order stay. What changes is that every size, color, word, and image becomes deliberate.

Removing slop is only half the job. A screen that is clean but could belong to any product is the next template. The run ends with a screen only this product could have.

### 10.1 Process

1. **Look at the screen.** Find the files that render it. If you can run the app and take a screenshot, do it, so you judge what people see and not only the code. With only a live URL, save the page (for example with the unslop snapshot script if installed) and work on a copy. With only a screenshot, rebuild it as a static HTML file first and treat that as the original. Say in the report that the result is a redesigned page in code to hand to whoever owns the real site.
2. **Audit.** Go through the tells in Section 2 and list every sign found, one line each with where it lives.
3. **Decide how much to change.**
   - **Heavy slop** (many signs across color, type, icons, and copy): run the full process.
   - **Light slop** (mostly designed, a few signs left): polish mode. Fix only what the audit found, take the direction from the existing brand, and keep the palette, type, layout, and visuals. Bigger ideas go in the report as suggestions, not changes.
   - **No slop:** say so plainly and suggest two or three small refinements with exact values. Apply them only if the user agrees. Never change a good screen just to make it different.
4. **Set the direction and stop.** Write the five-line brief from Section 3.2. Show the audit and the direction to the user and wait for their answer before editing, because changing direction later means redoing everything. Skip the wait only if the user already said to just do it.
5. **Fix in nine passes, in order,** finishing each pass across the whole screen before starting the next. The order matters: spacing first because everything else reads differently once the rhythm is right; copy before type and layout because headline length decides its size and position; visuals and motion last because they should fit a screen that already works without them.
6. **Check.** Run the checklist in Section 18, render again, and compare with the audit list. Anything still on the list gets fixed.
7. **Report** the direction, a few lines per pass about what changed, any claims removed or needing the user's confirmation, and any image prompt written.

Keep a run quick: render at most about three times. If you generate an image, start it right after the direction is confirmed and continue the early passes while it runs.

### 10.2 The nine passes

| # | Pass | What it fixes | Rules live in |
|---|---|---|---|
| 1 | Spacing | 4px grid, equal things equal size, grouping, alignment, nav density | 4.5 |
| 2 | Color | One tinted neutral ramp, three text roles, one accent, no hue gradients or glows | 6 |
| 3 | Icons | One set, one size and stroke, no emoji, aligned icon column | 14.2 |
| 4 | Copy | Plain specific headlines, no greetings, hype, or unverifiable claims | 14.3 |
| 5 | Type | Typeface for the character, two weights, sentence case, tabular numbers | 5 |
| 6 | Layout | Real app proportions, hero composition, one primary action | 4, 15 |
| 7 | Details | Nested radii, charts, stat cards, active and focus states, logo | 4.6 |
| 8 | Visuals | Replace filler with something true to the product | 14.4 |
| 9 | Motion | Remove pointless loops, name transitioned properties, one easing curve | 12 |

### 10.3 Do not

- Do not rename the product, even if the name contains "AI". Keep a real logo as is. If the logo itself is slop (an emoji, or a sparkle in a gradient tile), redraw it flat as the wordmark alone or a simple one-color glyph.
- Do not change what the product is. Keep features, content, and section order unless the user asks. Meaningless placeholder content may be replaced with content that means something.
- Do not replace removed decoration with new decoration, or swap one trend for another.
- Do not invent features, claims, or data.
- Do not fall back to the same look for every product. The direction decides the palette tint, type, and visual, not habit.

## 11. Interaction design and states

Every interactive element must have a clear purpose and complete behavior.

### Required states to consider

- Default.
- Hover.
- Focus-visible.
- Active / pressed.
- Disabled.
- Loading.
- Success.
- Error.
- Empty.
- Selected.
- Expanded / collapsed.

### Interaction rules

- Buttons must perform the action their labels promise.
- Links must navigate to meaningful destinations.
- Inputs need visible labels and useful validation.
- Forms need loading, success, and error feedback.
- Destructive actions should have appropriate confirmation or undo.
- Dialogs and menus should support keyboard use and sensible focus behavior.
- Provide clear feedback after user actions.
- Avoid hover-only functionality.
- Do not use a clickable-looking element that does nothing.
- Avoid surprising navigation or state changes.
- Preserve user input when validation fails where practical.

## 12. Motion and micro-interaction principles

Use motion to make an interface feel responsive and understandable, not to show off the animation library.

Good uses:

- A button press that confirms interaction (a tiny scale down).
- A menu or dialog that fades and rises a few pixels from where it opens.
- A tab indicator that follows the selected tab.
- A list item that enters after a successful action.
- A number that transitions when its value changes.
- A subtle hover response (a quick color or surface change) that makes an interactive surface discoverable.
- A progress indicator that communicates actual progress.

Avoid:

- Constant floating, pulsing, spinning, shimmering, or bouncing, unless it represents a live state.
- `transition-all`, bouncy springs, and hover scaling on cards. Hover should not move anything more than a few pixels.
- Scroll hijacking.
- Long intro animations before users can interact.
- Animating every word or card, or every card flying in from a different side.
- Large parallax effects that distract from content.
- Motion that causes layout shifts or makes text difficult to read.
- Infinite animation without a meaningful reason.

Implementation rules:

- Transition named properties only (for example `transition-colors` or `transition-[transform,opacity]` in Tailwind) instead of a catch-all.
- Never animate width, height, top, left, margins, or large blurs. They stutter on weak devices.
- Use one easing curve and a few durations across the product.
- At most one entrance animation on load: a short fade and rise for the main content with a small stagger.

Suggested starting ranges (adjust to context):

| Interaction | Typical duration |
|---|---:|
| Button / hover feedback | 100–180 ms |
| Tooltip / small menu | 120–200 ms |
| Dialog / drawer | 180–280 ms |
| Layout transition | 200–350 ms |
| Larger, intentional reveal | 300–500 ms |
| Staggered sequence (total) | under ~1000 ms |

These are starting points, not rigid requirements. Prefer consistent timing and easing across the product.

## 13. Accessibility and inclusive design

Accessibility is part of implementation quality.

- Use semantic HTML.
- Use buttons for actions and anchors for navigation.
- Provide labels for form controls.
- Maintain logical heading order.
- Support keyboard navigation.
- Make focus states visible.
- Use appropriate ARIA only when native semantics are insufficient.
- Provide meaningful alternative text for informative images.
- Do not communicate status through color alone.
- Check contrast (4.5:1 for normal text, including text on the accent color).
- Respect reduced-motion preferences.
- Ensure dialogs manage focus correctly.
- Make touch targets practical on mobile.
- Keep error messages specific and connected to their fields.

Do not remove native browser behavior without a good reason.

## 14. Content, copy, and visual assets

### 14.1 General

- Use real product content when available.
- Use authentic screenshots, product imagery, and illustrations when they add value.
- Do not invent customer logos, testimonials, ratings, analytics, or user counts.
- Avoid random stock imagery that does not support the message.
- Use consistent image aspect ratios and intentional cropping.
- Give images appropriate alt text.
- Use skeletons or placeholders only when they represent a real loading state.
- Make empty states explain what happened and what the user can do next.
- Mock data looks real, with plausible numbers and names.

### 14.2 Icons

- Every emoji used as an icon or label decoration becomes a line icon from one set. Use the set the project already has, otherwise a consistent library such as lucide.
- One size and one stroke everywhere (for example 16 or 18px with a 1.5 stroke).
- Icons take the color of their text role (usually secondary or muted), never their own colors.
- The icon box has the same width in every row and a fixed gap to the label (8 or 10px), so labels align.
- Drop icons that add nothing, such as an emoji in every card title. Categories that need color get a small status dot.
- Prefer SVG or the project's icon library over emoji for interface icons.

### 14.3 Copy

- Headlines say what the product does for whom, in plain words, so they could not fit another product. Use facts already on the page.
- No exclamation marks in interface text.
- No greeting headlines like "Welcome back, Sam! 👋". The title names the context, such as the page name or the period ("October 2026").
- Short labels: "Search", not "Search anything...".
- A change says what it compares to ("+12% vs last month").
- Headlines, subheads, labels, buttons, and captions end without a period. Only multi-sentence paragraphs keep periods.
- No hype words and no "AI-powered" on everything.
- Claims that cannot be checked ("Loved by 10,000+ teams", "10x faster") are removed unless the user confirms they are real. Ask, and list them in the report.
- Badges like "PRO", "New ✨", or "Beta 🚀" go away unless the product genuinely needs them, and then they are quiet text.

### 14.4 Visuals

- Decorative filler goes. A landing hero gets a visual that shows something true about the product.
- Dashboards and app screens rarely need generated images. Their moments come from the product itself: a chart drawn with care, figures set beautifully, real content, a status that feels alive. A physical object the product deals with (such as a payment card) is usually better built in code with real materials.
- Generate images for an app only for empty states, onboarding, and marketing moments, or when the user asks.
- With an image generation tool available, a landing hero can be a scene from the product's world, generated wide enough to sit behind the whole hero with calm empty space where the text goes. Without such a tool, build a product preview in code from what the page already promises, using plausible data, and leave properly sized slots for images with the prompt written down. Do not ship labeled placeholders as the final result.
- Showing what the copy already claims is not inventing a feature.

## 15. Page-specific guidance

### Landing pages

- Communicate what the product is, who it helps, and why it matters quickly.
- Give the hero a distinctive composition and a meaningful visual anchor: a scene, an asymmetric split with the visual getting at least half the width, or text over a large product view. Everything stacked and centered is the template default, so keep it only for a short hero with no visual.
- In a split hero, center the text block vertically against the visual so neither side leaves a big empty corner. Prefer one solid visual over floating cards and devices.
- Long headlines align left. Centered text works for one or two short lines.
- One primary action and at most one secondary action in the hero. Anything else moves out of it.
- Navigation stays quiet: logo, the existing links, one button, and a quiet text link for log in. On small screens the links collapse into one menu button.
- Compose the first screen as a whole, with no dead empty band. If content is short, center it or let the product view start low and run past the bottom edge so the page invites a scroll.
- Use proof only when it is real and verifiable.
- Vary section layouts according to the content.
- Avoid generic feature-card grids repeated down the entire page.

### Dashboards and admin panels

- Keep real app proportions: the shell fills the viewport, a sidebar of about 240 to 280px and fluid content (usually capped around 1440 to 1600px wide). Never shrink an app into a narrow centered column.
- Prioritize the user's daily tasks and most important information.
- Establish clear navigation and page context.
- Make data scannable with useful labels, comparisons, and units.
- Use charts only when they clarify a pattern or decision (see 4.6 for chart and stat-card rules).
- Avoid decorative charts and meaningless metrics.
- Use tables for precise comparisons and operational records.
- Provide filters, sorting, pagination, and empty states when relevant.
- Make status and destructive actions unmistakable.
- Keep motion minimal and functional.

### Forms and onboarding

- Ask only for information needed at that step.
- Group related fields.
- Use clear labels and concise helper text.
- Explain validation errors next to the relevant field.
- Show progress when a flow has multiple steps.
- Preserve entered information when moving between steps.
- Provide a clear completion state.

### Portfolios

- Let the work and the person's role be the focus.
- Use strong typography and intentional project imagery.
- Make project descriptions specific.
- Include real links and relevant technical details.
- Avoid unnecessary dashboard-like cards for every section.
- Keep contact information and navigation easy to find.
- A single signature interaction is enough; do not animate every section.

### Ecommerce

- Make product imagery, price, options, availability, and primary actions clear.
- Keep product selection and checkout friction low.
- Make cart and checkout feedback immediate.
- Do not hide important costs or conditions.
- Support empty, loading, error, and unavailable states.

### Interactive showcases and storytelling pages

- Define the narrative: what should the visitor understand or feel at each step?
- Tie each animation to a point in that narrative.
- Provide clear progress or navigation so visitors can orient themselves and skip ahead.
- Make the end state and call to action obvious.
- Follow Section 9 for performance and accessibility.

## 16. Engineering quality

A polished interface must also be maintainable.

- Follow the framework and conventions already used by the repository.
- Reuse existing components and tokens.
- Keep components focused and composable.
- Separate data, state, and presentation appropriately.
- Avoid unnecessary dependencies.
- Avoid duplicated CSS and contradictory utility classes.
- Do not rewrite unrelated parts of the application during a focused UI task.
- Preserve existing business logic and API contracts unless the task requires changes.
- Use stable keys for rendered collections.
- Handle loading, error, empty, and success states.
- Avoid console errors, broken imports, hydration issues, and React warnings.
- Optimize images and avoid unnecessary large assets.
- Lazy-load expensive sections when appropriate.
- Avoid layout shifts and unnecessary re-renders.
- Clean up animations, observers, and listeners on unmount.
- Test actual interactions, not just the static appearance.

Never sacrifice working functionality to achieve a visual effect.

## 17. Required AI implementation workflow

Follow this sequence for each substantial UI task. For redesigning an existing screen, also follow Section 10.

### Phase 1: Inspect

- Read the relevant project files.
- Identify framework, routing, styling system, component library, icon library, and animation dependencies.
- Inspect existing pages and shared components.
- Identify what must remain unchanged.
- Do not assume the project uses a stack that it does not use.
- If the task changes an existing screen, audit it against Section 2 first.

### Phase 2: Plan

- Identify the user and primary task.
- Write the direction brief (Section 3.2).
- Define the page hierarchy and composition.
- Reuse or define design tokens.
- Identify components and interactions needed.
- Decide where motion adds real value, and which single animation approach to use (Section 8.1).
- For dynamic sites, define the signature moment and the static/reduced-motion fallback (Section 9).
- Keep the plan proportional to the task.

### Phase 3: Implement

- Build with reusable components.
- Apply the visual system consistently.
- Use appropriate reference components where useful.
- Make all controls functional.
- Include responsive layouts and interaction states.
- Preserve existing business logic.

### Phase 4: Inspect and critique

Review the actual rendered interface when browser or screenshot tools are available.

Ask:

- Does this look specific to this product? Would it still fit if the product name were swapped for another?
- Is the hierarchy immediately clear, and is there one bright element with quiet chrome around it?
- Is the composition too predictable?
- Are there too many cards, pills, gradients, shadows, or borders?
- Is the typography distinctive and readable?
- Is spacing on the 4px grid and consistent?
- Are the most important actions obvious?
- Does anything look decorative but meaningless?
- Does every animation have a purpose?
- Does the mobile layout feel intentionally designed?
- Are all states and interactions complete?
- Does the page still work with animation disabled?

If visual inspection tools are unavailable, inspect the code carefully and state that browser-level visual verification was not performed. Do not claim to have visually tested what you did not see.

### Phase 5: Refine

Fix the highest-impact issues first:

1. Information hierarchy and layout.
2. Typography and spacing.
3. Color and contrast.
4. Component consistency.
5. Responsive behavior.
6. Interaction and motion.
7. Small visual details.

Do not spend time polishing tiny shadows while the page structure is still generic or confusing.

### Phase 6: Verify

- Run the project's available lint, type-check, build, and test commands where practical.
- Resolve errors introduced by the changes.
- Check responsive breakpoints.
- Test primary actions and form behavior.
- Check keyboard focus and reduced motion.
- Report what was changed and what could not be verified.

## 18. Definition of done

A UI task is not complete until the relevant checks pass.

- [ ] The direction brief is written and every decision follows it.
- [ ] The design has a clear, product-appropriate visual direction and does not rely on generic AI template patterns.
- [ ] Typography and hierarchy are intentional: weights 400 to 600 by default, sentence case, no negative tracking on small text, tabular numbers in one format.
- [ ] Spacing values are on the 4px scale, equal things have equal sizes, and icons, labels, and numbers sit in aligned columns.
- [ ] One tinted neutral ramp, three text roles, and one accent with enough contrast are in use.
- [ ] No hue gradients, gradient text, glows, colored shadows, or color blobs.
- [ ] No emoji in the interface, and one icon set at one size and stroke.
- [ ] No exclamation marks, greeting headlines, hype words, or unverified claims. Short strings have no trailing periods.
- [ ] Nested radii add up, and charts and stat cards follow the hierarchy rules in 4.6.
- [ ] A hero has a real visual or product preview with at least one moment, never filler or a labeled placeholder.
- [ ] The first screen is composed as a whole with no dead empty band.
- [ ] Layout is responsive and has no unintended overflow.
- [ ] Components fit together as one coherent system.
- [ ] All visible controls work.
- [ ] Loading, empty, error, and success states are handled where relevant.
- [ ] Accessibility basics are addressed.
- [ ] Motion is purposeful, respects reduced-motion preferences, has no looping or bouncy effects, uses one easing curve, and does not animate layout properties.
- [ ] Only one primary animation approach is used, and animations are cleaned up on unmount.
- [ ] Content is usable without JavaScript animation.
- [ ] Any externally generated code (for example from Manus or community registries) was inspected and adapted, not pasted blindly.
- [ ] Existing functionality and business logic remain intact.
- [ ] Relevant build, lint, type, and test checks have been run.
- [ ] The interface has been critiqued and refined at least once.

## 19. Instructions to the AI agent

When asked to build or improve a UI:

1. Read this file first.
2. Inspect the actual repository and current implementation.
3. Do not immediately generate a generic layout.
4. Write the direction brief before designing, and make decisions from the product and users.
5. Use the reference libraries as sources of patterns and components, not as permission to blindly copy.
6. Keep the visual identity coherent across every page.
7. Prefer fewer, better-executed effects over excessive decoration.
8. For "dynamic" requests, follow Section 9 and choose the animation approach using Section 8.1.
9. For "polish / clean up / unslop / redesign this screen" requests, follow Section 10: audit first, set the direction, and wait for the user's confirmation before editing unless told to just do it.
10. Do not claim a feature, interaction, test, tool usage, or visual inspection is complete unless it actually is.
11. Do not stop when the page merely compiles. Critique and refine the rendered result when possible.
12. If an existing design is already strong, preserve it and improve only what needs improvement. Never change a good screen just to make it different.

**The target is not "more effects." The target is a distinctive, coherent, usable, production-quality interface that looks deliberately designed by someone who understands the product.**

---

## 20. Official reference links

Use the official documentation and component pages for current APIs, installation steps, examples, and compatibility. These libraries and tools change over time; verify current instructions before installing or implementing anything.

| Reference | Best used for |
|---|---|
| [React Bits](https://reactbits.dev/) | Animated React components, text effects, backgrounds, and micro-interactions |
| [21st.dev](https://21st.dev/) | Community components, themes, templates, and design inspiration |
| [shadcn/ui](https://ui.shadcn.com/) | Accessible foundations, theming, components, blocks, and registries |
| [Magic UI](https://magicui.design/) | Animated components, landing-page sections, backgrounds, and visual effects |
| [Motion](https://motion.dev/) | React/JavaScript animation, gestures, layout, and scroll interactions |
| [Anime.js](https://animejs.com/) | Framework-agnostic timelines, stagger, SVG, and scroll-driven animation |
| [Manus](https://manus.im/) | AI agent for prototyping and generating full dynamic sites (review output before use) |
| [Impeccable](https://impeccable.style/) | AI design workflows, critique, audits, refinement, and design-system documentation |
| [unslop](https://github.com/heydamir/unslop) | Auditing and redesigning AI-looking UI in ordered passes (credit required, CC BY 4.0) |

### Additional useful references

- [shadcn/ui component documentation](https://ui.shadcn.com/docs/components)
- [shadcn/ui theming](https://ui.shadcn.com/docs/theming)
- [shadcn/ui registries](https://ui.shadcn.com/docs/registry)
- [Motion for React](https://motion.dev/docs/react)
- [Motion accessibility](https://motion.dev/docs/react-accessibility)
- [Magic UI components](https://magicui.design/docs/components)
- [Anime.js documentation](https://animejs.com/documentation)
- [Impeccable documentation](https://impeccable.style/docs/)

## 21. Credits and licensing

Portions of Sections 2, 3.2, 4.1, 4.5, 4.6, 5, 6, 10, 12, 14, and 15 are adapted from **unslop** by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)), https://github.com/heydamir/unslop, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes were made: the material was condensed, reworded, and merged with other guidance. Keep this credit in any copy or adaptation of this document.

---

*End of UI Design & Frontend Quality Standard.*