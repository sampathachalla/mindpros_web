# Naming conventions

| Thing | Pattern | Example |
|---|---|---|
| Asset ID | `ENV|CAB|HW|DEV|DSP|PER|CON|FX|COM-NNN` | `DEV-002` |
| Asset folder | `<ID>_<Name>` (Common Components: `<Name>`) | `DEV-002_NVIDIA_DGX_Spark` |
| Component | `PNN-CNN` (never renumbered) | `P03-C02` |
| Component folder | `<ID>_<Name>` | `P03-C02_Six_Core_Capabilities` |
| Scene ID / folder | `<LCG>_<COMPONENT>_SNN` / `SNN_<Name>` | `LCG03_P03-C02_S01` / `S01_Introduction` |
| Transition | `TR_<SOURCE>_to_<DEST>` (`_RETURN` for return paths) | `TR_P03-C02_to_P11` |
| Material | `MAT_<Family>_<Name>` | `MAT_Metal_Brushed_Aluminum` |
| Checkpoint | `<LEVEL_ID>/vNNN` | `A03_Geometry_Approved/v002` |
| Blender objects | `<ID>__<part>`, `CAM_<shot>`, `LGT_<role>` | `DEV-002__lid` |
| Collections | `MINDPROS_WORKSTATION` hierarchy (`05_Blender/01_Configuration/master_collections.json`) | `CODEX_MICRO.ENCLOSURE` |

## Files
- `DEV-002_DGX_Spark_v001.blend`, `LCG03_P03-C02_S01_v001.blend`, `LCG03_P03-C02_S01_CP04_v001.blend`, `TR_P03-C02_to_P11_v001.blend`
- `LCG03_P03-C02_S01_Preview_720p_v001.mp4`, `LCG03_P03-C02_S01_Frame_000001.png`
- Three-digit versions, six-digit frames, no spaces. Approved version numbers are never reused. Registries hold the current working and approved version.
