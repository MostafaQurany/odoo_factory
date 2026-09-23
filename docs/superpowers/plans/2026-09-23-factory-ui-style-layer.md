# Factory UI Style Layer Implementation Plan

> **For agentic workers:** This plan is executed by delegating each task to `agy` (Google Antigravity CLI) via the agy-delegate workflow, then reviewed by the orchestrator (git diff + manual check). No automated tests are authored for this work (explicit instruction).

**Goal:** Restyle native Odoo backend list views (status pill badges, avatar columns, list header polish) in `factory_base`, `factory_quality`, and `factory_mrp` to match the visual language of the reference mockups (colored status pills, avatar/photo column, filter dropdowns, list/grid toggle) using a shared SCSS asset layer — no new OWL widgets, no new frontend app.

**Architecture:** Add a `static/src/scss/` asset bundle to `factory_base`, registered under `web.assets_backend`, providing pill-badge classes and avatar/list styling. Apply those classes via `decoration-*`/`widget="badge"` and `widget="image"` attributes on existing list views in `factory_quality` and `factory_mrp`. Odoo's native search-panel filters and view-switcher are restyled with CSS only, not replaced.

**Tech Stack:** Odoo 18 (SCSS assets, view XML), no JS/OWL, no test framework.

**Spec:** `docs/superpowers/specs/2026-09-23-factory-ui-style-layer-design.md`

## Global Constraints

- No new OWL components.
- No separate frontend app.
- No automated tests written or run for this styling work.
- Only `factory_base`, `factory_quality`, `factory_mrp` are touched.
- No new models, fields, or data migrations — view/asset layer only.
- Implementation is delegated to `agy`, never written directly by the orchestrator.

---

### Task 1: Factory theme SCSS + asset registration

**Files:**
- Create: `custom/factory_base/static/src/scss/factory_theme.scss`
- Create: `custom/factory_base/static/src/scss/factory_list.scss`
- Modify: `custom/factory_base/__manifest__.py` (add `assets` key)

**Interfaces:**
- Produces: CSS classes consumed by Tasks 2 and 3 — `.o_factory_badge_success`, `.o_factory_badge_warning`, `.o_factory_badge_info`, `.o_factory_badge_muted` (pill badges), `.o_factory_avatar` (circular image, ~28px, for list-view `widget="image"` columns).

