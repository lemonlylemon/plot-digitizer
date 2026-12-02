"""Single-page Streamlit plot digitizer."""

from hashlib import sha256
from html import escape

import pandas as pd
from PIL import ImageDraw
import streamlit as st

from plot_digitizer.click_canvas import show_click_canvas
from plot_digitizer.core import pixel_to_value, validate_calibration, value_to_pixel
from plot_digitizer.datasets import DigitizedPoint, dataset_name_available, make_dataset, wide_csv
from plot_digitizer.editing import edited_points
from plot_digitizer.images import decode_plot_image
from plot_digitizer.known_points import fit_known_points


st.set_page_config(page_title="Plot Digitizer", layout="wide")
st.title("Plot Digitizer")
st.caption("Turn a graph image into x-y data: upload, calibrate, click points, and export.")

uploaded = st.file_uploader("1. Upload a graph", type=["png", "jpg", "jpeg", "gif", "tif", "tiff"])
if uploaded is None:
    st.info("Start with a PNG, JPEG, GIF, or TIFF graph. Then choose a calibration method, click data points, and download the CSV.")
    st.stop()

image_bytes = uploaded.getvalue()
image_id = sha256(image_bytes).hexdigest()
if st.session_state.get("image_id") != image_id:
    try:
        image = decode_plot_image(image_bytes)
    except ValueError as error:
        st.error(str(error))
        st.stop()
    st.session_state.image_id = image_id
    st.session_state.image = image
    st.session_state.calibration = []
    st.session_state.known_references = []
    st.session_state.known_digitizing = False
    st.session_state.datasets = [make_dataset(1, "Dataset 1")]
    st.session_state.active_dataset_id = 1
    st.session_state.next_dataset_id = 2
    st.session_state.axis_x_label = "x"
    st.session_state.axis_y_label = "y"
    st.session_state.magnifier_enabled = True
    st.session_state.editor_version = 0

if "datasets" not in st.session_state:
    st.session_state.datasets = [make_dataset(1, "Dataset 1")]
    st.session_state.active_dataset_id = 1
    st.session_state.next_dataset_id = 2
st.session_state.setdefault("axis_x_label", "x")
st.session_state.setdefault("axis_y_label", "y")
st.session_state.setdefault("magnifier_enabled", True)
st.session_state.setdefault("editor_version", 0)
st.session_state.setdefault("edit_error", None)

# Keep points from an already-open Streamlit session after a code reload.
for dataset in st.session_state.datasets:
    dataset.points = [
        point if isinstance(point, DigitizedPoint) else DigitizedPoint(point)
        for point in dataset.points
    ]

image = st.session_state.image
plot_col, controls_col, dataset_col = st.columns([3, 1.7, 2], gap="medium")
plot_col.subheader("Graph")
plot_col.caption(f"{uploaded.name} · {image.width} × {image.height} pixels")
magnifier_enabled = plot_col.toggle("Cursor magnifier", key="magnifier_enabled")
plot_col.caption("Move over the graph to inspect a point at 4x, then click to select it.")
controls_col.subheader("2. Calibrate the graph")
next_step = controls_col.empty()


def clear_all_dataset_points() -> None:
    for dataset in st.session_state.datasets:
        dataset.points.clear()
    st.session_state.editor_version += 1


def method_changed() -> None:
    clear_all_dataset_points()
    st.session_state.known_digitizing = False


method = controls_col.radio(
    "Calibration method",
    ("Axis intersection and references", "Known points anywhere"),
    format_func=lambda choice: "Axis references" if choice == "Axis intersection and references" else "Known points",
    horizontal=True,
    key="calibration_method",
    on_change=method_changed,
)

left, right = controls_col.columns(2)
with left:
    x_scale = st.selectbox("X axis scale", ("Linear", "Logarithmic"))
    x_label = st.text_input("X axis label", key="axis_x_label")
with right:
    y_scale = st.selectbox("Y axis scale", ("Linear", "Logarithmic"))
    y_label = st.text_input("Y axis label", key="axis_y_label")

if x_scale == "Logarithmic" or y_scale == "Logarithmic":
    controls_col.caption("For each logarithmic axis, enter two positive values. Its midpoint represents the geometric mean, not the arithmetic mean.")

