"""Kiểm tra tài khoản nhận tiền với danh sách cảnh báo lừa đảo của VietinBank."""
import timeit


def make_blacklist():
    """Có sẵn. Danh sách tài khoản cảnh báo mẫu (có số viết kèm dấu cách, dấu gạch)."""
    return ["1903 5566 7788", "0071000123456", "108-869-123-456", "19035566778899", "123456789", "9704 1234 5678"]


def money(amount):
    """Có sẵn. Số tiền có dấu chấm ngăn cách hàng nghìn."""
    return f"{amount:,}".replace(",", ".")


def normalize_account(text):
    """Bỏ dấu cách, dấu gạch; hợp lệ khi gồm 9 đến 14 chữ số."""
    account = text.replace(" ", "").replace("-", "")
    if not account.isdigit() or not 9 <= len(account) <= 14:
        raise ValueError("Số tài khoản phải gồm 9 đến 14 chữ số")
    return account


def build_index(accounts):
    """Set các số tài khoản đã chuẩn hóa (tạo một lần, tra nhiều lần)."""
    return {normalize_account(account) for account in accounts}


def check_transfer(index, account_text, amount_text):
    """Dòng kết quả kiểm tra một giao dịch."""
    account = normalize_account(account_text)
    try:
        amount = int(amount_text)
    except (TypeError, ValueError):
        raise ValueError("Số tiền phải là số nguyên từ 10000 trở lên") from None
    if amount < 10000:
        raise ValueError("Số tiền phải là số nguyên từ 10000 trở lên")
    if account in index:
        return f"CHẶN: tài khoản {account} nằm trong danh sách cảnh báo"
    return f"Cho phép chuyển {money(amount)}đ tới {account}"


def add_to_blacklist(index, account_text):
    """Thêm tài khoản cảnh báo; trả số đã chuẩn hóa."""
    account = normalize_account(account_text)
    if account in index:
        raise ValueError("Tài khoản đã có trong danh sách cảnh báo")
    index.add(account)
    return account


def screen_batch(index, batch_text):
    """Kiểm tra một lô số tài khoản cách nhau dấu phẩy; trả (số bị chặn, tổng số, list số bị chặn theo thứ tự)."""
    accounts = batch_text.split(",")
    normalized = [normalize_account(account) for account in accounts]
    blocked = [account for account in normalized if account in index]
    return len(blocked), len(normalized), blocked


def bench(sizes, queries=2000):
    """Mỗi n: (n, ms tra queries lần bằng `in` trên list, ms tra bằng `in` trên set). Dữ liệu dựng ngoài phần tính giờ."""
    rows = []
    for n in sizes:
        accounts = [str(100000000 + i) for i in range(n)]
        account_set = set(accounts)
        query_accounts = [str(200000000 + i) for i in range(queries)]

        list_ms = timeit.timeit(
            "for account in query_accounts:\n    account in accounts",
            globals={"accounts": accounts, "query_accounts": query_accounts},
            number=1,
        ) * 1000
        set_ms = timeit.timeit(
            "for account in query_accounts:\n    account in account_set",
            globals={"account_set": account_set, "query_accounts": query_accounts},
            number=1,
        ) * 1000
        rows.append((n, list_ms, set_ms))
    return rows
