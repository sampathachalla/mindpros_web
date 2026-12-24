# LCG05 — Five Cinematic Product Stories

Owner-supplied brief, 2026-12-23, kept word for word. It replaces the earlier LCG05 animation directions (real-world scenes, studio stage, per-product rooms). Implemented in `app/src/experiences/LCG05-Products/art/an01-partner.js` … `an05-school.js` and the shared kit `art/scene.js`; previewed with HyperFrames in `07_LCG_Production/LCG05_Products/P04-C02_Five_Product_Showcase/06_Animation/HyperFrames/`.

---

Each product will have an 8-second professional 2D animated commercial, followed by continuous ambient motion while visitors read the product description.

All five stories follow a consistent visual language without human characters, actual product screenshots, embedded text or narration.

⸻

## AN01 — Partner Dashboard

Concept: Centralized Business Operations
Tagline: Shared operations, visible.
Color: Electric blue #429BFF

Animation story

| Time | Animation |
|---|---|
| 0–2s | Multiple independent operational elements appear, including service request queues, scheduling calendars, task cards and workload indicators. Some queues are overloaded while others remain underutilized. |
| 2–4s | A central operations console assembles. The independent operational elements connect through illuminated blue pathways, bringing all activities into a unified view. |
| 4–6s | Service requests organize into queues, tasks distribute across available resources, calendars synchronize and workload indicators gradually balance. |
| 6–8s | The complete operational ecosystem becomes visible, with synchronized schedules, organized service queues and consolidated performance indicators. |

Ambient motion

* Gentle task progression.
* Synchronized calendar highlights.
* Subtle workload indicator movement.
* Continuous communication signals.

Visual message: Manage service queues, schedules, resources and operational decisions through one centralized workspace.

⸻

## AN02 — visitorPROS

Concept: Seamless Visitor Management
Tagline: A better arrival experience.
Color: Violet #A879FF

Animation story

| Time | Animation |
|---|---|
| 0–2s | A digital invitation arrives on a smartphone. Registration elements assemble and transform into a digital visitor pass containing an abstract QR pattern. |
| 2–4s | A reception kiosk emerges beside the smartphone. A scanning line travels across the visitor pass, followed by a successful check-in confirmation. |
| 4–6s | The access gate opens smoothly. Simultaneously, a host notification appears on another connected device. |
| 6–8s | The composition expands to reveal an abstract facility floor plan connecting the registration device, reception kiosk, access gate and host notification device. |

Ambient motion

* Soft visitor pass illumination.
* Gentle confirmation glow.
* Facility monitoring indicators.
* Subtle notification signals.

Visual message: Connect visitor registration, check-in, host notifications and facility oversight into one coordinated arrival experience.

⸻

## AN03 — eHealthPROS

Concept: Connected Healthcare Information
Tagline: Healthcare workflows connected.
Color: Mint green #54E2B2

Animation story

| Time | Animation |
|---|---|
| 0–2s | A luminous ECG waveform draws across the composition. Medical records, laboratory results, prescription documents and diagnostic information emerge independently. |
| 2–4s | The separate medical information elements organize themselves into a unified digital patient record, with the ECG waveform remaining visible behind it. |
| 4–6s | A transparent protective shield forms around the patient record. Clinical workflow indicators activate, demonstrating controlled information access and coordinated activities. |
| 6–8s | Medical information expands into connected clinical reports and analytical visualizations, revealing a complete healthcare information ecosystem. |

Ambient motion

* Continuous gentle ECG movement.
* Soft protective shield illumination.
* Subtle medical record activity.
* Analytical indicator movement.

Visual message: Bring patient information, clinical workflows, secure access and healthcare reporting together.

⸻

## AN04 — eDataPROS

Concept: From Data to Intelligence
Tagline: Operational data made useful.
Color: Electric orange #FF914D

Animation story

| Time | Animation |
|---|---|
| 0–2s | Multiple information sources emerge, including database cylinders, cloud storage, spreadsheets and enterprise systems, releasing scattered data particles. |
| 2–4s | The information streams converge into a centralized processing environment. Scattered data separates into organized categories and structured datasets. |
| 4–6s | Structured information transforms into analytical visualizations, including bar charts, trend lines, comparative graphs and reporting indicators. |
| 6–8s | A previously hidden pattern illuminates across the connected visualizations. The composition reveals the complete journey from information collection to actionable insight. |

Ambient motion

* Continuous data streams.
* Gentle particle movement.
* Subtle analytical chart activity.
* Periodic insight illumination.

Visual message: Transform information from multiple systems into organized, understandable and decision-ready insights.

⸻

## AN05 — eSchoolPROS

Concept: Unified Academic Operations
Tagline: One operating layer for education.
Color: Golden yellow #FFD05B

Animation story

| Time | Animation |
|---|---|
| 0–2s | A digital student record, academic calendar, attendance register and assignment documents appear independently within the composition. |
| 2–4s | The academic calendar organizes into scheduled classes. Attendance indicators activate, and assignments connect with the appropriate academic records. |
| 4–6s | Completed assignments contribute to academic progress indicators. Administrative information synchronizes and a consolidated progress report assembles. |
| 6–8s | A communication notification appears on a smartphone. The complete academic ecosystem becomes visible, connecting student information, academic activities, administration and communication. |

Ambient motion

* Gentle calendar highlights.
* Attendance indicator illumination.
* Subtle academic progress movement.
* Communication pulses between connected elements.

Visual message: Connect student information, academic processes, administrative workflows and educational communication through one unified platform.

Excluded elements: Books, campus buildings, graduation caps and human characters.

⸻

## Product-to-product cinematic transitions

These transformations will make the scrolling carousel feel like one continuous commercial.

| Transition | Visual transformation |
|---|---|
| Partner Dashboard → visitorPROS | An operational task card transforms into a digital visitor invitation. |
| visitorPROS → eHealthPROS | The QR scanning line extends and transforms into an ECG waveform. |
| eHealthPROS → eDataPROS | The ECG waveform becomes an analytical trend line as medical records dissolve into data particles. |
| eDataPROS → eSchoolPROS | Analytical charts transform into academic progress reports, while structured datasets become academic calendars. |
| eSchoolPROS → Partner Dashboard | Academic calendars transform into operational schedules, completing the commercial loop. |
| eSchoolPROS → AI capabilities | Academic elements shrink and join the other four product illustrations around the central AI network. |

## Final visual differentiation

| Product | Primary visual object | Dominant motion |
|---|---|---|
| Partner Dashboard | Operations console | Coordination and balancing |
| visitorPROS | Smartphone and reception kiosk | Registration and confirmation |
| eHealthPROS | Protected patient record | Integration and protection |
| eDataPROS | Data processing environment | Collection and transformation |
| eSchoolPROS | Academic information system | Organization and communication |

## Animation production rules

* Duration: 8 seconds per product, 40 seconds combined.
* Style: Premium enterprise 2D motion graphics.
* Background: Midnight navy with product-specific accent lighting.
* Opening montage: Continuous automatic playback.
* Product explanation: Play once and settle into ambient motion.
* Reading duration: Unlimited.
* Navigation: Scroll, click and direct product selection.
* Text: Independently rendered through React.
* Visual assets: Generic conceptual illustrations without invented product interfaces.

Each animation should communicate the product's purpose independently, while its final composition should remain meaningful and visually attractive even when paused.
