"""Generate the response types from the Comlink OpenAPI spec.

One walk of the spec writes two modules that describe the same responses, and the page that documents them:

* ``swgoh_comlink/wire.py``: ``TypedDict``s keyed exactly as Comlink sends them. They add no runtime cost;
  the clients' default return values are still the plain dictionaries ``json`` builds.
* ``swgoh_comlink/models.py``: ``msgspec.Struct``s with snake_case attributes, for ``decode_as=``. Importing
  it needs the optional ``msgspec`` extra.
* ``docs/api/models.md``: the reference page, one table per class giving each attribute, its response key
  and its type.

The spec is the document Comlink itself serves at ``/openapi.json``, kept in ``docs/ref/openapi.json``. To
move to a newer Comlink, save that document from it and rerun this script. A spec that describes another
service, even one with the same schema names, declares keys Comlink does not send and lacks ones it does.

Only the schemas reachable from :data:`ROOTS` are written. The spec is mapped by the rules below. They were
measured against the responses of a running Comlink for all ten endpoints, and
``tests/integration/test_typed_models.py`` repeats that check:

* ``integer`` with ``format: int64`` becomes ``str``: Comlink sends 64-bit integers as JSON strings.
* A reference to an enum schema becomes ``int``, the value sent unless the request sets ``enums: true``.
* A property that references another object is nullable: Comlink sends ``null`` for an unset message.
* Every other property is always present, except the keys in :data:`NOT_REQUIRED`. The spec marks nothing
  as required, so this is a rule of the generator, not of the spec.

Usage::

    uv run python .github/scripts/gen_types.py           # rewrite the files from docs/ref/openapi.json
    uv run python .github/scripts/gen_types.py --check   # exit 1 when one is stale
    uv run python .github/scripts/gen_types.py --spec path/to/openapi.json   # from another copy of the spec

Only the standard library and ``ruff``, already a dev dependency, are used.
"""

from __future__ import annotations

import argparse
import difflib
import json
import keyword
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "src" / "swgoh_comlink"
REFERENCE = ROOT / "docs" / "api" / "models.md"
DEFAULT_SPEC = ROOT / "docs" / "ref" / "openapi.json"


@dataclass(frozen=True)
class Root:
    """One endpoint whose response is typed.

    ``name`` names a response schema the spec declares inline. ``unwrap`` is the response property the client
    returns in place of the whole body, as ``get_guild()`` returns the value of ``guild``.
    """

    path: str
    name: str | None = None
    unwrap: str | None = None


#: The endpoints to type. ``/player`` is named after the domain term for its response, because the spec's own
#: ``Player`` schema is a different, larger shape. A response that only wraps lists of other schemas is named
#: ``...Response`` where the plain name is already a schema in the spec.
#:
#: Two JSON endpoints have no entry. ``/localization`` answers with one of two shapes, and the unzipped one
#: is a map of file name to text: ``dict[str, str]``. ``/enums`` is a map of maps: ``dict[str, dict[str, int]]``.
ROOTS: tuple[Root, ...] = (
    Root("/player", name="PlayerProfile"),
    Root("/playerArena", name="PlayerArenaProfile"),
    Root("/guild", unwrap="guild"),
    Root("/getGuilds", name="GuildSearchResults"),
    Root("/getLeaderboard", name="LeaderboardResponse"),
    Root("/getGuildLeaderboard", name="GuildLeaderboardResponse"),
    Root("/getEvents", name="Events"),
    Root("/metadata", name="GameMetadata"),
    Root("/data", name="GameData"),
    Root("/getSegmentedContent", name="SegmentedContentResponse"),
)

#: Keys Comlink sends only when the request asks for them.
NOT_REQUIRED: frozenset[str] = frozenset({"dynamicMessages"})

#: How many holders of a class the reference page names before it counts the rest.
MAX_USERS = 8

HEADER = (
    "# GENERATED from the Comlink OpenAPI spec {version} by .github/scripts/gen_types.py. "
    "Do not edit: rerun the generator.\n"
)

