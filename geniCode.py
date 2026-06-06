import argparse
import base64
import zipfile
from pathlib import Path

from Crypto.Hash import SHA1, SHA256
from Crypto.PublicKey import RSA
from Crypto.Signature import pkcs1_15
from Crypto.Util.asn1 import DerSequence, DerObjectId, DerNull, DerOctetString
from Crypto.Util.number import ceil_div
from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding

from license_part import LicensePart


DEFAULT_LICENSE_ID = "FV8EM46DQYC5AW9"

# 模幂运算指数
MOD_INDEX = "65537"

# 任意 root 证书的公钥模数（示例用）
ROOT_CERT_VERSION_1 = (
    "860106576952879101192782278876319243486072481962999610484027161162448933268423045647258145695082284265933019120714643752088997312766689988016808929265129401027490891810902278465065056686129972085119605237470899952751915070244375173428976413406363879128531449407795115913715863867259163957682164040613505040314747660800424242248055421184038777878268502955477482203711835548014501087778959157112423823275878824729132393281517778742463067583320091009916141454657614089600126948087954465055321987012989937065785013284988096504657892738536613208311013047138019418152103262155848541574327484510025594166239784429845180875774012229784878903603491426732347994359380330103328705981064044872334790365894924494923595382470094461546336020961505275530597716457288511366082299255537762891238136381924520749228412559219346777184174219999640906007205260040707839706131662149325151230558316068068139406816080119906833578907759960298749494098180107991752250725928647349597506532778539709852254478061194098069801549845163358315116260915270480057699929968468068015735162890213859113563672040630687357054902747438421559817252127187138838514773245413540030800888215961904267348727206110582505606182944023582459006406137831940959195566364811905585377246353"
)
ROOT_CERT_VERSION_2 = (
    "24156627931985958051017183040835577271803742470193804806479316178045088981962804168393398987646446251087541768081971475544151551235525470790716604369379805327668466429966167642117961353233058515180243264560201783520956161510523416923017697354365782825500659342029196527776056976223174394946371372849906309277537461992299774200098515526818746947230488275456663264920440977381968978227273889068919338259949793686590492904029279861913225794809675826299753284990778166519152326723946780528965868736869495336993456735232755342913885746267768375682771655854436236934171901662660193080235109535758464079136573948168636773471"
)

# 通用参数替换
COMMON_ARGS_STR = (
    "EQUAL,65537,24773058818499217187577663886010908531303294206336895556072197892590450942803807164562754911175164262596715237551312004078542654996496301487027034803410086499747369353221485073240039340641397198525027728751956658900801359887190562885573922317930300068615009483578963467556425525328780085523172495307229112069939166202511721671904748968934606589702999279663332403655662225374084460291376706916679151764149324177444374590606643838366605181996272409014933080082205048098737253668016260658830645459388519595314928290853199112791333551144805347785109465401055719331231478162870216035573012645710763533896540021550083104281->3,24773058818499217187577663886010908531303294206336895556072197892590450942803807164562754911175164262596715237551312004078542654996496301487027034803410086499747369353221485073240039340641397198525027728751956658900801359887190562885573922317930300068615009483578963467556425525328780085523172495307229112069939166202511721671904748968934606589702999279663332403655662225374084460291376706916679151764149324177444374590606643838366605181996272409014933080082205048098737253668016260658830645459388519595314928290853199112791333551144805347785109465401055719331231478162870216035573012645710763533896540021550083104281"
)


# noinspection PyTypeChecker
def pkcs15_encode(msg_hash, em_len, with_hash_parameters=True):
    """
    Implement the EMSA-PKCS1-V1_5-ENCODE function.
    """
    digest_algo = DerSequence([DerObjectId(msg_hash.oid).encode()])

    if with_hash_parameters:
        digest_algo.append(DerNull().encode())

    md = msg_hash.digest()
    digest = DerOctetString(md)
    digest_info = DerSequence([digest_algo.encode(), digest.encode()]).encode()

    if em_len < len(digest_info) + 11:
        raise TypeError(
            "Selected hash algorithm has a too long digest (%d bytes)." % len(digest)
        )
    ps = b"\xFF" * (em_len - len(digest_info) - 3)
    resdi = b"\x00\x01" + ps + b"\x00" + digest_info

    print(f"res:{base64.b64encode(resdi).decode('utf-8')}")
    print(f"md:{base64.b64encode(md).decode('utf-8')}")

    return resdi


