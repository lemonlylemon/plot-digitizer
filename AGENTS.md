# Agent Context & Instructions

Implement this NE111 project one feature at a time. After each feature, test it, explain what it does, and list changed files. Stop for the student's review.

## Project Overview

This is a plot digitizer that turns graph images into calibrated x/y datasets and CSV files. Preserve a working upload-to-export workflow at each checkpoint.

The feature plan is:

1. Minimum working app: image upload, three-click calibration, one dataset, point marks, and basic CSV.
2. Rotated-scan calibration and independent linear/log axes.
3. PNG, JPEG, GIF, and TIFF color/grayscale support.
3a. Alternative calibration from three or more arbitrary known points, with independent linear/log axes.
4. Multiple named datasets, colors, undo, and deletion.
5. Axis labels, results preview, and the handout's wide multi-dataset CSV.
6. Single-page layout and workflow polish.
7. Bonus cursor magnifier for precise clicks without changing original-image coordinates.
8. Bonus editable data table with synchronized image marks.
9. Deployment checks and documentation.

## Tech Stack & Ecosystem

Use Python 3.13, Streamlit, NumPy, pandas, and Pillow. Dependencies are declared in `pyproject.toml` and locked in `uv.lock`. Streamlit Community Cloud hosts the deployed app.

## Development & Build

Use `app.py` as the only Streamlit page and `src/plot_digitizer/` for reusable logic. Work from the repository root. Run `uv sync --locked` to set up dependencies and `uv run streamlit run app.py` to launch the app locally.

## Verification & Testing

Run `uv run python -m unittest discover -s tests -v` after changes. For interface changes, also check the upload, calibration, digitizing, editing, and CSV download flow in the browser. Explain what was checked and any remaining limitation.

## Project Conventions

Keep calibration, dataset, image, and export calculations in `src/plot_digitizer/`; keep `app.py` focused on the interface. Preserve original-image pixel coordinates for clicks and marks. Do not commit local CSV downloads or the virtual environment.