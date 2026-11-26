# Prodduct-AD — Product Advertisement Production Workspace

Workspace for producing premium, professional product advertisements:
reference analysis → PNG asset generation → cinematic video production → QC → delivery.

## Toolchain installed in this environment

### Binaries
| Tool | Install | Verify |
|---|---|---|
| FFmpeg + ffprobe (static n8.0.1) | `~/.local/bin/ffmpeg`, `~/.local/bin/ffprobe` (via `static-ffmpeg` pip pkg) | `ffmpeg -version` |
| yt-dlp (2026.11.23) | `pip3 install --user yt-dlp` | `yt-dlp --version` |
| Node.js + npx | system | `node -v` |
| uv / uvx | system | `uvx --version` |

### Cloned tool/skill repositories (`/workspace/tools/`)
- **[OpenMontage](https://github.com/OpenMontageInc/OpenMontage)** — agentic video production system, fully set up (`make setup`): `.venv` with all Python deps, Remotion composer (npm), HyperFrames runtime cached, `.env` created from template. Tool registry verified working.
- **[mcp-for-blender](https://github.com/ahujasid/mcp-for-blender)** — MCP server installed and runnable via `uvx mcp-for-blender` (subcommands: `setup`, `install-addon`, `addon-paths`). Blender desktop app itself is not installed in this headless sandbox; install the Blender addon on a machine with Blender via `uvx mcp-for-blender install-addon`.
- **[hyperframes](https://github.com/heygen-com/hyperframes)** — HTML→MP4 video editor; skills installed (see below), CLI cached via npx.
- **[yt-dlp](https://github.com/yt-dlp/yt-dlp)**, **[ffmpeg](https://github.com/ffmpeg/ffmpeg)** — reference clones; binaries installed system-wide.
- **[motion-skills](https://github.com/iart-ai/motion-skills)** and **[scenario-labs/skills](https://github.com/scenario-labs/skills)** — installed as agent skills (below).

### Agent skills — 149 installed globally (`~/.claude/skills` + `~/.agents/skills`)

Installed with `npx skills add <repo> -g -y`:

- **HyperFrames (heygen-com/hyperframes)** — `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, plus motion packs it bundles (`remotion-video`, `remotion-to-hyperframes`, `kinetic-typography`, `gsap-web`, `threejs-animation`, `lottie-animation`, `60fps-animation`, `beat-sync-editing`, …).
- **Scenario (scenario-labs/skills)** — all 87 skills: image (`scenario-image`, `scenario-product-shots`, `scenario-brand-kit`, `scenario-image-editing`, `scenario-text-overlay`), video (`scenario-video`, `scenario-video-ads`, `scenario-veo`, `scenario-seedance`, `scenario-kling`, `scenario-runway`, `scenario-video-editing`, `scenario-video-color-grade`, `scenario-caption-studio`, `scenario-video-assembly`), audio (`scenario-elevenlabs`, `scenario-audio`, `scenario-minimax-music`), 3D (`scenario-3d`, `scenario-blender`, `scenario-meshy`, `scenario-rodin`), consistency/quality (`scenario-consistency`, `scenario-identity-library`, `scenario-quality-gate`, `scenario-refine-loop`), plus all model connectors and workflow skills. Requires the Scenario MCP server + API key for cloud generation.
- **iart-ai motion packs — all 19**: `ad-video-skills`, `tiktok-video-skills`, `ecommerce-video-skills`, `youtube-video-skills`, `explainer-video-skills`, `text-message-video-skills`, `kinetic-typography-skills`, `data-animation-skills`, `web-animation-skills`, `webgl-animation-skills`, `javascript-animation-skills`, `manim-skills`, `motion-design-skills`, `generative-illustration-skills`, `lower-thirds-skills`, `b-roll-skills`, `talking-head-skills`, `map-animation-skills`, `freelance-motion-skills`.

### Notes
- `curl`/`wget` are blocked in this sandbox; network installs go through `pip`, `npm`/`npx`, `uv`, and `git` only.
- `ffmpeg/ffmpeg` source is not compiled (no sudo); the static release binary is installed instead.

## Re-verify environment
```bash
ffmpeg -version && ffprobe -version | head -1
yt-dlp --version
npx -y skills ls -g | tail -3
cd /workspace/tools/OpenMontage && .venv/bin/python -c "from tools.tool_registry import registry; registry.discover(); print(registry.support_envelope()['audio_energy']['status'])"
uvx mcp-for-blender --help | head -3
```
