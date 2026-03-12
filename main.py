import flet as ft
import asyncio
import aiohttp
import math
from datetime import datetime

# === НАСТРОЙКИ ===
HEADERS = {
    "user-agent": "Mozilla/5.0 (Windows NT 6.3; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Safari/537.36"
}

# 🔐 PIN-КОДЫ ПО ОРГАНИЗАЦИЯМ
PIN_CODES = {
    "1800": "Ўзсувтаъминот",           # Админ - все организации
    "1801": "Тошкент шахар сув таъминоти",
    "1802": "Андижон сув таъминоти",
    "1803": "Бухоро сув таъминоти",
    "1804": "Жиззах сув таъминоти",
    "1805": "Қашкадарё сув таъминоти",
    "1806": "Навоий сув таъминоти",
    "1807": "Наманган сув таъминоти",
    "1808": "Самарканд сув таъминоти",
    "1809": "Сурхондарё сув таъминоти",
    "1810": "Сирдарё сув таъминоти",
    "1811": "Тошкент сув таъминоти",
    "1812": "Фаргона сув таъминоти",
    "1813": "Хоразм сув таъминоти",
    "1814": "Қоракалпок сув таъминоти",
    "1815": "Мусаффо оби хаёт",
    "1816": "Дамхўжа сув таъминоти",
    "1817": "Чимган - Чорвок сув таъминоти",
    "1818": "Сувўлчагич",
}

ADMIN_PIN = "1800"  # Главный админ

# === ОРГАНИЗАЦИИ ===
REGIONS = {
    "Тошкент шахар сув таъминоти": 201052713,
    "Андижон сув таъминоти": 200230760,
    "Бухоро сув таъминоти": 201513859,
    "Жиззах сув таъминоти": 200345016,
    "Қашкадарё сув таъминоти": 204737079,
    "Навоий сув таъминоти": 300024824,
    "Наманган сув таъминоти": 200048456,
    "Самарканд сув таъминоти": 200613125,
    "Сурхондарё сув таъминоти": 206310371,
    "Сирдарё сув таъминоти": 200323842,
    "Тошкент сув таъминоти": 201577953,
    "Фаргона сув таъминоти": 200144908,
    "Хоразм сув таъминоти": 201733481,
    "Қоракалпок сув таъминоти": 200357143,
    "Мусаффо оби хаёт": 300472766,
    "Дамхўжа сув таъминоти": 201514224,
    "Чимган - Чорвок сув таъминоти": 203732506,
    "Ўзсувтаъминот": 307224696,
    "Сувўлчагич": 205136865,
}

# ✅ BIRJA_TYPES - ДОЛЖЕН БЫТЬ ЗДЕСЬ (ДО main())
BIRJA_TYPES = {
    "аукцион": "fetch_auction",
    "электрон_дўкон": "fetch_electron_dokon",
    "миллий_дўкон": "fetch_milliy_dokon",
    "тендер": "fetch_tender",
    "тўғридан_тўғри": "fetch_direct",
}

HEADERS_MAP = {
    "тўғридан_тўғри": ["№", "Тоифа", "Хизмат", "Маълумот", "Сони", "Сана", "Жойланган", "№", "Сумма", "Лот", "Харид", "Етказиб", "ИИН", "Таъсисчи", "Бенифициар", "Статус", "Асос", "Ҳавола"],
    "электрон_дўкон": ["№", "Лот", "Сана", "Шартнома", "Сумма", "Тоифа", "Маҳсулот", "Етказиб", "ИНН", "Манзил"],
    "миллий_дўкон": ["№", "Лот", "Сана", "Шартнома", "Сумма", "Тоифа", "Маҳсулот", "Етказиб", "ИНН", "Манзил"],
    "тендер": ["№", "Лот", "Сана", "Иштирокчилар", "Сумма", "Тоифа", "Маҳсулот", "Ғолиб", "ИНН", "Статус"],
    "аукцион": ["№", "Лот", "Белги", "Тоифа", "Бошланиш", "Тугаган", "Иштирокчилар", "Старт", "Сумма", "№", "Сана", "Етказиб", "ИНН", "Белги", "Статус"],
}


