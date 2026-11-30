"""Single-page Streamlit plot digitizer."""

from hashlib import sha256

from PIL import ImageDraw
import streamlit as st
from streamlit_image_coordinates import streamlit_image_coordinates

from plot_digitizer.core import pixel_to_value, points_csv, validate_calibration
from plot_digitizer.images import decode_plot_image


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
    st.session_state.points = []
    st.session_state.last_click_time = None

image = st.session_state.image
st.subheader("2. Set axis reference values")
st.write("Click the axis intersection, a known point on the x-axis, and a known point on the y-axis, in that order. Slightly rotated scans are supported.")

left, right = st.columns(2)
with left:
    x_scale = st.selectbox("X axis scale", ("Linear", "Logarithmic"))
    x_origin = st.number_input("X value at origin", value=0.0)
    x_reference_value = st.number_input("X value at x-axis reference", value=1.0)
with right:
    y_scale = st.selectbox("Y axis scale", ("Linear", "Logarithmic"))
    y_origin = st.number_input("Y value at origin", value=0.0)
    y_reference_value = st.number_input("Y value at y-axis reference", value=1.0)

if x_scale == "Logarithmic" or y_scale == "Logarithmic":
    st.caption("For each logarithmic axis, enter two positive values. Its midpoint represents the geometric mean, not the arithmetic mean.")

calibration = st.session_state.calibration
if st.button("Reset calibration and points"):
    calibration.clear()
    st.session_state.points.clear()
    st.rerun()

if len(calibration) < 3:
    st.info(f"Next click: {('origin', 'x-axis reference', 'y-axis reference')[len(calibration)]}.")
else:
    try:
        validate_calibration(
            calibration[0], calibration[1], calibration[2],
            (x_origin, x_reference_value), (y_origin, y_reference_value),
            x_scale, y_scale,
        )
    except ValueError as error:
        calibration_error = str(error)
        st.error(f"Calibration needs correction: {calibration_error}")
    else:
        calibration_error = None
        st.success("Calibration set. Click data points on the graph.")

display = image.copy()
draw = ImageDraw.Draw(display)
for index, point in enumerate(calibration):
    x, y = point
    draw.ellipse((x - 6, y - 6, x + 6, y + 6), fill="#e63946", outline="white", width=2)
    draw.text((x + 8, y - 10), ("O", "X", "Y")[index], fill="#e63946", stroke_width=2, stroke_fill="white")
for index, point in enumerate(st.session_state.points, start=1):
    x, y = point
    draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill="#1565c0", outline="white", width=2)
    draw.text((x + 7, y - 9), str(index), fill="#1565c0", stroke_width=2, stroke_fill="white")

click = streamlit_image_coordinates(display, key=f"plot_image_{image_id}")
if click is not None:
    click_time = click.get("unix_time")
    if click_time != st.session_state.last_click_time:
        st.session_state.last_click_time = click_time
        point = (int(click["x"]), int(click["y"]))
        if len(calibration) < 3:
            calibration.append(point)
            st.rerun()
        elif calibration_error is None:
            st.session_state.points.append(point)
            st.rerun()

if len(calibration) == 3 and calibration_error is None:
    st.subheader("3. Extracted points")
    try:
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
        st.error(str(error))
    else:
        st.dataframe([{"x": x, "y": y} for x, y in values], hide_index=True)
        st.download_button(
            "Download CSV",
            data=points_csv(values),
            file_name="digitized_points.csv",
            mime="text/csv",
            disabled=not values,
        )
