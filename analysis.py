from __future__ import annotations

import argparse
from pathlib import Path
from typing import Tuple

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "outputs"


def load_data() -> Tuple[pd.DataFrame, pd.DataFrame]:
    sentiment = pd.read_csv(ROOT / "fear_greed_index.csv")
    trades = pd.read_csv(ROOT / "historical_data.csv")
    return sentiment, trades


def prepare_sentiment(sentiment: pd.DataFrame) -> pd.DataFrame:
    sentiment = sentiment.copy()
    sentiment["date"] = pd.to_datetime(sentiment["date"], errors="coerce").dt.normalize()
    sentiment["value"] = pd.to_numeric(sentiment["value"], errors="coerce")
    sentiment = sentiment.dropna(subset=["date", "value", "classification"])
    sentiment = sentiment.sort_values("date")
    sentiment = sentiment.drop_duplicates(subset=["date"], keep="last")
    return sentiment


def prepare_trades(trades: pd.DataFrame) -> pd.DataFrame:
    trades = trades.copy()
    trades["trade_date"] = pd.to_datetime(trades["Timestamp IST"], format="%d-%m-%Y %H:%M", errors="coerce").dt.normalize()
    numeric_columns = ["Execution Price", "Size Tokens", "Size USD", "Start Position", "Closed PnL", "Fee"]
    for column in numeric_columns:
        if column in trades.columns:
            trades[column] = pd.to_numeric(trades[column], errors="coerce")
    trades = trades.dropna(subset=["trade_date", "Closed PnL", "Account"])
    return trades


def build_account_day_panel(trades: pd.DataFrame, sentiment: pd.DataFrame) -> pd.DataFrame:
    account_day = trades.groupby(["Account", "trade_date"], as_index=False).agg(
        pnl=("Closed PnL", "sum"),
        trades=("Closed PnL", "size"),
        volume_usd=("Size USD", "sum"),
        avg_leverage=("Start Position", "mean"),
        avg_price=("Execution Price", "mean"),
        avg_fee=("Fee", "mean"),
    )
    panel = account_day.merge(sentiment[["date", "value", "classification"]], left_on="trade_date", right_on="date", how="inner")
    panel = panel.drop(columns=["date"])
    return panel


def build_daily_panel(trades: pd.DataFrame, sentiment: pd.DataFrame) -> pd.DataFrame:
    daily = trades.groupby("trade_date", as_index=False).agg(
        pnl=("Closed PnL", "sum"),
        trades=("Closed PnL", "size"),
        accounts=("Account", "nunique"),
        volume_usd=("Size USD", "sum"),
        avg_leverage=("Start Position", "mean"),
    )
    panel = daily.merge(sentiment[["date", "value", "classification"]], left_on="trade_date", right_on="date", how="inner")
    panel = panel.drop(columns=["date"])
    return panel


def classification_summary(panel: pd.DataFrame, pnl_column: str) -> pd.DataFrame:
    summary = panel.groupby("classification").agg(
        days=(pnl_column, "size"),
        pnl_sum=(pnl_column, "sum"),
        pnl_mean=(pnl_column, "mean"),
        pnl_median=(pnl_column, "median"),
        win_rate=(pnl_column, lambda values: (values > 0).mean()),
        trades_mean=("trades", "mean"),
        volume_mean=("volume_usd", "mean"),
        sentiment_mean=("value", "mean"),
    ).sort_values("pnl_mean", ascending=False)
    return summary


def quartile_summary(panel: pd.DataFrame, pnl_column: str) -> pd.DataFrame:
    bucketed = panel.copy()
    bucketed["sentiment_bucket"] = pd.qcut(bucketed["value"], q=4, duplicates="drop")
    summary = bucketed.groupby("sentiment_bucket", observed=True).agg(
        days=(pnl_column, "size"),
        pnl_sum=(pnl_column, "sum"),
        pnl_mean=(pnl_column, "mean"),
        pnl_median=(pnl_column, "median"),
        win_rate=(pnl_column, lambda values: (values > 0).mean()),
    )
    return summary