calibration = st.session_state.calibration
known_references = st.session_state.known_references
known_fit = None
can_digitize = False
if method == "Axis intersection and references":
    controls_col.write("Click the axis intersection, a known point on the x-axis, and a known point on the y-axis, in that order. Slightly rotated scans are supported.")
    with left:
        x_origin = st.number_input("X value at origin", value=0.0)
        x_reference_value = st.number_input("X value at x-axis reference", value=1.0)
    with right:
        y_origin = st.number_input("Y value at origin", value=0.0)
        y_reference_value = st.number_input("Y value at y-axis reference", value=1.0)

    if controls_col.button("Reset calibration and points"):
        calibration.clear()
        clear_all_dataset_points()
        st.rerun()

    if len(calibration) < 3:
        controls_col.info(f"Next click: {('origin', 'x-axis reference', 'y-axis reference')[len(calibration)]}.")
    else:
        try:
            validate_calibration(
                calibration[0], calibration[1], calibration[2],
                (x_origin, x_reference_value), (y_origin, y_reference_value),
                x_scale, y_scale,
            )
        except ValueError as error:
            controls_col.error(f"Calibration needs correction: {error}")
        else:
            can_digitize = True
            controls_col.success("Calibration set. Click data points on the graph.")
else:
    controls_col.write("Click a known point on the graph. Enter its x and y values in the popup beside your click, then save. Use at least three points spread across the graph.")

    if known_references:
        controls_col.dataframe(
            [{"Point": index, "Pixel x": pixel[0], "Pixel y": pixel[1], "Known x": x, "Known y": y}
             for index, (pixel, x, y) in enumerate(known_references, start=1)],
            hide_index=True,
        )
    remove, clear = controls_col.columns(2)
    with remove:
        if st.button("Remove last known point", disabled=not known_references):
            known_references.pop()
            st.session_state.known_digitizing = False
            st.rerun()
    with clear:
        if st.button("Clear known points and data", disabled=not known_references and all(not d.points for d in st.session_state.datasets)):
            known_references.clear()
            st.session_state.known_digitizing = False
            clear_all_dataset_points()
            st.rerun()

    try:
        known_fit = fit_known_points(known_references, x_scale, y_scale)
    except ValueError as error:
        controls_col.info(str(error))
    else:
        can_digitize = True
        controls_col.success("Calibration ready. Add more known points or finish calibration to digitize data.")
        if len(known_references) > 3:
            controls_col.caption(f"Mean calibration mismatch: {known_fit.mean_error:.4g} in fitted axis units.")
    if st.session_state.known_digitizing:
        if controls_col.button("Add more known points"):
            st.session_state.known_digitizing = False
            st.rerun()
        controls_col.caption("Digitizing: click data points on the graph.")
    elif controls_col.button("Done calibrating - digitize data", disabled=not can_digitize):
        st.session_state.known_digitizing = True
        st.rerun()

if not can_digitize:
    next_step.info("Next: finish calibration before collecting data points.")
elif method == "Known points anywhere" and not st.session_state.known_digitizing:
    next_step.info("Next: add more known points or select Done calibrating.")
else:
    next_step.info("Next: choose a dataset and click its points on the graph.")

dataset_col.subheader("3. Datasets")
datasets = st.session_state.datasets
dataset_ids = [dataset.id for dataset in datasets]
if st.session_state.get("active_dataset_id") not in dataset_ids:
    st.session_state.active_dataset_id = dataset_ids[0]


def add_dataset(name_key: str) -> None:
    name = st.session_state[name_key].strip()
    if not dataset_name_available(st.session_state.datasets, name):
        st.session_state.dataset_error = "Enter a unique, nonempty dataset name."
        return
    dataset_id = st.session_state.next_dataset_id
    st.session_state.datasets.append(make_dataset(dataset_id, name))
    st.session_state.active_dataset_id = dataset_id
    st.session_state.next_dataset_id += 1
    st.session_state.dataset_error = None


def delete_dataset(dataset_id: int) -> None:
    if len(st.session_state.datasets) < 2:
        return
    st.session_state.datasets = [dataset for dataset in st.session_state.datasets if dataset.id != dataset_id]
    st.session_state.active_dataset_id = st.session_state.datasets[0].id


