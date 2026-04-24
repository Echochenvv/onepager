# onepager

Claude Code skill that turns any info source (URL / 飞书 link / plain text) into a 90s print-magazine style "one-pager" HTML — opened in your browser and copied to your clipboard as a full-page screenshot.

## Install

```bash
# Option 1: as a Claude Code skill
git clone https://github.com/Echochenvv/onepager.git ~/.claude/skills/onepager

# Option 2: standalone renderer
git clone https://github.com/Echochenvv/onepager.git
python3 onepager/render.py input.json output.html
```

## Files

- `SKILL.md` — skill definition (invoked by Claude Code)
- `render.py` — pure Python renderer, stdlib only
- `LICENSE` — MIT

## JSON schema

See [SKILL.md](./SKILL.md) for the full section-type spec (`compare` / `grid` / `trio` / `split` / `flow`).

## Screenshot

_Generated output looks like a vintage tech magazine — serif masthead, mono body, sepia texture, 4-col command grid._

## License

MIT © 2026 Echochenvv