**Delegation brief for `agy`:**
> Task: Add a shared SCSS style layer to the Odoo 18 module `custom/factory_base`.
>
> 1. Create `custom/factory_base/static/src/scss/factory_theme.scss` defining CSS custom properties for a small palette (success/warning/info/muted, matching Odoo's existing `btn-success`/`btn-warning`/`btn-info`/`text-muted` hues so it fits the existing backend theme) and four pill-badge classes: `.o_factory_badge_success`, `.o_factory_badge_warning`, `.o_factory_badge_info`, `.o_factory_badge_muted`. Each should render as a small rounded-pill (border-radius ~1em, padding ~0.15em 0.75em, bold small text, no border) in its respective color, visually similar to Odoo's default `badge` classes but pill-shaped and slightly more saturated.
> 2. Create `custom/factory_base/static/src/scss/factory_list.scss` defining `.o_factory_avatar` — a circular image class (width/height 28px, border-radius 50%, object-fit cover) intended for `<field widget="image" class="o_factory_avatar"/>` in list views — plus modest header/row spacing polish for `.o_list_view` (do not change column widths or break existing layouts).
> 3. Edit `custom/factory_base/__manifest__.py` to add an `assets` key (the module currently has no `static/` dir and no `assets` key at all) registering both new SCSS files under `web.assets_backend`, e.g.:
>    ```python
>    'assets': {
>        'web.assets_backend': [
>            'factory_base/static/src/scss/factory_theme.scss',
>            'factory_base/static/src/scss/factory_list.scss',
>        ],
>    },
>    ```
> 4. Do not write or run any tests. Do not touch any other files or modules.

- [ ] Dispatch Task 1 to `agy` via agy-delegate
- [ ] Review diff (`git status`, `git diff`) — confirm only the 3 files above changed, classes match the names in Interfaces
- [ ] Commit: `git add custom/factory_base/static custom/factory_base/__manifest__.py && git commit -m "feat(factory_base): add shared factory UI SCSS style layer"`

---

### Task 2: Apply badges + avatar to factory_quality list views

**Files:**
- Modify: `custom/factory_quality/views/qc_inspection_views.xml`
- Modify: `custom/factory_quality/views/factory_rework_order_views.xml`
- Modify: `custom/factory_quality/views/stock_scrap_views.xml`

**Interfaces:**
- Consumes: `.o_factory_badge_success/warning/info/muted` and `.o_factory_avatar` from Task 1.

**Delegation brief for `agy`:**
> Task: In the Odoo 18 module `custom/factory_quality`, restyle existing list views to use the new factory badge/avatar CSS classes from `factory_base` (already added as a dependency-available asset — `factory_quality` already depends on `factory_base`, no manifest change needed for the CSS itself, but confirm `factory_base` is listed in `factory_quality/__manifest__.py`'s `depends`).
>
> 1. In `qc_inspection_views.xml`: find or add a `<list>`/`<tree>` view for `qc.inspection` (if none exists in this module, check whether the base `quality_control_oca` module's list view can be extended via `inherit_id` the same way the form view already is in this file). Add `decoration-success`, `decoration-warning`, `decoration-info`, `decoration-muted` (or `widget="badge"` with `decoration-*`) attributes on the `factory_disposition` field driven by its value (pass -> success, hold -> warning, rework -> info, scrap -> muted), and apply the `o_factory_badge_*` CSS classes via the `class` attribute pattern Odoo list views use for decorated badge widgets. If `inspector_id` is shown in the list, render it with `widget="image"` and `class="o_factory_avatar"` only if `inspector_id` resolves to a `res.users`/`res.partner` record with an image field — otherwise leave it as a normal field, do not fabricate an image.
> 2. In `factory_rework_order_views.xml` and `stock_scrap_views.xml`: apply the same `o_factory_badge_*` decoration pattern to each model's state/selection field in their list views.
> 3. Do not modify any model/Python file, do not add fields, do not write or run tests.

- [ ] Dispatch Task 2 to `agy` via agy-delegate
- [ ] Review diff — confirm only view XML changed, badge classes match Task 1's names, no field/model changes
- [ ] Manually sanity-check the XML is well-formed (`python -c "import xml.dom.minidom as m; [m.parse(f) for f in [...]]"` or open in editor)
- [ ] Commit: `git add custom/factory_quality/views && git commit -m "feat(factory_quality): restyle list views with factory UI badges"`

---

### Task 3: Apply badges + avatar to factory_mrp list views

**Files:**
- Modify: relevant list views under `custom/factory_mrp/views/` (identify exact files during delegation — factory_mrp's view files were not enumerated during brainstorming; `agy` must locate them first)

**Interfaces:**
- Consumes: `.o_factory_badge_success/warning/info/muted` and `.o_factory_avatar` from Task 1.

**Delegation brief for `agy`:**
> Task: In the Odoo 18 module `custom/factory_mrp`, find its list views (under `custom/factory_mrp/views/`) that display a state/selection field (e.g. manufacturing/work-order status) or a user/partner-backed field suitable for an avatar column. Apply the same pattern as `factory_quality` in the prior task:
> 1. Confirm `factory_mrp/__manifest__.py` depends on `factory_base` (it should already, as the whole platform is built on it — do not add a dependency if the styling still loads via the shared backend asset bundle, but flag it if `factory_base` is genuinely missing from `depends`).
> 2. Add `decoration-*`/`widget="badge"` attributes with the `o_factory_badge_success/warning/info/muted` classes to each list view's state field, choosing color mapping consistent with the field's selection values (e.g. done/success -> success, in-progress -> info, blocked/late -> warning, cancelled -> muted).
> 3. Where a list view already shows a `res.users`-backed responsible/operator field, add `widget="image"` with `class="o_factory_avatar"`; do not add new fields.
> 4. Do not modify Python/model files, do not write or run tests.

- [ ] Dispatch Task 3 to `agy` via agy-delegate
- [ ] Review diff — confirm only view XML changed under factory_mrp/views, badge classes match Task 1's names
- [ ] Manually sanity-check the XML is well-formed
- [ ] Commit: `git add custom/factory_mrp/views && git commit -m "feat(factory_mrp): restyle list views with factory UI badges"`

---

### Task 4: Verify assets load

**Files:** none (verification only)

- [ ] Start Odoo (`docker-compose up` or existing project's run flow) and upgrade `factory_base`, `factory_quality`, `factory_mrp`
- [ ] Open a `qc.inspection` list view and a `factory_mrp` list view in the browser; confirm pill badges render in the mapped colors and avatar columns (where applicable) render as circles, with no console errors
- [ ] If assets fail to load or views break, fix inline (small XML/SCSS corrections only) and commit a follow-up fix — do not re-delegate for trivial corrections
