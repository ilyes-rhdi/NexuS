# Design System Specification: The Clinical Atelier

## 1. Overview & Creative North Star
**Creative North Star: "The Curated Precision"**

In the world of medical education, information density is the enemy of retention. This design system moves away from the "data-heavy dashboard" trope, opting instead for an **Editorial Workspace** aesthetic. It treats medical data with the reverence of a high-end scientific journal but with the fluid interactivity of a modern productivity tool (like Linear or Notion).

The design breaks the traditional "template" look through **Intentional Asymmetry**. We utilize a heavy sidebar-to-content ratio, generous "white space" (which is actually a carefully orchestrated sequence of cool grays), and high-contrast typography scales that make complex diagnoses feel like readable narratives. We are not just building a SaaS; we are building a cognitive environment for the medical elite.

---

## 2. Colors: Tonal Architecture
We move beyond flat UI by utilizing a "No-Line" rule. Boundaries are defined by light, not by strokes.

### The Palette (Material Design Convention)
*   **Primary System:** `primary (#003bb4)` for high-impact actions; `primary_container (#004eea)` for subtle brand presence.
*   **Surface System:** `surface (#f7f9fb)` serves as our canvas. We use `surface_container_lowest (#ffffff)` for the highest priority content (like active cards) and `surface_container_high (#e6e8ea)` for recessed areas like sidebars.
*   **Accents:** `tertiary (#005245)` for "Success" or "Correct" medical states; `error (#ba1a1a)` for critical alerts.

### The "No-Line" Rule
Explicitly prohibit 1px solid borders for sectioning. To separate the sidebar from the main workspace, use a background shift from `surface_container_high` to `surface`. If a container needs to stand out, use a shift to `surface_container_lowest`.

### The "Glass & Gradient" Rule
To add "soul" to the clinical environment, use **Signature Textures**:
*   **Primary CTAs:** Apply a subtle linear gradient from `primary` to `primary_container` at a 135° angle.
*   **Floating Modals:** Use Glassmorphism. Set the background to `surface_container_lowest` at 80% opacity with a 20px backdrop-blur. This ensures the medical context remains visible but softened behind the active task.

---

## 3. Typography: The Intellectual Voice
We pair **Manrope** (Display/Headlines) for its geometric authority with **Inter** (Body/Labels) for its unrivaled legibility in dense data.

*   **Display-LG (3.5rem / Manrope):** Used for "Aha!" moments or module introductions.
*   **Headline-SM (1.5rem / Manrope):** The standard for section headers. It feels authoritative yet approachable.
*   **Body-MD (0.875rem / Inter):** The workhorse. All medical case studies and descriptions live here. The slightly smaller size allows for more information density without sacrificing clarity.
*   **Label-SM (0.6875rem / Inter):** Used for metadata, such as "Time to read" or "Medical Category."

---

## 4. Elevation & Depth: Tonal Layering
Traditional shadows are often "dirty." We use **Ambient Light** and **Tonal Layering**.

*   **The Layering Principle:** 
    *   Level 0 (Base): `surface`
    *   Level 1 (Sectioning): `surface_container_low`
    *   Level 2 (Cards/Interaction): `surface_container_lowest`
*   **Ambient Shadows:** For floating elements (like a "Draggable Anatomy Model"), use a shadow: `0px 12px 32px rgba(25, 28, 30, 0.06)`. Note the tint—the shadow color is derived from `on_surface`, not pure black.
*   **The "Ghost Border" Fallback:** If a border is required for accessibility in input fields, use `outline_variant` at 20% opacity. It should feel like a suggestion of a boundary, not a cage.

---

## 5. Components: The Clinical Primitives

### Premium Cards
*   **Construction:** Background `surface_container_lowest`, Corner Radius `xl (0.75rem)`.
*   **Constraint:** No borders. Use the `xl` radius and the ambient shadow to define the card against the `surface`.
*   **Spacing:** Use 24px (1.5rem) internal padding to give medical data room to breathe.

### Linear-Inspired Sidebar
*   **Color:** `surface_container_high`.
*   **Navigation Items:** Use `label-md` for links. Active states should use a subtle background shift to `surface_container_highest` rather than a bold color block.

### Immersive Chat Interface
*   **User Bubbles:** `primary` with `on_primary` text.
*   **AI/System Bubbles:** `surface_container_lowest` with a `ghost border`.
*   **Interaction:** Text area grows organically; no heavy "Send" bar—just a minimal input field floating on a glassmorphic background.

### Inputs & Fields
*   **Default State:** `surface_container_low` background, no border.
*   **Focus State:** A 2px "Ghost Border" using `surface_tint`.
*   **Error State:** Background `error_container`, text `on_error_container`.

---

## 6. Do’s and Don’ts

### Do:
*   **Use Asymmetric Margins:** Let the right side of the layout have more breathing room than the left to create an editorial feel.
*   **Use Tonal Shifts:** If you need to group two items, put them on a `surface_container_low` island together.
*   **Prioritize White Space:** If a screen feels "complex," increase the vertical spacing before you try to add a divider line.

### Don’t:
*   **Don't use pure black (#000):** It is too harsh for medical study. Use `on_surface (#191c1e)` for all primary text.
*   **Don't use 100% opaque borders:** They clutter the visual field and distract from the medical data.
*   **Don't use standard "Blue":** Avoid the generic "SaaS Blue." Always stick to the sophisticated `primary (#003bb4)` which leans toward a deep, trustworthy navy-cobalt.
*   **Don't use dividers in lists:** Use a 12px vertical gap instead. Let the alignment create the line.