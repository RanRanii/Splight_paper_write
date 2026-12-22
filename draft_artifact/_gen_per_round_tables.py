
"""Generate per-round md tables for COPT local vs zip 8-2-8 results."""
import json
from pathlib import Path

BASE = Path(r"E:\Codex_project\Splight_研究辅助\Splight_BD_search\Splight_H_RK_COPT")
ROOT = Path(r"E:\Codex_project\Splight_研究辅助\Splight算法绘图\Splight_FIG_tex\test_splight\splight_bd\rk22r_copt_20261221")
OUT_DIR = ROOT / "result_tables"

SRC = {
    "local": BASE / "results" / "8-2-8_636" / ".json" / "8-2-8.json",
    "zip": OUT_DIR / "8-2-8_636_zip" / ".json" / "8-2-8.json",
}
EXT = {
    "local": ROOT / "extension_values_local.json",
    "zip": ROOT / "extension_values_zip.json",
}

def load(label):
    data = json.loads(SRC[label].read_text(encoding="utf-8"))
    ext = json.loads(EXT[label].read_text(encoding="utf-8"))
    return data, ext

def cell(v):
    if v in ("", None, "none", "None"):
        return "`—`"
    return "`" + str(v) + "`"

def trail_rows(trail):
    """Return per-round rows with global round labels."""
    rows = []
    n = int(trail.get("nrounds", 8))
    off = int(trail.get("round_offset", 0))
    for i in range(n):
        rows.append({
            "grnd": off + i,
            "x": trail.get("x_" + str(i), ""),
            "y": trail.get("y_" + str(i), ""),
            "l": trail.get("l_" + str(i), ""),
            "rk": trail.get("rk_" + str(i), ""),
            "ak": trail.get("ak_" + str(i), ""),
            "z": trail.get("z_" + str(i), ""),
            "ks": trail.get("ks_" + str(i), ""),
        })
    rows.append({
        "grnd": off + n,
        "x": trail.get("x_" + str(n), ""),
        "y": "", "l": "", "rk": "", "ak": "", "z": "",
        "ks": "",
    })
    return rows

def g(d, k):
    return cell(d.get(k, ""))

def md_trail_table(title, local_rows, zip_rows):
    hdr = "| grnd | x | y | l | rk | ak | z | KS |"
    sep = "|---|---|---|---|---|---|---|---|"
    lines = ["### " + title, "", hdr, sep]
    for i in range(len(local_rows)):
        lr = local_rows[i]
        lines.append(
            "| " + str(lr["grnd"]) + " | " + g(lr, "x") + " | " + g(lr, "y") + " | "
            + g(lr, "l") + " | " + g(lr, "rk") + " | " + g(lr, "ak") + " | "
            + g(lr, "z") + " | " + g(lr, "ks") + " |"
        )
        if i < len(zip_rows):
            zd = zip_rows[i]
            same = all(g(zd, k) == g(lr, k) for k in ("x", "y", "l", "rk", "ak", "z", "ks"))
            if not same:
                lines.append(
                    "| z" + str(zd["grnd"]) + " | " + g(zd, "x") + " | " + g(zd, "y") + " | "
                    + g(zd, "l") + " | " + g(zd, "rk") + " | " + g(zd, "ak") + " | "
                    + g(zd, "z") + " | " + g(zd, "ks") + " |"
                )
    return "\n".join(lines)

def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    lo, lo_ext = load("local")
    zi, zi_ext = load("zip")

    up_lo = lo["diff_upper_trail"]
    lo_lo = lo["diff_lower_trail"]
    up_zi = zi["diff_upper_trail"]
    lo_zi = zi["diff_lower_trail"]

    out = []
    out.append("# COPT 8-2-8 local vs zip 逐轮对照")
    out.append("")
    out.append("> local = `Splight_BD_search/Splight_H_RK_COPT/results/8-2-8_636`")
    out.append("> zip = `results.zip` 内 `8-2-8_636`（解压到本目录 `8-2-8_636_zip`）")
    out.append("> 外部扩展值来自 `rk22r_copt_20261221/extension_values_*.json`")
    out.append("> `*` 表示未知、允许为零，不代表必然活跃")
    out.append("")
    out.append("## A. 边界量对照")
    out.append("")
    out.append("| 字段 | local | zip | 是否相同 |")
    out.append("|---|---|---|---|")
    for k, name in (("alpha", "alpha (upper x_0)"), ("delta", "delta (lower x_8)"),
                    ("upper_master_key_diff", "upper master key diff"),
                    ("lower_ks_global_18", "lower ks_global_18")):
        a = lo_ext["boundaries"].get(k, "")
        b = zi_ext["boundaries"].get(k, "")
        flag = "相同" if a == b else "不同"
        out.append("| " + name + " | " + cell(a) + " | " + cell(b) + " | " + flag + " |")
    up_same = up_lo.get("master_key_diff", "") == up_zi.get("master_key_diff", "")
    lo_same = lo_lo.get("master_key_diff", "") == lo_zi.get("master_key_diff", "")
    out.append("| lower master key diff | " + cell(lo_lo.get("master_key_diff", "")) + " | "
               + cell(lo_zi.get("master_key_diff", "")) + " | " + ("相同" if lo_same else "不同") + " |")
    out.append("")
    out.append("## B. 外部扩展位置逐轮（2+18+2 骨架）")
    out.append("")
    out.append("> 两版外部扩展值一致（边界量相同），只列一份。")
    out.append("")
    ext = lo_ext["values"]
    out.append("| U | XL | XR | y | l | rk | a | z |")
    out.append("|---|---|---|---|---|---|---|---|")
    for k in ("U0", "U1", "U2", "U20", "U21", "U22"):
        v = ext[k]
        out.append(
            "| " + k + " | " + cell(v.get("XL", "")) + " | " + cell(v.get("XR", "")) + " | "
            + cell(v.get("y", "")) + " | " + cell(v.get("l", "")) + " | " + cell(v.get("rk", "")) + " | "
            + cell(v.get("a", "")) + " | " + cell(v.get("z", "")) + " |"
        )
    out.append("")
    out.append("## C. Upper 区分器 8 轮（两版一致）")
    out.append("")
    out.append(md_trail_table("Upper differential trail", trail_rows(up_lo), trail_rows(up_zi)))
    out.append("")
    out.append("## D. Lower 区分器 8 轮（两版不同，重点）")
    out.append("")
    out.append(md_trail_table("Lower differential trail", trail_rows(lo_lo), trail_rows(lo_zi)))
    out.append("")

    target = OUT_DIR / "copt_8-2-8_per_round.md"
    target.write_text("\n".join(out), encoding="utf-8", newline="\n")
    print("wrote", target)

if __name__ == "__main__":
    main()

