# Rust tools and scripts used for Phase 00

The Rust tools are separate open projects. They are not copied here. These are the exact versions used:

| Tool | Used for | Source | Commit |
|---|---|---|---|
| Sculta | hard-surface shapes (`.sculta` files) | https://github.com/wrong-nebula/sculta | `729f70ed2d481e4f271a4d2ef160ddcc878a7669` |
| Hullyeah | mesh work | https://github.com/wrong-nebula/hullyeah | `8f1f97c746dcc5f4b2a5a5c859e2705a7d86d4ec` |
| BoneDry | rigs and mechanisms | https://github.com/wrong-nebula/bonedry | `d9e347466d24891163e0ead9c23fe6a5d262b4a3` |
| Jolteon | quick CPU previews | https://github.com/wrong-nebula/jolteon | `211fdc43be42782a6597f5432a77b14f6e5b5b29` |

To set one up: clone it, check out the commit, then run `cargo build --release` in its folder and follow its own README.

Blender version: 5.3.1.

## Where the scripts are

- `05_Blender/02_Scripts`: Blender scripts that build, light and check the desk.
- `scripts`: the PC build, screen artwork, lighting and camera push-in scripts. In the full project the first three belong in `05_Blender/02_Scripts/Assets`; put them there before running them, because they look for files relative to that folder.
- `09_Automation`: project, checkpoint and web export tools.
- `production/tools`: tool checks and previews. Some paths assume the tools are in `F:\3d-stack` and the project is in `F:\mindpros`.

Approved PC: `06_Master_Workstation/02_Assembly/MW_P00_Master_v034.blend`.
