"""Image click component with an on-image known-value editor."""

from base64 import b64encode
from io import BytesIO

from PIL import Image
import streamlit as st


HTML = """
<div class="plot-click-host">
  <img class="plot-click-image" alt="Clickable graph for calibration and digitizing" />
  <form class="plot-click-popup" hidden>
    <strong>Known graph point</strong>
    <label>X value <input name="x" type="number" step="any" required /></label>
    <label>Y value <input name="y" type="number" step="any" required /></label>
    <p class="plot-click-error" role="alert"></p>
    <div class="plot-click-actions">
      <button type="button" class="plot-click-cancel">Cancel</button>
      <button type="submit">Save point</button>
    </div>
  </form>
</div>
"""

CSS = """
.plot-click-host { position: relative; display: block; width: fit-content; max-width: 100%; }
.plot-click-image { display: block; max-width: 100%; height: auto; cursor: crosshair; }
.plot-click-popup {
  position: absolute; z-index: 10; width: 210px; box-sizing: border-box;
  padding: 12px; border: 1px solid #adb5bd; border-radius: 8px;
  background: var(--st-background-color, white); color: var(--st-text-color, #222);
  box-shadow: 0 6px 20px #0003; font: 14px sans-serif;
}
.plot-click-popup[hidden] { display: none; }
.plot-click-popup strong { display: block; margin-bottom: 8px; }
.plot-click-popup label { display: block; margin: 6px 0; }
.plot-click-popup input { box-sizing: border-box; width: 100%; padding: 5px; }
.plot-click-error { color: #b42318; margin: 4px 0; min-height: 1em; }
.plot-click-actions { display: flex; gap: 8px; justify-content: flex-end; }
.plot-click-actions button { cursor: pointer; padding: 5px 8px; }
"""

JS = """
export default function({ parentElement, data, setTriggerValue }) {
  const host = parentElement.querySelector('.plot-click-host');
  const image = host.querySelector('.plot-click-image');
  const popup = host.querySelector('.plot-click-popup');
  const xInput = popup.elements.namedItem('x');
  const yInput = popup.elements.namedItem('y');
  const error = host.querySelector('.plot-click-error');
  image.src = data.image;
  let pending = null;

  image.onclick = (event) => {
    const rect = image.getBoundingClientRect();
    const imageX = Math.max(0, Math.min(image.naturalWidth - 1,
      Math.round((event.clientX - rect.left) * image.naturalWidth / rect.width)));
    const imageY = Math.max(0, Math.min(image.naturalHeight - 1,
      Math.round((event.clientY - rect.top) * image.naturalHeight / rect.height)));
    if (data.mode === 'digitize') {
      setTriggerValue('point', { kind: 'data', x: imageX, y: imageY });
      return;
    }
    pending = { x: imageX, y: imageY };
    xInput.value = '';
    yInput.value = '';
    error.textContent = '';
    popup.hidden = false;
    const clickX = event.clientX - rect.left;
    const clickY = event.clientY - rect.top;
    popup.style.left = Math.max(0, Math.min(clickX + 10, rect.width - popup.offsetWidth)) + 'px';
    popup.style.top = Math.max(0, Math.min(clickY + 10, rect.height - popup.offsetHeight)) + 'px';
    xInput.focus();
  };

  host.querySelector('.plot-click-cancel').onclick = () => {
    popup.hidden = true;
    pending = null;
  };
  popup.onsubmit = (event) => {
    event.preventDefault();
    if (!pending) return;
    const x = Number(xInput.value);
    const y = Number(yInput.value);
    if (!xInput.value || !yInput.value || !Number.isFinite(x) || !Number.isFinite(y)) {
      error.textContent = 'Enter both x and y values.';
      return;
    }
    if ((data.xScale === 'Logarithmic' && x <= 0) ||
        (data.yScale === 'Logarithmic' && y <= 0)) {
      error.textContent = 'Logarithmic axis values must be positive.';
      return;
    }
    setTriggerValue('point', { kind: 'known', x: pending.x, y: pending.y,
      xValue: x, yValue: y });
    popup.hidden = true;
    pending = null;
  };
}
"""


click_canvas = st.components.v2.component(
    "plot_digitizer.click_canvas", html=HTML, css=CSS, js=JS
)


def show_click_canvas(
    image: Image.Image, *, mode: str, x_scale: str, y_scale: str, key: str
) -> dict | None:
    """Return a saved known point or a digitized data click."""
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    image_url = "data:image/png;base64," + b64encode(buffer.getvalue()).decode("ascii")
    result = click_canvas(
        data={"image": image_url, "mode": mode, "xScale": x_scale, "yScale": y_scale},
        key=key,
        on_point_change=lambda: None,
    )
    return result.point
