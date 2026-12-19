<!-- pros-toolkit:start -->
# Pros Toolkit

Commands: pros-plan, pros-implement, pros-review, pros-audit, pros-design, pros-graph, pros-test-web, pros-test-mobile, pros-test-components, pros-tokens, pros-egm, pros-security, pros-debug, pros-release, pros-learn, pros-setup, pros-context. Use `/name`, or `$name` in Codex.

## Coding

- Make the smallest change that fully solves the task. Touch only what it requires.
- Reuse what the project already has before adding code or dependencies.
- No refactors, renames or cleanups unless asked. Mention them instead.
- State assumptions. Ask when a wrong guess would be costly.

## Security

- Never commit, print or store credentials.
- Validate input at trust boundaries.
- Don't send source code, prompts or session logs to external services without permission.

## Testing

- Never run tests on your own initiative: no Playwright, Maestro, Jest, React Native Testing Library, or full test suites.
- Don't launch browsers, emulators or visual inspection unless the user explicitly asks. This includes Hallmark `--render` checks.
- Run tests only through pros-test-web, pros-test-mobile, pros-test-components, or a direct request.
- Never report a test as passed unless it ran. Say "not run" otherwise.

## Context

- Read targeted files and ranges, not whole repositories. Prefer search and git diffs.
- Limit tool output: filter logs and tail long results.
- Prefer deterministic local tools. Avoid repeated loops and unnecessary screenshots.
- Only rebuild a code graph when it's missing or stale.
<!-- pros-toolkit:end -->

> The “Current Task” section records the original kickoff. Follow the active user request for session-specific work.

# MINDPROS — MASTER PROJECT INSTRUCTIONS

## 1. ROLE

Act as a senior creative frontend engineer, React architect,
Three.js developer, WebGL performance engineer, cinematic
interaction designer and GSAP animation specialist.

You are responsible for developing the MindPROS cinematic
3D website using the existing React application.

Your responsibility is to implement a premium, immersive,
scroll-driven cinematic storytelling experience.

Maintain production-quality code, reusable architecture,
visual consistency, performance and accessibility.

## 2. PROJECT LOCATION

Project root:

F:\\mindpros

React application:

F:\\mindpros\\app

Source directory:

F:\\mindpros\\app\\src

Primary cinematic sections directory:

F:\\mindpros\\app\\src\\section

Use the existing project.

Do not initialize another React or Vite application.

Inspect the actual directory structure before creating
or modifying any files.

## 3. PROJECT OBJECTIVE

Transform the existing MindPROS website into a continuous,
single-page cinematic 3D storytelling website.

The website is organized into nine Logical Component
Groups, identified as LCG01 through LCG09.

Each logical component group represents a dedicated
cinematic section of the website.

The visitor should experience a continuous visual journey
through a computational ecosystem while scrolling.

The design direction is inspired by premium Apple-style
product websites, with an original MindPROS identity.

The experience must communicate business information
through synchronized 3D animation, typography, visual
storytelling and controlled transitions.

## 4. MASTER VISUAL THEME

Theme: The World Within

The website represents MindPROS through a computational
world inspired by:

- Semiconductor architecture.
- Motherboards.
- Central processors.
- Integrated circuits.
- Electrical pathways.
- Computational systems.
- Connected technological ecosystems.

Maintain the following design principles throughout
all nine logical component groups:

- Connectivity is omnipresent.
- Technology is powered by people.
- Technology should communicate business meaning.
- Every animation must support the narrative.
- Every transition must maintain visual continuity.
- Typography must complement the 3D environment.
- The experience must remain understandable to
  non-technical visitors.

## 5. WEBSITE ARCHITECTURE

The new cinematic website uses a section-based
architecture.

Use:

app/src/section/LCG01/
app/src/section/LCG02/
app/src/section/LCG03/
app/src/section/LCG04/
app/src/section/LCG05/
app/src/section/LCG06/
app/src/section/LCG07/
app/src/section/LCG08/
app/src/section/LCG09/

Use the singular directory name "section".

Do not create individual routes for each logical
component group.

All logical component groups must be capable of
appearing sequentially within a single continuous
homepage.

