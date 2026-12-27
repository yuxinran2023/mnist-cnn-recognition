"""下载公开 MNIST 数据集到 data/mnist.npz。"""
from pathlib import Path
from urllib.request import Request, urlopen

URLS = [
    "https://storage.googleapis.com/tensorflow/tf-keras-datasets/mnist.npz",
    "https://ossci-datasets.s3.amazonaws.com/mnist/mnist.npz",
]


def main() -> None:
    out = Path(__file__).resolve().parent / "mnist.npz"
    if out.exists():
        print(f"已存在: {out} ({out.stat().st_size / 1e6:.1f} MB)")
        return
    last = None
    for url in URLS:
        try:
            print("下载", url)
            req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urlopen(req, timeout=120) as r, open(out, "wb") as f:
                f.write(r.read())
            print("完成", out.stat().st_size)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            out.unlink(missing_ok=True)
            print("失败", exc)
    raise SystemExit(f"下载失败：{last}")


if __name__ == "__main__":
    main()
