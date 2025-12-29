import csv
import pandas as pd

def load_alipay_csv(path: str) -> pd.DataFrame:
    with open(path, "r", encoding="gbk") as f:
        reader = csv.reader(f)
        for idx, row in enumerate(reader):
            if row and "支付宝支付科技有限公司  电子客户回单" in row[0]:
                header_row = idx + 1
                break
        else:
            raise ValueError("未找到支付宝账单起始位置")

    df = pd.read_csv(path, encoding="gbk", skiprows=header_row)

    # 去掉多余空列 & 重复列
    df = df.drop(columns=[c for c in df.columns if c.startswith("Unnamed")])
    df = df.loc[:, ~df.columns.duplicated()]

    # 时间正序（老 → 新）
    df = df.sort_values("交易时间", ascending=True).reset_index(drop=True)

    return df


# if __name__ == "__main__":
#     df = load_alipay_csv("alipay.csv")
#
#     rows_to_write = []
#     for _, raw_row in df.iterrows():
#         adapted = alipay_adapter(raw_row)
#         if adapted is not None:  # 👈 跳过交易关闭
#             rows_to_write.append(adapted)
#
#     write_rows_batch(rows_to_write)
