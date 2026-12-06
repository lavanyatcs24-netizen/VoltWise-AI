import streamlit as st


def build_navigation(page_definitions):
    """Build the sole native Streamlit navigation from ordered page definitions."""
    pages = [
        st.Page(
            render_function,
            title=title,
            url_path=url_path,
            icon=icon,
            default=index == 0,
        )
        for index, (title, url_path, icon, render_function) in enumerate(page_definitions)
    ]
    page = st.navigation({"VOLTWISE AI": pages}, position="sidebar")

    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-note">
                <span class="live-dot"></span> BATTERY INTELLIGENCE
                <div class="sidebar-note-sub">Data provenance stays visible across the workspace.</div>
            </div>
            <div class="sidebar-footer">VOLTWISE AI · Engineering analytics workspace</div>
            """,
            unsafe_allow_html=True,
        )
    return page
