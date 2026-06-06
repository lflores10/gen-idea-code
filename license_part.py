from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from typing import List


@dataclass
class Product:
    code: str
    fallbackDate: str
    paidUpTo: str
    extended: bool


@dataclass
class LicensePart:
    licenseId: str
    licenseeName: str
    licenseeType: str
    assigneeName: str
    assigneeEmail: str
    licenseRestriction: str
    checkConcurrentUse: bool = False
    products: List[Product] = field(default_factory=list)
    metadata: str = ""
    hash: str = ""
    gracePeriodDays: int = 7
    autoProlongated: bool = False
    isAutoProlongated: bool = False
    trial: bool = False
    aiAllowed: bool = True

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False, separators=(",", ":"))

    @staticmethod
    def build_json(user_name: str, day: str, license_id: str = "FV8EM46DQYC5AW9") -> str:
        products = [
            Product("GO", day, day, False),
            Product("RS0", day, day, False),
            Product("DM", day, day, False),
            Product("CL", day, day, False),
            Product("RSU", day, day, False),
            Product("RSC", day, day, True),
            Product("PC", day, day, False),
            Product("DS", day, day, False),
            Product("RD", day, day, False),
            Product("RC", day, day, False),
            Product("RSF", day, day, True),
            Product("RM", day, day, False),
            Product("II", day, day, False),
            Product("DPN", day, day, False),
            Product("DB", day, day, False),
            Product("DC", day, day, False),
            Product("PS", day, day, False),
            Product("RSV", day, day, True),
            Product("WS", day, day, False),
            Product("PSI", day, day, True),
            Product("PCWMP", day, day, True),
            Product("RS", day, day, True),
            Product("DP", day, day, True),
            Product("PDB", day, day, True),
            Product("PRR", day, day, True),
        ]

        license_part = LicensePart(
            licenseId=license_id,
            licenseeName=user_name,
            licenseeType="PERSONAL",
            assigneeName="",
            assigneeEmail="",
            licenseRestriction="",
            products=products,
            metadata="0220240702PSAX000005X",
            hash="12345678/0-541816629",
            gracePeriodDays=7,
        )
        return license_part.to_json()


if __name__ == "__main__":
    # Example usage:
    print(LicensePart.build_json("Vpen", "2026-09-14"))