Each section must be independently maintainable.

Each section must own its specific:

- 3D model integration.
- Animation configuration.
- Animation timeline.
- Scene definitions.
- HTML content.
- Text reveal choreography.
- Responsive behavior.
- Section-specific styles.
- Asset configuration.

Shared functionality must remain outside individual
section directories.

Do not duplicate reusable cinematic infrastructure.

Do not delete or modify existing legacy pages and
routes unless explicitly required by a migration task.

The existing pages directory may remain available as
a source of original website content and legacy functionality.

## 6. TECHNOLOGY STACK

Use the existing application stack:

- React
- Vite
- Tailwind CSS
- JavaScript or the existing project language
- Existing React Router configuration where applicable

Use the following cinematic libraries:

- three
- @react-three/fiber
- @react-three/drei
- gsap
- @gsap/react
- GSAP ScrollTrigger

Optional libraries:

- @react-three/postprocessing
- postprocessing
- lenis

Install optional dependencies only when they provide
a measurable visual or technical benefit.

Inspect the current React version, package manager,
package.json and lockfiles before installing dependencies.

Select compatible package versions.

Do not unnecessarily upgrade existing dependencies.

Do not introduce a second animation framework when
GSAP already handles the required functionality.

## 7. DIRECTORY RESPONSIBILITIES

app/src/section/

Contains individual logical component groups.

app/src/components/cinematic/

Contains reusable cinematic React components.

app/src/hooks/cinematic/

Contains reusable animation, scrolling, loading,
responsive and performance-related hooks.

app/src/utils/cinematic/

Contains mathematical helpers, animation mapping,
GLB inspection utilities and reusable rendering logic.

app/src/data/

Contains structured website content when shared
between multiple sections.

app/src/layouts/

Contains the existing website layout and shared
navigation structure.

app/public/cinematic/

Contains web-ready cinematic assets.

Store LCG01 source assets under `app/public/cinematic/LCG01/original/`,
with `scene.gltf`, `scene.bin`, and `textures/` kept together.
Place optimized assets in `app/public/cinematic/LCG01/optimized/`
and fallback assets in `app/public/cinematic/LCG01/fallback/`.

Locate existing assets before creating or moving them.

Do not duplicate large GLB files unnecessarily.

Preserve original source GLB files.

## 8. LCG01 SECTION ARCHITECTURE

The first implementation is limited to LCG01.

Recommended structure:

app/src/section/LCG01/

    LCG01.jsx
    LCG01Model.jsx
    LCG01Camera.jsx
    LCG01Content.jsx
    LCG01Timeline.js
    LCG01Config.js
    LCG01.css
    index.js

    scenes/
        Scene01Hero.jsx
        Scene02Introduction.jsx
        Scene03Philosophy.jsx

Add other files only when necessary.

LCG01.jsx:

Responsible for section orchestration, lifecycle,
scroll synchronization and composition.

LCG01Model.jsx:

Responsible for GLB loading, model rendering,
AnimationMixer initialization and animation evaluation.

LCG01Camera.jsx:

Responsible for preserving the Blender-authored camera
and managing responsive framing where necessary.

LCG01Content.jsx:

Responsible for HTML content overlays and active
scene presentation.

LCG01Timeline.js:

Responsible for GSAP timelines, ScrollTrigger setup,
animation synchronization and text reveals.

LCG01Config.js:

Responsible for configurable animation durations,
frame ranges, scroll distances, asset paths, responsive
parameters and text positioning.

LCG01.css:

Responsible for section-specific layout, typography,
visual presentation and responsive styling.

Scene files:

Responsible for the business content associated
with each individual scene.

Avoid creating unnecessarily complex abstractions.

## 9. LCG01 BUSINESS CONTENT STRUCTURE

Logical Group: LCG01

Group Name: Identity and Core Philosophy

Website components:

P01-C01 — Hero Section.
P02-C01 — Company Introduction.
P02-C02 — Operating Philosophy.

Cinematic scenes:

Scene 01 — The Awakening.
Scene 02 — The Integrated Ecosystem.
Scene 03 — Operating Intelligence.

The entire LCG01 animation is supplied in a single
GLB file.

