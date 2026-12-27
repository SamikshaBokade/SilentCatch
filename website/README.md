# SilentCatch landing page

This folder contains a static HTML, CSS, and JavaScript landing page.

## Run it

From the SilentCatch repository root:

```powershell
python -m http.server 8000 --directory .
```

Open `http://localhost:8000/website/` in a browser.

The app link is set in `website/config.js`. It is currently
`http://localhost:8501`.

## Test the links

1. Start the Streamlit app with `streamlit run app.py`.
2. Open `http://localhost:8000/website/`.
3. Select **Open app**.
4. Confirm that the browser opens `http://localhost:8501`.
5. Select **GitHub**.
6. Confirm that the browser opens the SilentCatch GitHub repository.
7. Select **Help**.
8. Confirm that the browser opens `docs/USER_MANUAL.md`.

## Test fallback and mobile behavior

1. Block the Three.js CDN request in browser developer tools.
2. Reload the page.
3. Confirm that the code window and text remain readable.
4. Enable **Reduce motion** in the browser or operating system.
5. Confirm that the code window does not tilt and the 3D scene is static.
6. Narrow the browser to a phone width.
7. Confirm that the text, buttons, and code window remain readable.
