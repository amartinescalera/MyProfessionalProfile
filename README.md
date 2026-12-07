# Professional profile
Edit `data/resume.en.json` (JSON Resume-inspired format with dateLabel and internships extensions). Public data excludes phone and email. WordPress reads the raw JSON URL.

GitHub Actions builds HTML, Markdown, PDF and DOCX on main/master and publishes stable download assets to the `cv-latest` release on the default branch. The repository must be public for anonymous downloads. Workflow needs contents: write permission.

Local generation:

```sh
python -m pip install playwright python-docx==1.2.0
python -m playwright install chromium
python scripts/generate.py
python scripts/generate_docx.py
```

Files appear in `output/`. The release tag is stable; assets are replaced on each publication.
