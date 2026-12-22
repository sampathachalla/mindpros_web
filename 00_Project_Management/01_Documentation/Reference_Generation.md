# Reference generation (Nano Banana and Google Flow)

**Read when:** workflow Step 04, or whenever an asset or scene lacks visual or motion information.
The owner runs both tools manually. **Never configure paid Gemini or Veo APIs.** AI images are references, never technical drawings or exact product geometry. Dimensions come from verified product data.

## When to request references
Only when the missing information would materially change the result. Check first what already exists in `02_Visual_References/`, in the asset's `01_References/`, and in the scene or component `02_References/`.

## Prompt record (one per reference)
Save each prompt as a Markdown file in the relevant Prompts folder:
- Asset: `03_Asset_Library/<cat>/<asset>/01_References/Nano_Banana/`
- Component: `<component>/02_References/Nano_Banana/Prompts/`
- Global: `02_Visual_References/04_Nano_Banana/Prompts/`
- Motion: `<component>/02_References/Google_Flow/Prompts/` (or the scene's `02_References/`)

```
Reference ID:   REF-<ASSET|COMPONENT|SCENE>-NN        e.g. REF-DEV-002-03
Filename:       REF-DEV-002-03_rear_ports.png
Purpose:        what will be built or decided from it
Dimensions:     e.g. 2048x2048 (1:1) | 1920x1080 (16:9)
Viewing angle:  front | rear | left | right | top | bottom | three-quarter | exploded | internal | material close-up
Prompt:         copy-ready text (subject, exact view, lens and perspective, lighting, materials, background, "no text, no logos" unless branding is the subject)
Destination:    folder where the owner saves the generated file (…/Generated/ then …/Approved/)
```
Google Flow prompts must say: **low resolution (target 360p, or the lowest Flow offers), the cheapest or fastest model, the shortest useful duration, and one variation**, so that credits last. Flow videos are motion references only and are never used at high quality. Google Flow prompts use the same fields plus duration, fps (30), camera movement, speed curve, start and end framing and transitions. Files go to `Videos/`, and extracted frames to `Keyframes/`. Frame extraction needs FFmpeg, which is not installed yet.

## Then
Give the owner every full prompt record in the chat reply, copy-ready, and not only the file paths. The owner pastes each prompt into Gemini (Nano Banana) or Google Flow and returns the result. Present the list to the owner and continue independent work. Pause only the work that really depends on the reference. When files arrive, inspect them, record the measurable observations in the asset or scene notes, and register them in `02_Visual_References/07_Reference_Index/references.json`, with credits in `source_credits.json`. Recreate motion with real Blender cameras, objects and keyframes. Videos never ship.
