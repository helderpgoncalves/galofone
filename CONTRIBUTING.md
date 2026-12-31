# Contributing

Portuguese and English are both welcome in issues.

## What helps most

1. **Conversation in European Portuguese** that you have the right to share: regional accents, several people, a microphone on a
   table. Open an issue first and do not attach audio of anyone who has not agreed.
2. **Transcripts where the model fails**, on public audio, with what was really said.
3. **Results of other models** on the sets in `benchmarks/`, made as [AGENTS.md](AGENTS.md) describes.

## Changing the code

```bash
pip install -e ".[dev]"
ruff check . && ruff format --check .
python -m unittest discover -s tests
```

One change per pull request, [Conventional Commits](https://www.conventionalcommits.org), and a line in the
[changelog](CHANGELOG.md) when users would notice. Results come with their transcripts. New data comes with its licence.

By contributing you agree that your work is distributed under this project's [licence](LICENSE), and that the maintainer may also
license it for commercial use. If you do not want that, say so in the pull request and we will find another way.
