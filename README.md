# Color Sea

Color Sea is a collection of dark VS Code themes built around a shared deep-surface system and bold accent families that stay readable during long sessions.

## Variants

- `Color Sea Orange`
- `Color Sea Red`
- `Color Sea Yellow`
- `Color Sea Purple`
- `Color Sea Green`
- `Color Sea Racing Green`
- `Color Sea Amber`
- `Vibrant Gray`
- `Colorful Daybreak`
- `Color Sea Blue`
- `Color Sea Gray`

## Design Notes

- Shared structure: low-contrast UI surfaces, stronger editor selection layers, and a neutral text ladder derived from the editor background.
- Variant differences come from accent roles rather than from unstable background shifts.
- The palettes are intentionally vivid: hot reds and oranges, bright golds, electric blues, and luminous cyan highlights against calm dark surfaces.
- This release is published as a standalone theme set. The original source work comes from the MIT-licensed `rubysea-vscode` project by `barkerbg001`; the required attribution is preserved in `LICENSE`.

## Preview

![Color Sea preview 1](images/demo_1.png)
![Color Sea preview 2](images/demo_2.png)
![Color Sea preview 3](images/demo_3.png)
![Color Sea preview 4](images/demo_4.png)
![Color Sea preview 5](images/demo_5.png)
![Color Sea preview 6](images/demo_6.png)

## Marketplace Readiness

- Publisher: `danesed`
- Extension ID: `danesed.color-sea`
- Repository: `https://github.com/danesed/colorsea-vscode`
- License: MIT with preserved attribution in `LICENSE`

## Install Locally

```bash
npm install
npm run package:vsix
code --install-extension color-sea-1.0.0.vsix --force
```

Then open `Preferences: Color Theme` in VS Code and select one of the `Color Sea` variants.

## Development

- The legacy shared generator lives in `generate_themes.py` and uses `themes/color-sea-template.json`.
- The custom generators live in `generate_racing_green.py`, `generate_amber.py`, `generate_vibrant_gray.py`, and `generate_daybreak.py`.
- Generated themes live in `themes/color-sea-*.json`.
- Run `npm run vscode:prepublish` to regenerate the custom themes before packaging.
