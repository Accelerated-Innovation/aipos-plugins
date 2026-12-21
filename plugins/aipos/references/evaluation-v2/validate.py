"""Read-only offline validation of a version 2 evaluation handoff."""

import argparse
import json
import sys
from pathlib import Path

import yaml

from evaluation_contract import validate_shared

SCHEMA = Path(__file__).with_name("eval_criteria.schema.json")


class StrictLoader(yaml.SafeLoader):
    """Reject constructs that the receiving GovKit reader cannot preserve."""

    yaml_implicit_resolvers = {
        key: [(tag, regex) for tag, regex in values if tag != "tag:yaml.org,2002:timestamp"]
        for key, values in yaml.SafeLoader.yaml_implicit_resolvers.items()
    }

    def compose_node(self, parent, index):
        if self.check_event(yaml.AliasEvent):
            raise ValueError("YAML aliases are unsupported in a shared handoff")
        return super().compose_node(parent, index)

    def construct_mapping(self, node, deep=False):
        result = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str) or key in result:
                raise ValueError("expected unique string keys")
            result[key] = self.construct_object(value_node, deep=deep)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-draft", action="store_true", help="Check draft structure only")
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    try:
        doc = yaml.load(args.path.read_text(encoding="utf-8"), Loader=StrictLoader)
        json.dumps(doc, allow_nan=False)
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        validate_shared(doc, schema, require_ready=not args.allow_draft)
    except (OSError, ValueError, TypeError, RecursionError, yaml.YAMLError) as exc:
        print(f"{args.path}: {exc}", file=sys.stderr)
        return 1
    print(f"{doc['status']} ({len(doc['criteria'])} criteria). Structure only, no approval or test run.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
