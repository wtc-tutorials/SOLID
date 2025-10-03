import json
import csv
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
        output_file += ".json"
        with open(output_file, "w") as f:
            json.dump(data, f, indent=2)
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}()"


class CsvReportWriter:
    def write(self, output_file: str, data: dict[str, Any]) -> None:
        output_file += ".csv"
        
        with open(output_file, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Metric", "Value"])
            for metric, value in data.items():
                writer.writerow([metric, value])

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}()"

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


class DataRangeFilter:
    def __init__(
        self, start_date: datetime | None = None, end_date: datetime | None = None
    ) -> None:
        self.start_date = start_date
        self.end_date = end_date

    def filter(self, df: pd.DataFrame) -> pd.DataFrame:
        # your code goes here
        if self.start_date:
            df = df[df["date"] >= pd.Timestamp(self.start_date)]
        if self.end_date:
            df = df[df["date"] <= pd.Timestamp(self.end_date)]
        return df


class SalesReport:
    def __init__(
        self, reader: SalesReader, writers: list[ReportWriter], metrics: list[Metric]
    ) -> None:
        self.metrics = metrics
        self.reader = reader
        self.writers = writers

    def generate(
        self,
        input_file: str,
        output_file: str,
        date_filter: DataRangeFilter | None = None,
    ) -> None:
        df = self.reader.read(input_file=input_file)

        if date_filter:
            df = date_filter.filter(df)

        report = {
            "report_start": date_filter.start_date.strftime("%Y-%m-%d")
            if date_filter.start_date
            else "N/A",
            "report_end": date_filter.end_date.strftime("%Y-%m-%d")
            if date_filter.end_date
            else "N/A",
        }

        for metric in self.metrics:
            report.update(metric.compute(df))

        print(f"\n{report = }")

        for writer in self.writers:
            print(f"\n{writer}")

            writer.write(output_file=output_file, data=report)


def main() -> None:
    report = SalesReport(
        reader=CsvSalesReader(),
        writers=[JSONReportWriter(), CsvReportWriter()],
        metrics=[
            CustomerCountMetric(),
            AverageOrderValueMetric(),
            ReturnPercentageMetric(),
            TotalSalesMetric(),
        ],
    )
    report.generate(
        input_file="sales_data.csv",
        output_file="sales_report",
        date_filter=DataRangeFilter(
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 12, 31),
        ),
    )


if __name__ == "__main__":
    main()