# === ФУНКЦИИ ЗАПРОСОВ ===
async def fetch_direct(session, stir, progress_callback=None):
    result = []
    batch_size = 20
    from_ = 1
    total_count = batch_size
    count = 1
    while from_ <= total_count:
        to_ = from_ + batch_size - 1
        try:
            url = 'https://xarid-api-purchase.uzex.uz/Common/GetDirectPurchases'
            payload = {"region_ids": [], "from": from_, "to": to_, "tin": stir}
            async with session.post(url, headers=HEADERS, json=payload) as resp:
                data = await resp.json()
        except:
            break
        if not data:
            break
        if from_ == 1:
            total_count = data[0].get("total_count", batch_size)
        for xarid in data:
            d_id = xarid.get("id")
            if not d_id:
                continue
            try:
                detail_url = f'https://xarid-api-purchase.uzex.uz/Common/GetDirectPurchase/{d_id}'
                async with session.get(detail_url, headers=HEADERS) as resp:
                    details = await resp.json()
            except:
                details = {}
            js_details = details.get("js_details", [])
            for c in js_details:
                result.append([
                    count, xarid.get("category_name", ""), c.get("product_name", ""),
                    str(c.get("description", "")).replace("\n", "").strip(),
                    c.get("quantity", ""),
                    xarid.get("contract_date", "").split("T")[0] if xarid.get("contract_date") else "",
                    details.get("date_ini", "").split("T")[0] if details.get("date_ini") else "",
                    xarid.get("contract_num", ""), xarid.get("contract_sum", ""),
                    xarid.get("display_id", ""), xarid.get("typ_direct_purchase_name", ""),
                    details.get("provider_name", ""), details.get("provider_inn", ""),
                    details.get("founder_name", ""), details.get("benefit_name", ""),
                    details.get("status_name", ""), details.get("direct_purchase_decree_name", ""),
                    f'https://xarid.uzex.uz/purchase/direct-purchase/{d_id}/details'
                ])
                count += 1
                if progress_callback and count % 5 == 0:
                    await progress_callback(count)
        from_ += batch_size
    return result


async def fetch_electron_dokon(session, stir, progress_callback=None):
    result = []
    page_size = 12
    count = 1
    payload = {"region_ids": [], "display_on_shop": 1, "display_on_national": 0,
               "year_id": datetime.now().year, "from": 1, "to": page_size, "customer_tin": str(stir)}
    try:
        async with session.post("https://xarid-api-shop.uzex.uz/Common/GetCompletedDeals", headers=HEADERS, json=payload) as resp:
            data = await resp.json()
        if not data or not isinstance(data, list):
            return result
        total_count = data[0].get("total_count", 0)
        total_pages = math.ceil(total_count / page_size)
    except:
        return result
    for xarid in data:
        result.append([count, xarid.get("lot_display_no", ""),
                      xarid.get("deal_date", "").replace("T", " ") if xarid.get("deal_date") else "",
                      xarid.get("deal_id", ""), int(xarid.get("deal_cost", 0)),
                      xarid.get("category_name", ""), xarid.get("product_name", ""),
                      xarid.get("provider_name", ""), xarid.get("provider_inn", ""),
                      xarid.get("provider_region_name", "")])
        count += 1
        if progress_callback and count % 5 == 0:
            await progress_callback(count)
    for page in range(2, min(total_pages + 1, 5)):
        start = (page - 1) * page_size + 1
        end = page * page_size
        payload["from"], payload["to"] = start, end
        try:
            async with session.post("https://xarid-api-shop.uzex.uz/Common/GetCompletedDeals", headers=HEADERS, json=payload) as resp:
                data = await resp.json()
            if not data:
                break
            for xarid in data:
                result.append([count, xarid.get("lot_display_no", ""),
                              xarid.get("deal_date", "").replace("T", " ") if xarid.get("deal_date") else "",
                              xarid.get("deal_id", ""), int(xarid.get("deal_cost", 0)),
                              xarid.get("category_name", ""), xarid.get("product_name", ""),
                              xarid.get("provider_name", ""), xarid.get("provider_inn", ""),
                              xarid.get("provider_region_name", "")])
                count += 1
                if progress_callback and count % 5 == 0:
                    await progress_callback(count)
            await asyncio.sleep(0.1)
        except:
            break
    return result


