---
name: animated-web
description: >-
  Build high-craft, responsive, animated websites and product promo pages with
  CSS/JS micro-interactions, scroll-reveal animations, interactive device mockups,
  accessible reduced-motion support, and SEO/OpenGraph metadata. Works across
  Antigravity, Claude, ChatGPT, OpenCode, and Cursor.
---

# Animated Web & Promo Page Builder

## 1. Visual & Motion Architecture
- **Hero & Focal Motion**: Use GPU-composited properties only (`transform`, `opacity`, `clip-path`) for 60fps animations—never animate `width`, `height`, `top`, or `left`.
- **Scroll Reveals**: Use `IntersectionObserver` (adding `.is-visible` once with `threshold: 0.12`) instead of heavy scroll listeners.
- **Interactive Mockups**: Include at least one live interactive widget in the hero (e.g., filter switcher, theme preview, live waveform, or tab toggle) so visitors experience the product immediately.
- **Reduced Motion**: Always respect `@media (prefers-reduced-motion: reduce)` by disabling looping keyframes and transitions.

## 2. Layout, Typography & SEO Checklist
1. **Responsive Grid**: CSS Grid with `clamp()` fluid headings and mobile breakpoints (`@media (max-width: 900px)`).
2. **Metadata**: Canonical `<link>`, Open Graph (`og:title`, `og:description`, `og:image`), Twitter Card, and `application/ld+json` Schema.org markup.
3. **Navigation & Sitemap**: Update `index.html`, `sitemap.xml`, and `_redirects` / routes together when adding a new page.
4. **Performance**: Lazy-load below-the-fold images (`loading="lazy"`), defer non-critical scripts, and keep inline styles scoped.
