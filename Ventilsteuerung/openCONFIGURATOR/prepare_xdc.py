#!/usr/bin/env python3
"""Copy the B&R XDD files of the sample hardware into deviceConfiguration/ and set the PDO mapping.

The XDD files come from the B&R "ModXDD" package (POWERLINK modular XDD files), which is not part
of this repository. Usage:

    python3 prepare_xdc.py <path to the mxdd folder of the ModXDD package>

The bus coupler X20BC0083 maps nothing into its PDOs by default, so the mapping of the module
images is set here:
    TPDO 0x1A00/1: X20DI9371 input image  (0x2101/0x1E, 24 bit)
    RPDO 0x1600/1: X20DO9322 output image (0x2102/0x20, 16 bit)
0x2100 is the X20PS9402 (address 1), 0x2101 the X20DI9371 (address 2), 0x2102 the X20DO9322
(address 3), as in plk_x20.xml.
"""
import re
import shutil
import sys
from pathlib import Path

MODULES = ["X20BC0083", "X20PS9402", "X20DI9371", "X20DO9322"]

# mapping entry: length (16 bit) | offset (16 bit) | reserved (8 bit) | subindex (8 bit) | index (16 bit)
TPDO_MAPPING = ["0x00180000001E2101"]
RPDO_MAPPING = ["0x0010000000202102"]


def set_mapping(xdc: str, index: str, entries: list[str]) -> str:
    match = re.search(r'(<Object index="%s"[^>]*>)(.*?)(</Object>)' % index, xdc, re.S)
    if match is None:
        sys.exit(f"object {index} not found")

    def fix(sub_match: re.Match) -> str:
        tag = re.sub(r' actualValue="[^"]*"', "", sub_match.group(0))
        sub = int(sub_match.group(1), 16)
        if sub == 0:
            value = str(len(entries))
        elif sub <= len(entries):
            value = entries[sub - 1]
        else:
            value = "0x0000000000000000"
        return tag.replace("/>", f' actualValue="{value}"/>')

    body = re.sub(r'<SubObject subIndex="([0-9A-F]{2})"[^>]*/>', fix, match.group(2))
    return xdc[: match.start(2)] + body + xdc[match.end(2) :]


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    source = Path(sys.argv[1])
    target = Path(__file__).resolve().parent / "deviceConfiguration"
    for module in MODULES:
        shutil.copyfile(source / f"0100006C_{module}.xdd", target / f"0100006C_{module}.xdc")

    coupler = target / "0100006C_X20BC0083.xdc"
    xdc = coupler.read_text(encoding="utf-8")
    xdc = set_mapping(xdc, "1A00", TPDO_MAPPING)
    xdc = set_mapping(xdc, "1600", RPDO_MAPPING)
    coupler.write_text(xdc, encoding="utf-8")
    print(f"XDC files written to {target}")


if __name__ == "__main__":
    main()
