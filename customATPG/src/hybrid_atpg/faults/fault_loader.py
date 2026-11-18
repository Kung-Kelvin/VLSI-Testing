
import csv
import re
from pathlib import Path

from hybrid_atpg.faults.fault_model import (
    Fault,
    FaultLocation,
    FaultType,
)


class FaultLoader:
    """Loads stuck-at faults from CSV datasets."""

    @staticmethod
    def load(path: str | Path) -> list[Fault]:
        path = Path(path)

        if not path.is_file():
            raise FileNotFoundError(path)

        faults = []

        with path.open(
            "r",
            newline="",
            encoding="utf-8-sig",
        ) as file:
            reader = csv.DictReader(file)

            if reader.fieldnames is None:
                raise ValueError("CSV file has no header.")

            # Normalize headers, including leading/trailing spaces.
            headers = {
                name.strip(): name
                for name in reader.fieldnames
                if name is not None
            }

            required = {"FaultType", "FaultSite"}
            missing = required - headers.keys()

            if missing:
                raise ValueError(
                    f"Missing CSV columns: {sorted(missing)}"
                )

            for row_number, row in enumerate(reader, start=2):
                fault_type_text = (
                    row[headers["FaultType"]] or ""
                ).strip().lower()

                fault_site = (
                    row[headers["FaultSite"]] or ""
                ).strip().lower()

                if fault_type_text == "sa0":
                    fault_type = FaultType.SA0
                elif fault_type_text == "sa1":
                    fault_type = FaultType.SA1
                else:
                    raise ValueError(
                        f"Invalid fault type at CSV row "
                        f"{row_number}: {fault_type_text!r}"
                    )

                output_match = re.fullmatch(
                    r"(.+)/o",
                    fault_site,
                )

                input_match = re.fullmatch(
                    r"(.+)/i(\d+)",
                    fault_site,
                )

                if output_match:
                    fault = Fault(
                        fault_type=fault_type,
                        gate_id=output_match.group(1),
                        location=FaultLocation.OUTPUT,
                    )

                elif input_match:
                    # Dataset pin indices are zero-based.
                    input_index = int(input_match.group(2))

                    fault = Fault(
                        fault_type=fault_type,
                        gate_id=input_match.group(1),
                        location=FaultLocation.INPUT,
                        input_index=input_index,
                    )

                else:
                    raise ValueError(
                        f"Invalid fault site at CSV row "
                        f"{row_number}: {fault_site!r}"
                    )

                faults.append(fault)

        return faults
