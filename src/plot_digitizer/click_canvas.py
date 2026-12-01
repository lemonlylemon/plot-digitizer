"""Image click component with a cursor magnifier and known-value editor."""

from base64 import b64encode
from io import BytesIO

from PIL import Image
import streamlit as st


HTML = """
<div class="plot-click-host">
  <img class="plot-click-image" alt="Clickable graph for calibration and digitizing" />
  <canvas class="plot-magnifier" width="160" height="160" hidden aria-hidden="true"></canvas>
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
.plot-click-host { position: relative; display: block; width: fit-content; max-width: 100%; overflow: visible; }
.plot-click-image { display: block; max-width: 100%; height: auto; cursor: crosshair; }
.plot-magnifier {
  position: fixed; z-index: 10000; width: 160px; height: 160px;
  border: 3px solid var(--st-primary-color, #357ae8); border-radius: 50%;
  background: white; box-shadow: 0 5px 18px #0005; pointer-events: none;
}
.plot-magnifier[hidden] { display: none; }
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
  const magnifier = host.querySelector('.plot-magnifier');
  const magnifierContext = magnifier.getContext('2d');
  const xInput = popup.elements.namedItem('x');
  const yInput = popup.elements.namedItem('y');
  const error = host.querySelector('.plot-click-error');
  image.src = data.image;
  let pending = null;

  function imagePoint(event) {
    const rect = image.getBoundingClientRect();
    return {
      rect,
      x: Math.max(0, Math.min(image.naturalWidth - 1,
        Math.round((event.clientX - rect.left) * image.naturalWidth / rect.width))),
      y: Math.max(0, Math.min(image.naturalHeight - 1,
        Math.round((event.clientY - rect.top) * image.naturalHeight / rect.height)))
    };
  }

  image.onmousemove = (event) => {
    if (!data.magnifier || !popup.hidden || !image.naturalWidth) {
      magnifier.hidden = true;
      return;
    }
    const { rect, x, y } = imagePoint(event);
    const size = magnifier.width;
    const sourceWidth = Math.min(image.naturalWidth, size * image.naturalWidth / rect.width / 4);
    const sourceHeight = Math.min(image.naturalHeight, size * image.naturalHeight / rect.height / 4);
    const sourceX = Math.max(0, Math.min(x - sourceWidth / 2, image.naturalWidth - sourceWidth));
    const sourceY = Math.max(0, Math.min(y - sourceHeight / 2, image.naturalHeight - sourceHeight));
    magnifierContext.fillStyle = 'white';
    magnifierContext.fillRect(0, 0, size, size);
    magnifierContext.imageSmoothingEnabled = false;
    magnifierContext.drawImage(image, sourceX, sourceY, sourceWidth, sourceHeight, 0, 0, size, size);
    const crossX = (x - sourceX) * size / sourceWidth;
    const crossY = (y - sourceY) * size / sourceHeight;
    magnifierContext.strokeStyle = '#ffffff';
    magnifierContext.lineWidth = 3;
    magnifierContext.beginPath();
    magnifierContext.moveTo(crossX - 8, crossY); magnifierContext.lineTo(crossX + 8, crossY);
    magnifierContext.moveTo(crossX, crossY - 8); magnifierContext.lineTo(crossX, crossY + 8);
    magnifierContext.stroke();
    magnifierContext.strokeStyle = '#111111';
    magnifierContext.lineWidth = 1;
    magnifierContext.stroke();
    magnifier.hidden = false;
    const bubbleWidth = magnifier.offsetWidth;
    const bubbleHeight = magnifier.offsetHeight;
    const bubbleX = event.clientX + 18 + bubbleWidth <= window.innerWidth
      ? event.clientX + 18 : event.clientX - bubbleWidth - 18;
    const bubbleY = event.clientY + 18 + bubbleHeight <= window.innerHeight
      ? event.clientY + 18 : event.clientY - bubbleHeight - 18;
    magnifier.style.left = Math.max(0, bubbleX) + 'px';
    magnifier.style.top = Math.max(0, bubbleY) + 'px';
  };
  image.onmouseleave = () => { magnifier.hidden = true; };

  image.onclick = (event) => {
    const { rect, x: imageX, y: imageY } = imagePoint(event);
    if (data.mode === 'axis') {
      setTriggerValue('point', { kind: 'axis', x: imageX, y: imageY });
      return;
    }
    if (data.mode === 'digitize') {
      setTriggerValue('point', { kind: 'data', x: imageX, y: imageY });
      return;
    }
    magnifier.hidden = true;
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
    image: Image.Image, *, mode: str, x_scale: str, y_scale: str,
    magnifier: bool, key: str,
) -> dict | None:
    """Return an axis, known-reference, or digitized-data click."""
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    image_url = "data:image/png;base64," + b64encode(buffer.getvalue()).decode("ascii")
    result = click_canvas(
        data={
            "image": image_url, "mode": mode, "xScale": x_scale,
            "yScale": y_scale, "magnifier": magnifier,
        },
        key=key,
        on_point_change=lambda: None,
    )
    return result.point
