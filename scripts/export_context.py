"""Export LoanGuard's documentation and source as one readable text file."""

from pathlib import Path


def project_files(root: Path) -> list[Path]:
    # Select project text explicitly so local data, environments, and credentials stay out.
    fixed_paths = (
        ".gitignore",
        ".github/workflows/tests.yml",
        "README.md",
        "requirements.txt",
        "reports/validation_results.json",
        "reports/test_results.json",
        "artifacts/threshold.json",
    )
    patterns = (
        "docs/*.md",
        "src/**/*.py",
        "api/*.py",
        "tests/*.py",
        "scripts/export_context.py",
        "sql/*.sql",
        "*/.gitkeep",
        "data/*/.gitkeep",
    )
    candidates = {root / relative for relative in fixed_paths}
    for pattern in patterns:
        candidates.update(root.glob(pattern))

    return sorted(
        path.relative_to(root)
        for path in candidates
        if path.is_file() and path.resolve() == root / path.relative_to(root)
    )


def render_tree(paths: list[Path]) -> str:
    lines = ["loanguard/"]
    shown_directories: set[tuple[str, ...]] = set()
    for path in paths:
        for depth, name in enumerate(path.parts[:-1]):
            directory = path.parts[: depth + 1]
            if directory not in shown_directories:
                lines.append(f"{'  ' * (depth + 1)}{name}/")
                shown_directories.add(directory)
        lines.append(f"{'  ' * len(path.parts)}{path.name}")
    return "\n".join(lines)


def build_export(root: Path) -> str:
    root = root.resolve()
    paths = project_files(root)
    sections = ["LoanGuard context export", "Project tree\n" + render_tree(paths)]
    # Show placeholders in the tree without adding empty sections to the bundle.
    for path in paths:
        if path.name != ".gitkeep":
            contents = (root / path).read_text(encoding="utf-8").rstrip()
            sections.append(f"===== {path.as_posix()} =====\n{contents}")
    return "\n\n".join(sections) + "\n"


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    output = root / "context_export.txt"
    output.write_text(build_export(root), encoding="utf-8")
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