async def fetch_milliy_dokon(session, stir, progress_callback=None):
    result = []
    page_size = 12
    count = 1
    payload = {"region_ids": [], "display_on_shop": 0, "display_on_national": 1,
               "year_id": datetime.now().year, "from": 1, "to": page_size, "customer_tin": str(stir)}
    try:
        async with session.post("https://xarid-api-shop.uzex.uz/Common/GetCompletedDeals", headers=HEADERS, json=payload) as resp:
            data = await resp.json()
        if not data or not isinstance(data, list):
            return result
        total_count = data[0].get("total_count", 0)
        total_pages = math.ceil(total_count / page_size)
    except:
        return result
    for xarid in data:
        result.append([count, xarid.get("lot_display_no", ""),
                      xarid.get("deal_date", "").replace("T", " ") if xarid.get("deal_date") else "",
                      xarid.get("deal_id", ""), int(xarid.get("deal_cost", 0)),
                      xarid.get("category_name", ""), xarid.get("product_name", ""),
                      xarid.get("provider_name", ""), xarid.get("provider_inn", ""),
                      xarid.get("provider_region_name", "")])
        count += 1
        if progress_callback and count % 5 == 0:
            await progress_callback(count)
    for page in range(2, min(total_pages + 1, 5)):
        start = (page - 1) * page_size + 1
        end = page * page_size
        payload["from"], payload["to"] = start, end
        try:
            async with session.post("https://xarid-api-shop.uzex.uz/Common/GetCompletedDeals", headers=HEADERS, json=payload) as resp:
                data = await resp.json()
            if not data:
                break
            for xarid in data:
                result.append([count, xarid.get("lot_display_no", ""),
                              xarid.get("deal_date", "").replace("T", " ") if xarid.get("deal_date") else "",
                              xarid.get("deal_id", ""), int(xarid.get("deal_cost", 0)),
                              xarid.get("category_name", ""), xarid.get("product_name", ""),
                              xarid.get("provider_name", ""), xarid.get("provider_inn", ""),
                              xarid.get("provider_region_name", "")])
                count += 1
                if progress_callback and count % 5 == 0:
                    await progress_callback(count)
            await asyncio.sleep(0.1)
        except:
            break
    return result


async def fetch_tender(session, stir, progress_callback=None):
    result = []
    page_size = 12
    count = 1
    payload = {"From": 1, "To": page_size, "currencyId": None, "System_Id": 0, "CustomerTin": str(stir)}
    try:
        async with session.post("https://apietender.uzex.uz/api/common/DealsList", headers=HEADERS, json=payload) as resp:
            data = await resp.json()
        if not data or not isinstance(data, list):
            return result
        total_count = data[0].get("total_count", 0)
        total_pages = math.ceil(total_count / page_size)
    except:
        return result
    for xarid in data:
        result.append([count, xarid.get("display_no", ""),
                      xarid.get("additional_protocol_file_date", "").replace("T", " ") if xarid.get("additional_protocol_file_date") else "",
                      xarid.get("participants_count", ""), int(xarid.get("deal_cost", 0)),
                      xarid.get("deal_contract_kazna_status_name", ""), xarid.get("category_name", ""),
                      xarid.get("product_name", ""), xarid.get("provider_name", ""),
                      xarid.get("provider_inn", ""), xarid.get("deal_status_name", "")])
        count += 1
        if progress_callback and count % 5 == 0:
            await progress_callback(count)
    for page in range(2, min(total_pages + 1, 5)):
        start = (page - 1) * page_size + 1
        end = page * page_size
        payload["From"], payload["To"] = start, end
        try:
            async with session.post("https://apietender.uzex.uz/api/common/DealsList", headers=HEADERS, json=payload) as resp:
                data = await resp.json()
            if not data:
                break
            for xarid in data:
                result.append([count, xarid.get("display_no", ""),
                              xarid.get("additional_protocol_file_date", "").replace("T", " ") if xarid.get("additional_protocol_file_date") else "",
                              xarid.get("participants_count", ""), int(xarid.get("deal_cost", 0)),
                              xarid.get("deal_contract_kazna_status_name", ""), xarid.get("category_name", ""),
                              xarid.get("product_name", ""), xarid.get("provider_name", ""),
                              xarid.get("provider_inn", ""), xarid.get("deal_status_name", "")])
                count += 1
                if progress_callback and count % 5 == 0:
                    await progress_callback(count)
        except:
            break
    return result