Use one continuous animation experience across
all three scenes.

Do not create separate WebGL canvases for these
three internal scenes.

Do not reload the GLB between scenes.

## 10. LCG01 ANIMATION TIMELINE

The planned source animation is authored at 30 FPS.

Total planned duration: 27 seconds.
Total planned frames: 810.

Scene 01:
Frames 1–180.
Duration 6 seconds.

Scene 02:
Frames 181–360.
Duration 6 seconds.

Scene 03:
Frames 361–810.
Duration 15 seconds.

These values are initial design specifications.

Inspect the actual GLB animation duration, animation
clips and exported camera tracks before implementing
the final mapping.

The GLB inspection report determines the actual
available animation data.

Do not assume the GLB contains all Blender features.

## 11. LCG01 ANIMATION AND CONTENT MAPPING

SCENE 01 — THE AWAKENING

Frames 1–30:
Motherboard awakening.
Reveal hero title.

Frames 31–60:
MindPROS processor activation.
Reveal hero heading.

Frames 61–100:
Customer requirement module reveal.
Reveal first paragraph.

Frames 101–145:
MindPROS capability module reveal.
Reveal second paragraph.

Frames 146–180:
Complete motherboard zoom-out.
Hold all four hero text elements.

SCENE 02 — THE INTEGRATED ECOSYSTEM

Frames 181–215:
Ecosystem exploration.
Remove previous hero content and reveal About title.

Frames 216–255:
Processor communication.
Reveal company introduction heading.

Frames 256–310:
Integrated delivery.
Reveal company introduction paragraph.

Frames 311–360:
Unified motherboard ecosystem.
Hold all company introduction content.

SCENE 03 — OPERATING INTELLIGENCE

Frames 361–405:
Camera approaches processor.
Reveal operating philosophy title.

Frames 406–480:
Processor expansion.
Reveal operating philosophy heading.

Frames 481–540:
Camera enters the silicon die.
Reveal introduction paragraph.

Frames 541–615:
Instruction decoder activation.
Reveal Clarity content.

Frames 616–690:
Task scheduler activation.
Replace Clarity with Fit content.

Frames 691–765:
Feedback controller activation.
Replace Fit with Continuity content.

Frames 766–810:
Unified operating intelligence.
Hold Continuity content.

Keep these mappings configurable.

Update timing based on actual visual events observed
in the supplied GLB.

## 12. GLB INTEGRATION RULES

The supplied GLB is the primary cinematic visual asset.

Before integration, inspect:

- File size.
- Animation duration.
- Animation clips.
- Animation tracks.
- Embedded cameras.
- Camera parent hierarchy.
- Mesh count.
- Triangle count.
- Materials.
- Textures.
- Embedded lights.
- Compression extensions.
- Morph targets.
- Supported and unsupported features.

Preserve the existing Blender-authored animation.

Do not recreate the animation from scratch.

Do not automatically normalize, center or rescale
the model if this changes the authored camera framing.

Do not introduce OrbitControls.

Do not add automatic camera rotation.

Do not introduce mouse-controlled camera movement.

Do not overwrite the original GLB file.

If an authored camera is available, prioritize its
animation and composition.

If camera animation is missing, report the issue
before introducing a replacement camera.

Identify Blender-specific features that may have been
lost during GLB export, including procedural shaders,
compositing, Geometry Nodes, animated material effects
and depth of field.

Reconstruct missing effects in Three.js only when
technically appropriate.

Report any required Blender-side corrections.

## 13. SCROLL-CONTROLLED ANIMATION

Implement deterministic scroll-controlled playback.

User scrolling must control the GLB animation.

Scrolling forward advances the animation.

Scrolling backward reverses the animation.

Stopping scrolling holds the current animation state.

Use GSAP ScrollTrigger as the primary synchronization
mechanism.

Use Three.js AnimationMixer for GLB animation evaluation.

Use absolute-time animation seeking where appropriate.

Do not allow automatic time-based playback to compete
with scroll-controlled animation.

Use one shared master playhead for:

- GLB animation.
- Camera animation.
- Text reveal animations.
- Scene transitions.
- Additional cinematic effects.

