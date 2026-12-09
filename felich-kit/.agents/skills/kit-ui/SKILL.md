---
name: kit-ui
description: Anti-slop UI, visual design, responsive desktop and mobile layout. Use for any page, component, dashboard or styling work.
---

## Before code
State: audience, the page's one job, 4-6 color tokens, 1-2 typefaces, layout idea (desktop and mobile), one signature element. If it would fit any random product, redo it. An existing design system or `docs/design.md` wins.

## Avoid unless the brief asks
- Purple-blue gradients, glassmorphism, glow blobs
- Hero + three identical icon cards; every block a rounded card with the same shadow
- All-caps eyebrow labels, one highlighted word in headlines, emoji as icons
- Fade-up on every section; fake stats, testimonials or logos

## Layout
- Mobile first at 375px, then 768px and 1440px. Desktop must use the width, not a stretched phone column.
- Spacing scale in multiples of 4. Body text 16px or more, line length under 75 characters.
- Touch targets 44px or more. No horizontal page scroll. Tables scroll in their own container or become lists.
- Use `100dvh` and safe-area insets on mobile.

## Every data view has
Loading, empty, error and success states.

## Accessibility
Semantic HTML, visible focus, labels on inputs, contrast 4.5:1, respect reduced motion.