def undo_dataset_point(dataset_id: int) -> None:
    dataset = next((item for item in st.session_state.datasets if item.id == dataset_id), None)
    if dataset is not None and dataset.points:
        dataset.points.pop()
        st.session_state.editor_version += 1


def rename_dataset(dataset_id: int, name_key: str) -> None:
    name = st.session_state[name_key].strip()
    current = next((item for item in st.session_state.datasets if item.id == dataset_id), None)
    if current is None:
        st.session_state.dataset_error = "That dataset is no longer available. Select a dataset and try again."
        return
    if not dataset_name_available(st.session_state.datasets, name, except_id=dataset_id):
        st.session_state.dataset_error = "Enter a unique, nonempty dataset name."
        return
    current.name = name
    st.session_state.dataset_error = None


selected_id = dataset_col.selectbox(
    "Active dataset for new points",
    dataset_ids,
    format_func=lambda dataset_id: next(
        (dataset.name for dataset in datasets if dataset.id == dataset_id),
        "Unavailable dataset",
    ),
    key="active_dataset_id",
)
active = next(dataset for dataset in datasets if dataset.id == selected_id)
dataset_col.caption(f"{len(active.points)} points in {active.name}.")
legend = " ".join(
    f'<span style="white-space:nowrap;margin-right:10px"><span style="color:{dataset.color}">&#9679;</span> {escape(dataset.name)}</span>'
    for dataset in datasets
)
dataset_col.markdown(legend, unsafe_allow_html=True)
dataset_col.caption("Red marks show calibration; colored marks show data points.")

undo_col, delete_col = dataset_col.columns(2)
with undo_col:
    st.button("Undo last point", disabled=not active.points, on_click=undo_dataset_point, args=(active.id,))
with delete_col:
    st.button("Delete dataset", disabled=len(datasets) == 1, on_click=delete_dataset, args=(active.id,))

with dataset_col.expander("Add or rename datasets"):
    new_name_key = f"new_dataset_name_{st.session_state.next_dataset_id}"
    with st.form("add_dataset_form"):
        st.text_input("New dataset name", value=f"Dataset {st.session_state.next_dataset_id}", key=new_name_key)
        st.form_submit_button("Add dataset", on_click=add_dataset, args=(new_name_key,))
    rename_key = f"rename_dataset_{active.id}"
    with st.form(f"rename_dataset_form_{active.id}"):
        st.text_input("Selected dataset name", value=active.name, key=rename_key)
        st.form_submit_button("Save name", on_click=rename_dataset, args=(active.id, rename_key))
if st.session_state.get("dataset_error"):
    dataset_col.error(st.session_state.dataset_error)

if can_digitize:
    if method == "Known points anywhere":
        to_pixel = known_fit.pixel_at
    else:
        def to_pixel(value: tuple[float, float]) -> tuple[int, int]:
            return value_to_pixel(
                value, calibration[0], calibration[1], calibration[2],
                (x_origin, x_reference_value), (y_origin, y_reference_value),
                x_scale, y_scale,
            )

    # An edited value stays attached to its mark if calibration is adjusted later.
    for dataset in datasets:
        for point in dataset.points:
            if point.edited_value is not None:
                try:
                    relocated = to_pixel(point.edited_value)
                    if 0 <= relocated[0] < image.width and 0 <= relocated[1] < image.height:
                        point.pixel = relocated
                except ValueError:
                    pass

display = image.copy()
draw = ImageDraw.Draw(display)
for index, point in enumerate(calibration if method == "Axis intersection and references" else []):
    x, y = point
    draw.ellipse((x - 6, y - 6, x + 6, y + 6), fill="#e63946", outline="white", width=2)
    draw.text((x + 8, y - 10), ("O", "X", "Y")[index], fill="#e63946", stroke_width=2, stroke_fill="white")
for index, (point, _, _) in enumerate(known_references if method == "Known points anywhere" else [], start=1):
    x, y = point
    draw.ellipse((x - 6, y - 6, x + 6, y + 6), fill="#e63946", outline="white", width=2)
    draw.text((x + 8, y - 10), f"R{index}", fill="#e63946", stroke_width=2, stroke_fill="white")
for dataset in datasets:
    for index, point in enumerate(dataset.points, start=1):
        x, y = point.pixel
        draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill=dataset.color, outline="white", width=2)
        draw.text((x + 7, y - 9), str(index), fill=dataset.color, stroke_width=2, stroke_fill="white")

