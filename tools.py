from langchain_core.tools import tool

FLIGHTS_DB = {
    ("Hà Nội", "Đà Nẵng"): [
        {"airline": "Vietnam Airlines", "departure": "06:00", "arrival": "07:20", "price": 1_450_000, "class": "economy"},
        {"airline": "Vietnam Airlines", "departure": "14:00", "arrival": "15:20", "price": 2_800_000, "class": "business"},
        {"airline": "VietJet Air", "departure": "08:30", "arrival": "09:50", "price": 890_000, "class": "economy"},
        {"airline": "Bamboo Airways", "departure": "11:00", "arrival": "12:20", "price": 1_200_000, "class": "economy"},
    ],
    ("Hà Nội", "Phú Quốc"): [
        {"airline": "Vietnam Airlines", "departure": "07:00", "arrival": "09:15", "price": 2_100_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "10:00", "arrival": "12:15", "price": 1_350_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "16:00", "arrival": "18:15", "price": 1_100_000, "class": "economy"},
    ],
    ("Hà Nội", "Hồ Chí Minh"): [
        {"airline": "Vietnam Airlines", "departure": "06:00", "arrival": "08:10", "price": 1_600_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "07:30", "arrival": "09:40", "price": 950_000, "class": "economy"},
        {"airline": "Bamboo Airways", "departure": "12:00", "arrival": "14:10", "price": 1_300_000, "class": "economy"},
        {"airline": "Vietnam Airlines", "departure": "18:00", "arrival": "20:10", "price": 3_200_000, "class": "business"},
    ],
    ("Hồ Chí Minh", "Đà Nẵng"): [
        {"airline": "Vietnam Airlines", "departure": "09:00", "arrival": "10:20", "price": 1_300_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "13:00", "arrival": "14:20", "price": 780_000, "class": "economy"},
    ],
    ("Hồ Chí Minh", "Phú Quốc"): [
        {"airline": "Vietnam Airlines", "departure": "08:00", "arrival": "09:00", "price": 1_100_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "15:00", "arrival": "16:00", "price": 650_000, "class": "economy"},
    ],
}

HOTELS_DB = {
    "Đà Nẵng": [
        {"name": "Mường Thanh Luxury", "area": "Mỹ Khê", "stars": 5, "price_per_night": 1_800_000, "rating": 4.5},
        {"name": "Sala Danang Beach", "area": "Mỹ Khê", "stars": 4, "price_per_night": 1_200_000, "rating": 4.3},
        {"name": "Fivitel Danang", "area": "Sơn Trà", "stars": 3, "price_per_night": 650_000, "rating": 4.1},
        {"name": "Memory Hostel", "area": "Hải Châu", "stars": 2, "price_per_night": 250_000, "rating": 4.6},
        {"name": "Christina's Homestay", "area": "An Thượng", "stars": 2, "price_per_night": 350_000, "rating": 4.7},
    ],
    "Phú Quốc": [
        {"name": "Vinpearl Resort", "area": "Bãi Dài", "stars": 5, "price_per_night": 3_500_000, "rating": 4.8},
        {"name": "Sol by Meliá", "area": "Bãi Trường", "stars": 4, "price_per_night": 1_500_000, "rating": 4.4},
        {"name": "Lahana Resort", "area": "Dương Đông", "stars": 3, "price_per_night": 800_000, "rating": 4.2},
        {"name": "9Station Hostel", "area": "Dương Đông", "stars": 2, "price_per_night": 200_000, "rating": 4.1},
    ],
    "Hồ Chí Minh": [
        {"name": "Rex Hotel", "area": "Quận 1", "stars": 5, "price_per_night": 2_800_000, "rating": 4.4},
        {"name": "Liberty Central", "area": "Quận 1", "stars": 4, "price_per_night": 1_400_000, "rating": 4.2},
        {"name": "Cochin Zen Hotel", "area": "Quận 3", "stars": 3, "price_per_night": 550_000, "rating": 4.0},
        {"name": "The Common Room", "area": "Quận 1", "stars": 2, "price_per_night": 180_000, "rating": 4.5},
    ],
}


def format_currency(value: int) -> str:
    return f"{value:,}".replace(",", ".") + "₫"


