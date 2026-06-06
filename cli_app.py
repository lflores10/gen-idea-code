import argparse
import shutil
from pathlib import Path

from genCa import generate_ca
from geniCode import DEFAULT_LICENSE_ID, generate_license
from license_part import LicensePart


def main() -> None:
    parser = argparse.ArgumentParser(description="Shell/CLI generator (no GUI).")
    parser.add_argument(
        "--out",
        default=str(Path(__file__).resolve().parent),
        help="Output base directory.",
    )
    parser.add_argument(
        "--license-id",
        default=DEFAULT_LICENSE_ID,
        help="License ID used in JSON and output.",
    )
    parser.add_argument(
        "--user-name",
        required=True,
        help="User name.",
    )
    parser.add_argument(
        "--day",
        required=True,
        help="Date string (YYYY-MM-DD).",
    )
    parser.add_argument(
        "--no-zip",
        action="store_true",
        help="Do not generate ja-netfilter.zip.",
    )
    args = parser.parse_args()

    output_dir = Path(args.out).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    src_netfilter = Path(__file__).resolve().parent / "ja-netfilter"
    target_base = output_dir / "ja-netfilter"
    if src_netfilter.exists() and src_netfilter.is_dir():
        if src_netfilter.resolve() != target_base.resolve():
            shutil.copytree(src_netfilter, target_base, dirs_exist_ok=True)
    else:
        target_base.mkdir(parents=True, exist_ok=True)

    generate_ca(target_base)

    temp_dir = target_base / "temp"
    temp_dir.mkdir(parents=True, exist_ok=True)
    license_json = LicensePart.build_json(
        args.user_name,
        args.day,
        args.license_id,
    )
    license_json_path = temp_dir / "license_part.json"
    license_json_path.write_text(license_json, encoding="utf-8")

    result = generate_license(
        target_base,
        license_json,
        args.license_id,
        generate_zip=not args.no_zip,
    )

    print(f"ja-netfilter: {target_base}")
    print(f"license_part.json: {license_json_path}")
    print(f"activeCode.txt: {result['active_code']}")
    print(f"power.conf: {result['power_conf']}")
    if result.get("ja-netfilter_zip"):
        print(f"ja-netfilter.zip: {result['ja-netfilter_zip']}")


if __name__ == "__main__":
    main()
