# Factory UI Style Layer — Design Spec

Date: 2026-09-23
Status: Approved (pilot scope)

## Context

Two reference mockups (generic HR employee-grid and Helpdesk ticket-list SaaS
screens, lorem-ipsum placeholders — not screens from this system) were
provided as visual inspiration: colored status pill badges, dropdown
filters, an avatar/photo column, and a list/grid view toggle.

This repo is a suite of Odoo 18 modules (`custom/factory_*`). Odoo renders
its own backend UI from view XML (list/kanban/form) plus registered web
assets — there is no separate hand-built frontend app. `factory_base`
(the foundational module all others depend on) currently has no
`static/` directory and no `assets` key in its manifest.

## Decision

Restyle Odoo's **native** backend components (list-view badges, search
filters, image widgets, the view switcher) with a shared SCSS layer,
rather than building a separate custom frontend app or bespoke OWL
widgets. This stays inside Odoo's existing rendering/upgrade path and
requires no new hosting, auth bridge, or API surface.

## Architecture

New static asset layer in `custom/factory_base/static/src/`:

- `scss/factory_theme.scss` — CSS custom properties for the palette,
  plus pill-badge classes: `.o_factory_badge_success`,
  `.o_factory_badge_warning`, `.o_factory_badge_info`,
  `.o_factory_badge_muted`. Mirrors the mockups' "Full time / Part time
  / Weekend" and "Open / In review / Closed" pill styling.
- `scss/factory_list.scss` — circular avatar sizing/border for
  `widget="image"` columns in list views; tightened list-header spacing.
- No new OWL components. The mockups' filter dropdowns and list/kanban
  toggle map onto Odoo's native search-panel filters/groupby and the
  existing view-switcher — restyled with CSS only.

`factory_base/__manifest__.py` gains an `assets` key registering both
SCSS files under `web.assets_backend`.

## View changes (pilot modules)

Pilot scope: **factory_quality** and **factory_mrp** only. Other
`factory_*` modules are out of scope for this pass — future rollout is a
separate follow-up once this pattern is proven.

- Apply `decoration-*` / `widget="badge"` attributes on existing list
  views that already have a state/selection field (e.g.
  `qc.inspection.factory_disposition`, `stock.scrap` state,
  `factory.rework.order` state, and the equivalent state fields in
  factory_mrp list views), mapped to the new `o_factory_badge_*` classes
  instead of Odoo's default flat decoration colors.
- Add `widget="image"` (circular, small) avatar columns to list views
  that reference a `res.users`/`res.partner`-backed field (e.g.
  inspector, responsible) where one exists and isn't already shown.
  Skip where no such field exists — don't add one.
- No new models, fields, or data migrations. Pure view/asset-layer
  change on top of existing data.

## Explicitly out of scope

- No new custom OWL widgets.
- No separate frontend app.
- No automated tests for this styling work (per explicit instruction).
- No changes to modules other than factory_base, factory_quality,
  factory_mrp.

## Implementation

Delegated to `agy` (Google Antigravity) via the agy-delegate workflow,
reviewed by the orchestrator (git diff + manual check in Odoo) before
landing. No test suite is authored as part of this task.
