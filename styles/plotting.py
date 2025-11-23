#styles/plotting.py
def style_plot(fig):
    """Apply consistent styling to Plotly figures"""
    fig.update_layout(
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(color="black", size=16, family="Arial", weight="bold"),
        title_font=dict(color="black", size=20, family="Arial", weight="bold"),
        legend=dict(font=dict(size=14, color="black"), bgcolor="white", bordercolor="black", borderwidth=1),
        xaxis=dict(
            title_font=dict(size=16, color="black", family="Arial", weight="bold"),
            tickfont=dict(size=14, color="black", family="Arial", weight="bold"),
            showgrid=False
        ),
        yaxis=dict(
            title_font=dict(size=16, color="black", family="Arial", weight="bold"),
            tickfont=dict(size=14, color="black", family="Arial", weight="bold"),
            showgrid=False
        )
    )
    return fig
