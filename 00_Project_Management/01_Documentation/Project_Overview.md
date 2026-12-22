# MindPROS-3D: project overview

MindPROS-3D is a cinematic 3D website. One physical workstation and its computational world are told through nine Logical Component Groups (LCGs) containing 42 content components. Animations are pre-rendered in Blender and played back on scroll in the existing React + GSAP site.

## Current state
- **Phase: not set.** The project owner sets it explicitly (`update_registry.py phase ... --owner-instructed`).
- Asset production, the master workstation, component production, animation and final rendering have **not started**. Nothing is approved.
- Live state: `00_Project_Management/04_Project_State/project_state.json`.

## LCGs and components (narrative order, as in the brief)
| LCG | Name | Count | Components | Device |
|---|---|---|---|---|
| LCG01 | Identity | 3 | P01-C01, P02-C01, P02-C02 | HW-001 |
| LCG02 | Operational Engine | 5 | P01-C02, P03-C03, P01-C06, P06-C05, P06-C06 | CAB-001 |
| LCG03 | Capabilities | 5 | P03-C01, P03-C02, P10-C01, P10-C02, P10-C03 | DEV-001 |
| LCG04 | Intelligence | 5 | P07-C01, P07-C02, P11-C01, P11-C02, P11-C03 | DEV-002 |
| LCG05 | Products | 5 | P04-C01, P04-C03, P04-C02, P04-C04, P04-C05 | DSP-001 |
| LCG06 | Clients | 5 | P06-C01, P06-C02, P06-C03, P06-C04, P02-C03 | PER-001 |
| LCG07 | Government | 4 | P05-C01, P05-C02, P05-C03, P05-C04 | DSP-002 |
| LCG08 | People | 5 | P08-C01, P08-C04, P08-C02, P08-C03, P08-C05 | TBD |
| LCG09 | Connectivity | 5 | P09-C01, P09-C05, P09-C02, P09-C03, P09-C04 | TBD |

Total: 42. P10 and P11 exist once (in LCG03 and LCG04) and are reached by seven detail links. See `12_Website/01_Manifests/navigation.json`.

## Production sequence (owner brief, section 34)
00 Project foundation, 01 Visual establishment, 02 Individual asset development, 03 Material establishment, 04 Master workstation (approval required before any LCG animation), 05 Logical component development, 06 Transitions, 07 Final cinematic production, 08 Website integration.
The phases are named here for orientation only. Which phase is active is decided by the owner.

## Where to look
- Instructions for Claude: `CLAUDE.md`. Web build rules: `AGENTS.md`.
- Workflow: `Production_Workflow.md`. Tools: `Tool_Responsibilities.md`. Engine details and benchmarks: `docs/pipeline/`.
