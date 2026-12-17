"""Build the GitBook Actions page from a local Intents Connect catalog."""

import argparse
import json
import logging
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import isfinite
from pathlib import Path


LOGGER = logging.getLogger(__name__)
DEFAULT_OUTPUT = Path(__file__).resolve().parents[2] / "docs/intents-connect/actions.md"
IDENTIFIER = re.compile(r"[a-z0-9][a-z0-9._-]*")
LONE_SURROGATE = re.compile(r"[\ud800-\udfff]")
MARKER = re.compile(
    r"^(?P<blank>\n?)[ \t]*<!--[ \t]*"
    r"(?P<slot>actions-list|other-categories|category\((?P<category>[^\n]*)\))"
    r"[ \t]*-->[ \t]*(?:\n|$)",
    re.MULTILINE,
)


@dataclass(frozen=True)
class Action:
    name: str
    action_id: str
    category: str
    order: int | float | None
    version: int
    supported_chains: tuple[str, ...]
    body: str
    tags: tuple[str, ...] = ()
    description: str = ""

    @property
    def anchor(self):
        return f"{self.action_id}-v{self.version}"

    def title(self, show_version):
        name = markdown_text(self.name)
        return f"{name} (v{self.version})" if show_version else name


def markdown_text(value):
    return re.sub(r"([\\`*_\[\]<>&#])", r"\\\1", " ".join(value.splitlines()))


def read_json(path):
    if not path.is_file():
        raise ValueError(f"{path.name}: missing or not a regular file")
    try:
        result = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, RecursionError) as error:
        raise ValueError(f"{path.name}: {error}") from error
    if not isinstance(result, dict):
        raise ValueError(f"{path.name}: expected a JSON object")
    return result


def load_action(directory):
    config_path = directory / "userdoc.json"
    body_path = directory / "userdoc.md"
    if not any(path.exists() or path.is_symlink() for path in (config_path, body_path)):
        return None
    config = read_json(config_path)
    included = config.get("includeInDocumentation")
    if included is False:
        return None
    if included is not True:
        raise ValueError("userdoc.json: includeInDocumentation must be a boolean")
    if not body_path.is_file():
        raise ValueError("userdoc.md: missing or not a regular file")

    category = config.get("category")
    order = config.get("order")
    if category is not None and (not isinstance(category, str) or LONE_SURROGATE.search(category)):
        raise ValueError("userdoc.json: category must be a UTF-8 string or null")
    if order is not None and type(order) not in (int, float):
        raise ValueError("userdoc.json: order must be a number or null")
    if isinstance(order, float) and not isfinite(order):
        raise ValueError("userdoc.json: order must be finite")

    definition = read_json(directory / "definition.json")
    action_id = definition.get("id")
    version = definition.get("version")
    supported_chains = definition.get("supportedChains")
    if not isinstance(action_id, str) or not IDENTIFIER.fullmatch(action_id):
        raise ValueError("definition.json: expected a lowercase action ID")
    if type(version) is not int or version < 0:
        raise ValueError("definition.json: version must be a nonnegative integer")
    if not isinstance(supported_chains, list) or not supported_chains or not all(
        isinstance(chain, str) and IDENTIFIER.fullmatch(chain) for chain in supported_chains
    ):
        raise ValueError("definition.json: supportedChains must be a nonempty array of chain IDs")
    if len(set(supported_chains)) != len(supported_chains):
        raise ValueError("definition.json: supportedChains must contain unique chain IDs")

    meta = read_json(directory / "meta.json")
    name = meta.get("name")
    tags = meta.get("tags", [])
    description = meta.get("description", "")
    if not isinstance(name, str) or not name.strip() or LONE_SURROGATE.search(name):
        raise ValueError("meta.json: name must be a nonempty UTF-8 string")
    if not isinstance(tags, list) or not all(
        isinstance(tag, str) and not LONE_SURROGATE.search(tag) for tag in tags
    ):
        raise ValueError("meta.json: tags must be an array of UTF-8 strings")
    if not isinstance(description, str) or LONE_SURROGATE.search(description):
        raise ValueError("meta.json: description must be a UTF-8 string")
    with body_path.open(encoding="utf-8", newline="") as body_file:
        body = body_file.read()
    return Action(
        name=name.strip(),
        action_id=action_id,
        category=(category or "").strip() or "Other",
        order=order,
        version=version,
        supported_chains=tuple(supported_chains),
        body=body,
        tags=tuple(tags),
        description=description.strip(),
    )