def write_report(
    output_dir: Path,
    account_panel: pd.DataFrame,
    daily_panel: pd.DataFrame,
    account_summary: pd.DataFrame,
    daily_summary: pd.DataFrame,
    account_quartiles: pd.DataFrame,
    daily_quartiles: pd.DataFrame,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / "sentiment_trader_report.md"

    overlap_start = daily_panel["trade_date"].min().date()
    overlap_end = daily_panel["trade_date"].max().date()
    overlap_days = daily_panel["trade_date"].nunique()

    account_corr = account_panel["pnl"].corr(account_panel["value"])
    daily_corr = daily_panel["pnl"].corr(daily_panel["value"])
    daily_sorted = daily_panel.sort_values("trade_date")
    next_day_corr = daily_sorted["pnl"].shift(-1).corr(daily_sorted["value"])

    top_account = account_panel.groupby("Account")["pnl"].sum().sort_values(ascending=False).head(5)

    lines = []
    lines.append("# Trader Performance vs Market Sentiment")
    lines.append("")
    lines.append("## Scope")
    lines.append(f"- Sentiment overlap window: {overlap_start} to {overlap_end} ({overlap_days} matched sentiment days).")
    lines.append(f"- Account-day panel: {len(account_panel):,} rows across {account_panel['Account'].nunique():,} accounts.")
    lines.append(f"- Daily panel: {len(daily_panel):,} rows with {daily_panel['trades'].sum():,} executed trades mapped to sentiment.")
    lines.append("")
    lines.append("## Key Findings")
    lines.append(f"- Raw linear correlation between sentiment value and account-day PnL is {account_corr:.4f}; on the daily panel it is {daily_corr:.4f}. In other words, the relationship is weak if you look only at a straight line.")
    lines.append(f"- The day-after relationship is also weak ({next_day_corr:.4f}), so the main signal is not a simple one-day lead/lag effect.")
    lines.append("- Regime buckets are more informative than raw score correlation: the average PnL and win rate shift across Fear/Greed bands instead of moving smoothly with the index.")
    lines.append("")
    lines.append("## Account-Day Summary by Sentiment Class")
    lines.append(account_summary.round(2).to_markdown())
    lines.append("")
    lines.append("## Daily Summary by Sentiment Class")
    lines.append(daily_summary.round(2).to_markdown())
    lines.append("")
    lines.append("## Sentiment Quartiles")
    lines.append(account_quartiles.round(2).to_markdown())
    lines.append("")
    lines.append("## Daily Sentiment Quartiles")
    lines.append(daily_quartiles.round(2).to_markdown())
    lines.append("")
    lines.append("## Top Accounts By Total PnL")
    for account, pnl in top_account.items():
        lines.append(f"- {account}: {pnl:,.2f}")
    lines.append("")
    lines.append("## Interpretation")
    lines.append("- The sentiment index does not behave like a standalone forecasting rule for PnL.")
    lines.append("- The more useful pattern is conditional: performance differs by sentiment regime, so position sizing or risk controls may be more valuable than directional sentiment trading.")
    lines.append("- Because one or two large accounts can dominate totals, the account-day view is included alongside the daily view to keep the result from being overstated by a single cluster of fills.")

    report_path.write_text("\n".join(lines), encoding="utf-8")


def plot_outputs(output_dir: Path, daily_panel: pd.DataFrame) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    sentiment_order = ["Extreme Fear", "Fear", "Neutral", "Greed", "Extreme Greed"]
    palette = {
        "Extreme Fear": "#b91c1c",
        "Fear": "#ef4444",
        "Neutral": "#64748b",
        "Greed": "#22c55e",
        "Extreme Greed": "#15803d",
    }

    class_order = [sentiment for sentiment in sentiment_order if sentiment in daily_panel["classification"].unique()]
    class_means = daily_panel.groupby("classification", as_index=False).agg(pnl=("pnl", "mean"))
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(data=class_means, x="classification", y="pnl", order=class_order, hue="classification", palette=palette, dodge=False, legend=False, ax=ax)
    ax.set_title("Average Daily PnL by Sentiment Class")
    ax.set_xlabel("Sentiment class")
    ax.set_ylabel("Average daily PnL")
    ax.tick_params(axis="x", rotation=20)
    fig.tight_layout()
    fig.savefig(output_dir / "avg_daily_pnl_by_class.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.scatterplot(data=daily_panel, x="value", y="pnl", hue="classification", hue_order=class_order, palette=palette, alpha=0.65, s=40, ax=ax)
    ax.set_title("Daily PnL vs Fear & Greed Index")
    ax.set_xlabel("Fear & Greed value")
    ax.set_ylabel("Daily PnL")
    fig.tight_layout()
    fig.savefig(output_dir / "pnl_vs_sentiment.png", dpi=160)
    plt.close(fig)

    rolling = daily_panel.sort_values("trade_date").copy()
    rolling["pnl_7d"] = rolling["pnl"].rolling(7).mean()
    rolling["value_7d"] = rolling["value"].rolling(7).mean()
    fig, ax1 = plt.subplots(figsize=(12, 6))
    ax1.plot(rolling["trade_date"], rolling["pnl_7d"], color="#0f172a", linewidth=2, label="7-day avg PnL")
    ax1.set_ylabel("7-day average PnL", color="#0f172a")
    ax1.tick_params(axis="y", labelcolor="#0f172a")
    ax2 = ax1.twinx()
    ax2.plot(rolling["trade_date"], rolling["value_7d"], color="#16a34a", linewidth=2, label="7-day avg sentiment")
    ax2.set_ylabel("7-day average sentiment", color="#16a34a")
    ax2.tick_params(axis="y", labelcolor="#16a34a")
    ax1.set_title("Smoothed Sentiment and PnL Over Time")
    fig.tight_layout()
    fig.savefig(output_dir / "rolling_sentiment_and_pnl.png", dpi=160)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze the relationship between trader performance and market sentiment.")
    parser.add_argument("--output-dir", default=str(OUTPUT_DIR), help="Directory where charts and the report will be written.")
    args = parser.parse_args()

    output_dir = Path(args.output_dir)

    sentiment, trades = load_data()
    sentiment = prepare_sentiment(sentiment)
    trades = prepare_trades(trades)

    account_panel = build_account_day_panel(trades, sentiment)
    daily_panel = build_daily_panel(trades, sentiment)

    account_summary = classification_summary(account_panel, "pnl")
    daily_summary = classification_summary(daily_panel, "pnl")
    account_quartiles = quartile_summary(account_panel, "pnl")
    daily_quartiles = quartile_summary(daily_panel, "pnl")

    write_report(output_dir, account_panel, daily_panel, account_summary, daily_summary, account_quartiles, daily_quartiles)
    plot_outputs(output_dir, daily_panel)

    print(f"Wrote report to {output_dir / 'sentiment_trader_report.md'}")
    print(f"Wrote charts to {output_dir}")


if __name__ == "__main__":
    main()