if method == "Axis intersection and references":
    click_mode = "axis" if len(calibration) < 3 else "digitize"
else:
    click_mode = "digitize" if st.session_state.known_digitizing else "calibrate"
with plot_col:
    event = show_click_canvas(
        display,
        mode=click_mode,
        x_scale=x_scale,
        y_scale=y_scale,
        magnifier=magnifier_enabled,
        key=f"plot_click_{image_id}_{method}",
    )
if event is not None:
    point = (int(event["x"]), int(event["y"]))
    if method == "Axis intersection and references" and event["kind"] == "axis" and len(calibration) < 3:
        calibration.append(point)
        st.rerun()
    elif method == "Known points anywhere" and event["kind"] == "known" and not st.session_state.known_digitizing:
        known_references.append((point, float(event["xValue"]), float(event["yValue"])))
        st.rerun()
    elif event["kind"] == "data" and can_digitize and (
        method == "Axis intersection and references" or st.session_state.known_digitizing
    ):
        active.points.append(DigitizedPoint(point))
        st.session_state.editor_version += 1
        st.rerun()

if can_digitize:
    dataset_col.subheader("4. Extracted points")
    try:
        export_datasets = []
        selected_values = []
        for dataset in datasets:
            dataset_values = []
            for point in dataset.points:
                if point.edited_value is not None:
                    value = point.edited_value
                elif method == "Known points anywhere":
                    value = known_fit.value_at(point.pixel)
                else:
                    value = pixel_to_value(
                        point.pixel,
                        calibration[0], calibration[1], calibration[2],
                        (x_origin, x_reference_value), (y_origin, y_reference_value),
                        x_scale, y_scale,
                    )
                dataset_values.append(value)
                if dataset.id == active.id:
                    selected_values.append(value)
            export_datasets.append((dataset.name, dataset_values))
    except ValueError as error:
        dataset_col.error(str(error))
    else:
        dataset_col.caption(f"Showing points from {active.name}.")
        dataset_col.caption("Edit x or y below to move that numbered point on the graph. Values must map inside the image.")
        if st.session_state.edit_error:
            dataset_col.error(st.session_state.edit_error)
        if selected_values:
            preview = pd.DataFrame(
                selected_values,
                columns=["x", "y"],
                index=range(1, len(selected_values) + 1),
            )
            preview.index.name = "Point"
            edited = dataset_col.data_editor(
                preview,
                num_rows="fixed",
                disabled=["_index"],
                column_config={
                    "_index": st.column_config.NumberColumn(
                        "Point", width=55, help="Point number shown on the graph"
                    ),
                    "x": st.column_config.NumberColumn(x_label or "x", format="%.6g"),
                    "y": st.column_config.NumberColumn(y_label or "y", format="%.6g"),
                },
                height=220,
                key=f"point_editor_{image_id}_{active.id}_{st.session_state.editor_version}",
            )
            entries = [tuple(row) for row in edited[["x", "y"]].itertuples(index=False, name=None)]
            if entries != selected_values:
                try:
                    active.points = edited_points(
                        active.points, selected_values, entries, to_pixel, image.size
                    )
                except ValueError as error:
                    st.session_state.edit_error = str(error)
                else:
                    st.session_state.edit_error = None
                st.session_state.editor_version += 1
                st.rerun()
        else:
            dataset_col.info("No points in this dataset yet. Click the graph to add one.")
        export_scope = dataset_col.radio(
            "CSV export",
            ("Current dataset", "All datasets"),
            horizontal=True,
        )
        selected_only = export_scope == "Current dataset"
        chosen_datasets = [(active.name, selected_values)] if selected_only else export_datasets
        if not x_label.strip() or not y_label.strip():
            dataset_col.warning("Enter both axis labels before exporting.")
        dataset_col.download_button(
            "Download CSV",
            data=wide_csv(chosen_datasets, x_label.strip(), y_label.strip()),
            file_name=(f"digitized_dataset_{active.id}.csv" if selected_only else "digitized_all_datasets.csv"),
            mime="text/csv",
            disabled=not (selected_values if selected_only else any(values for _, values in export_datasets))
            or not x_label.strip() or not y_label.strip(),
        )