def normalize_text(value: str) -> str:
    return value.strip()


@tool
def search_flights(origin: str, destination: str) -> str:
    """Tìm kiếm các chuyến bay giữa hai thành phố."""
    origin = normalize_text(origin)
    destination = normalize_text(destination)

    flights = FLIGHTS_DB.get((origin, destination))
    reverse_lookup = False
    if flights is None:
        flights = FLIGHTS_DB.get((destination, origin))
        reverse_lookup = flights is not None

    if not flights:
        return f"Không tìm thấy chuyến bay từ {origin} đến {destination}."

    sorted_flights = sorted(flights, key=lambda item: item["price"])
    route_label = f"{destination} đến {origin}" if reverse_lookup else f"{origin} đến {destination}"

    lines = [f"Các chuyến bay từ {route_label}:"]
    for index, flight in enumerate(sorted_flights, start=1):
        lines.append(
            f"{index}. {flight['airline']} | {flight['departure']} - {flight['arrival']} | "
            f"Hạng: {flight['class']} | Giá: {format_currency(flight['price'])}"
        )
    return "\n".join(lines)


@tool
def search_hotels(city: str, max_price_per_night: int = 99_999_999) -> str:
    """Tìm kiếm khách sạn tại một thành phố, có thể lọc theo giá tối đa mỗi đêm."""
    city = normalize_text(city)
    hotels = HOTELS_DB.get(city, [])
    matched_hotels = [hotel for hotel in hotels if hotel["price_per_night"] <= max_price_per_night]
    matched_hotels = sorted(matched_hotels, key=lambda item: (-item["rating"], item["price_per_night"]))

    if not matched_hotels:
        return f"Không tìm thấy khách sạn tại {city} với giá dưới {format_currency(max_price_per_night)}/đêm. Hãy thử tăng ngân sách."

    lines = [f"Khách sạn phù hợp tại {city}:"]
    for index, hotel in enumerate(matched_hotels, start=1):
        lines.append(
            f"{index}. {hotel['name']} | {hotel['stars']} sao | Khu vực: {hotel['area']} | "
            f"Giá/đêm: {format_currency(hotel['price_per_night'])} | Rating: {hotel['rating']}"
        )
    return "\n".join(lines)


@tool
def calculate_budget(total_budget: int, expenses: str) -> str:
    """Tính toán ngân sách còn lại sau khi trừ các khoản chi phí."""
    if total_budget < 0:
        return "Lỗi: total_budget phải là số nguyên không âm."

    if not expenses or not expenses.strip():
        return "Lỗi: expenses không được để trống."

    expense_items = []
    expense_map = {}

    for raw_item in expenses.split(","):
        item = raw_item.strip()
        if not item:
            continue
        if ":" not in item:
            return "Lỗi: expenses phải có định dạng 'tên_khoản:số_tiền', các khoản cách nhau bởi dấu phẩy."

        name, amount_text = item.split(":", 1)
        name = name.strip()
        amount_text = amount_text.strip()

        if not name or not amount_text:
            return "Lỗi: mỗi khoản chi phải có cả tên và số tiền."

        try:
            amount = int(amount_text.replace(".", "").replace(",", ""))
        except ValueError:
            return f"Lỗi: số tiền của khoản '{name}' không hợp lệ."

        if amount < 0:
            return f"Lỗi: số tiền của khoản '{name}' phải không âm."

        expense_map[name] = amount
        expense_items.append((name, amount))

    if not expense_items:
        return "Lỗi: không tìm thấy khoản chi hợp lệ nào trong expenses."

    total_expenses = sum(expense_map.values())
    remaining = total_budget - total_expenses

    lines = ["Bảng chi phí:"]
    for name, amount in expense_items:
        pretty_name = name.replace("_", " ").capitalize()
        lines.append(f"- {pretty_name}: {format_currency(amount)}")
    lines.append(f"Tổng chi: {format_currency(total_expenses)}")
    lines.append(f"Ngân sách: {format_currency(total_budget)}")

    if remaining >= 0:
        lines.append(f"Còn lại: {format_currency(remaining)}")
    else:
        lines.append(f"Vượt ngân sách {format_currency(abs(remaining))}! Cần điều chỉnh.")

    return "\n".join(lines)
