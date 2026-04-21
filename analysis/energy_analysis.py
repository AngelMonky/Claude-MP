#!/usr/bin/env python3
"""
Home Energy Pricing Analysis Tool

Analyzes home energy usage and compares costs between fixed and dynamic pricing models.
"""

import json
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns


class EnergyAnalyzer:
    def __init__(self, config_path: str = "config.json"):
        """Initialize the analyzer with configuration."""
        with open(config_path) as f:
            self.config = json.load(f)

        self.usage_df = None
        self.fixed_rates_df = None
        self.dynamic_rates_df = None
        self.results = {}

    def load_data(self):
        """Load usage and pricing data from CSV files."""
        print("Loading energy usage data...")
        self.usage_df = pd.read_csv(self.config["data_files"]["usage_csv"])

        # Handle P1 smart meter format
        if "time" in self.usage_df.columns:
            self.usage_df["date"] = pd.to_datetime(self.usage_df["time"])
            # P1 format: Import T1 (peak) + Import T2 (off-peak)
            # Calculate 15-minute consumption changes
            t1_change = self.usage_df["Import T1 kWh"].diff().fillna(0)
            t2_change = self.usage_df["Import T2 kWh"].diff().fillna(0)
            # Convert from cumulative to hourly (multiply by 4 since 15-minute intervals)
            self.usage_df["usage_kwh"] = (t1_change + t2_change) * 4
            # Remove negative changes (meter rollover)
            self.usage_df.loc[self.usage_df["usage_kwh"] < 0, "usage_kwh"] = 0
        elif "date" in self.usage_df.columns:
            self.usage_df["date"] = pd.to_datetime(self.usage_df["date"])
        else:
            raise ValueError("CSV must contain 'time' (P1 format) or 'date' column")

        print("Loading fixed rate data...")
        self.fixed_rates_df = pd.read_csv(self.config["data_files"]["fixed_rates_csv"])
        self.fixed_rates_df["date"] = pd.to_datetime(self.fixed_rates_df["date"])

        if self.config["dynamic_pricing"]["enabled"]:
            print("Loading dynamic rate data...")
            self.dynamic_rates_df = pd.read_csv(self.config["data_files"]["dynamic_rates_csv"])
            self.dynamic_rates_df["date"] = pd.to_datetime(self.dynamic_rates_df["date"])

    def analyze_usage_patterns(self):
        """Analyze usage patterns."""
        print("\n=== Usage Pattern Analysis ===")

        self.usage_df["month"] = self.usage_df["date"].dt.to_period("M")
        self.usage_df["date_only"] = self.usage_df["date"].dt.date
        self.usage_df["day_of_week"] = self.usage_df["date"].dt.day_name()
        self.usage_df["hour"] = self.usage_df["date"].dt.hour

        # Aggregate to daily totals
        daily_totals = self.usage_df.groupby("date_only")["usage_kwh"].sum()
        monthly_usage = self.usage_df.groupby("month")["usage_kwh"].agg(["sum", "mean", "std"])
        daily_usage = self.usage_df.groupby("day_of_week")["usage_kwh"].sum() / (365/7)

        total_kwh = self.usage_df['usage_kwh'].sum()
        avg_daily = daily_totals.mean()
        peak_daily = daily_totals.max()
        low_daily = daily_totals.min()

        print(f"Total Usage: {total_kwh:.2f} kWh")
        print(f"Average Daily: {avg_daily:.2f} kWh")
        print(f"Peak Day: {peak_daily:.2f} kWh")
        print(f"Low Day: {low_daily:.2f} kWh")

        # Convert monthly summary to serializable format
        monthly_dict = {}
        for month, row in monthly_usage.iterrows():
            monthly_dict[str(month)] = {
                "sum": float(row["sum"]),
                "mean": float(row["mean"]),
                "std": float(row["std"])
            }

        self.results["usage_patterns"] = {
            "total_kwh": float(total_kwh),
            "average_daily_kwh": float(avg_daily),
            "peak_day_kwh": float(peak_daily),
            "low_day_kwh": float(low_daily),
            "monthly_summary": monthly_dict
        }

        return monthly_usage, daily_usage

    def calculate_fixed_pricing_cost(self):
        """Calculate cost under fixed pricing."""
        print("\n=== Fixed Pricing Analysis ===")

        # Use the fixed rate from config as default
        fixed_rate = self.config["fixed_pricing"]["rate_per_kwh"]

        self.usage_df["fixed_cost"] = self.usage_df["usage_kwh"] * fixed_rate
        total_fixed_cost = self.usage_df["fixed_cost"].sum()

        print(f"Fixed Rate: ${fixed_rate:.4f} per kWh")
        print(f"Total Cost (Fixed): ${total_fixed_cost:.2f}")

        self.results["fixed_pricing"] = {
            "rate_per_kwh": fixed_rate,
            "total_cost": float(total_fixed_cost),
            "average_monthly_cost": float(total_fixed_cost / 12)
        }

        return total_fixed_cost

    def calculate_dynamic_pricing_cost(self):
        """Calculate cost under dynamic pricing."""
        if not self.config["dynamic_pricing"]["enabled"] or self.dynamic_rates_df is None:
            print("\n=== Dynamic Pricing Analysis ===")
            print("Dynamic pricing analysis disabled or data not available")
            return None

        print("\n=== Dynamic Pricing Analysis ===")

        # Merge usage with dynamic rates based on date and hour
        merged_df = self.usage_df.merge(
            self.dynamic_rates_df,
            on=["date", "hour"],
            how="left"
        )

        # For rows without hourly data, use daily average dynamic rate
        if merged_df["rate_per_kwh"].isna().any():
            daily_avg_rates = self.dynamic_rates_df.groupby("date")["rate_per_kwh"].mean()
            mask = merged_df["rate_per_kwh"].isna()
            merged_df.loc[mask, "rate_per_kwh"] = merged_df.loc[mask, "date"].map(daily_avg_rates)

        merged_df["dynamic_cost"] = merged_df["usage_kwh"] * merged_df["rate_per_kwh"]
        total_dynamic_cost = merged_df["dynamic_cost"].sum()

        print(f"Total Cost (Dynamic): ${total_dynamic_cost:.2f}")

        self.results["dynamic_pricing"] = {
            "total_cost": float(total_dynamic_cost),
            "average_monthly_cost": float(total_dynamic_cost / 12)
        }

        return total_dynamic_cost

    def compare_pricing(self):
        """Compare fixed vs dynamic pricing."""
        print("\n=== Pricing Comparison ===")

        fixed_cost = self.results["fixed_pricing"]["total_cost"]
        dynamic_cost = self.results.get("dynamic_pricing", {}).get("total_cost")

        if dynamic_cost is None:
            print("Cannot compare: Dynamic pricing data not available")
            return

        difference = fixed_cost - dynamic_cost
        percentage = (difference / fixed_cost) * 100 if fixed_cost > 0 else 0

        print(f"Fixed Cost:   ${fixed_cost:>10.2f}")
        print(f"Dynamic Cost: ${dynamic_cost:>10.2f}")
        print(f"Difference:   ${difference:>10.2f}")
        print(f"Percentage:   {percentage:>10.2f}%")

        if difference > 0:
            print(f"\n✓ Dynamic pricing would have SAVED ${difference:.2f} ({percentage:.2f}%)")
        elif difference < 0:
            print(f"\n✗ Dynamic pricing would have COST ${abs(difference):.2f} more ({abs(percentage):.2f}%)")
        else:
            print("\n= Both pricing models would have resulted in equal costs")

        self.results["comparison"] = {
            "fixed_cost": fixed_cost,
            "dynamic_cost": dynamic_cost,
            "savings": float(difference),
            "savings_percentage": float(percentage)
        }

    def generate_report(self):
        """Generate JSON report."""
        output_dir = Path(self.config["output"]["results_dir"])
        output_dir.mkdir(parents=True, exist_ok=True)

        report_path = output_dir / "comparison_report.json"
        with open(report_path, "w") as f:
            json.dump(self.results, f, indent=2, default=str)

        print(f"\nReport saved to: {report_path}")

    def generate_visualizations(self):
        """Generate visualization charts."""
        if not self.config["output"]["generate_charts"]:
            return

        output_dir = Path(self.config["output"]["results_dir"]) / "charts"
        output_dir.mkdir(parents=True, exist_ok=True)

        # Usage over time
        fig, ax = plt.subplots(figsize=(14, 5))
        self.usage_df.set_index("date")["usage_kwh"].plot(ax=ax)
        ax.set_title("Daily Energy Usage")
        ax.set_ylabel("Usage (kWh)")
        ax.set_xlabel("Date")
        plt.tight_layout()
        plt.savefig(output_dir / "usage_over_time.png")
        plt.close()

        # Monthly usage comparison
        monthly = self.usage_df.groupby(self.usage_df["date"].dt.to_period("M"))["usage_kwh"].sum()
        fig, ax = plt.subplots(figsize=(12, 5))
        monthly.plot(kind="bar", ax=ax)
        ax.set_title("Monthly Energy Usage")
        ax.set_ylabel("Usage (kWh)")
        ax.set_xlabel("Month")
        plt.tight_layout()
        plt.savefig(output_dir / "monthly_usage.png")
        plt.close()

        # Cost comparison
        if "comparison" in self.results:
            fig, ax = plt.subplots(figsize=(8, 5))
            costs = [
                self.results["comparison"]["fixed_cost"],
                self.results["comparison"]["dynamic_cost"]
            ]
            labels = ["Fixed Pricing", "Dynamic Pricing"]
            colors = ["#ff9999", "#99ff99"]
            ax.bar(labels, costs, color=colors)
            ax.set_ylabel("Cost ($)")
            ax.set_title("Annual Cost Comparison: Fixed vs Dynamic Pricing")
            for i, v in enumerate(costs):
                ax.text(i, v + 100, f"${v:.2f}", ha="center")
            plt.tight_layout()
            plt.savefig(output_dir / "cost_comparison.png")
            plt.close()

        print(f"Charts saved to: {output_dir}")

    def run(self):
        """Run the full analysis."""
        try:
            self.load_data()
            self.analyze_usage_patterns()
            self.calculate_fixed_pricing_cost()
            self.calculate_dynamic_pricing_cost()
            self.compare_pricing()
            self.generate_report()
            self.generate_visualizations()

            print("\n" + "="*50)
            print("Analysis Complete!")
            print("="*50)

        except Exception as e:
            print(f"Error during analysis: {e}")
            raise


if __name__ == "__main__":
    analyzer = EnergyAnalyzer()
    analyzer.run()
