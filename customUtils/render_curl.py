"""Render a curl template from Curls/ using the selected environment settings."""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PLACEHOLDER_PATTERN = re.compile(r"\{([A-Za-z][A-Za-z0-9_-]*)\}")


def render_curl(target_filename, environment):
    """Return a curl template with environment-specific values substituted."""
    if environment not in ("uat", "prod"):
        raise ValueError("Environment must be 'uat' or 'prod'")
    if Path(target_filename).name != target_filename:
        raise ValueError("Provide a curl filename from the Curls folder, not a path")

    template_path = REPOSITORY_ROOT / "Curls" / target_filename
    if not template_path.is_file():
        raise FileNotFoundError(f"Curl template not found: {template_path}")

    load_dotenv(REPOSITORY_ROOT / ".env", override=False)
    config_path = REPOSITORY_ROOT / "Notebooks" / "config.json"
    with config_path.open(encoding="utf-8") as config_file:
        config = json.load(config_file)

    try:
        api_doc_url = config[environment]["API_DOC_BASE_URL"].rstrip("/")
    except (KeyError, AttributeError) as error:
        raise ValueError(
            f"API_DOC_BASE_URL is missing for environment '{environment}' "
            f"in {config_path}"
        ) from error

    parsed_url = urlsplit(api_doc_url)
    if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
        raise ValueError(f"Invalid API_DOC_BASE_URL for '{environment}'")

    token_variable = f"DATACORE_{environment.upper()}_API_TOKEN"
    token = os.environ.get(token_variable)
    if not token:
        raise ValueError(
            f"{token_variable} is not set; add it to .env or the process environment"
        )

    template = template_path.read_text(encoding="utf-8")
    values = {
        "API_BASE_URL": f"{parsed_url.scheme}://{parsed_url.netloc}",
        "API_DOC_BASE_URL": api_doc_url,
        "x-iss-authtoken": token,
    }
    placeholders = set(PLACEHOLDER_PATTERN.findall(template))
    unknown_placeholders = placeholders.difference(values)
    if unknown_placeholders:
        names = ", ".join(sorted(unknown_placeholders))
        raise ValueError(f"Unsupported placeholder(s) in {target_filename}: {names}")

    def replace_placeholder(match):
        # The curl template uses single-quoted shell arguments.
        return values[match.group(1)].replace("'", "'\\''")

    return PLACEHOLDER_PATTERN.sub(replace_placeholder, template)


def main():
    parser = argparse.ArgumentParser(
        description="Render an environment-specific curl command from Curls/."
    )
    parser.add_argument("target_filename", help="Filename of a template in Curls/")
    parser.add_argument(
        "--environment",
        required=True,
        choices=("uat", "prod"),
        help="Target environment",
    )
    args = parser.parse_args()

    try:
        sys.stdout.write(render_curl(args.target_filename, args.environment))
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
