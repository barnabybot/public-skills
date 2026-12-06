# Naming Conventions

- **Folder and frontmatter `name:`:** lowercase kebab-case, <=64 chars, folder name equals `name:`.
- **Files inside a skill:** Python scripts in `scripts/` (`verb-noun.py` or `verb_noun.py`), references in `references/`, workflows in `workflows/`, templates in `templates/`.
- **Renames:** grep `<old-name>` across sibling scripts, workflows, `README.md` and harness symlinks before renaming; pass absolute output paths into sub-scripts that resolve paths relative to their own folder.
- **Sentinel blocks:** never hand-edit inside machine-owned `<!-- ...:begin -->` / `<!-- ...:end -->` sentinel pairs.
