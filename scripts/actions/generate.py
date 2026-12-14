"""Build the GitBook Actions page from a local Intents Connect catalog."""

import argparse
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path


DEFAULT_OUTPUT = Path(__file__).resolve().parents[2] / "docs/intents-connect/actions.md"
IDENTIFIER = re.compile(r"[a-z0-9][a-z0-9._-]*")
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

    @property
    def anchor(self):
        return f"{self.action_id}-v{self.version}"

    def title(self, show_version):
        name = markdown_text(self.name)
        return f"{name} (v{self.version})" if show_version else name


def markdown_text(value):
    return re.sub(r"([\\`*_\[\]<>&#])", r"\\\1", " ".join(value.splitlines()))


def read_json(path):
    try:
        result = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"{path}: {error}") from error
    if not isinstance(result, dict):
        raise ValueError(f"{path}: expected a JSON object")
    return result


def load_categories(catalog):
    if (catalog / "actions").is_dir():
        catalog = catalog / "actions"
    categories = defaultdict(list)
    anchors = set()
    for directory in sorted(catalog.iterdir()):
        config_path = directory / "userdoc.json"
        body_path = directory / "userdoc.md"
        if not (config_path.is_file() and body_path.is_file()):
            continue
        config = read_json(config_path)
        if config.get("includeInDocumentation") is not True:
            continue

        category = config.get("category")
        order = config.get("order")
        if category is not None and not isinstance(category, str):
            raise ValueError(f"{config_path}: category must be a string or null")
        if order is not None and type(order) not in (int, float):
            raise ValueError(f"{config_path}: order must be a number or null")
        category = (category or "").strip() or "Other"

        definition_path = directory / "definition.json"
        definition = read_json(definition_path)
        action_id = definition.get("id")
        version = definition.get("version")
        supported_chains = definition.get("supportedChains")
        if not isinstance(action_id, str) or not IDENTIFIER.fullmatch(action_id):
            raise ValueError(f"{definition_path}: expected a lowercase action ID")
        if type(version) is not int or version < 0:
            raise ValueError(f"{definition_path}: version must be a nonnegative integer")
        if not isinstance(supported_chains, list) or not supported_chains or not all(
            isinstance(chain, str) and IDENTIFIER.fullmatch(chain) for chain in supported_chains
        ):
            raise ValueError(f"{definition_path}: supportedChains must be a nonempty array of chain IDs")
        anchor = f"{action_id}-v{version}"
        if anchor in anchors:
            raise ValueError(f"{definition_path}: duplicate action {anchor}")
        anchors.add(anchor)

        meta_path = directory / "meta.json"
        name = read_json(meta_path).get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"{meta_path}: name must be a nonempty string")
        with body_path.open(encoding="utf-8", newline="") as body_file:
            body = body_file.read()
        action = Action(
            name=name.strip(),
            action_id=action_id,
            category=category,
            order=order,
            version=version,
            supported_chains=tuple(supported_chains),
            body=body,
        )
        categories[category.lower()].append(action)

    for actions in categories.values():
        actions.sort(key=lambda action: (
            action.order is None, action.order, action.name.casefold(), action.version, action.anchor
        ))
    return categories


def render_actions(actions, titles):
    sections = []
    for action in actions:
        heading = f'### {titles[action.anchor]} <a href="#{action.anchor}" id="{action.anchor}"></a>'
        chains = ", ".join(action.supported_chains)
        metadata = "\\\n".join((
            f"id: `{action.action_id}`",
            f"version: `{action.version}`",
            f"supported chains: `{chains}`",
        ))
        section = f"{heading}\n\n{metadata}\n\n{action.body}"
        sections.append(section if section.endswith("\n") else f"{section}\n")
    return "\n".join(sections)


def generate_page(template, categories):
    markers = list(MARKER.finditer(template))
    slots = [marker["slot"] for marker in markers]
    named_categories = [marker["category"].strip() for marker in markers if marker["category"] is not None]
    category_names = {name.lower(): name for name in named_categories}
    if any(slots.count(slot) > 1 for slot in ("actions-list", "other-categories")):
        raise ValueError("actions-list and other-categories may each appear only once")
    if "" in category_names or len(category_names) != len(named_categories):
        raise ValueError("category markers must have unique, nonempty names")

    page_actions = [action for group in categories.values() for action in group]
    version_counts = Counter(action.action_id for action in page_actions)
    titles = {action.anchor: action.title(version_counts[action.action_id] > 1) for action in page_actions}

    remaining = sorted(categories.keys() - category_names.keys())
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

    overview = []
    for key in category_order:
        if key in categories:
            actions = categories[key]
            label = markdown_text(category_names.get(key, actions[0].category))
            links = ", ".join(f"[{titles[action.anchor]}](#{action.anchor})" for action in actions)
            overview.append(f"- {label}: {links}\n")
    action_list = "".join(overview)

    def replace(marker):
        if marker["slot"] == "actions-list":
            content = action_list
        elif marker["slot"] == "other-categories":
            content = other_sections
        else:
            content = render_actions(categories.get(marker["category"].strip().lower(), ()), titles)
        return f'{marker["blank"]}{content}' if content else ""

    page = MARKER.sub(replace, template)
    if action_list and "actions-list" not in slots:
        page = f"{action_list}\n{page}"
    if other_sections and "other-categories" not in slots:
        if page and not page.endswith("\n\n"):
            page += "\n" if page.endswith("\n") else "\n\n"
        page += other_sections
    return page


def main():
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
