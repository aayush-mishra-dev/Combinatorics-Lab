"""Names and colours used all over the app, kept in one place."""

APP_NAME = "Combinatorics Lab"
APP_ICON = "🎲"
TAGLINE = "Count anything. See why the answer is right."

# Palette: cool graph paper, navy ink, cobalt for anything you can press; the rest are tile colours
VIOLET = "#2F54C8"       # cobalt (old name kept so every tab picks it up)
COBALT = VIOLET
INDIGO = "#24418F"
TEAL = "#1F8A70"         # green
AMBER = "#E8A317"        # mustard
ROSE = "#E0482F"         # tomato
INK = "#1B2433"
MUTED = "#6B7686"
GRID = "#DFE5EC"

# Tile and chart colours, chosen to sit side by side and stay readable
SERIES = ["#2F54C8", "#E0482F", "#E8A317", "#1F8A70", "#7A3B69", "#3B8FCF", "#C2577B", "#6B7A2E"]
TILE_INK = {"#E8A317": "#1B2433"}       # dark letters on mustard, white on the rest


def tile_colour(ch):
    """Each letter always gets the same colour, everywhere in the app."""
    return SERIES[(ord(ch) - 65) % len(SERIES)]


PLOTLY_CONFIG = {"displayModeBar": False, "scrollZoom": False, "responsive": True}

FONT = "Atkinson Hyperlegible, Segoe UI, system-ui, sans-serif"
DISPLAY = "Bricolage Grotesque, Segoe UI, system-ui, sans-serif"


def base_layout(fig, height=380, **kw):
    """Common chart look: clean, transparent, same font everywhere."""
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=30, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, color=INK, size=13),
        hoverlabel=dict(font_family=FONT, bgcolor="white", bordercolor=GRID),
        dragmode=False,
        showlegend=False,
        **kw,
    )
    fig.update_xaxes(fixedrange=True, gridcolor=GRID, zeroline=False)
    fig.update_yaxes(fixedrange=True, gridcolor=GRID, zeroline=False)
    return fig


def play_button(fig, label="▶ Play", duration=300, transition=150, redraw=False, x=0, y=1.0):
    """Add a Play / Pause pair above the top-left of an animated chart."""
    fig.update_layout(updatemenus=[dict(
        type="buttons", direction="left", showactive=False, x=x, y=y, xanchor="left", yanchor="bottom",
        pad=dict(t=0, r=6), bgcolor="white", bordercolor=GRID, font=dict(size=13, family=FONT),
        buttons=[dict(label=label, method="animate",
                      args=[None, dict(frame=dict(duration=duration, redraw=redraw),
                                       transition=dict(duration=transition, easing="cubic-in-out"),
                                       fromcurrent=False, mode="immediate")]),
                 dict(label="Pause", method="animate",
                      args=[[None], dict(frame=dict(duration=0, redraw=False), transition=dict(duration=0), mode="immediate")])])])
    return fig


def label(fig, x, y, text, xshift=0, yshift=0, size=11, color=MUTED, bg="rgba(255,255,255,.92)", xanchor="center", bold=False):
    """A small text label with a background box, so it never blends into the lines under it."""
    fig.add_annotation(x=x, y=y, text=f"<b>{text}</b>" if bold else text, showarrow=False, xshift=xshift, yshift=yshift,
                       xanchor=xanchor, font=dict(size=size, color=color, family=FONT), bgcolor=bg, borderpad=2)
