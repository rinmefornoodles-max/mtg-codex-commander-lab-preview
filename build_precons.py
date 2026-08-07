name: Build official precon catalog

on:
  workflow_dispatch:
  push:
    branches: [main]
    paths:
      - "scripts/build_precons.py"
      - ".github/workflows/build-precons.yml"
  
permissions:
  contents: write

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Check out repo
        uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Build same-origin Commander precon catalog
        run: python scripts/build_precons.py

      - name: Commit generated catalog
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add data/precons
          if git diff --cached --quiet; then
            echo "Precon catalog is already current."
          else
            git commit -m "Build official Commander precon catalog"
            git push
          fi
