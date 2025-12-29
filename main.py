import os

from alipay.alipay import load_alipay_csv
from output.myUniversityOutput import (
    alipay_adapter,
    wechat_adapter,
    write_rows_batch,
)
from wechat.wechat import load_wechat_xlsx


def main():
    print("请选择账单类型：")
    print("1. 微信")
    print("2. 支付宝")

    mode = input("请输入 1 或 2：").strip()

    if mode not in ("1", "2"):
        print("选择无效")
        return

    path = input("请输入账单文件路径：").strip()
    if not os.path.exists(path):
        print("文件不存在")
        return

    if mode == "1":
        df = load_wechat_xlsx(path)
        adapter = wechat_adapter
    else:
        df = load_alipay_csv(path)
        adapter = alipay_adapter

    rows_to_write = []
    for _, raw_row in df.iterrows():
        adapted = adapter(raw_row)
        if adapted is not None:
            adapted = apply_rules(adapted)
            rows_to_write.append(adapted)

    if not rows_to_write:
        print("没有可写入的记录")
        return

    write_rows_batch(rows_to_write, path="大学生活.xlsx")
    print(f"成功写入 {len(rows_to_write)} 条记录 → 大学生活.xlsx")

def apply_rules(row: list, rule_path="大学生活rule.txt") -> list:
    if not os.path.exists(rule_path):
        return row

    src = str(row[1]) if row[1] is not None else ""
    note = str(row[4]) if row[4] is not None else ""
    amount = row[3]

    def match_text(rule, value):
        if rule == "*":
            return True
        if rule == "/":
            return value == ""
        return rule in value

    def match_amount(rule, value):
        if rule == "*":
            return True
        if rule == "/":
            return value in ("", None)
        try:
            return float(rule) == float(value)
        except ValueError:
            return str(rule) in str(value)

    with open(rule_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or ":" not in line:
                continue

            left, right = line.split(":", 1)
            left_parts = left.split(",")
            d, e = right.split(",", 1)

            # 旧规则 a,b:c,d
            if len(left_parts) == 2:
                a, b = left_parts
                if match_text(a, src) and match_text(b, note):
                    row[1] = d.replace("#", src)
                    row[4] = e.replace("#", note)
                    return row

            # 新规则 a,b,c:d,e
            elif len(left_parts) == 3:
                a, b, c = left_parts
                if (
                    match_text(a, src)
                    and match_text(b, note)
                    and match_amount(c, amount)
                ):
                    row[1] = d.replace("#", src)
                    row[4] = e.replace("#", note)
                    return row

    return row

if __name__ == "__main__":
    main()
