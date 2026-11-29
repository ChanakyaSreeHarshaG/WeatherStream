"""Bronze Layer Local Parquet Landing Writer."""

import json
from pathlib import Path
from typing import List, Union
import pyarrow as pa
import pyarrow.parquet as pq

from src.models.envelope import BronzeEnvelope


class BronzeLandingWriter:
    """Persists BronzeEnvelope events to disk as partitioned Parquet files."""

    def __init__(self, base_dir: Union[str, Path] = "./data/bronze"):
        self.base_dir = Path(base_dir)

    def write_envelope(self, envelope: BronzeEnvelope) -> Path:
        """
        Write a single BronzeEnvelope to date-partitioned Parquet storage.

        :param envelope: The validated Bronze audit envelope.
        :return: Path of written Parquet file.
        """
        return self.write_batch([envelope])[0]

    def write_batch(self, envelopes: List[BronzeEnvelope]) -> List[Path]:
        """
        Write a batch of envelopes partitioned by source and date.

        :param envelopes: List of BronzeEnvelope objects.
        :return: List of created file paths.
        """
        if not envelopes:
            return []

        written_paths: List[Path] = []

        # Group envelopes by (source_name, ingestion_date)
        grouped = {}
        for env in envelopes:
            partition_date = env.ingested_at_utc.strftime("%Y-%m-%d")
            key = (env.source_name, partition_date)
            grouped.setdefault(key, []).append(env)

        for (source_name, partition_date), env_list in grouped.items():
            partition_dir = self.base_dir / f"source={source_name}" / f"date={partition_date}"
            partition_dir.mkdir(parents=True, exist_ok=True)

            first_id = env_list[0].payload_id
            target_file = partition_dir / f"batch_{first_id}.parquet"

            # Build PyArrow Table
            table = pa.Table.from_pydict(
                {
                    "payload_id": [str(e.payload_id) for e in env_list],
                    "source_name": [e.source_name for e in env_list],
                    "endpoint_url": [e.endpoint_url for e in env_list],
                    "ingested_at_utc": [e.ingested_at_utc.isoformat() for e in env_list],
                    "station_id": [e.station_id for e in env_list],
                    "latitude": [e.latitude for e in env_list],
                    "longitude": [e.longitude for e in env_list],
                    "raw_payload_json": [json.dumps(e.raw_payload) for e in env_list],
                },
                schema=pa.schema([
                    ("payload_id", pa.string()),
                    ("source_name", pa.string()),
                    ("endpoint_url", pa.string()),
                    ("ingested_at_utc", pa.string()),
                    ("station_id", pa.string()),
                    ("latitude", pa.float64()),
                    ("longitude", pa.float64()),
                    ("raw_payload_json", pa.string()),
                ]),
            )

            pq.write_table(table, target_file, compression="snappy")
            written_paths.append(target_file)

        return written_paths

    def read_landed_parquet(self, file_path: Union[str, Path]) -> pa.Table:
        """Read a landed Parquet file for inspection."""
        return pq.read_table(Path(file_path))
