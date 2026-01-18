import streamlit as st
from imageio.v2 import imread
from seam_carver import SeamCarver

st.set_page_config(page_title="Seam Carver — Image Resizing", layout="wide")

# ── Header ────────────────────────────────────────────────────────────────
st.title("Image Resizing")
st.markdown("**Seam Carving** via Shortest Path on a Directed Acyclic Graph (DAG)")

# ── Upload & Controls ─────────────────────────────────────────────────────
col_ctrl1, col_ctrl2, col_ctrl3, col_ctrl4 = st.columns([2, 1, 1, 1])
with col_ctrl1:
    uploaded_file = st.file_uploader(
        "Upload your image (JPG / PNG)",
        type=["jpg", "jpeg", "png"],
        help="Portrait or landscape images are supported."
    )

if uploaded_file is not None:
    original = imread(uploaded_file)
    orig_h, orig_w = original.shape[:2]

    with col_ctrl2:
        max_remove = max(10, orig_w - 10)
        pixels_to_remove = st.number_input(
            "Pixels to remove (width)",
            min_value=10,
            max_value=max_remove,
            value=min(50, max_remove),
            step=10,
            help="Number of vertical seams to carve out."
        )

    with col_ctrl3:
        show_intermediates = st.checkbox(
            "Show intermediate results (every 10 seams)",
            value=False,
            help="Display steps during carving (slower for large k)"
        )

    with col_ctrl4:
        st.markdown("<br>", unsafe_allow_html=True)  # vertical spacing
        run_button = st.button("Resize Image", type="primary", use_container_width=True)

    # ── Processing ────────────────────────────────────────────────────────
    if run_button:
        with st.spinner(f"Carving {pixels_to_remove} seams..."):
            carver = SeamCarver(original.copy())

            steps = pixels_to_remove // 10
            intermediates = []

            progress_bar = st.progress(0)
            status_text = st.empty()

            total_seams = pixels_to_remove
            seams_done = 0

            def update_progress():
                global seams_done
                seams_done += 1
                progress_bar.progress(seams_done / total_seams)
                status_text.text(f"Seams removed: {seams_done} / {total_seams}")

            if show_intermediates:
                for step in range(1, steps + 1):
                    for _ in range(10):
                        carver.carve_column()
                        update_progress()
                    intermediates.append((step * 10, carver.get_current_image()))
            else:
                for _ in range(pixels_to_remove):
                    carver.carve_column()
                    update_progress()

            final_img = carver.get_current_image()
            final_h, final_w = final_img.shape[:2]

            st.success("Carving complete!")

        # ── Main Result Section ───────────────────────────────────────────
        st.markdown("---")
        st.subheader("Result")

        compare_col1, compare_col2 = st.columns(2, gap="medium")

        with compare_col1:
            with st.container(border=True):
                st.markdown(f"**Original**")
                st.caption(f"{orig_w} × {orig_h} pixels")
                st.image(original, use_container_width=True)

        with compare_col2:
            with st.container(border=True):
                st.markdown(f"**After removing {pixels_to_remove} pixels**")
                st.caption(f"{final_w} × {final_h} pixels")
                st.image(final_img, use_container_width=True)

        # ── Intermediate Steps ───────────────────────────────────
        if show_intermediates and intermediates:
            st.markdown("---")
            st.subheader("Carving Progress (every 10 seams)")

            # Responsive grid — max 5 columns
            n_steps = len(intermediates)
            cols = st.columns(min(5, n_steps))

            for idx, (removed, img) in enumerate(intermediates):
                with cols[idx % 5]:
                    st.image(img, caption=f"−{removed}", use_container_width=True)

            # Show final in last position if needed
            if n_steps % 5 != 0:
                with cols[n_steps % 5]:
                    st.image(final_img, caption=f"−{pixels_to_remove} (final)", use_container_width=True)
