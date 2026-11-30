# Plot digitizer workflow

Implement this NE111 project one feature at a time. After each feature, test it, explain what it does, list changed files, and suggest the commit message. Stop for the student's review and commit before starting the next feature. The student makes all commits.

1. Minimum working app: image upload, three-click calibration, one dataset, point marks, and basic CSV. Commit: `feat: add minimum working plot digitizer`.
2. Rotated-scan calibration and independent linear/log axes. Commit: `feat: support rotated and logarithmic plot calibration`.
3. PNG, JPEG, GIF, and TIFF color/grayscale support. Commit: `feat: support required image formats`.
4. Multiple named datasets, colors, undo, and deletion. Commit: `feat: add multiple datasets and point editing`.
5. Axis labels, results preview, and the handout's wide multi-dataset CSV. Commit: `feat: export labeled multi-dataset CSV`.
6. Single-page layout and workflow polish. Commit: `feat: polish digitizing workflow and layout`.
7. Bonus zoom with original-image coordinates. Commit: `feat: add precision zoom for point selection`.
8. Bonus editable data table with synchronized image marks. Commit: `feat: sync editable data table with plot marks`.
9. Deployment checks and documentation. Commit: `docs: add deployment and usage instructions`.

Use `app.py` as the only Streamlit page and `src/plot_digitizer/` for reusable logic. Preserve a working upload-to-export workflow at each checkpoint. Ask the student to perform account-only deployment and LEARN submission steps when reached.
