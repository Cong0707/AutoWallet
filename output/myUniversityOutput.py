from copy import copy

import pandas as pd
from openpyxl import load_workbook

def wechat_adapter(row: pd.Series) -> list | None:
    # 只保留成功交易
    if row["当前状态"] not in ("支付成功", "已存入零钱", "已转账"):
        return None

    # 金额处理（去 ¥，支出为负）
    amount_str = str(row["金额(元)"]).replace("¥", "").strip()
    amount = float(amount_str)
    if row["收/支"] == "支出":
        amount = -amount

    # 支付方式 / 渠道
    channel_raw = row["支付方式"]
    if pd.isna(channel_raw) or channel_raw == "/":
        channel = ""
    else:
        channel = str(channel_raw).strip()

    # 包含关系规则
    if channel == "" or "零钱" in channel:
        channel = "微信余额"

    if "邮储银行" in channel:
        channel = "邮政 银行卡"

    if "农业银行" in channel:
        channel = "农业 银行卡"

    return [
        pd.to_datetime(row["交易时间"]).strftime("%Y/%m/%d %H:%M"),
        row["交易对方"],
        channel,
        amount,
        row["商品"],
    ]

def alipay_adapter(row: pd.Series) -> list | None:
    if row["交易状态"] != "交易成功":
        return None

    amount = float(row["金额"])
    if row["收/支"] == "支出":
        amount = -amount

    # 👇 正确处理 NaN
    channel_raw = row["收/付款方式"]
    if pd.isna(channel_raw):
        channel = ""
    else:
        channel = str(channel_raw).strip()

    # 包含关系规则
    if channel == "" or "余额" in channel:
        channel = "支付宝余额"

    if "邮储银行储蓄卡" in channel:
        channel = "邮政 银行卡"

    return [
        pd.to_datetime(row["交易时间"]).strftime("%Y/%m/%d %H:%M"),
        row["交易对方"],
        channel,
        amount,
        row["商品说明"],
    ]

def copy_cell_style(src, dst):
    dst.font = copy(src.font)
    dst.border = copy(src.border)
    dst.fill = copy(src.fill)
    dst.number_format = src.number_format
    dst.alignment = copy(src.alignment)
    dst.protection = copy(src.protection)

def write_rows_batch(rows: list[list], path: str = "test.xlsx"):
    if not rows:
        return

    wb = load_workbook(path)
    ws = wb.active

    current_row = ws.max_row  # 样式模板行

    for row_data in rows:
        current_row += 1
        for col, value in enumerate(row_data, start=1):
            src = ws.cell(row=current_row - 1, column=col)
            dst = ws.cell(row=current_row, column=col, value=value)
            copy_cell_style(src, dst)

    wb.save(path)