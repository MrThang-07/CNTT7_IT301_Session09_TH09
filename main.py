"""Chương trình menu dòng lệnh báo cáo ca trụ bơm Petrolimex. Chạy: python main.py"""
from nhat_ky_bom import FUELS, make_log, liters_text, parse_liters, record, report_fast, benchmark

SIZES = (500, 1000, 2000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== PETROLIMEX - BÁO CÁO CA TRỤ BƠM =====")
    print("1. Xem nhật ký bơm")
    print("2. Ghi lần bơm")
    print("3. Báo cáo ca")
    print("4. Đo bản cũ và bản mới")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    log = make_log()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:                     # hết dữ liệu nhập thì thoát êm
            break
        try:
            if choice == "1":
                node = log.head
                while node is not None:
                    code, fuel, dl = node.value
                    print(f"{code} | {fuel} | {liters_text(dl)} lít")
                    node = node.next
            elif choice == "2":
                fuel_text = input(f"Nhiên liệu ({', '.join(FUELS)}): ")
                liters_input = input("Số lít: ")
                code, fuel, dl = record(log, fuel_text, liters_input)
                print(f"Đã ghi {code}: {fuel} {liters_text(dl)} lít.")
            elif choice == "3":
                threshold = parse_liters(input("Ngưỡng (lít): "))
                totals, largest, over = report_fast(log, threshold)
                print(" | ".join(f"{fuel}: {liters_text(dl)} lít" for fuel, dl in zip(FUELS, totals)))
                print("Lần bơm nhiều nhất:", largest if largest is not None else "không có")
                print(f"Từ {liters_text(threshold)} lít trở lên:", ", ".join(over) if over else "không có")
            elif choice == "4":
                print("n | bản cũ (ms) | bản mới (ms)")
                for n, ms_slow, ms_fast in benchmark(SIZES):
                    print(f"{n} | {ms_slow:.1f} | {ms_fast:.1f}")
            elif choice == "5":
                print("Đã chốt ca. Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:          # dữ liệu sai: báo lỗi, không dừng chương trình
            print(f"Lỗi: {error}")
        except EOFError:
            break


if __name__ == "__main__":
    main()