def load_categories(catalog):
    if (catalog / "actions").is_dir():
        catalog = catalog / "actions"
    categories = defaultdict(list)
    anchors = set()
    for directory in sorted(catalog.iterdir()):
        try:
            action = load_action(directory)
            if action is None:
                continue
            if action.anchor in anchors:
                raise ValueError(f"duplicate action {action.anchor}")
        except (OSError, ValueError) as error:
            LOGGER.warning("Skipping action in %s: %s", directory, error)
            continue
        anchors.add(action.anchor)
        categories[action.category.lower()].append(action)

    for actions in categories.values():
        actions.sort(key=lambda action: (
            action.order is None, action.order, action.name.casefold(), action.version, action.anchor
        ))
    return categories


def render_actions(actions, titles):
    sections = []
    for action in actions:
        heading = f'### {titles[action.anchor]} <a href="#{action.anchor}" id="{action.anchor}"></a>'
        chains = ", ".join(f"`{chain}`" for chain in action.supported_chains)
        metadata = "\\\n".join((
            f"id: `{action.action_id}`",
            f"version: `{action.version}`",
            f"supported chains: {chains}",
        ))
        section = f"{heading}\n\n{metadata}\n\n{action.body}"
        sections.append(section if section.endswith("\n") else f"{section}\n")
    return "\n".join(sections)


def render_action_table(actions, titles):
    rows = []
    for action in actions:
        cells = (
            f"[{titles[action.anchor]}](#{action.anchor})",
            f"`{action.action_id}` (v{action.version})",
            ", ".join(f"`{chain}`" for chain in action.supported_chains),
            ", ".join(f"`{markdown_text(tag)}`" for tag in action.tags),
            markdown_text(action.description),
        )
        rows.append("| " + " | ".join(cell.replace("|", r"\|") for cell in cells) + " |\n")
    if not rows:
        return ""
    return (
        "| Action | ID + Version | Chains | Tags | Short Description |\n"
        "| --- | --- | --- | --- | --- |\n"
        + "".join(rows)
    )


def generate_page(template, categories):
    markers = list(MARKER.finditer(template))
    slots = [marker["slot"] for marker in markers]
    named_categories = [marker["category"].strip() for marker in markers if marker["category"] is not None]
    category_names = {name.lower() for name in named_categories}
    if any(slots.count(slot) > 1 for slot in ("actions-list", "other-categories")):
        raise ValueError("actions-list and other-categories may each appear only once")
    if "" in category_names or len(category_names) != len(named_categories):
        raise ValueError("category markers must have unique, nonempty names")

    page_actions = [action for group in categories.values() for action in group]
    version_counts = Counter(action.action_id for action in page_actions)
    titles = {action.anchor: action.title(version_counts[action.action_id] > 1) for action in page_actions}

    remaining = sorted(categories.keys() - category_names)
    other_sections = "\n".join(
        f"## {markdown_text(categories[key][0].category)}\n\n{render_actions(categories[key], titles)}"
        for key in remaining
    )

    category_order = []
    for marker in markers:
        if marker["slot"] == "other-categories":
            category_order.extend(remaining)
        elif marker["category"] is not None:
            category_order.append(marker["category"].strip().lower())
    if "other-categories" not in slots:
        category_order.extend(remaining)

    action_table = render_action_table(
        (action for key in category_order for action in categories.get(key, ())), titles
    )

    def replace(marker):
        if marker["slot"] == "actions-list":
            if not action_table:
                return ""
            before = "\n" if marker.start() or marker["blank"] else ""
            after = "\n" if template[marker.end():marker.end() + 1] not in ("", "\n") else ""
            return f"{before}{action_table}{after}"
        if marker["slot"] == "other-categories":
            content = other_sections
        else:
            content = render_actions(categories.get(marker["category"].strip().lower(), ()), titles)
        return f'{marker["blank"]}{content}' if content else ""

    page = MARKER.sub(replace, template)
    if action_table and "actions-list" not in slots:
        page = f"{action_table}\n{page}"
    if other_sections and "other-categories" not in slots:
        if page and not page.endswith("\n\n"):
            page += "\n" if page.endswith("\n") else "\n\n"
        page += other_sections
    return page


def main():
    logging.basicConfig(format="%(levelname)s: %(message)s")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path, help="actions directory or catalog checkout")
    parser.add_argument("template", type=Path, help="Markdown template with injection markers")
    parser.add_argument("output", nargs="?", type=Path, default=DEFAULT_OUTPUT,
                        help="output Markdown file (default: docs/intents-connect/actions.md)")
    args = parser.parse_args()
    try:
        categories = load_categories(args.catalog)
        template = args.template.read_text(encoding="utf-8")
        try:
            page = generate_page(template, categories)
        except ValueError as error:
            raise ValueError(f"{args.template}: {error}") from error
        args.output.write_text(page, encoding="utf-8", newline="")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
