# Plot Digitizer

A single-page Streamlit app for extracting x/y data from graph images. It supports rotated scans, linear or logarithmic axes, multiple datasets, editable coordinates, and CSV export.

## Run locally

Use Python 3.13 and [uv](https://docs.astral.sh/uv/). From the repository root:

```powershell
uv sync --locked
uv run streamlit run app.py
```

Open the local URL printed by Streamlit. Stop it with Ctrl+C. If the terminal remains on "Stopping," open a new terminal and run the command again. A full restart also clears old Python modules after code changes.

## Digitize a graph

1. Upload a PNG, JPEG, GIF, or TIFF image. For animated GIFs or multipage TIFFs, the app uses the first frame or page.
2. Choose **Axis references** and click the axis intersection, a point on the x-axis, then a point on the y-axis. Enter the graph values at those three positions. Alternatively, choose **Known points**, click at least three spread-out known points, enter each point's x/y values in its popup, and select **Done calibrating**. Select the scale of each axis separately.
3. Click the plotted data points. The cursor magnifier helps place each click; the numbered, colored marks identify saved points. Add and name datasets to separate curves. Select a dataset before adding, undoing, deleting, or editing its points.
4. In **Extracted points**, edit an x or y cell to move its corresponding numbered mark. The edited value must map inside the image. Enter axis labels, choose **Current dataset** or **All datasets**, and download the CSV.

The CSV has dataset names in its first row and the x/y axis labels in its second row. Each dataset gets a pair of columns; shorter datasets leave blank cells. The table's **Point** numbers match the marks on the graph but are not CSV columns.

**Calibration tip:** Graph value and image position must match. For example, if the y-axis crosses the month axis halfway before January, that crossing represents about `x = 0.5` when January is `1`, even if December is `12`. Click tick positions precisely. For logarithmic axes, enter positive reference values.

Points and calibration are kept in the current browser session. Download your CSV before closing the page or reloading the app.

## Check before deployment

From the repository root:

```powershell
uv sync --locked
uv run python -m unittest discover -s tests -v
uv run streamlit run app.py
```

Confirm that the app opens, upload a reference graph, calibrate it, collect and edit points in two datasets, and download both CSV choices. Check that the files contain the axis labels and expected coordinates. The automated tests include an app startup check; the browser check covers actual clicking and downloading.

## Deploy to Streamlit Community Cloud

1. Commit and push `app.py`, `pyproject.toml`, `uv.lock`, `.python-version`, `src/plot_digitizer/`, and this README to your GitHub repository. The local `.venv` and downloaded CSVs are not needed.
2. In [Streamlit Community Cloud](https://share.streamlit.io/), create an app using your repository and branch. Set the main file path to `app.py`.
3. In **Advanced settings**, select **Python 3.13** to match `.python-version` and `pyproject.toml`. Community Cloud uses the tracked `uv.lock` for dependencies. Deploy the app.
4. Open the public app URL in a fresh browser session and repeat the upload-to-export check. If deployment fails, inspect the app's Cloud logs for the build or startup error.
5. Put the working `*.streamlit.app` URL in your LEARN submission comment, as required by the project rubric. Verify the URL remains accessible after submission.

Do not put credentials in the repository. If Streamlit secrets are ever needed, configure them in the Cloud app settings; `.streamlit/secrets.toml` is ignored by Git.

Deployment references: [Community Cloud dependencies](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies) and [deployment steps](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).
