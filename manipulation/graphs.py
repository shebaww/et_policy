import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import MultipleLocator
from paths import RESULTS, ETH_CSV, ETH_INF_CSV, ETH_FX_CSV
from . import analysis
import pandas as pd


class Illustrate:
    TENOR_COLORS = {"28 DAYS": "#9467bd", "91 DAYS": "#1f77b4", "182 DAYS": "#ff7f0e", "364 DAYS": "#2ca02c"}
    TENOR_LS = {"28 DAYS": ":", "91 DAYS": "-", "182 DAYS": "--", "364 DAYS": "-."}
    TENORS = ["28 DAYS", "91 DAYS", "182 DAYS", "364 DAYS"]

    def __init__(self):
        self.Calc = analysis.Calc()
        self.master_inflation = pd.read_csv(ETH_INF_CSV, parse_dates=["date"])
        self.master_fx = pd.read_csv(ETH_FX_CSV, parse_dates=["date"])
        self.df = pd.read_csv(ETH_CSV)
        self.df["Issue Date"] = pd.to_datetime(self.df["Issue Date"], errors="coerce")
        self.df.sort_values("Issue Date", inplace=True)
        self.df.reset_index(drop=True, inplace=True)

        self.eth_tenors = {
            tenor: self.df.loc[(self.df["Tenor"] == tenor) & (self.df["Country"] == "Ethiopia")]
            for tenor in self.TENORS
        }

    def run(self):
        self.nominal_yield()
        self.yield_spread()
        self.local_real_yield()
        self.real_yield_fx()
        self.annualized_inflation()
        self.annualized_fx_rate()

    @staticmethod
    def _style_axes(ax, ylabel):
        ax.grid(True, which="major", axis="y", alpha=0.25, linewidth=0.6)
        ax.grid(True, which="major", axis="x", alpha=0.15, linewidth=0.6)
        ax.set_axisbelow(True)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        ax.spines["left"].set_color("#888888")
        ax.spines["bottom"].set_color("#888888")
        ax.set_ylabel(ylabel, fontsize=10)

    @staticmethod
    def _format_xaxis(ax, xlabel="Issue Month"):
        ax.set_xlabel(xlabel, fontsize=11)
        ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 4, 7, 10]))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%Y"))
        ax.xaxis.set_minor_locator(mdates.MonthLocator())
        ax.tick_params(axis="x", which="major", length=5)
        ax.tick_params(axis="x", which="minor", length=2, color="#bbbbbb")

    def nominal_yield(self):
        fig, ax = plt.subplots(figsize=(11, 6), dpi=150)

        all_dates = []
        for tenor in self.TENORS:
            d = self.eth_tenors[tenor].copy()
            d["Issue Date"] = pd.to_datetime(d["Issue Date"], errors="coerce")
            d = d.dropna(subset=["Issue Date", "Weighted Average Yield (Annual in %)"]).sort_values("Issue Date")
            all_dates.extend(d["Issue Date"].tolist())
            ax.plot(
                d["Issue Date"],
                d["Weighted Average Yield (Annual in %)"],
                color=self.TENOR_COLORS[tenor],
                linewidth=1.6,
                label=tenor.replace(" DAYS", "d"),
                ls=self.TENOR_LS[tenor],
            )

        ax.set_xlabel("Issue Month", fontsize=10)
        self._style_axes(ax, "Yield (%)")
        ax.set_xlim(min(all_dates), max(all_dates))
        ax.legend(title="Ethiopia", loc="upper left", frameon=False, fontsize=9, title_fontsize=10)
        self._format_xaxis(ax)

        output_path = RESULTS / "time-series-yield-curve.pdf"
        fig.savefig(output_path, bbox_inches="tight")
        print("Saved to:", output_path)
        plt.close(fig)

    def yield_spread(self):
        spreads = self.Calc.yield_spread()

        fig, ax = plt.subplots(figsize=(11, 6), dpi=150)

        for tenor in self.Calc.TENORS[1:]:
            s = spreads[tenor]
            ax.plot(
                s["date"],
                s["Yield"],
                color=self.TENOR_COLORS[f"{tenor} DAYS"],
                linewidth=1.8,
                marker="o",
                markersize=3.5,
                markeredgewidth=0,
                label=f"{tenor}-day vs 28-day spread",
                ls=self.TENOR_LS[f"{tenor} DAYS"],
            )

        ax.axhline(0, color="black", linewidth=0.9, linestyle="--", alpha=0.7)

        ax.set_xlabel("Issue month", fontsize=11)
        self._style_axes(ax, "Yield Spread (Percentage Points)")
        self._format_xaxis(ax)

        leg = ax.legend(
            loc="lower right",
            frameon=True,
            framealpha=0.95,
            edgecolor="#dddddd",
            fontsize=10,
            title="Term spread vs 28-day",
            title_fontsize=10,
        )
        leg.get_frame().set_linewidth(0.6)

        fig.tight_layout(rect=[0, 0.02, 1, 1])

        output_path = RESULTS / "yield_spread_et.pdf"
        fig.savefig(output_path, bbox_inches="tight")
        print("Saved to:", output_path)
        plt.close(fig)

    def local_real_yield(self):
        local_real = self.Calc.local_real_yield()

        fig, axes = plt.subplots(4, 1, figsize=(11, 12), dpi=150, sharex=True)

        tenor_panels = [
            (axes[0], local_real["28"], "28-Day Tenor"),
            (axes[1], local_real["91"], "91-Day Tenor"),
            (axes[2], local_real["182"], "182-Day Tenor"),
            (axes[3], local_real["364"], "364-Day Tenor"),
        ]

        for ax, eth_series, tenor_title in tenor_panels:
            ax.plot(
                eth_series["date"],
                eth_series["Yield"],
                color="#d62728",
                linestyle="-",
                linewidth=1.8,
                marker="o",
                markersize=3.0,
                markeredgewidth=0,
                label="Ethiopia (ETB)",
            )

            ax.axhline(0, color="black", linewidth=0.9, linestyle="--", alpha=0.7)

            ax.text(
                0.015, 0.90, tenor_title,
                transform=ax.transAxes,
                fontsize=10.5,
                fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="#cccccc", alpha=0.9)
            )

            self._style_axes(ax, "Real Yield (%)")
            ax.tick_params(axis="y", labelsize=9.5)

            leg = ax.legend(
                loc="lower right",
                frameon=True,
                framealpha=0.95,
                edgecolor="#dddddd",
                fontsize=9.5,
            )
            leg.get_frame().set_linewidth(0.6)

        self._format_xaxis(axes[3])

        fig.tight_layout(rect=[0, 0.02, 1, 1])

        output_path = RESULTS / "local_real_yield_tenor_comparison.pdf"
        fig.savefig(output_path, bbox_inches="tight")
        print("Saved to:", output_path)
        plt.close(fig)

    def real_yield_fx(self):
        fx_real = self.Calc.real_yield_fx()

        fig, axes = plt.subplots(4, 1, figsize=(11, 12), dpi=150, sharex=True)

        tenor_panels = [
            (axes[0], "28-Day Tenor (FX-Adjusted)", fx_real["28"]),
            (axes[1], "91-Day Tenor (FX-Adjusted)", fx_real["91"]),
            (axes[2], "182-Day Tenor (FX-Adjusted)", fx_real["182"]),
            (axes[3], "364-Day Tenor (FX-Adjusted)", fx_real["364"]),
        ]

        for ax, tenor_title, eth_series in tenor_panels:
            ax.plot(
                eth_series["date"],
                eth_series["Yield"],
                color="#d62728",
                linestyle="--",
                linewidth=1.8,
                marker="s",
                markersize=3.0,
                markeredgewidth=0,
                label="Ethiopia (ETB)",
            )

            ax.axhline(0, color="black", linewidth=0.9, linestyle="--", alpha=0.7)

            ax.text(
                0.015, 0.88, tenor_title,
                transform=ax.transAxes,
                fontsize=10.5,
                fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="#cccccc", alpha=0.9)
            )
            ax.set_ylim(-200, 50)

            self._style_axes(ax, "FX-Adjusted Real Yield (%)")
            ax.tick_params(axis="y", labelsize=9.5)

            leg = ax.legend(
                loc="upper right",
                frameon=True,
                framealpha=0.95,
                edgecolor="#dddddd",
                fontsize=9.5,
            )
            leg.get_frame().set_linewidth(0.6)

        self._format_xaxis(axes[3])

        fig.tight_layout(rect=[0, 0.02, 1, 1])

        output_path = RESULTS / "real_yield_fx_tenor_comparison.pdf"
        fig.savefig(output_path, bbox_inches="tight")
        print("Saved to:", output_path)
        plt.close(fig)

    def annualized_inflation(self):
        ann_inf = self.Calc._annualizing_inflation(self.master_inflation)
        dates = self.master_inflation["date"]

        fig, ax = plt.subplots(figsize=(11, 6), dpi=150)

        ax.plot(
            dates, ann_inf["Ethiopia 3MA"],
            color="#d62728", ls="--", lw=1.8,
            marker="s", ms=3.0, markeredgewidth=0,
            label="Ethiopia (3MA)",
        )

        ax.axhline(0, color="black", linewidth=0.9, linestyle="--", alpha=0.7)

        ax.set_xlabel("Observation Month", fontsize=11)
        self._style_axes(ax, "Annualized Inflation (%)")

        leg = ax.legend(
            loc="upper right",
            frameon=True,
            framealpha=0.95,
            edgecolor="#dddddd",
            fontsize=10,
            title="3MA of Annualized Inflation Rates",
            title_fontsize=10,
        )
        leg.get_frame().set_linewidth(0.6)

        self._format_xaxis(ax, xlabel="Observation Month")
        fig.tight_layout(rect=[0, 0.02, 1, 1])

        output_path = RESULTS / "annualized_inflation_et.pdf"
        fig.savefig(output_path, bbox_inches="tight")
        print("Saved to:", output_path)
        plt.close(fig)

    def annualized_fx_rate(self):
        ann_fx = self.Calc._annualizing_fx_rates(self.master_fx)
        dates = self.master_fx["date"]

        fig, ax = plt.subplots(figsize=(11, 6), dpi=150)

        ax.plot(
            dates, ann_fx["Ethiopia 3MA"],
            color="#d62728", ls="--", lw=1.8,
            marker="s", ms=3.0, markeredgewidth=0,
            label="Ethiopia FX (3MA)",
        )

        ax.axhline(0, color="black", linewidth=0.9, linestyle="--", alpha=0.7)

        ax.set_xlabel("Observation Month", fontsize=11)
        self._style_axes(ax, "Annualized FX Depreciation Rate (%)")

        leg = ax.legend(
            loc="upper right",
            frameon=True,
            framealpha=0.95,
            edgecolor="#dddddd",
            fontsize=10,
            title="Annualized FX Rate (3MA)",
            title_fontsize=10,
        )
        leg.get_frame().set_linewidth(0.6)

        self._format_xaxis(ax, xlabel="Observation Month")
        fig.tight_layout(rect=[0, 0.02, 1, 1])

        output_path = RESULTS / "annualized_fx_rate_et.pdf"
        fig.savefig(output_path, bbox_inches="tight")
        print("Saved to:", output_path)
        plt.close(fig)