async def fetch_auction(session, stir, progress_callback=None):
    result = []
    try:
        async with session.post("https://xarid-api-auction.uzex.uz/Common/GetCompletedDeals",
                               headers=HEADERS, json={"region_ids": [], "from": 1, "to": 1, "tin": str(stir)}) as resp:
            first_resp = await resp.json()
        if not first_resp or not isinstance(first_resp, list):
            return result
        total_count = first_resp[0].get("total_count", 0)
        if total_count == 0:
            return result
        async with session.post("https://xarid-api-auction.uzex.uz/Common/GetCompletedDeals",
                               headers=HEADERS, json={"region_ids": [], "from": 1, "to": min(total_count, 50), "tin": str(stir)}) as resp:
            data = await resp.json()
        if not data or not isinstance(data, list):
            return result
        count = 1
        for xarid in data:
            lot_end_date = xarid.get("lot_end_date", "")
            deal_date = xarid.get("deal_date", "")
            kazna_payment_status = str(xarid.get("kazna_payment_status", "")).replace("Не оплачен", "Тўлов амалга оширилмаган").replace("Оплачен", "Тўлов амалга оширилган")
            kazna_status = str(xarid.get("kazna_status", "")).replace("Договор Незарегистрирован", "Шартнома рўйхатдан ўтмаган").replace("Договор Зарегистрирован", "Шартнома рўйхатдан ўтган")
            result.append([count, xarid.get("lot_display_no", ""), xarid.get("type_name", ""),
                          xarid.get("category_name", ""),
                          xarid.get("lot_start_date", "").replace("T", " ") if xarid.get("lot_start_date") else "",
                          lot_end_date.replace("T", " ") if lot_end_date else "",
                          int(xarid.get("pcp_count", 0)), int(xarid.get("start_cost", 0)),
                          int(xarid.get("deal_cost", 0)), xarid.get("deal_id", ""),
                          deal_date.replace("T", " ") if deal_date else "",
                          xarid.get("provider_name", ""), xarid.get("provider_inn", ""),
                          kazna_payment_status, kazna_status])
            count += 1
            if progress_callback and count % 5 == 0:
                await progress_callback(count)
    except:
        return result
    return result


