import pandas as pd

def load_wechat_xlsx(path: str) -> pd.DataFrame:
    # 先不设表头，整张表读进来
    raw = pd.read_excel(path, header=None)

    for idx, row in raw.iterrows():
        if row.astype(str).str.contains("微信支付账单明细列表").any():
            header_row = idx + 1
            break
    else:
        raise ValueError("未找到微信账单起始位置")

    df = pd.read_excel(path, skiprows=header_row)

    # 去掉多余空列 & 重复列
    df = df.drop(columns=[c for c in df.columns if str(c).startswith("Unnamed")])
    df = df.loc[:, ~df.columns.duplicated()]

    # 时间正序（老 → 新）
    df = df.sort_values("交易时间", ascending=True).reset_index(drop=True)

    return df

# if __name__ == "__main__":
#     df = load_wechat_xlsx("wechat.xlsx")
#
#     rows_to_write = []
#     for _, raw_row in df.iterrows():
#         adapted = wechat_adapter(raw_row)
#         if adapted is not None:  # 👈 跳过交易关闭
#             rows_to_write.append(adapted)
#
#     write_rows_batch(rows_to_write)