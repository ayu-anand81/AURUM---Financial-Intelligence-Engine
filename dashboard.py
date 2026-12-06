
# ─────────────────────────── HELPERS ──────────────────────────

@st.cache_data(ttl=60)
def _fetch_api_data(endpoint):
    """
    Fetch API data and cache successful responses for 60 seconds.
    Failed requests raise an exception and are not cached.
    """
    response = requests.get(
        f"{API_URL}/{endpoint}",
        timeout=60
    )
    response.raise_for_status()
    return response.json()


def get_api_data(endpoint):
    """
    Return API data. Failed requests return None without
    caching the failure, allowing the next rerun to retry.
    """
    try:
        return _fetch_api_data(endpoint)
    except (requests.RequestException, ValueError) as e:
        print(f"API request failed for {endpoint}: {e}")
        return None


def show(fig):
    """Render a Plotly chart; works across Streamlit versions."""
    try:
        st.plotly_chart(
            fig,
            width="stretch",
            config={"displayModeBar": False}
        )
    except TypeError:
        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )


def style_fig(fig, height=380, title=None):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Space Grotesk", color=TEXT, size=13),
        title=dict(
            text=title,
            font=dict(family="Fraunces", size=20, color=TEXT),
            x=0.02
        ) if title else None,
        margin=dict(l=20, r=20, t=60 if title else 20, b=20),
        hoverlabel=dict(
            bgcolor="#14141C",
            bordercolor=GOLD,
            font=dict(
                family="JetBrains Mono",
                color=TEXT
            )
        ),
        legend=dict(font=dict(color=MUTED)),
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        color=MUTED,
        linecolor="rgba(255,255,255,.08)"
    )

    fig.update_yaxes(
        gridcolor="rgba(255,255,255,.05)",
        zeroline=False,
        color=MUTED
    )

    return fig


def section(num, title):
    st.markdown(
        f'<div class="sec"><span class="num">{num}</span>'
        f'<h2>{title}</h2><span class="rule"></span></div>',
        unsafe_allow_html=True,
    )


def card(label, value, sub="", accent=GOLD, suffix="", off=False):
    cls = "card off" if off else "card"
    suffix_html = f"<small>{suffix}</small>" if suffix else ""

    return (
        f'<div class="{cls}" style="--accent:{accent}">'
        f'<div class="label">{label}</div>'
        f'<div class="value">{value}{suffix_html}</div>'
        f'<div class="sub">{sub}</div></div>'
    )
