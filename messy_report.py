import json
from datetime import datetime
from typing import Any, Protocol
import pandas as pd


class SalesReader(Protocol):
    def read(self, input_file: str) -> pd.DataFrame: ...


class CsvSalesReader:
    def read(self, input_file: str) -> pd.DataFrame:
        return pd.read_csv(input_file, parse_dates=["date"])


class ReportWriter(Protocol):
    def write(self, output_file: str, data: dict[str, Any]) -> None: ...


class JSONReportWriter:
    def write(self, output_file: str, data: dict[str, Any]) -> None:
        with open(output_file, "w") as f:
            json.dump(data, f, indent=2)


class Metric(Protocol):
    def compute(self, df: pd.DataFrame) -> dict[str, Any]: ...


class CustomerCountMetric:
    def compute(self, df: pd.DataFrame) -> dict[str, Any]:
        return {"number_of_customers": df["name"].nunique()}


class AverageOrderValueMetric:
    def compute(self, df: pd.DataFrame) -> dict[str, Any]:
        positive_price = df["price"] > 0
        avg_order = (
            df[positive_price]["price"].mean() if not df[positive_price].empty else 0
        )
        return {"average_order_value (pre tax)": round(avg_order, 2)}


class ReturnPercentageMetric:
    def compute(self, df: pd.DataFrame) -> dict[str, Any]:
        returns = df[df["price"] > 0]
        return_pct = (len(returns) / len(df)) * 100 if len(df) > 0 else 0
        return {"percentage_of_returns": round(return_pct, 2)}


class TotalSalesMetric:
    def compute(self, df: pd.DataFrame) -> dict[str, Any]:
        total_sales = df["price"].sum()
        return {"percentage_of_returns": round(total_sales, 2)}


class MessySalesReport:
    def __init__(
        self, reader: SalesReader, writer: ReportWriter, metrics: list[Metric]
    ) -> None:
        self.metrics = metrics
        self.reader = reader
        self.writer = writer

    def generate(
        self,
        input_file: str,
        output_file: str,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> None:
        df = self.reader.read(input_file=input_file)

        if start_date:
            df = df[df["date"] >= pd.Timestamp(start_date)]
        if end_date:
            df = df[df["date"] <= pd.Timestamp(end_date)]

        report_data: dict[str, Any] = {}

        for metric in self.metrics:
            report_data.update(metric.compute(df))

        report = {
            "report_start": start_date.strftime("%Y-%m-%d") if start_date else "N/A",
            "report_end": end_date.strftime("%Y-%m-%d") if end_date else "N/A",
            **report_data,
        }

        print(f"\n{report = }")

        self.writer.write(output_file=output_file, data=report)


def main() -> None:
    report = MessySalesReport(
        reader=CsvSalesReader(),
        writer=JSONReportWriter(),
        metrics=[
            CustomerCountMetric(),
            AverageOrderValueMetric(),
            ReturnPercentageMetric(),
            TotalSalesMetric(),
        ],
    )
    report.generate(
        input_file="sales_data.csv",
        output_file="sales_report.json",
        start_date=datetime(2024, 1, 1),
        end_date=datetime(2024, 12, 31),
    )


if __name__ == "__main__":
    main()
