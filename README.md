# Aurora Intents Documentation

This repository contains the source for the Aurora Intents documentation, published with GitBook at [docs.intents.aurora.dev](https://docs.intents.aurora.dev/).

The original widget repository is [aurora-is-near/intents-swap-widget](https://github.com/aurora-is-near/intents-swap-widget).

## Generate the Actions page

From this repository root, run the generator with Python 3.10 or later and a
local checkout of the actions catalog.

```sh
python3 scripts/actions/generate.py ../intents-connect-actions/actions scripts/actions/template.md
```

The command writes `docs/intents-connect/actions.md`. An optional third path
lets you write the result elsewhere. Edit the template or the catalog's
`userdoc` files to update the page, then regenerate it.

The generator logs the first error for each invalid action to standard error
and skips that action. If valid entries share an ID and version, it keeps the
first directory by name and logs the duplicates it skips.

Put each template marker on its own line.

- `<!-- actions-list -->` inserts the linked overview. If omitted, the overview starts the page.
- `<!-- category(Aave V3) -->` inserts that category's actions under a heading supplied by the template.
- `<!-- other-categories -->` inserts the remaining categories and their headings in alphabetical order. If omitted, those categories go at the end. Their position also determines where they appear in the overview.
