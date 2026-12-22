# Asset standards

- Every asset uses the asset template (`03_Asset_Library/_Asset_Template`): `ASSET.md`, `asset.json`, `state.json`, `dimensions.json`, `dependencies.json`, `connection_points.json`, plus the numbered work folders.
- Status starts at PLANNED. The `confirmation` field is CONFIRMED_DEVICE_ASSIGNMENT only for devices named in the device mapping. Everything else stays PENDING_WORKSTATION_DESIGN until the layout is approved.
- Dimensions come from verified product data, and the source is recorded. AI images never define dimensions.
- Sources stay editable: Sculta scripts and parameters, Hullyeah pipes and Blender scripts are kept and versioned. Exports are regenerable.
- Repeated parts (screws, capacitors, keys) are instanced. Subassemblies are linked into parents.
- Connection anchors (named empties) are added for cables and signal paths and listed in `connection_points.json`.
- Versions are `vNNN`, never overwritten. Superseded approved versions move to `13_Archive/Superseded_Assets`.