_SCALARS = {"string": "str", "boolean": "bool", "number": "float"}
# Annotation and Struct default for each scalar kind. int64 is a string on the wire, enum an int.
_ANNOTATION = {"str": "str", "int": "int", "bool": "bool", "float": "float", "int64": "str", "enum": "int"}
_DEFAULT = {"str": '""', "int": "0", "bool": "False", "float": "0.0", "int64": '"0"', "enum": "0"}
_WORD_BOUNDARY = re.compile(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")


@dataclass(frozen=True)
class FieldType:
    """The type of one property: a scalar kind, ``ref`` to an object, ``list``, ``object`` or ``any``."""

    kind: str
    name: str = ""
    item: FieldType | None = None


@dataclass(frozen=True)
class Model:
    """One object schema: its class name, where it came from, and its properties in spec order."""

    name: str
    source: str
    fields: tuple[tuple[str, FieldType], ...]


class Spec:
    """The parts of an OpenAPI document the generator reads."""

    def __init__(self, document: dict[str, Any]) -> None:
        self.version: str = document.get("info", {}).get("version", "unknown")
        self._paths: dict[str, Any] = document["paths"]
        self._schemas: dict[str, Any] = document["components"]["schemas"]

    def response(self, path: str) -> dict[str, Any]:
        """The schema of the successful JSON response of *path*, which a spec keys ``200`` or ``2XX``."""
        operations = self._paths[path]
        responses = (operations.get("post") or operations["get"])["responses"]
        success = responses.get("200") or responses.get("2XX")
        if success is None:
            raise SystemExit(f"{path}: no 200 or 2XX response in the spec, only {sorted(responses)}.")
        return success["content"]["application/json"]["schema"]

    def component(self, name: str) -> dict[str, Any]:
        return self._schemas[name]

    def has_component(self, name: str) -> bool:
        return name in self._schemas

    @staticmethod
    def ref(schema: dict[str, Any]) -> str | None:
        """The component a ``$ref`` schema names, or ``None``."""
        target = schema.get("$ref")
        return None if target is None else target.rsplit("/", 1)[-1]

    @staticmethod
    def is_enum(schema: dict[str, Any]) -> bool:
        """Whether *schema* is an enum: an integer with listed values, or its name as a string."""
        return any("enum" in alternative for alternative in schema.get("oneOf", ()))

    def field_type(self, schema: dict[str, Any]) -> FieldType:
        """The type of a property declared as *schema*."""
        if (name := self.ref(schema)) is not None:
            target = self.component(name)
            if "properties" in target:
                return FieldType("ref", name)
            if self.is_enum(target):
                return FieldType("enum", name)
            return self.field_type(target)
        kind = schema.get("type")
        if kind == "array":
            return FieldType("list", item=self.field_type(schema.get("items", {})))
        if kind == "integer":
            return FieldType("int64" if schema.get("format") == "int64" else "int")
        if kind in _SCALARS:
            return FieldType(_SCALARS[kind])
        if kind == "object":
            return FieldType("object")
        return FieldType("any")

    def model(self, name: str, source: str, schema: dict[str, Any]) -> Model:
        fields = tuple((key, self.field_type(prop)) for key, prop in schema["properties"].items())
        for key, _ in fields:
            if not key.isidentifier() or keyword.iskeyword(key):
                raise SystemExit(f"{name}.{key}: not a usable TypedDict key; the generator needs a rule for it.")
        return Model(name, source, fields)


def collect(spec: Spec, roots: tuple[Root, ...]) -> tuple[dict[str, Model], dict[str, str]]:
    """The models reachable from *roots*, by name, and the type each root's endpoint returns, by path."""
    models: dict[str, Model] = {}
    returns: dict[str, str] = {}

    def visit(kind: FieldType) -> None:
        if kind.kind == "list" and kind.item is not None:
            visit(kind.item)
        elif kind.kind == "ref" and kind.name not in models:
            add(spec.model(kind.name, f"``{kind.name}`` in the Comlink schema.", spec.component(kind.name)))

    def add(model: Model) -> None:
        models[model.name] = model
        for _, kind in model.fields:
            visit(kind)

    for root in roots:
        schema = spec.response(root.path)
        if root.unwrap is not None:
            schema = schema["properties"][root.unwrap]
        if (name := spec.ref(schema)) is not None:
            visit(FieldType("ref", name))
        elif root.name is None:
            raise SystemExit(f"{root.path}: the response schema is inline, so its Root needs a name.")
        elif spec.has_component(root.name) or root.name in models:
            raise SystemExit(f"{root.path}: the name {root.name!r} is already a schema in the spec.")
        else:
            name = root.name
            add(spec.model(name, f"The ``{root.path}`` response.", schema))
        returns[root.path] = name
    return models, returns


def snake(key: str) -> str:
    """A camelCase wire key as a snake_case attribute name: ``rosterUnit`` -> ``roster_unit``."""
    name = _WORD_BOUNDARY.sub("_", key).lower()
    return f"{name}_" if keyword.iskeyword(name) else name


def _camel(name: str) -> str | None:
    """What msgspec's ``rename="camel"`` makes of *name*, or ``None`` when that is not safely predictable."""
    head, *rest = name.split("_")
    if any(not part or part[0].isdigit() or re.search(r"\d[a-z]", part) for part in rest):
        return None
    return head + "".join(part.capitalize() for part in rest)


def _annotation(kind: FieldType, *, nullable_ref: bool) -> str:
    """The annotation for *kind*. A direct object reference is nullable; one inside a list is not."""
    if kind.kind == "ref":
        return f"{kind.name} | None" if nullable_ref else kind.name
    if kind.kind == "list" and kind.item is not None:
        return f"list[{_annotation(kind.item, nullable_ref=False)}]"
    if kind.kind == "object":
        return "dict[str, Any]"
    return _ANNOTATION.get(kind.kind, "Any")


def _note(kind: FieldType) -> str:
    """A trailing comment for the wire facts the annotation cannot show."""
    inner = kind.item if kind.kind == "list" and kind.item is not None else kind
    if inner.kind == "int64":
        return "  # int64"
    if inner.kind == "enum":
        return f"  # enum {inner.name}"
    return ""


def _leaves(models: dict[str, Model]) -> set[str]:
    """The models whose Structs can skip garbage collection: those that hold typed values all the way down.

    A leaf holds only scalars, lists of them, and other leaves. A model that can hold an untyped ``dict`` or
    ``Any``, directly or through another model, is not one. Two schemas that refer to each other, as ``StatMod``
    and ``BucketItem`` do, are still leaves: a decoded response is a tree whatever its schema allows.
    """
    leaves = set(models)

    def typed(kind: FieldType) -> bool:
        if kind.kind == "list" and kind.item is not None:
            return typed(kind.item)
        if kind.kind == "ref":
            return kind.name in leaves
        return kind.kind in _ANNOTATION

    # Start from "every model is a leaf" and remove until nothing changes, so mutual references do not
    # disqualify each other.
    while untyped := {name for name in leaves if not all(typed(kind) for _, kind in models[name].fields)}:
        leaves -= untyped
    return leaves


def _endpoint_table(returns: dict[str, str]) -> str:
    width = max(len(path) for path in returns)
    return "\n".join(f"* ``{path}``{' ' * (width - len(path))} -> :class:`{name}`" for path, name in returns.items())


def render_wire(spec: Spec, models: dict[str, Model], returns: dict[str, str]) -> str:
    """The source of ``wire.py``."""
    body: list[str] = []
    used: set[str] = {"TypedDict"}
    for name in sorted(models):
        model = models[name]
        lines = [f"class {name}(TypedDict):", f'    """{model.source}"""', ""]
        for key, kind in model.fields:
            annotation = _annotation(kind, nullable_ref=True)
            if "Any" in annotation:
                used.add("Any")
            if key in NOT_REQUIRED:
                used.add("NotRequired")
                annotation = f"NotRequired[{annotation}]"
            lines.append(f"    {key}: {annotation}{_note(kind)}")
        body.append("\n".join(lines))
    return (
        "# coding=utf-8\n"
        + HEADER.format(version=spec.version)
        + '"""Response shapes as ``TypedDict``s, keyed exactly as Comlink sends them.\n\n'
        "These describe the dictionaries the clients already return; they add no runtime cost and no dependency.\n"
        "They hold for the default ``enums=False``: with ``enums=True`` Comlink sends each ``enum`` value's name\n"
        "as a string instead, and the clients' return type is ``dict[str, Any]``.\n\n"
        "A value marked ``int64`` is a 64-bit integer that Comlink sends as a string. A nullable value is one\n"
        "Comlink sends as ``null`` when it is unset.\n\n"
        f"{_endpoint_table(returns)}\n"
        '"""\n\n'
        "from __future__ import annotations\n\n"
        f"from typing import {', '.join(sorted(used))}\n\n"
        f"__all__ = {sorted(models)!r}\n\n\n" + "\n\n\n".join(body) + "\n"
    )


def render_models(spec: Spec, models: dict[str, Model], returns: dict[str, str]) -> str:
    """The source of ``models.py``."""
    leaves = _leaves(models)
    body: list[str] = []
    uses_any = False
    for name in sorted(models):
        model = models[name]
        lines = [f"class {name}({'_Leaf' if name in leaves else '_Model'}):", f'    """{model.source}"""', ""]
        for key, kind in model.fields:
            attribute = snake(key)
            annotation = _annotation(kind, nullable_ref=True)
            uses_any = uses_any or "Any" in annotation
            if kind.kind == "ref" or kind.kind == "any":
                default = "None"
            elif kind.kind == "list":
                default = "[]"
            elif kind.kind == "object":
                default = "{}"
            else:
                default = _DEFAULT[kind.kind]
            if _camel(attribute) != key:
                default = f'msgspec.field(default={default}, name="{key}")'
            lines.append(f"    {attribute}: {annotation} = {default}{_note(kind)}")
        body.append("\n".join(lines))
    return (
        "# coding=utf-8\n"
        + HEADER.format(version=spec.version)
        + '"""Response shapes as ``msgspec.Struct``s, for the clients\' ``decode_as=`` argument.\n\n'
        "Importing this module needs the optional ``msgspec`` extra. Each class has the same name as its\n"
        "``TypedDict`` in :mod:`swgoh_comlink.wire`, with snake_case attributes for the camelCase wire keys.\n\n"
        "A key Comlink leaves out decodes to the attribute's default, and a key that is not declared here is\n"
        "dropped. The classes hold for the default ``enums=False``: decoding an ``enums=True`` response fails\n"
        "on the first ``enum`` attribute. A value marked ``int64`` is a 64-bit integer that Comlink sends as a\n"
        "string.\n\n"
        f"{_endpoint_table(returns)}\n"
        '"""\n\n'
        "from __future__ import annotations\n\n"
        + ("from typing import Any\n\n" if uses_any else "")
        + "import msgspec\n\n"
        f"__all__ = {sorted(models)!r}\n\n\n"
        'class _Model(msgspec.Struct, rename="camel"):\n'
        '    """A response object: camelCase on the wire, unknown keys ignored."""\n\n\n'
        'class _Leaf(msgspec.Struct, rename="camel", gc=False):\n'
        '    """A response object that holds only scalars, lists of them and other leaves.\n\n'
        "    Such an object cannot be part of a reference cycle unless code builds one by assigning to it, so it is\n"
        "    left out of garbage collection, which makes decoding large responses cheaper.\n"
        '    """\n\n\n' + "\n\n\n".join(body) + "\n"
    )


def _anchor(name: str) -> str:
    """The id MkDocs gives the heading of class *name* on the reference page."""
    return name.lower()


def _type_cell(kind: FieldType, *, nullable_ref: bool) -> str:
    """The type of a property as Markdown, with each class linked to its own table."""
    if kind.kind == "ref":
        link = f"[`{kind.name}`](#{_anchor(kind.name)})"
        return f"{link} or `None`" if nullable_ref else link
    if kind.kind == "list" and kind.item is not None:
        return f"`list` of {_type_cell(kind.item, nullable_ref=False)}"
    return f"`{_annotation(kind, nullable_ref=False)}`"


def _note_cell(key: str, kind: FieldType) -> str:
    """The wire facts the type cannot show, for the Notes column."""
    inner = kind.item if kind.kind == "list" and kind.item is not None else kind
    notes = []
    if inner.kind == "int64":
        notes.append("int64")
    if inner.kind == "enum":
        notes.append(f"enum `{inner.name}`")
    if key in NOT_REQUIRED:
        notes.append("optional key")
    return ", ".join(notes)


def _users(models: dict[str, Model]) -> dict[str, list[str]]:
    """For each model, the names of the models with a property that holds it, in name order."""
    users: dict[str, set[str]] = {name: set() for name in models}
    for model in models.values():
        for _, kind in model.fields:
            inner = kind
            while inner.kind == "list" and inner.item is not None:
                inner = inner.item
            if inner.kind == "ref":
                users[inner.name].add(model.name)
    return {name: sorted(holders) for name, holders in users.items()}


def render_reference(spec: Spec, models: dict[str, Model], returns: dict[str, str]) -> str:
    """The source of ``docs/api/models.md``."""
    anchors = [_anchor(name) for name in models]
    if len(set(anchors)) != len(anchors):
        raise SystemExit("Two class names differ only by case, so their headings would share an anchor.")
    users = _users(models)
    width = max(len(path) for path in returns)
    endpoints = "\n".join(
        f"| `{path}`{' ' * (width - len(path))} | [`{name}`](#{_anchor(name)}) |" for path, name in returns.items()
    )
    sections: list[str] = []
    for name in sorted(models):
        model = models[name]
        lines = [f"### `{name}`", ""]
        if name in returns.values():
            lines += [model.source.replace("``", "`"), ""]
        if holders := users[name]:
            shown = ", ".join(f"[`{holder}`](#{_anchor(holder)})" for holder in holders[:MAX_USERS])
            more = f" and {len(holders) - MAX_USERS} more" if len(holders) > MAX_USERS else ""
            lines += [f"Held by {shown}{more}.", ""]
        lines += ["| Attribute | Response key | Type | Notes |", "|-----------|--------------|------|-------|"]
        lines += [
            f"| `{snake(key)}` | `{key}` | {_type_cell(kind, nullable_ref=True)} | {_note_cell(key, kind)} |"
            for key, kind in model.fields
        ]
        sections.append("\n".join(lines))
    return (
        "# Models API\n\n"
        f"<!-- {HEADER.format(version=spec.version).removeprefix('# ').strip()} -->\n\n"
        "The classes in `swgoh_comlink.models`, which you pass as `decode_as` to get objects with attributes\n"
        "in place of a dictionary. [Typed Responses](../typed-responses.md) explains how to use them; this page\n"
        "lists what each one holds.\n\n"
        "```python\n"
        "from swgoh_comlink import SwgohComlink, models\n\n"
        "with SwgohComlink() as comlink:\n"
        "    player = comlink.get_player(allycode=245866537, decode_as=models.PlayerProfile)\n"
        "```\n\n"
        "Importing `swgoh_comlink.models` needs the optional `msgspec` extra.\n\n"
        f"The classes are generated from version {spec.version} of Comlink's OpenAPI description. There are\n"
        f"{len(models)} of them, most of which describe the collections of the game data.\n\n"
        "## Responses\n\n"
        "The class for a whole response, by Comlink endpoint. The\n"
        "[table in Typed Responses](../typed-responses.md#decode_as-with-a-generated-model) gives the client\n"
        "method for each.\n\n"
        f"| Endpoint{' ' * (width - 6)} | Class |\n|{'-' * (width + 4)}|-------|\n{endpoints}\n\n"
        "## Reading the tables\n\n"
        "Each class below has one row per attribute:\n\n"
        "- **Attribute** is the name on the model: `player.roster_unit`.\n"
        "- **Response key** is the key Comlink sends, and the key of the `TypedDict` with the same class name\n"
        '  in `swgoh_comlink.wire`: `player["rosterUnit"]`.\n'
        "- **Type** is the attribute's type. A class name links to that class's table. An attribute that\n"
        "  holds another class directly can be `None`, because Comlink sends `null` for an object that is\n"
        "  not set. One inside a list cannot.\n"
        "- **Notes** marks what the type alone does not say:\n"
        "    - *int64* is a 64-bit integer, which Comlink sends as a string. Convert it with `int()`.\n"
        "    - *enum* is the number of a member of the named enum. `get_enums()` returns the names.\n"
        + (
            "    - *optional key* is a key Comlink sends only when the request asks for it.\n\n"
            if any(key in NOT_REQUIRED for model in models.values() for key, _ in model.fields)
            else "\n"
        )
        + 'A key missing from a response leaves the attribute at its default: `""` for a `str` (`"0"` for an\n'
        "int64), `0` for an `int`, `0.0` for a `float`, `False` for a `bool`, `[]` for a list, `{}` for a `dict`\n"
        "and `None` for a class.\n\n"
        '"Held by" names the classes with an attribute of that type, so you can find where a class sits in a\n'
        "response.\n\n"
        "## Classes\n\n" + "\n\n".join(sections) + "\n"
    )


def _ruff(source: str, filename: Path) -> str:
    """Import-sort and format *source* with the project's ruff settings."""
    ruff = shutil.which("ruff")
    if ruff is None:
        raise SystemExit("ruff not found: run this through `uv run` so the dev dependencies are on PATH.")
    for args in (["check", "--select", "I", "--fix", "--exit-zero", "--quiet"], ["format", "--quiet"]):
        source = subprocess.run(
            [ruff, *args, "--stdin-filename", str(filename), "-"],
            input=source,
            capture_output=True,
            text=True,
            check=True,
            cwd=ROOT,
        ).stdout
    return source


def generate(spec_path: Path) -> dict[Path, str]:
    """The text of each generated file, by its path."""
    spec = Spec(json.loads(spec_path.read_text(encoding="utf-8")))
    models, returns = collect(spec, ROOTS)
    sources = {
        PACKAGE / "wire.py": render_wire(spec, models, returns),
        PACKAGE / "models.py": render_models(spec, models, returns),
    }
    return {
        **{path: _ruff(source, path) for path, source in sources.items()},
        REFERENCE: render_reference(spec, models, returns),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate the response types from the Comlink OpenAPI spec.")
    parser.add_argument("--spec", type=Path, default=DEFAULT_SPEC, help="the OpenAPI document [docs/ref/openapi.json]")
    parser.add_argument("--check", action="store_true", help="exit 1 and print a diff when a file is stale")
    args = parser.parse_args(argv)
    if not args.spec.is_file():
        parser.error(f"no OpenAPI document at {args.spec}: pass --spec")
    stale = []
    for path, expected in generate(args.spec).items():
        current = path.read_text(encoding="utf-8") if path.exists() else ""
        if current == expected:
            continue
        rel = path.relative_to(ROOT).as_posix()
        if args.check:
            stale.append(rel)
            sys.stdout.writelines(
                difflib.unified_diff(
                    current.splitlines(keepends=True), expected.splitlines(keepends=True), rel, f"{rel} (generated)"
                )
            )
        else:
            path.write_text(expected, encoding="utf-8")
            print(f"wrote {rel}")
    if stale:
        command = "uv run python .github/scripts/gen_types.py"
        if args.spec.resolve() != DEFAULT_SPEC:
            command += f" --spec {args.spec}"
        print(f"\nOut of date: {', '.join(stale)}. Run `{command}`.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
