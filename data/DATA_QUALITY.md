# Data Quality & Provenance Notes

## 1. Study Boundary & Acquisition Protocol
- **Corridor Scope:** Central and North Baltimore transit corridor spanning the MTA Maryland Light RailLink spine from Baltimore Penn Station (`V01`) to Camden Yards (`V10`) and connecting MTA LocalLink / CityLink bus corridors along Charles Street, Howard Street, Eutaw Street, Paca Street, North Avenue, and Pratt Street (`V11`–`V30`).
- **Primary Sources:** MTA Maryland official schedules and stop listings (`SRC_MTA_LRL`, `SRC_MTA_BUS`), point-to-point transit schedule/map checks (`SRC_MAP_CHECK`), and documented pedestrian transfer buffers (`SRC_WALK_XFER`), retrieved on `2026-12-03`.
- **Canonical Counts:** 30 distinct vertices (`|V| = 30`), 52 unique physical connections, 98 directed arcs, and 2 distinct transportation modes (`light_rail`, `bus`).

## 2. Direction & Parallel Service Representation
- **Directional Semantics:** `bidirectional` edges generate two directed arcs `(u, v)` and `(v, u)` in $G=(V,E,w)$ while counting as **one physical connection** toward the 50-connection minimum. `one-way` edges (`E11`–`E18` along southbound Charles Street) generate a single directed arc `(u, v)`.
- **Parallel Services:** Distinct services sharing endpoints (such as `E11` one-way bus and `E50` bidirectional bus service between `V11` and `V12`) are recorded as separate rows with distinct `edge_id` values, while physical connection counts deduplicate unordered endpoint pairs `{u, v}`. In the single-weight adjacency matrix, parallel arcs collapse to minimum travel time.

## 3. Conflict Resolution, Wait-Time Assumptions & Limitations
- **Travel-Time Conflicts:** Where scheduled segment runtimes and point-to-point map checks differed by 0.5–1.0 minutes, published MTA timetable values (`value_type = published`) were selected for primary rail and bus corridors, and map-checked values (`value_type = estimated`) were used only for cross-corridor connectors.
- **Missing Links:** Unverified direct connections or stops outside the defined downtown/midtown corridor were omitted rather than interpolated.
- **Transfer & Wait Assumptions:** Station-to-stop transfer connectors (`E10`, `E23`, `E38`) use deterministic 1.5–2.0 minute walking estimates (`value_type = assumed`) and do not include stochastic headway waiting times; headway sensitivity is evaluated separately in `src/analysis/scenarios.py`.
- **Operational Limitations:** Static edge weights reflect scheduled weekday daytime running times and do not capture peak-hour traffic incidents, signal preemption variability, or late-night headway reductions.
