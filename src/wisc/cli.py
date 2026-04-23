import argparse
import asyncio
import os
import sys
from getpass import getpass
from importlib.resources import as_file, files
from pathlib import Path

from glyph import run_markdown_workflow

CONFIG_DIR = Path.home() / ".wisc"
API_KEY_PATH = CONFIG_DIR / "openai_api_key"


def _parse_openai_api_key(raw_value: str) -> str | None:
    key = raw_value.strip()
    if not key:
        return None

    if key.startswith("OPENAI_API_KEY="):
        key = key.split("=", 1)[1].strip().strip("'\"")

    return key or None


def _load_openai_api_key() -> str | None:
    if API_KEY_PATH.exists():
        return _parse_openai_api_key(API_KEY_PATH.read_text(encoding="utf-8"))
    return None


def _store_openai_api_key(key: str) -> None:
    CONFIG_DIR.mkdir(mode=0o700, exist_ok=True)
    API_KEY_PATH.write_text(f"{key}\n", encoding="utf-8")
    CONFIG_DIR.chmod(0o700)
    API_KEY_PATH.chmod(0o600)


def _prompt_for_openai_api_key() -> str:
    if not sys.stdin.isatty():
        raise SystemExit(
            "Missing OpenAI API key. Set `OPENAI_API_KEY` or create `~/.wisc/openai_api_key`."
        )

    while True:
        key = getpass("Enter OpenAI API key (it will be asked only once): ").strip()
        if key:
            return key
        print("OpenAI API key cannot be empty.", file=sys.stderr)


def ensure_openai_api_key() -> None:
    key = os.environ.get("OPENAI_API_KEY") or _load_openai_api_key()
    if not key:
        key = _prompt_for_openai_api_key()
        _store_openai_api_key(key)
        print(f"OpenAI key stored in {API_KEY_PATH}")

    os.environ["OPENAI_API_KEY"] = key


async def run_prompt(prompt: str) -> None:
    ensure_openai_api_key()

    workflow_resource = files("wisc").joinpath("workflow.md")
    with as_file(workflow_resource) as workflow_path:
        result = await run_markdown_workflow(workflow_path, initial_input={"query": prompt})

    if hasattr(result, "message") and result.message:
        print(result.message)
        return

    print(result)
    print()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wisc",
        description="Turn a natural-language shell task into the command to run.",
    )
    parser.add_argument("prompt", nargs="+", help="Describe the shell task you want to achieve.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    prompt = " ".join(args.prompt).strip()
    asyncio.run(run_prompt(prompt))
    return 0
