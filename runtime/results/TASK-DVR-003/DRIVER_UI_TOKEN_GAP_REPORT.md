# DRIVER_UI_TOKEN_GAP_REPORT

## Task
`TASK-DVR-003`

## Scope
Quick scan only.  
Scanned:

- `ui/theme_tokens.py`
- `ui/theme_css.py`
- `ui/page_css.py`
- `ui/inject.py`
- `portal_driver/`
- `driver_app/` if exists

Not scanned deeply:

- unrelated large folders
- backend repo logic
- database schema
- route implementations outside the targeted driver UI surface

`driver_app/` was not found during the quick check.

---

## 1. Existing Reusable UI Pieces

### Global reusable foundation already present

#### `ui/theme_tokens.py`
Reusable token categories already exist for:

- card background and borders
- text hierarchy
- shadows
- radius system
- button height and radius
- chip height
- sidebar width
- topbar height
- table header colors

This is a usable base for a UI system, but it is still desktop/portal oriented.

#### `ui/theme_css.py`
Reusable CSS primitives already exist for:

- app background
- portal cards
- headings
- inputs
- primary / secondary buttons
- pills
- table headers
- segmented controls

This means the project already has a workable token-to-CSS export layer.

#### `ui/page_css.py`
Reusable visual patterns already exist for:

- sticky toolbars
- shell layout spacing
- card containers
- segmented button groups
- calendar toolbar structure
- table styling

However, the file is strongly agency-oriented and not structured as a driver-mobile component layer.

#### `ui/inject.py`
Reusable injection mechanism already exists:

- theme injection
- shell/page CSS injection

But it is currently agency-heavy and not a dedicated driver-mobile entry point.

### Driver-specific reusable pieces already present

#### `portal_driver/styles.py`
This is the strongest existing driver UI base.

It already provides:

- driver shell
- driver sidebar
- driver topbar
- driver panel containers
- button styling
- input styling
- dataframe/table adjustments

#### `portal_driver/components.py`
Reusable components already present:

- `status_badge(...)`
- `driver_order_card(...)`
- `driver_section_head(...)`

These are good starting points for a richer driver component library.

### Page-local reusable patterns already visible

#### `portal_driver/today_page.py`
Already contains page-local patterns for:

- task cards
- KPI cards
- detail blocks
- route / map placeholder panels
- action areas

#### `portal_driver/calendar_page.py`
Already contains page-local patterns for:

- calendar task cards
- task summary content
- status badge usage

#### `portal_driver/map_page.py`
Already contains page-local patterns for:

- map placeholder cards
- action cards

#### `portal_driver/profile_page.py`
Already contains page-local patterns for:

- profile summary cards
- key/value profile blocks

---

## 2. Missing Driver Mobile Components

Compared with a dedicated driver mobile UI demo, the current system is missing these shared capabilities:

### A. Mobile shell
Missing:

- mobile-first shell tokens
- handset viewport layout rules
- compact header rules
- full-height app panel structure

Current state:
The shell is desktop/sidebar oriented.

### B. Bottom navigation
Missing:

- fixed bottom navigation bar
- active/inactive nav icon states
- safe-area aware bottom spacing

Current state:
Driver navigation is still sidebar based.

### C. Driver task cards
Missing:

- standardized shared task-card component family
- compact / expanded / active variants
- consistent metadata slots

Current state:
Task cards exist, but only as page-local patterns.

### D. Driver calendar cards
Missing:

- shared calendar event card component
- compact timeline/day-card variants
- unified spacing/height rules

Current state:
Calendar cards exist only inside the calendar page implementation.

### E. Timeline execution nodes
Missing:

- progress stepper nodes
- event timeline node component
- current-step emphasis pattern

Current state:
Execution status uses forms and tables, not a true timeline node system.

### F. Upload cards
Missing:

- upload card layout
- image preview tile cards
- attachment state cards

Current state:
Upload workflow exists, but mainly through standard Streamlit controls.

### G. Map cards
Missing:

- shared map panel component
- compact location info card
- route summary card

Current state:
Map card patterns exist only in page-local form.

### H. Profile cards
Missing:

- standardized profile header card
- status/profile info tiles
- small mobile setting cards

Current state:
Profile rendering exists, but is not cleanly componentized.

### I. Emergency modal
Missing:

- emergency modal container
- modal severity states
- modal quick-action layout

Current state:
Emergency handling exists only as a normal page form.

---

## 3. Recommended Files for Next Task

If the next task is to build a proper driver mobile UI layer, these are the most suitable files to modify:

### Shared UI foundation

- `ui/theme_tokens.py`
- `ui/theme_css.py`
- `ui/inject.py`

Purpose:

- add driver-mobile tokens
- expose reusable driver-mobile CSS vars
- create driver-mobile injection entry if needed

### Driver shell and shared components

- `portal_driver/styles.py`
- `portal_driver/components.py`
- `portal_driver/main.py`
- `portal_driver/sidebar.py`

Purpose:

- shift from sidebar-first to mobile-shell capable layout
- add bottom navigation support
- extract shared driver component family

### Driver feature pages that should consume the new components

- `portal_driver/today_page.py`
- `portal_driver/calendar_page.py`
- `portal_driver/progress_page.py`
- `portal_driver/upload_page.py`
- `portal_driver/map_page.py`
- `portal_driver/profile_page.py`
- `portal_driver/emergency_page.py`

Purpose:

- replace page-local card styles with shared components
- align layout and spacing
- support driver-mobile interaction patterns

---

## 4. Risk Level

### Overall risk
`Medium`

### Why the risk is not low

1. Existing driver UI is only partially shared; many patterns are embedded directly inside pages.
2. Several labels and copy strings contain mojibake / broken text, which increases visual cleanup effort.
3. `profile_page.py` appears to contain overlapping render logic, so refactoring that page may require extra caution.

### Why the risk is not high

1. Core driver logic already exists.
2. The project already has a token system and injection mechanism.
3. A driver-specific style injector already exists.
4. The gap is mainly componentization and mobile-shell structure, not backend dependency.

### Practical risk summary

- UI-only refactor risk: `Medium`
- Backend impact risk if next task stays UI-only: `Low`
- Copy/visual cleanup risk: `Medium`

---

## 5. Confirmation

No existing source file was modified during this task.

Confirmed:

- no backend logic modified
- no database schema modified
- no routes modified
- no execution logic modified
- only result files were created under `runtime/results/TASK-DVR-003/`

---

## Final Summary

The current project already has enough reusable UI foundation to support a future driver-mobile layer, but that support is incomplete.

### What is already reusable

- token base
- CSS variable injection
- button/card/table primitives
- driver shell styling
- section header / badge / order-card helpers

### What is still missing

- true mobile shell
- bottom navigation
- shared driver task/calendar/timeline/upload/map/profile/emergency components

The next task should focus on extracting those missing components from the existing driver pages rather than inventing a completely separate UI system.
