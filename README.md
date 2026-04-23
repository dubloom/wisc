# wisc

`wisc` is a tiny CLI that turns a plain-English terminal task into the command you want to run.

Example:

```bash
wisc "How do I squash commits?"
```

This is powered by [glyph-agents](https://github.com/dubloom/glyph)

## Install

### With `pipx` from the project directory

```bash
pipx install "git+https://github.com/dubloom/wisc.git"
```

## OpenAI API key

`wisc` needs an OpenAI API key for the underlying agent workflow.

It looks for the key in this order:

1. `OPENAI_API_KEY`
2. `~/.wisc/openai_api_key`

If neither exists and you run `wisc` in an interactive terminal, it will prompt once and store the key in `~/.wisc/openai_api_key` with restricted permissions.