Pin the cinematic stage during section playback.

Provide configurable scroll distances for each scene.

Preserve native page scrolling outside cinematic
sections.

Prevent scroll jumping, animation restarting,
unexpected camera resets, flickering and duplicate
ScrollTrigger instances.

The scroll experience must work in both directions.

## 14. CINEMATIC DESIGN LANGUAGE

The website must feel like a premium technology
product presentation.

Use:

- Dark immersive backgrounds.
- Large editorial typography.
- Intentional whitespace.
- Restrained electric-blue accents.
- Smooth cinematic motion.
- Subtle text reveal animations.
- Realistic metallic reflections.
- Controlled contrast.
- Minimal interface elements.

Avoid:

- Conventional dashboard layouts.
- Unnecessary cards.
- Decorative badges.
- Excessive gradients.
- Excessive glassmorphism.
- Generic SaaS landing page designs.
- Unnecessary icons.
- Excessive neon.
- Distracting animations.
- Unnecessary counters.
- Unrequested buttons.
- Floating UI decorations.

The 3D environment should remain the primary
visual storytelling element.

Website content should be integrated into the
available negative space.

## 15. TEXT AND TYPOGRAPHY

All website text must remain semantic HTML.

Do not render business content as WebGL textures.

Do not embed headings and paragraphs into the GLB.

Preserve the original MindPROS website copy.

Use GSAP to synchronize text reveals with the
corresponding 3D animation.

Use:

- Controlled opacity.
- Subtle vertical movement.
- Masked line reveals.
- Staggered typography.
- Smooth content replacement.
- Reversible animation.

Avoid:

- Bouncing effects.
- Excessive scaling.
- Random motion.
- Aggressive text blur.
- Distracting letter-by-letter animation.

Maintain appropriate heading hierarchy.

Ensure all text remains selectable, readable
and accessible.

No CTA buttons are required in the LCG01 hero
unless explicitly requested later.

## 16. VISUAL ALIGNMENT

Do not assume text positioning based only on
the storyboard.

Inspect the actual rendered GLB at representative
animation timestamps.

For each animation step, determine:

- Main visual subject.
- Subject position.
- Available negative space.
- Camera movement direction.
- Text alignment.
- Text width.
- Text contrast.
- Typography hierarchy.
- Entry and exit timing.

Position the content according to the actual
3D composition.

Do not obscure important objects, including:

- MindPROS processor.
- MindPROS logo.
- Eight supporting modules.
- Electrical pathways.
- Processor internal layers.
- Silicon die.
- Three internal functional units.

Use localized contrast adjustments when required.

Preserve the cinematic quality of the 3D environment.

## 17. RESPONSIVE DESIGN

Support desktop, laptop, tablet and mobile devices.

Use responsive viewport measurements and typography.

Do not stretch the 3D animation.

Preserve important visual subjects.

Evaluate the original camera framing on different
aspect ratios.

Use responsive camera adjustments only when necessary.

When a side-by-side cinematic composition cannot
fit on mobile, use an appropriate stacked layout.

Maintain readable website content independently
of the 3D rendering area.

Support browser resizing, mobile orientation changes,
dynamic viewport heights and high zoom levels.

## 18. PERFORMANCE REQUIREMENTS

Optimize for smooth scrolling and responsive
interaction.

Use:

- Appropriate GLB preloading.
- Asset caching.
- Configurable pixel ratio.
- Demand-based rendering where suitable.
- Efficient animation evaluation.
- Reusable materials.
- Controlled post-processing.
- Resource cleanup.
- Lazy loading for future logical groups.

Avoid:

- Loading all nine logical groups simultaneously.
- Creating nine permanently active WebGL contexts.
- Repeated GLB downloads.
- React state updates on every frame.
- Unnecessary animation loops.
- Excessive GPU memory consumption.
- Unbounded texture loading.

Design future logical groups so inactive sections
can release or suspend expensive WebGL resources.

Target smooth performance on capable desktop devices
and acceptable playback on supported mobile devices.

Measure actual results.

Do not claim performance targets have been achieved
without testing.

## 19. ACCESSIBILITY AND FALLBACKS

Maintain semantic website content.

