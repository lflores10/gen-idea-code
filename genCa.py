import argparse
import datetime
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID


def generate_ca(base_dir: Path) -> tuple[Path, Path]:
    # 时间辅助：生成证书有效期窗口。
    one_day = datetime.timedelta(days=1)
    ten_day = datetime.timedelta(days=3650)
    today = datetime.datetime.today()
    yesterday = today - one_day
    tomorrow = today + ten_day

    # 生成 4096 位 RSA 私钥。
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=4096,
        backend=default_backend()
    )
    # 从私钥派生公钥。
    public_key = private_key.public_key()
    builder = x509.CertificateBuilder()

    # 设置证书主体（证书所属对象）。
    builder = builder.subject_name(x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, 'MoYuno-from-2025-07-25'),
    ]))
    # 设置证书签发者（签名方）。
    builder = builder.issuer_name(x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, 'JetProfile CA'),
    ]))
    # 设置有效期与其他必要字段。
    builder = builder.not_valid_before(yesterday)
    builder = builder.not_valid_after(tomorrow)
    builder = builder.serial_number(x509.random_serial_number())
    builder = builder.public_key(public_key)

    # 使用私钥与 SHA-256 自签名证书。
    certificate = builder.sign(
        private_key=private_key, algorithm=hashes.SHA256(),
        backend=default_backend()
    )
    # 私钥序列化为 PEM（不加密）。
    private_bytes = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.TraditionalOpenSSL,
        encryption_algorithm=serialization.NoEncryption())
    # 证书序列化为 PEM。
    public_bytes = certificate.public_bytes(
        encoding=serialization.Encoding.PEM)

    base_dir = base_dir.resolve()
    temp_dir = base_dir
    temp_dir.mkdir(parents=True, exist_ok=True)

    # 将私钥与证书写入 ja-netfilter 目录。
    key_path = temp_dir / "ca.key"
    cert_path = temp_dir / "ca.crt"
    with open(key_path, "wb") as fout:
        fout.write(private_bytes)
    with open(cert_path, "wb") as fout:
        fout.write(public_bytes)

    return key_path, cert_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate CA key and certificate.")
    parser.add_argument(
        "--out",
        default=str(Path(__file__).resolve().parent),
        help="Output base directory (ca.key, ca.crt).",
    )
    args = parser.parse_args()
    base_dir = Path(args.out).expanduser().resolve()
    key_path, cert_path = generate_ca(base_dir)
    print(f"write into {key_path}")
    print(f"write into {cert_path}")


if __name__ == "__main__":
    main()