def _load_cert_base64(cert_path: Path) -> str:
    certificate_content = ""
    reading_certificate = False
    with open(cert_path, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if line == "-----BEGIN CERTIFICATE-----":
                reading_certificate = True
                continue
            if line == "-----END CERTIFICATE-----":
                reading_certificate = False
                break
            if reading_certificate:
                certificate_content += line
    return certificate_content


def generate_license(
    base_dir: Path,
    license_part: str,
    license_id: str = DEFAULT_LICENSE_ID,
    generate_zip: bool = True,
) -> dict:
    base_dir = base_dir.resolve()
    temp_dir = base_dir
    config_dir = temp_dir / "config"
    temp_dir.mkdir(parents=True, exist_ok=True)
    config_dir.mkdir(parents=True, exist_ok=True)

    cert_path = temp_dir / "ca.crt"
    key_path = temp_dir / "ca.key"

    cert_base64 = _load_cert_base64(cert_path)
    cert = x509.load_der_x509_certificate(base64.b64decode(cert_base64))
    public_key = cert.public_key()
    sign = int.from_bytes(cert.signature, byteorder="big")

    mod_bits = public_key.key_size
    digest_cert = SHA256.new(cert.tbs_certificate_bytes)
    r = int.from_bytes(pkcs15_encode(digest_cert, ceil_div(mod_bits, 8)), byteorder="big", signed=False)
    print(f"result:{r}")

    power = "[Result]\n; Suit 230914\n"
    power += "EQUAL," + str(sign) + "," + MOD_INDEX + "," + ROOT_CERT_VERSION_1 + "->" + str(r) + "\n"
    power += "EQUAL," + str(sign) + "," + MOD_INDEX + "," + ROOT_CERT_VERSION_2 + "->" + str(r) + "\n"
    power += "\n[Args]\n"
    power += COMMON_ARGS_STR

    power_path = config_dir / "power.conf"
    with open(power_path, "w", encoding="utf-8") as file:
        file.write(power)
    print("write into power.conf")

    if license_id != DEFAULT_LICENSE_ID:
        license_part = license_part.replace(
            f'"licenseId":"{DEFAULT_LICENSE_ID}"',
            f'"licenseId":"{license_id}"',
        )

    digest = SHA1.new(license_part.encode("utf-8"))
    with open(key_path) as prifile:
        private_key = RSA.import_key(prifile.read())
        signature = pkcs1_15.new(private_key).sign(digest)

        sig_results = base64.b64encode(signature)
        license_part_base64 = base64.b64encode(license_part.encode("utf-8"))
        public_key.verify(
            base64.b64decode(sig_results),
            base64.b64decode(license_part_base64),
            padding=padding.PKCS1v15(),
            algorithm=hashes.SHA1(),
        )
        result = (
            license_id
            + "-"
            + license_part_base64.decode("utf-8")
            + "-"
            + sig_results.decode("utf-8")
            + "-"
            + cert_base64
        )
        print("-----")
        print(f"{license_part_base64.decode('utf-8')}")
        print("-----")
        print(sig_results.decode("utf-8"))
        print("-----")
        print(result)

    active_code_path = temp_dir / "activeCode.txt"
    with open(active_code_path, "w", encoding="utf-8") as file:
        file.write(result)
    print("write into activeCode.txt")

    zip_path = None
    if generate_zip:
        zip_path = base_dir.parent / f"{base_dir.name}.zip"
        files_to_zip = sorted(path for path in temp_dir.rglob("*") if path.is_file())
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for path in files_to_zip:
                zf.write(path, arcname=path.relative_to(base_dir.parent))
        print(f"write into {zip_path.name}")

    return {
        "power_conf": power_path,
        "active_code": active_code_path,
        "ja-netfilter_zip": zip_path,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate license JSON (no signing).")
    parser.add_argument(
        "--out",
        default=str(Path(__file__).resolve().parent),
        help="Output base directory (ja-netfilter/).",
    )
    parser.add_argument(
        "--license-id",
        default=DEFAULT_LICENSE_ID,
        help="License ID used in the JSON.",
    )
    parser.add_argument(
        "--user-name",
        required=True,
        help="User name for the JSON.",
    )
    parser.add_argument(
        "--day",
        required=True,
        help="Date string (YYYY-MM-DD).",
    )
    args = parser.parse_args()
    base_dir = Path(args.out).expanduser().resolve()
    temp_dir = base_dir / "ja-netfilter"
    temp_dir.mkdir(parents=True, exist_ok=True)
    license_json = LicensePart.build_json(args.user_name, args.day, args.license_id)
    license_json_path = temp_dir / "license_part.json"
    license_json_path.write_text(license_json, encoding="utf-8")
    print(f"write into {license_json_path}")
    generate_license(base_dir,license_json,args.license_id)

if __name__ == "__main__":
    main()
