#!/usr/bin/env python3
"""把所有 VR 增量补丁从 patch/**/*.b64 还原成可直接 git apply 的 .patch。

用法（在 build-scripts 根目录执行）: python3 .github/scripts/restore_patches.py
产物写到当前目录（vr.patch、vr2.patch … vr13.patch）。
"""

import base64
import gzip
import hashlib
import pathlib
import sys

ROOT = pathlib.Path("patch")

# vr.patch 由 7 片组成
BASE_PARTS = [
    "part-00",
    "part-01",
    "part-02a",
    "part-02b",
    "part-02c",
    "part-02d",
    "part-02e",
]

# 分片增量：编号 -> 分片数
CHUNKED = {5: 6, 6: 2, 7: 4, 8: 3, 9: 3, 10: 3, 11: 6, 12: 4, 13: 7}

# vr2 首次推送时 base64 被抄坏了 4 个字符，这里是按位修复表。
VR2_FIXES = {2380: "Z", 2382: "m", 2385: "Q", 2386: "c"}

EXPECTED = {
    "vr2": "ac7b42a307b60885eab54665fcc83715f1385e904b0897af0cc01fdc2b5a7e19",
    "vr3": "bc1a262b5749b45705d47d8f72d56e514ef3e44d33654fe568bd0eb2f93b6a57",
    "vr4": "d7647e625348d64d857963ff3a9887ec8da58ebf26ea214328326ceec2b991c9",
    "vr5": "911e200ebfb710229e77cda0f3f8e30ca8ae888658f838b1a63be6e85038c3de",
    "vr6": "b2710d10d6bb723c5a1a688960811ae6691ba814487619c955ab2289d4aa847e",
    "vr7": "fa315dfe4992d0a847d96f76336afca1653047e830e3d0392e23412c942c6e86",
    "vr8": "49a06fce4244e96dac48fa1791623d3763f38e56f878259e3cbe8f702e93c862",
    "vr9": "e5d4bbeeac0a31f148ebf8d40803444caef4287f5cc8f529009ec06d9d4fb21e",
    "vr10": "fb6741d293fef1be751c319c86dcbb81e4e0da39949a4a96af05b92d8a0a86d0",
    "vr11": "3903071240a2f4f426b664d8b7b26abc1bb71b851fe6581cc25dfe6fefcc584f",
    "vr12": "0c98d6d7cc4b055f8cda23bdee8fb70a9967b5c73212fed53078108d806a5624",
    "vr13": "74a23a2381819ab3e6e115e15e4fbc58903fdef3925405b18fddaab78df4cdc1",
}


def decode(b64_text):
    return gzip.decompress(base64.b64decode(b64_text))


def write(name, data):
    digest = hashlib.sha256(data).hexdigest()
    expected = EXPECTED.get(name)
    if expected and digest != expected:
        sys.exit(f"[FATAL] {name}.patch sha mismatch: {digest} != {expected}")
    pathlib.Path(f"{name}.patch").write_bytes(data)
    print(f"{name}.patch {len(data)} bytes sha {digest[:12]}")


def main():
    base = "".join((ROOT / part).read_text().strip() for part in BASE_PARTS)
    pathlib.Path("vr.patch").write_bytes(decode(base))
    print(f"vr.patch {pathlib.Path('vr.patch').stat().st_size} bytes")

    for name, files in {
        "vr3": ["vr3.b64"],
        "vr4": ["vr4a.b64", "vr4b.b64"],
    }.items():
        write(name, decode("".join((ROOT / f).read_text().strip() for f in files)))

    for number, count in CHUNKED.items():
        text = "".join((ROOT / f"vr{number}_{i}.b64").read_text().strip() for i in range(count))
        write(f"vr{number}", decode(text))

    chars = list((ROOT / "vr2.b64").read_text().strip())
    for index, ch in VR2_FIXES.items():
        chars[index] = ch
    write("vr2", decode("".join(chars)))


if __name__ == "__main__":
    main()
