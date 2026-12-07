# MyProfessionalProfile
<p>
    <img src="logo.png" alt="Project logo" width="140">
</p>


A version-controlled professional profile: maintain your CV once in JSON, generate portable documents automatically, and synchronise your WordPress website without editing its content manually.

![Python](https://img.shields.io/badge/Python-3.12-3776AB) ![Formats](https://img.shields.io/badge/formats-PDF%20%7C%20DOCX%20%7C%20HTML%20%7C%20MD-blue)

**Live example:** [Professional CV](https://www.antoniomartin.info/cv/) · **WordPress integration:** [antoniomartin.info](https://www.antoniomartin.info/)

<!-- Add a link to the public WordPress source repository here once published. -->
https://www.antoniomartin.info

## Contents

- [Architecture](#architecture)
- [Getting started](#getting-started)
- [Profile schema](#profile-schema)
- [Generate documents locally](#generate-documents-locally)
- [GitHub Actions and downloads](#github-actions-and-downloads)
- [WordPress integration](#wordpress-integration)
- [Troubleshooting](#troubleshooting)
- [Privacy and licensing](#privacy-and-licensing)

## Architecture

```mermaid
flowchart TD
  J[data/resume.en.json] --> G[scripts/generate.py]
  J --> D[scripts/generate_docx.py]
  G --> O[HTML / Markdown / PDF]
  D --> W[DOCX]
  O --> R[GitHub Actions artifact and release]
  W --> R
  J --> P[WordPress plugin: hourly sync]
  P --> C[WordPress CV page]
  R --> C
```

JSON is the single source of truth for CV content. The theme still owns website-specific content and styling. The browser-print PDF and generated PDF use different layouts; the DOCX is editable and uses a separate document generator rather than converting WordPress HTML.

```text
.
├── data/resume.en.json
├── scripts/
│   ├── generate.py
│   └── generate_docx.py
├── .github/workflows/build.yml
├── output/                  # Generated locally; not source data
└── README.md
```

The DOCX script and release publication step are part of the DOCX extension; older snapshots only generate HTML, Markdown and PDF artifacts.

## Getting started

Use Git, Python 3.12 (the CI version), and a GitHub account. Fork or copy the repository after checking its licence, then replace the original personal data before publishing. Alternatively create a new repository and copy the permitted scripts and workflow.

```bash
git clone https://github.com/YOUR-USER/YOUR-PROFILE-REPO.git
cd YOUR-PROFILE-REPO
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install playwright python-docx==1.2.0
python -m playwright install chromium
```

On Windows PowerShell use `.venv\Scripts\Activate.ps1`. On Linux CI, `python -m playwright install --with-deps chromium` installs required system dependencies as well. Docker is not required for this repository; the companion WordPress project provides Docker Compose for integration testing.

## Profile schema

Edit `data/resume.en.json`. This project uses a custom JSON Resume-inspired structure, not guaranteed compatibility with the full JSON Resume standard. The following fictional example is suitable as a starting point:

```json
{
  "basics": {
    "name": "Alex Example",
    "label": "Software Engineer",
    "url": "https://example.com",
    "summary": "Software engineer focused on reliable applications.",
    "location": "Madrid, Spain"
  },
  "work": [
    {
      "name": "Example Company",
      "position": "Software Engineer",
      "dateLabel": "January 2024 – Present",
      "highlights": ["Developed backend services.", "Improved automated testing."]
    }
  ],
  "education": [
    {
      "institution": "Example University",
      "studyType": "Degree in Computer Science",
      "dateLabel": "2018 – 2022",
      "summary": "Software engineering and distributed systems."
    }
  ],
  "skills": [
    {"name": "Backend engineering", "keywords": ["Java", "Python", "SQL"]}
  ],
  "projects": [
    {"name": "Document assistant", "type": "Personal project", "description": "A searchable document application."}
  ],
  "internships": ["Example internship — 2021"],
  "languages": [
    {"language": "English", "fluency": "Professional proficiency"}
  ]
}
```

| Section | Required fields / types |
| --- | --- |
| `basics` | `name`, `label`, `summary` strings; `url` string required by generators; `location` optional string |
| `work[]` | `name`, `position`, `dateLabel` strings; `highlights` array of strings |
| `education[]` | `institution`, `studyType`, `dateLabel`, `summary` strings |
| `skills[]` | `name` string; `keywords` array of strings |
| `projects[]` | `name`, `type`, `description` strings |
| `internships[]` | Strings, not objects |
| `languages[]` | `language`, `fluency` strings |

All six list sections must exist, even if empty (`[]`). Use UTF-8, no comments or trailing commas. Keep date labels human-readable and order entries as you want them displayed; the generators do not sort them. Avoid extra nested fields: the current generators iterate over row values and expect strings or lists of strings. The website and generators do not necessarily display every optional field (for example `basics.location`). Adding new sections requires changes to both generators and the WordPress renderer/validator.

Replace the original name, summary, URL, experience, education, skills, projects and languages. Do not invent achievements or include confidential employer details. For a different language, translate section headings in both Python scripts and WordPress templates; renaming `resume.en.json` also requires updating the plugin URL validator, fallback path, workflow and download URLs.

## Generate documents locally

```bash
python -m json.tool data/resume.en.json > /dev/null
python scripts/generate.py
python scripts/generate_docx.py
ls -lh output/
```

| Output | Implementation |
| --- | --- |
| `output/resume.en.md` | Markdown text generated from JSON |
| `output/resume.en.html` | Standalone HTML with inline CSS and escaped text |
| `output/resume.en.pdf` | Playwright Chromium prints generated HTML to A4 PDF |
| `output/resume.en.docx` | python-docx creates an editable A4 Word document |

`json.tool` checks syntax only, not the complete schema. The generators perform limited checks; the WordPress plugin separately validates the expected types. Open each output and verify layout, text, page breaks and links before sharing. The single-column DOCX is intended to be easy to parse, but ATS compatibility is not guaranteed. Modify HTML CSS in `generate.py` and Word styles/margins in `generate_docx.py` to customise appearance. Current DOCX defaults: Calibri 11pt body, A4, 16mm vertical and 18mm horizontal margins. The PDF uses Arial 11pt and A4.

Recommended `.gitignore` entries:

```gitignore
.venv/
__pycache__/
output/
.idea/
.DS_Store
.env
```

## GitHub Actions and downloads

The updated `.github/workflows/build.yml` runs on pushes to `main` or `master` and manual dispatch. It uses Ubuntu, Python 3.12, Playwright and python-docx 1.2.0, installs Chromium, runs both generators and uploads the `resume` artifact. The build job requests `contents: write` for release publication using the built-in `GITHUB_TOKEN`; no personal access token is required under normal repository policies.

On the repository's **default branch only**, the workflow creates the `cv-latest` release if absent and uploads `output/resume.en.*` with `--clobber`. This provides stable asset URLs. The release tag itself is not moved on subsequent builds; its source archive may therefore represent an older commit even when the downloadable CV assets are current. Release replacement is not atomic. Actions artifacts are temporary and are not the public download mechanism.

```bash
git add data/resume.en.json
git commit -m "Update professional profile"
git push origin master
```

Use `main` if that is your branch. In GitHub → Actions → Build resume, verify the run succeeded, then open Releases → Current CV (`cv-latest`). If the workflow is disabled on a fork, enable it after reviewing the code. Review repository/organisation Actions permissions if publishing fails.

Stable public download URLs (replace owner and repository):

```text
https://github.com/YOUR-USER/YOUR-PROFILE-REPO/releases/download/cv-latest/resume.en.pdf
https://github.com/YOUR-USER/YOUR-PROFILE-REPO/releases/download/cv-latest/resume.en.docx
https://github.com/YOUR-USER/YOUR-PROFILE-REPO/releases/download/cv-latest/resume.en.html
https://github.com/YOUR-USER/YOUR-PROFILE-REPO/releases/download/cv-latest/resume.en.md
```

Test anonymously before using these links on your site. Private repositories require authentication and are not supported by the current unauthenticated WordPress synchronisation design.

## WordPress integration

Install the companion theme and AM Professional Profile plugin using its README. Copy your JSON to `themes/antoniomartin/inc/resume.en.json` as a local fallback. In WordPress → Settings → Professional Profile, set:

```text
https://raw.githubusercontent.com/YOUR-USER/YOUR-PROFILE-REPO/master/data/resume.en.json
```

Use the actual default branch. Click Save and synchronise; check the timestamp. The plugin validates the response and retains the last valid profile in the database. Its hourly WP-Cron event refreshes data when WordPress runs scheduled tasks. A GitHub release is not required for JSON synchronisation; the raw branch and generated assets are separate paths and may briefly be out of sync.

Create a published page with slug `cv` in the companion theme. Configure Appearance → Customize → CV Settings → DOCX download URL with the stable DOCX release link. The Print / Save as PDF button uses the browser; it does not fetch the generated PDF. You may link the generated PDF separately if desired.

For local integration tests, from the **WordPress repository** (not this repository):

```bash
docker compose up -d
docker compose --profile tools run --rm wp-cli plugin activate am-professional-profile
docker compose --profile tools run --rm wp-cli cron event run ampp_hourly
docker compose --profile tools run --rm wp-cli option get ampp_status
```

## Troubleshooting

| Symptom | Resolution |
| --- | --- |
| `ModuleNotFoundError: playwright` or `docx` | Activate the virtual environment and install `playwright` and `python-docx==1.2.0` (not the unrelated `docx` package). |
| Chromium executable missing | Run `python -m playwright install chromium`; on Linux install system dependencies as needed. |
| JSONDecodeError / KeyError / AssertionError | Check syntax, exact field names, all required sections and types. `basics.url` is needed by the generators. |
| Workflow does not run | Check Actions enabled, workflow path, branch filters and push; try workflow_dispatch. |
| Release missing / HTTP 403 | Check default branch condition, job `contents: write`, organisation policies and repository Actions settings. |
| Release asset returns 404 | Verify actual repository name, public visibility, release tag and filename; check upload step. |
| WordPress says Configure a valid GitHub raw URL | Remove `/refs/heads/`; use the short branch form and exact `data/resume.en.json` path. |
| WordPress says Invalid profile | Compare JSON to schema above; keep empty arrays for unused sections. |
| WordPress shows stale data | Check last sync status, run manual sync, check WP-Cron and clear page cache if necessary. |
| DOCX button absent | Install updated theme, configure DOCX URL and publish Customizer settings. |

The raw URL validation failure was encountered in production: GitHub's longer `refs/heads/master` URL was valid for GitHub but rejected by the plugin's strict regex. Other generator and CI troubleshooting entries are preventive guidance.

## Privacy and licensing

This repository is designed to publish a professional profile, not private records. Review the JSON, generated files, releases, Actions artifacts and Git history before making it public. Remove home addresses, private phone numbers, sensitive employer information and any credentials you do not intend to disclose. Deleting a file in a later commit does not erase its history or previously downloaded copies. Rotate any exposed credentials and clean history where needed.

Do not commit virtual environments, generated output, IDE metadata or secrets. Use placeholders in reusable examples. A public repository does not grant automatic reuse rights: add a LICENSE for the code and clarify separate rights for personal CV content, logos and other assets. Contributions should preserve the JSON contract or document coordinated changes to the WordPress integration.
