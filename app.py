"""Single-page Streamlit plot digitizer."""

from hashlib import sha256

from PIL import ImageDraw
import streamlit as st
from streamlit_image_coordinates import streamlit_image_coordinates

from plot_digitizer.click_canvas import show_click_canvas
from plot_digitizer.core import pixel_to_value, points_csv, validate_calibration
from plot_digitizer.images import decode_plot_image
from plot_digitizer.known_points import fit_known_points


st.set_page_config(page_title="Plot Digitizer", layout="wide")
st.title("Plot Digitizer")
st.caption("Upload a graph, mark its axes, then click points to extract their values.")

uploaded = st.file_uploader("1. Upload a plot image", type=["png", "jpg", "jpeg", "gif", "tif", "tiff"])
if uploaded is None:
    st.info("Upload a PNG, JPEG, GIF, or TIFF image to begin.")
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
    st.session_state.points = []
    st.session_state.last_click_time = None

image = st.session_state.image
plot_col, controls_col = st.columns([3, 2], gap="large")
plot_col.subheader("Graph")
controls_col.subheader("2. Calibrate the graph")


def method_changed() -> None:
    st.session_state.points = []
    st.session_state.known_digitizing = False


method = controls_col.radio(
    "Calibration method",
    ("Axis intersection and references", "Known points anywhere"),
    horizontal=True,
    key="calibration_method",
    on_change=method_changed,
)

left, right = controls_col.columns(2)
with left:
    x_scale = st.selectbox("X axis scale", ("Linear", "Logarithmic"))
with right:
    y_scale = st.selectbox("Y axis scale", ("Linear", "Logarithmic"))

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
        st.session_state.points.clear()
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
        if st.button("Clear known points and data", disabled=not known_references and not st.session_state.points):
            known_references.clear()
            st.session_state.known_digitizing = False
            st.session_state.points.clear()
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
for index, point in enumerate(st.session_state.points, start=1):
    x, y = point
    draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill="#1565c0", outline="white", width=2)
    draw.text((x + 7, y - 9), str(index), fill="#1565c0", stroke_width=2, stroke_fill="white")

if method == "Axis intersection and references":
    with plot_col:
        click = streamlit_image_coordinates(display, key=f"plot_image_{image_id}")
    if click is not None:
        click_time = click.get("unix_time")
        if click_time != st.session_state.last_click_time:
            st.session_state.last_click_time = click_time
            point = (int(click["x"]), int(click["y"]))
            if len(calibration) < 3:
                calibration.append(point)
                st.rerun()
            elif can_digitize:
                st.session_state.points.append(point)
                st.rerun()
else:
    with plot_col:
        event = show_click_canvas(
            display,
            mode="digitize" if st.session_state.known_digitizing else "calibrate",
            x_scale=x_scale,
            y_scale=y_scale,
            key=f"known_point_canvas_{image_id}",
        )
    if event is not None:
        point = (int(event["x"]), int(event["y"]))
        if event["kind"] == "known" and not st.session_state.known_digitizing:
            known_references.append((point, float(event["xValue"]), float(event["yValue"])))
            st.rerun()
        elif event["kind"] == "data" and st.session_state.known_digitizing and can_digitize:
            st.session_state.points.append(point)
            st.rerun()

if can_digitize:
    controls_col.subheader("3. Extracted points")
    try:
        if method == "Known points anywhere":
            values = [known_fit.value_at(point) for point in st.session_state.points]
        else:
            values = [
                pixel_to_value(
                    point,
                    calibration[0], calibration[1], calibration[2],
                    (x_origin, x_reference_value), (y_origin, y_reference_value),
                    x_scale, y_scale,
                )
                for point in st.session_state.points
            ]
    except ValueError as error:
        controls_col.error(str(error))
    else:
        controls_col.dataframe([{"x": x, "y": y} for x, y in values], hide_index=True)
        controls_col.download_button(
            "Download CSV",
            data=points_csv(values),
            file_name="digitized_points.csv",
            mime="text/csv",
            disabled=not values,
        )
