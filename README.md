# Plot Digitizer

A single-page Streamlit app for extracting x-y data from a graph image.

## Run locally

From this project folder, run:

```powershell
uv sync
uv run streamlit run app.py
```

Open the local URL printed by Streamlit. Press Ctrl+C in the terminal to stop the app.

## Use the app

1. Upload a PNG, JPEG, GIF, or TIFF graph image. The first frame or page is used for GIF and TIFF files.
2. Choose a calibration method. **Axis intersection and references** uses three clicks: the intersection, a known x-axis point, then a known y-axis point. Enter the numeric axis values in the controls. **Known points anywhere** lets you click a point and save its known x/y values in the popup. Save at least three points spread across the graph, then select **Done calibrating**.
3. Choose a dataset and click its data points. Add and name more datasets as needed. Each dataset has its own color. **Undo last point** affects the selected dataset.
   Move the cursor over the graph to see a magnified bubble with a crosshair. Click when the crosshair is on the desired point. The **Cursor magnifier** switch above the graph turns the bubble on or off.
4. Enter x and y axis labels. Preview the selected dataset, then download either its CSV or one CSV containing all datasets.

The CSV places dataset names in the first row, axis labels in the second row, and x/y values below. For datasets of different lengths, unused cells are blank.