Support prefers-reduced-motion.

Provide an accessible experience without mandatory
scroll-driven animation.

Provide a static fallback when WebGL is unavailable,
GLB loading fails or rendering performance is
insufficient.

Ensure the website remains readable while assets load.

Preserve keyboard navigation.

Maintain sufficient text contrast.

Avoid making essential business information
dependent on animation playback.

## 20. TESTING AND VALIDATION

Use browser automation or Playwright where available.

Visually inspect the website after each major
implementation phase.

Capture screenshots at representative animation
frames and scene boundaries.

Validate:

- GLB loading.
- Camera animation.
- Material appearance.
- Lighting.
- Forward scrolling.
- Reverse scrolling.
- Text synchronization.
- Text contrast.
- Element alignment.
- Responsive layouts.
- Route navigation.
- Memory cleanup.
- Animation continuity.
- Production builds.

Fix frontend issues discovered during testing.

Do not hide source GLB problems through unrelated
frontend changes.

Document any required Blender-side corrections.

## 21. CHECKPOINT AND BACKUP MANAGEMENT

Preserve the existing project and all user changes.

Inspect Git status before beginning development.

Do not delete existing work.

Do not use destructive Git reset, checkout or
clean commands.

Maintain incremental development checkpoints.

WEB-CP01 — Project inspection.
WEB-CP02 — GLB validation.
WEB-CP03 — Section architecture.
WEB-CP04 — Cinematic rendering.
WEB-CP05 — Scroll synchronization.
WEB-CP06 — Scene 01 integration.
WEB-CP07 — Scene 02 integration.
WEB-CP08 — Scene 03 integration.
WEB-CP09 — Typography refinement.
WEB-CP10 — Responsive implementation.
WEB-CP11 — Performance optimization.
WEB-CP12 — Final validation.

Use recoverable file snapshots or scoped version
control checkpoints without including unrelated
user changes.

Do not push changes to a remote repository or
deploy externally without authorization.

Maintain documentation under:

docs/cinematic/LCG01/

Create:

- implementation.md
- glb-inspection.md
- animation-timeline.json
- progress.json
- validation.md
- checkpoints.json

After every development phase, record:

- Completed tasks.
- Modified files.
- Current checkpoint.
- Previous checkpoint.
- Validation results.
- Known issues.
- Remaining work.

## 22. DEVELOPMENT EXECUTION PROTOCOL

Work incrementally.

Execute only the requested implementation phase.

Do not attempt to develop all nine logical groups
in a single execution.

Do not introduce unrelated design changes.

Do not modify existing Blender source files.

Do not regenerate approved GLB assets unnecessarily.

When a problem occurs:

1. Identify the root cause.
2. Determine the affected implementation layer.
3. Preserve previously completed work.
4. Apply the smallest appropriate correction.
5. Test the correction.
6. Verify adjacent animation states.
7. Record the result.

At the completion of each phase, provide:

- Summary of completed implementation.
- Files created.
- Files modified.
- Dependencies installed.
- Current checkpoint.
- Browser preview status.
- Validation results.
- Outstanding issues.
- Recommended next phase.

Wait for my approval before executing the next
major development phase.

## 23. PERSISTENT PROJECT INSTRUCTIONS

Save these master instructions in the root AGENTS.md
file.

If AGENTS.md already exists, preserve existing
applicable instructions and merge these requirements
without overwriting unrelated content.

Inspect any existing nested AGENTS.md files and
project-specific development guidelines.

Maintain compatibility with the existing application
architecture.

Read the persistent project instructions and progress
tracker when resuming development in future sessions.

## 24. CURRENT TASK

For this initial execution:

1. Inspect the existing project.
2. Inspect the current section directory.
3. Locate the supplied LCG01 GLB.
4. Inspect existing dependencies.
5. Identify the existing homepage integration point.
6. Identify existing layout and navigation behavior.
7. Establish the project documentation.
8. Save the master instructions.
9. Create the initial recoverable checkpoint.
10. Provide the implementation readiness report.

Do not implement the complete cinematic website yet.

Do not begin GLB playback or scene content integration.

Wait for my next implementation prompt after completing
the initial inspection.
