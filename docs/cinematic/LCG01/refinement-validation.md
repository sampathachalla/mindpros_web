# WEB-CP09 · LCG01 cinematic refinement

The refinement covers the hero, company introduction, and operating philosophy. Before editing, the review used the saved WEB-CP06 through WEB-CP08 captures, including the opening, intermediate reveals, final scene holds, die entry, and all three operating principles. The comparison sheets match the earlier and refined desktop captures by exported frame.

## Typography and motion

LCG01 uses the site's existing Inter and Inter Tight font tokens. The shared scale defines responsive sizes for off-white headings, restrained blue eyebrows, and neutral body copy. At 1,440 px, the scale resolves to roughly 16 px for eyebrows, 71 px for the hero, 55 px for secondary headings, 47 px for principles, 21 px for primary paragraphs, and 18 px for supporting paragraphs.

Heading lines use the same mask across all three scenes. The operating-philosophy headings now stagger inside their existing cue windows. GSAP's sine easing drives opacity and vertical motion from the shared frame rather than elapsed wall-clock time, preserving the reading holds and reverse playback. The compact layout keeps copy below the authored image, and the existing side gradients keep desktop copy readable. The homepage navigation retains its normal-flow dark header above the pinned stage.

## Comparison captures

- [Hero · frames 1–360](visuals/WEB-CP09/comparison-hero.jpg)
- [Company introduction · frames 395–540](visuals/WEB-CP09/comparison-introduction.jpg)
- [Operating philosophy · frames 585–990](visuals/WEB-CP09/comparison-philosophy.jpg)
- [Compact final hold](visuals/WEB-CP09/after-mobile-990.jpg)

Chrome rendered 18 matched desktop states, including opening and end holds and mid-reveal samples. Five reverse seeks matched forward captures pixel-for-pixel. The sampled text fit at 1,024 × 768 and 390 × 844. Native navigation reached the final frame through the Capabilities anchor and returned to the opening through Home. The mobile menu opened and closed with Escape. Reduced motion displayed the full copy with the static poster. Browser checks used software WebGL. Production build and lint completed with existing warnings.