# === ГЛАВНОЕ ПРИЛОЖЕНИЕ ===
def main(page: ft.Page):
    page.title = "Xarid Ma'lumotlari"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.scroll = ft.ScrollMode.AUTO
    page.padding = 10

    pin_view = ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=20)
    main_view = ft.Column(controls=[], visible=False)

    all_filtered_data = []
    current_headers = []
    current_birja_key = ""
    
    # 🔑 Переменные для PIN-системы
    assigned_region = ""
    is_admin = False

    # ===== PIN ЭКРАН =====
    pin_title = ft.Text("🔐 Xarid Tizimi", size=28, weight=ft.FontWeight.BOLD, color="blue", text_align=ft.TextAlign.CENTER)
    pin_subtitle = ft.Text("Iltimos, PIN-kodni kiriting", size=14, color="grey", text_align=ft.TextAlign.CENTER)
    pin_input = ft.TextField(label="PIN-kod", hint_text="****", password=True, text_size=24, text_align=ft.TextAlign.CENTER, width=200, max_length=4)
    pin_status = ft.Text("", size=14, color="red", text_align=ft.TextAlign.CENTER)
    pin_attempts = 0
    max_attempts = 5

    def check_pin(e):
        nonlocal pin_attempts, assigned_region, is_admin
        entered_pin = pin_input.value.strip()
        
        if not entered_pin:
            pin_status.value = "❗ Kodni kiriting!"
            pin_status.color = "red"
            page.update()
            return
        
        # ✅ ПРОВЕРКА PIN-КОДА
        if entered_pin in PIN_CODES:
            pin_status.value = "✅ Tasdiqlandi!"
            pin_status.color = "green"
            page.update()
            
            assigned_region = PIN_CODES[entered_pin]
            
            # 🔓 Админ или обычный сотрудник?
            if entered_pin == ADMIN_PIN:
                is_admin = True
                org_dropdown.options = [ft.dropdown.Option(key=str(v), text=k) for k, v in REGIONS.items()]
                org_dropdown.label = "🏢 Ташкилотни танланг"
                org_dropdown.disabled = False
            else:
                is_admin = False
                org_dropdown.options = [ft.dropdown.Option(key=str(REGIONS[assigned_region]), text=assigned_region)]
                org_dropdown.value = str(REGIONS[assigned_region])
                org_dropdown.label = f"🏢 {assigned_region}"
                org_dropdown.disabled = True
            
            pin_view.visible = False
            main_view.visible = True
            page.update()
        else:
            pin_attempts += 1
            remaining = max_attempts - pin_attempts
            if remaining > 0:
                pin_status.value = f"❌ Noto'g'ri! {remaining} urinish qoldi"
                pin_status.color = "red"
                pin_input.value = ""
                page.update()
            else:
                pin_status.value = "🚫 Ruxsat yo'q!"
                pin_status.color = "red"
                pin_input.disabled = True
                submit_pin_btn.disabled = True
                page.update()
                page.window.destroy()

    submit_pin_btn = ft.ElevatedButton("🔓 Kirish", on_click=check_pin, bgcolor="blue", color="white", height=50, width=200)
    pin_view.controls = [ft.Container(height=50), ft.Text("🔒", size=60), pin_title, pin_subtitle, pin_input, submit_pin_btn, pin_status]

    # ===== ОСНОВНОЙ ИНТЕРФЕЙС =====
    org_dropdown = ft.Dropdown(label="🏢 Ташкилот", options=[], expand=True, text_size=14)
    birja_dropdown = ft.Dropdown(label="📊 Биржа тури", options=[ft.dropdown.Option(key=k, text=k.replace("_", " ").title()) for k in BIRJA_TYPES.keys()], expand=True, text_size=14)

    search_field = ft.TextField(label="🔍 Қидирув", hint_text="Маҳсулот, етказиб...", expand=True, text_size=12)
    filter_category = ft.Dropdown(label="📁 Тоифа", options=[ft.dropdown.Option(text="Барчаси")], expand=True, text_size=12)
    min_amount = ft.TextField(label="💰 Мин", hint_text="0", expand=True, text_size=12)
    max_amount = ft.TextField(label="💰 Макс", hint_text="Чексиз", expand=True, text_size=12)

    show_filters_btn = ft.ElevatedButton("🎛️ Фильтрлар", on_click=lambda e: toggle_filters(), bgcolor="orange", color="white")
    apply_filters_btn = ft.ElevatedButton("✅ Қўллаш", on_click=lambda e: apply_filters(), bgcolor="green", color="white", visible=False)

    def toggle_filters():
        is_visible = not search_field.visible
        search_field.visible = is_visible
        filter_category.visible = is_visible
        min_amount.visible = is_visible
        max_amount.visible = is_visible
        apply_filters_btn.visible = is_visible
        page.update()

    progress_bar = ft.ProgressBar(width=400, value=0, visible=False)
    status_text = ft.Text("", size=14, color="blue", visible=False, weight=ft.FontWeight.BOLD)

    data_table = ft.DataTable(
        columns=[ft.DataColumn(ft.Text("..."))],
        rows=[],
        border=ft.border.all(1, "blue200"),
        visible=False
    )

    stats_container = ft.Container(
        content=ft.Text("", size=13, weight=ft.FontWeight.BOLD, color="green"),
        padding=10, bgcolor="green50", border_radius=8, visible=False
    )

    # ===== ФУНКЦИИ =====
    def apply_filters():
        if not all_filtered_data or not current_headers:
            return
        search_text = search_field.value.lower().strip() if search_field.value else ""
        category_filter = filter_category.value if filter_category.value and filter_category.value != "Барчаси" else ""
        min_amt = int(min_amount.value) if min_amount.value and min_amount.value.isdigit() else 0
        max_amt = int(max_amount.value) if max_amount.value and max_amount.value.isdigit() else float('inf')

        if current_birja_key == "тўғридан_тўғри":
            category_idx, product_idx, amount_idx, supplier_idx = 1, 2, 8, 11
        elif current_birja_key in ["электрон_дўкон", "миллий_дўкон"]:
            category_idx, product_idx, amount_idx, supplier_idx = 5, 6, 4, 7
        elif current_birja_key == "тендер":
            category_idx, product_idx, amount_idx, supplier_idx = 5, 6, 4, 7
        elif current_birja_key == "аукцион":
            category_idx, product_idx, amount_idx, supplier_idx = 3, 1, 8, 11
        else:
            category_idx, product_idx, amount_idx, supplier_idx = 1, 2, 8, 11

        filtered = []
        for row in all_filtered_data:
            if search_text:
                row_text = " ".join(str(cell).lower() for cell in row)
                if search_text not in row_text:
                    continue
            if category_filter and len(row) > category_idx and row[category_idx] != category_filter:
                continue
            if len(row) > amount_idx:
                try:
                    amount = int(row[amount_idx]) if row[amount_idx] else 0
                    if amount < min_amt or amount > max_amt:
                        continue
                except:
                    pass
            filtered.append(row)
        display_table(filtered)

    def display_table(filtered):
        nonlocal current_headers
        
        if not filtered or not current_headers:
            data_table.visible = False
            stats_container.content = ft.Text("😕 Ҳеч нима топилмади", size=14, color="grey", weight=ft.FontWeight.BOLD)
            stats_container.visible = True
            page.update()
            return

        if current_birja_key == "тўғридан_тўғри":
            category_idx, product_idx, amount_idx, supplier_idx = 1, 2, 8, 11
        elif current_birja_key in ["электрон_дўкон", "миллий_дўкон"]:
            category_idx, product_idx, amount_idx, supplier_idx = 5, 6, 4, 7
        elif current_birja_key == "тендер":
            category_idx, product_idx, amount_idx, supplier_idx = 5, 6, 4, 7
        elif current_birja_key == "аукцион":
            category_idx, product_idx, amount_idx, supplier_idx = 3, 1, 8, 11
        else:
            category_idx, product_idx, amount_idx, supplier_idx = 1, 2, 8, 11

        expected_cols = len(current_headers)
        categories = set()
        total_sum = 0
        
        for row in filtered:
            if len(row) > category_idx:
                categories.add(row[category_idx])
            if len(row) > amount_idx:
                try:
                    total_sum += int(row[amount_idx]) if row[amount_idx] else 0
                except:
                    pass

        filter_category.options = [ft.dropdown.Option(text="Барчаси")] + [ft.dropdown.Option(text=cat) for cat in sorted(categories) if cat]
        stats_container.content = ft.Text(f"📊 {len(filtered)} та | 💰 {total_sum:,} сўм".replace(",", " "), size=13, weight=ft.FontWeight.BOLD, color="green")
        stats_container.visible = True

        data_table.columns = [ft.DataColumn(ft.Text(h, size=11, weight=ft.FontWeight.BOLD)) for h in current_headers]
        data_table.rows = []

        display_count = min(len(filtered), 100)
        for i in range(display_count):
            row = filtered[i]
            cells = []
            for j in range(expected_cols):
                if j < len(row):
                    cell = row[j]
                    if j == amount_idx:
                        try:
                            cell = f"{int(cell):,}".replace(",", " ")
                        except:
                            pass
                    if j in [product_idx, supplier_idx] and cell and len(str(cell)) > 40:
                        cell = str(cell)[:40] + "..."
                else:
                    cell = "-"
                cells.append(ft.DataCell(ft.Text(str(cell) if cell else "-", size=10)))
            data_table.rows.append(ft.DataRow(cells=cells))

        if len(filtered) > 100:
            stats_container.content = ft.Text(f"📊 {len(filtered)} та (кўрсатилмоқда: 100) | 💰 {total_sum:,} сўм".replace(",", " "), size=13, weight=ft.FontWeight.BOLD, color="green")

        data_table.visible = True
        page.update()

    async def on_progress(count):
        progress_bar.value = min(count / 100, 1.0)
        status_text.value = f"⏳ Юкланмоқда: {count} қатор..."
        page.update()

    async def fetch_data(e):
        nonlocal all_filtered_data, current_headers, current_birja_key
        
        if not org_dropdown.value or not birja_dropdown.value:
            status_text.value = "❗ Ташкилот ва биржа турини танланг!"
            status_text.color = "red"
            status_text.visible = True
            page.update()
            return

        org_stir = org_dropdown.value
        current_birja_key = birja_dropdown.value
        stir = org_stir

        data_table.columns = [ft.DataColumn(ft.Text("..."))]
        data_table.rows = []
        data_table.visible = False
        
        fetch_btn.disabled = True
        show_filters_btn.disabled = True
        progress_bar.visible = True
        progress_bar.value = 0
        status_text.value = "🔄 Бошланди..."
        status_text.color = "blue"
        status_text.visible = True
        stats_container.visible = False
        page.update()

        try:
            timeout = aiohttp.ClientTimeout(total=60)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                fetch_func = {"fetch_direct": fetch_direct, "fetch_electron_dokon": fetch_electron_dokon, "fetch_milliy_dokon": fetch_milliy_dokon, "fetch_tender": fetch_tender, "fetch_auction": fetch_auction}[BIRJA_TYPES[current_birja_key]]
                raw_data = await fetch_func(session, stir, progress_callback=on_progress)

                now = datetime.now()
                filtered = []
                total_sum = 0
                for row in raw_data:
                    date_str, cost = None, 0
                    if current_birja_key == "тўғридан_тўғри":
                        date_str, cost = row[5], row[8]
                    elif current_birja_key in ["электрон_дўкон", "миллий_дўкон", "тендер"]:
                        date_str, cost = row[2], row[4]
                    elif current_birja_key == "аукцион":
                        date_str, cost = row[10], row[8]
                    if date_str and len(date_str) >= 7:
                        try:
                            y, m = int(date_str[:4]), int(date_str[5:7])
                            if y == now.year and m == now.month:
                                filtered.append(row)
                                try:
                                    total_sum += int(cost) if cost else 0
                                except:
                                    pass
                        except:
                            pass

                if not filtered:
                    status_text.value = f"ℹ️ {now.year}-{now.month:02d} да маълумот йўқ"
                    status_text.color = "grey"
                    page.update()
                    return

                all_filtered_data = filtered
                current_headers = HEADERS_MAP.get(current_birja_key, [])
                search_field.visible = True
                filter_category.visible = True
                min_amount.visible = True
                max_amount.visible = True
                apply_filters_btn.visible = True
                display_table(filtered)
                status_text.value = f"✅ Тугади! {len(filtered)} қатор"
                status_text.color = "green"
                page.update()
        except Exception as err:
            status_text.value = f"❌ Хатолик: {str(err)[:80]}"
            status_text.color = "red"
            page.update()
        finally:
            fetch_btn.disabled = False
            show_filters_btn.disabled = False
            progress_bar.visible = False
            page.update()

    fetch_btn = ft.ElevatedButton("🔍 Маълумот олиш", on_click=fetch_data, bgcolor="blue", color="white", height=50, expand=True)

    table_column = ft.Column(
        controls=[data_table],
        scroll=ft.ScrollMode.AUTO,
        height=400
    )

    main_view.controls = [
        ft.Text("📊 Xarid.uzex.uz", size=24, weight=ft.FontWeight.BOLD, color="blue", text_align=ft.TextAlign.CENTER),
        ft.Divider(height=15),
        org_dropdown,
        birja_dropdown,
        ft.Divider(height=10),
        fetch_btn,
        ft.Divider(height=10),
        progress_bar,
        status_text,
        ft.Divider(height=10),
        ft.Row([show_filters_btn, apply_filters_btn], alignment=ft.MainAxisAlignment.CENTER),
        ft.Divider(height=10),
        search_field,
        ft.Row([filter_category, min_amount, max_amount], wrap=True),
        ft.Divider(height=10),
        stats_container,
        ft.Divider(height=10),
        table_column,
    ]

    page.add(pin_view, main_view)

    def on_key_event(e):
        if e.key == "Enter" and pin_view.visible:
            check_pin(None)
    page.on_keyboard_event = on_key_event

if __name__ == "__main__":
    ft.app(target=main)
