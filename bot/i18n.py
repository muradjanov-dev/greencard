"""Bot matnlari: o'zbek, rus, ingliz."""
from __future__ import annotations

LANGS = {"uz": "🇺🇿 O'zbekcha", "ru": "🇷🇺 Русский", "en": "🇬🇧 English"}

TEXTS: dict[str, dict[str, str]] = {
    "uz": {
        "choose_lang": "Tilni tanlang / Выберите язык / Choose language",
        "welcome": (
            "Assalomu alaykum! 🇺🇸 Bu bot <b>DV Lottery (Green Card)</b> anketasini to'ldirishda yordam beradi.\n\n"
            "⚠️ <b>Muhim:</b>\n"
            "• Bu <b>norasmiy</b> yordamchi xizmat. Rasmiy sayt — <b>dvprogram.state.gov</b>, u yerda ariza topshirish <b>bepul</b>.\n"
            "• Bizning to'lov faqat anketani to'g'ri to'ldirish va topshirish xizmati uchun. <b>Yutuq kafolatlanmaydi</b> — g'oliblar tasodifiy tanlanadi.\n"
            "• Bir kishi <b>faqat bitta</b> ariza topshirishi mumkin. Ikkita ariza bo'lsa — ikkalasi ham bekor qilinadi.\n"
            "• Confirmation Number (tasdiqlash raqami) sizga beriladi — uni albatta saqlang.\n\n"
            "Davom etish orqali shaxsiy ma'lumotlaringizni ushbu xizmat uchun qayta ishlashga rozilik bildirasiz."
        ),
        "btn_agree": "✅ Roziman, boshlash",
        "btn_skip": "⏭ O'tkazib yuborish",
        "btn_confirm": "✅ Hammasi to'g'ri",
        "btn_edit": "✏️ Tahrirlash",
        "btn_restart": "🔄 Boshidan",
        "btn_pay": "💳 To'lash",
        "btn_approve": "✅ Tasdiqlash",
        "btn_reject": "❌ Rad etish",
        "sec_main": "👤 <b>Asosiy arizachi</b>",
        "sec_spouse": "💍 <b>Turmush o'rtog'i</b>",
        "sec_child": "👶 <b>{n}-farzand</b>",
        "q_last_name": "Familiya (pasportdagidek, lotin harflarida):",
        "q_first_name": "Ism (pasportdagidek, lotin harflarida):",
        "q_middle_name": "Otasining ismi (pasportda bo'lmasa — o'tkazib yuboring):",
        "q_gender": "Jinsi:",
        "q_birth_date": "Tug'ilgan sana (KK.OO.YYYY, masalan 25.03.1995):",
        "q_birth_city": "Tug'ilgan shahar/tuman (lotin harflarida):",
        "q_birth_country": "Tug'ilgan davlat (inglizcha, masalan Uzbekistan):",
        "q_eligibility_same": "Siz tug'ilgan davlatingiz orqali qatnashasizmi? (Ko'pchilik uchun — Ha)",
        "q_eligibility_country": "Qaysi davlat orqali qatnashasiz? (turmush o'rtog'ingiz yoki ota-onangiz tug'ilgan davlat):",
        "q_passport_number": "Xalqaro pasport raqami (masalan FA1234567):",
        "q_passport_country": "Pasportni bergan davlat (inglizcha):",
        "q_passport_expiry": "Pasport amal qilish muddati (KK.OO.YYYY):",
        "q_photo": (
            "📸 Rasm yuboring:\n• oq yoki och fon, to'g'ridan qarab\n• ko'zoynaksiz, bosh kiyimsiz (diniy holatlardan tashqari)\n"
            "• oxirgi 6 oy ichida olingan\n• kamida 600×600 piksel\n\n"
            "Iloji bo'lsa <b>fayl (hujjat)</b> sifatida yuboring — sifat yo'qolmaydi."
        ),
        "q_in_care_of": "In Care Of (pochta kimning qo'liga) — odatda bo'sh qoldiriladi:",
        "q_address1": "Manzil: ko'cha va uy raqami (lotin harflarida):",
        "q_address2": "Manzil, 2-qator (xonadon va h.k.):",
        "q_city": "Shahar/tuman:",
        "q_region": "Viloyat (masalan Tashkent region):",
        "q_postal_code": "Pochta indeksi:",
        "q_address_country": "Pochta manzili joylashgan davlat (inglizcha):",
        "q_residence_country": "Hozir qaysi davlatda yashaysiz? (inglizcha):",
        "q_phone": "Telefon raqami (+998...):",
        "q_email": "📧 Email manzil. <b>Muhim:</b> bu email sizga tegishli va unga kira olishingiz kerak — g'oliblar haqida xabar shu yerga kelishi mumkin:",
        "q_education": "Eng yuqori ma'lumotingiz:",
        "q_marital": "Oilaviy holatingiz:",
        "q_children_count": (
            "21 yoshga to'lmagan, turmush qurmagan farzandlaringiz soni (o'gay va asrab olinganlar ham, AQSh fuqarolaridan tashqari). "
            "Farzand bo'lmasa — 0:"
        ),
        "opt_gender_0": "Erkak", "opt_gender_1": "Ayol",
        "opt_eligibility_same_0": "Ha", "opt_eligibility_same_1": "Yo'q",
        "opt_education_0": "Faqat boshlang'ich maktab",
        "opt_education_1": "O'rta maktab (tugatmagan)",
        "opt_education_2": "O'rta maktab (attestat)",
        "opt_education_3": "Kollej / texnikum",
        "opt_education_4": "Oliygohda o'qigan (tugatmagan)",
        "opt_education_5": "Oliy ma'lumot (bakalavr)",
        "opt_education_6": "Magistraturada o'qigan (tugatmagan)",
        "opt_education_7": "Magistr",
        "opt_education_8": "Doktoranturada o'qigan (tugatmagan)",
        "opt_education_9": "Fan doktori (PhD)",
        "opt_marital_0": "Turmush qurmagan",
        "opt_marital_1": "Turmush qurgan (turmush o'rtog'i AQSh fuqarosi EMAS)",
        "opt_marital_2": "Turmush qurgan (turmush o'rtog'i AQSh fuqarosi/Green Card egasi)",
        "opt_marital_3": "Ajrashgan",
        "opt_marital_4": "Beva",
        "opt_marital_5": "Rasman alohida yashaydi",
        "err_latin": "❌ Faqat lotin harflaridan foydalaning (kirill harflari mumkin emas).",
        "err_too_long": "❌ Juda uzun.",
        "err_date": "❌ Sana formati noto'g'ri. Masalan: 25.03.1995",
        "err_date_past": "❌ Sana o'tmishda bo'lishi kerak.",
        "err_child_age": "❌ 21 yoshdan katta farzandlar anketaga kiritilmaydi.",
        "err_passport_expired": "❌ Pasport muddati o'tgan. Amaldagi pasport kerak.",
        "err_int": "❌ 0 dan 15 gacha son kiriting.",
        "err_email": "❌ Email noto'g'ri.",
        "err_phone": "❌ Telefon raqami noto'g'ri.",
        "err_passport": "❌ Pasport raqami noto'g'ri (faqat lotin harflari va raqamlar).",
        "err_choice": "❌ Iltimos, tugmalardan birini tanlang.",
        "err_need_photo": "❌ Iltimos, rasm yuboring.",
        "err_photo_read": "❌ Rasmni o'qib bo'lmadi. JPG yoki PNG yuboring.",
        "err_photo_small": "❌ Rasm juda kichik. Kamida 600×600 piksel bo'lishi kerak — fayl sifatida yuboring.",
        "err_photo_ratio": "❌ Rasm deyarli kvadrat bo'lishi kerak (yuz markazda).",
        "err_photo_size": "❌ Rasmni 240 KB ga sig'dirib bo'lmadi. Boshqa rasm yuboring.",
        "err_duplicate": "⛔ Bu pasport raqami bilan ariza allaqachon mavjud (#{id}). Bir kishi faqat bitta ariza topshira oladi!",
        "photo_ok": "✅ Rasm qabul qilindi (600×600, {kb} KB).",
        "review": "📋 <b>Anketani tekshiring:</b>\n\n{body}\n\nTahrirlash uchun maydon raqamini yuboring yoki tugmani bosing.",
        "edit_hint": "Qaysi maydonni o'zgartirmoqchisiz? Raqamini yuboring (masalan 3).",
        "edit_bad": "❌ Bunday raqam yo'q.",
        "submitted": "✅ Anketa saqlandi (#{id}).\n\nXizmat narxi: <b>{price}</b>.",
        "pay_manual": (
            "💳 Quyidagi kartaga <b>{price}</b> o'tkazing:\n<code>{card}</code>\n\n"
            "So'ng to'lov chekining skrinshotini shu yerga yuboring."
        ),
        "pay_title": "DV Lottery xizmati",
        "pay_desc": "Anketa #{id}ni to'ldirish va topshirish xizmati",
        "receipt_received": "⏳ Chek qabul qilindi. Admin tekshirgach xabar beramiz.",
        "paid": "✅ To'lov tasdiqlandi! Anketangiz navbatga qo'yildi. Topshirilgach Confirmation Number yuboriladi.",
        "pay_rejected": "❌ To'lov tasdiqlanmadi. Savollar bo'lsa admin bilan bog'laning.",
        "done": (
            "🎉 Arizangiz topshirildi!\n\n<b>Confirmation Number:</b> <code>{conf}</code>\n\n"
            "⚠️ Bu raqamni saqlab qo'ying! Natijani dvprogram.state.gov saytida (Entrant Status Check) "
            "shu raqam, familiya va tug'ilgan yil orqali tekshirasiz."
        ),
        "rejected": "❌ Arizangiz bo'yicha muammo: {reason}\nTuzatish uchun /new buyrug'ini bosing yoki admin bilan bog'laning.",
        "status_none": "Sizda hali ariza yo'q. Boshlash uchun /new",
        "status": "Ariza #{id}: <b>{status}</b>",
        "st_draft": "to'ldirilmoqda", "st_submitted": "to'lov kutilmoqda", "st_review": "to'lov tekshirilmoqda",
        "st_paid": "navbatda", "st_done": "topshirildi", "st_rejected": "rad etildi",
        "cancelled": "Bekor qilindi. Qaytadan boshlash: /new",
        "deleted": "🗑 Ma'lumotlaringiz o'chirildi.",
        "help": "/new — yangi anketa\n/status — ariza holati\n/lang — tilni o'zgartirish\n/cancel — bekor qilish\n/deletedata — ma'lumotlarimni o'chirish",
        "already_active": "Sizda faol ariza bor (#{id}, {status}). Holatini /status orqali ko'ring.",
        "no_value": "—",
        "lbl_spouse": "Turmush o'rtog'i", "lbl_child": "{n}-farzand",
    },
    "ru": {
        "choose_lang": "Tilni tanlang / Выберите язык / Choose language",
        "welcome": (
            "Здравствуйте! 🇺🇸 Этот бот поможет заполнить анкету <b>DV Lottery (Green Card)</b>.\n\n"
            "⚠️ <b>Важно:</b>\n"
            "• Это <b>неофициальный</b> сервис-помощник. Официальный сайт — <b>dvprogram.state.gov</b>, подача там <b>бесплатна</b>.\n"
            "• Наша оплата — только за услугу правильного заполнения и подачи. <b>Выигрыш не гарантируется</b> — победители выбираются случайно.\n"
            "• Один человек может подать <b>только одну</b> заявку. При двух заявках обе аннулируются.\n"
            "• Вы получите Confirmation Number — обязательно сохраните его.\n\n"
            "Продолжая, вы соглашаетесь на обработку ваших персональных данных для этой услуги."
        ),
        "btn_agree": "✅ Согласен, начать",
        "btn_skip": "⏭ Пропустить",
        "btn_confirm": "✅ Всё верно",
        "btn_edit": "✏️ Изменить",
        "btn_restart": "🔄 Заново",
        "btn_pay": "💳 Оплатить",
        "btn_approve": "✅ Подтвердить",
        "btn_reject": "❌ Отклонить",
        "sec_main": "👤 <b>Основной заявитель</b>",
        "sec_spouse": "💍 <b>Супруг(а)</b>",
        "sec_child": "👶 <b>Ребёнок {n}</b>",
        "q_last_name": "Фамилия (как в паспорте, латиницей):",
        "q_first_name": "Имя (как в паспорте, латиницей):",
        "q_middle_name": "Отчество (если нет в паспорте — пропустите):",
        "q_gender": "Пол:",
        "q_birth_date": "Дата рождения (ДД.ММ.ГГГГ, например 25.03.1995):",
        "q_birth_city": "Город/район рождения (латиницей):",
        "q_birth_country": "Страна рождения (по-английски, например Uzbekistan):",
        "q_eligibility_same": "Вы участвуете по стране рождения? (Для большинства — Да)",
        "q_eligibility_country": "По какой стране участвуете? (страна рождения супруга или родителей):",
        "q_passport_number": "Номер загранпаспорта (например FA1234567):",
        "q_passport_country": "Страна выдачи паспорта (по-английски):",
        "q_passport_expiry": "Срок действия паспорта (ДД.ММ.ГГГГ):",
        "q_photo": (
            "📸 Отправьте фото:\n• белый или светлый фон, взгляд прямо\n• без очков и головного убора (кроме религиозных)\n"
            "• сделано за последние 6 месяцев\n• минимум 600×600 пикселей\n\n"
            "По возможности отправьте <b>файлом (документом)</b> — без потери качества."
        ),
        "q_in_care_of": "In Care Of (на чьё имя почта) — обычно оставляют пустым:",
        "q_address1": "Адрес: улица и дом (латиницей):",
        "q_address2": "Адрес, строка 2 (квартира и т.д.):",
        "q_city": "Город/район:",
        "q_region": "Область (например Tashkent region):",
        "q_postal_code": "Почтовый индекс:",
        "q_address_country": "Страна почтового адреса (по-английски):",
        "q_residence_country": "В какой стране вы сейчас живёте? (по-английски):",
        "q_phone": "Телефон (+998...):",
        "q_email": "📧 Email. <b>Важно:</b> он должен принадлежать вам, и у вас должен быть к нему доступ:",
        "q_education": "Ваше высшее образование:",
        "q_marital": "Семейное положение:",
        "q_children_count": (
            "Количество неженатых детей младше 21 года (включая приёмных и усыновлённых, кроме граждан США). "
            "Если детей нет — 0:"
        ),
        "opt_gender_0": "Мужской", "opt_gender_1": "Женский",
        "opt_eligibility_same_0": "Да", "opt_eligibility_same_1": "Нет",
        "opt_education_0": "Только начальная школа",
        "opt_education_1": "Средняя школа (без аттестата)",
        "opt_education_2": "Средняя школа (аттестат)",
        "opt_education_3": "Колледж / техникум",
        "opt_education_4": "Неоконченное высшее",
        "opt_education_5": "Высшее (бакалавр)",
        "opt_education_6": "Неоконченная магистратура",
        "opt_education_7": "Магистр",
        "opt_education_8": "Неоконченная докторантура",
        "opt_education_9": "Доктор наук (PhD)",
        "opt_marital_0": "Не женат / не замужем",
        "opt_marital_1": "В браке (супруг(а) НЕ гражданин США)",
        "opt_marital_2": "В браке (супруг(а) гражданин/резидент США)",
        "opt_marital_3": "Разведён(а)",
        "opt_marital_4": "Вдовец / вдова",
        "opt_marital_5": "Официально раздельно проживаем",
        "err_latin": "❌ Используйте только латинские буквы (кириллица недопустима).",
        "err_too_long": "❌ Слишком длинно.",
        "err_date": "❌ Неверный формат даты. Например: 25.03.1995",
        "err_date_past": "❌ Дата должна быть в прошлом.",
        "err_child_age": "❌ Дети старше 21 года в анкету не включаются.",
        "err_passport_expired": "❌ Срок паспорта истёк. Нужен действующий паспорт.",
        "err_int": "❌ Введите число от 0 до 15.",
        "err_email": "❌ Неверный email.",
        "err_phone": "❌ Неверный номер телефона.",
        "err_passport": "❌ Неверный номер паспорта (только латиница и цифры).",
        "err_choice": "❌ Пожалуйста, выберите одну из кнопок.",
        "err_need_photo": "❌ Пожалуйста, отправьте фото.",
        "err_photo_read": "❌ Не удалось прочитать фото. Отправьте JPG или PNG.",
        "err_photo_small": "❌ Фото слишком маленькое. Нужно минимум 600×600 — отправьте файлом.",
        "err_photo_ratio": "❌ Фото должно быть почти квадратным (лицо по центру).",
        "err_photo_size": "❌ Не удалось уложить фото в 240 КБ. Отправьте другое.",
        "err_duplicate": "⛔ Заявка с этим номером паспорта уже существует (#{id}). Один человек — только одна заявка!",
        "photo_ok": "✅ Фото принято (600×600, {kb} КБ).",
        "review": "📋 <b>Проверьте анкету:</b>\n\n{body}\n\nДля изменения отправьте номер поля или нажмите кнопку.",
        "edit_hint": "Какое поле изменить? Отправьте номер (например 3).",
        "edit_bad": "❌ Нет такого номера.",
        "submitted": "✅ Анкета сохранена (#{id}).\n\nСтоимость услуги: <b>{price}</b>.",
        "pay_manual": (
            "💳 Переведите <b>{price}</b> на карту:\n<code>{card}</code>\n\n"
            "Затем отправьте сюда скриншот чека."
        ),
        "pay_title": "Услуга DV Lottery",
        "pay_desc": "Заполнение и подача анкеты #{id}",
        "receipt_received": "⏳ Чек получен. Сообщим после проверки администратором.",
        "paid": "✅ Оплата подтверждена! Анкета в очереди. После подачи пришлём Confirmation Number.",
        "pay_rejected": "❌ Оплата не подтверждена. По вопросам обратитесь к администратору.",
        "done": (
            "🎉 Ваша заявка подана!\n\n<b>Confirmation Number:</b> <code>{conf}</code>\n\n"
            "⚠️ Сохраните этот номер! Результат проверяется на dvprogram.state.gov (Entrant Status Check) "
            "по этому номеру, фамилии и году рождения."
        ),
        "rejected": "❌ Проблема с заявкой: {reason}\nДля исправления нажмите /new или свяжитесь с администратором.",
        "status_none": "У вас пока нет заявки. Начать: /new",
        "status": "Заявка #{id}: <b>{status}</b>",
        "st_draft": "заполняется", "st_submitted": "ожидает оплаты", "st_review": "оплата проверяется",
        "st_paid": "в очереди", "st_done": "подана", "st_rejected": "отклонена",
        "cancelled": "Отменено. Начать заново: /new",
        "deleted": "🗑 Ваши данные удалены.",
        "help": "/new — новая анкета\n/status — статус заявки\n/lang — сменить язык\n/cancel — отменить\n/deletedata — удалить мои данные",
        "already_active": "У вас есть активная заявка (#{id}, {status}). Статус: /status",
        "no_value": "—",
        "lbl_spouse": "Супруг(а)", "lbl_child": "Ребёнок {n}",
    },
    "en": {
        "choose_lang": "Tilni tanlang / Выберите язык / Choose language",
        "welcome": (
            "Hello! 🇺🇸 This bot helps you fill in the <b>DV Lottery (Green Card)</b> entry form.\n\n"
            "⚠️ <b>Important:</b>\n"
            "• This is an <b>unofficial</b> assistance service. The official site is <b>dvprogram.state.gov</b>, where entry is <b>free</b>.\n"
            "• Our fee covers only the form filling and submission service. <b>Winning is not guaranteed</b> — winners are selected at random.\n"
            "• One person may submit <b>only one</b> entry. Multiple entries disqualify the person.\n"
            "• You will receive your Confirmation Number — be sure to keep it.\n\n"
            "By continuing you consent to the processing of your personal data for this service."
        ),
        "btn_agree": "✅ I agree, start",
        "btn_skip": "⏭ Skip",
        "btn_confirm": "✅ All correct",
        "btn_edit": "✏️ Edit",
        "btn_restart": "🔄 Start over",
        "btn_pay": "💳 Pay",
        "btn_approve": "✅ Approve",
        "btn_reject": "❌ Reject",
        "sec_main": "👤 <b>Principal entrant</b>",
        "sec_spouse": "💍 <b>Spouse</b>",
        "sec_child": "👶 <b>Child {n}</b>",
        "q_last_name": "Last name (as in passport, Latin letters):",
        "q_first_name": "First name (as in passport, Latin letters):",
        "q_middle_name": "Middle name (skip if not in passport):",
        "q_gender": "Gender:",
        "q_birth_date": "Date of birth (DD.MM.YYYY, e.g. 25.03.1995):",
        "q_birth_city": "City/district of birth (Latin letters):",
        "q_birth_country": "Country of birth (in English, e.g. Uzbekistan):",
        "q_eligibility_same": "Are you claiming eligibility through your country of birth? (Yes for most people)",
        "q_eligibility_country": "Which country are you claiming eligibility through? (spouse's or parents' country of birth):",
        "q_passport_number": "Passport number (e.g. FA1234567):",
        "q_passport_country": "Passport issuing country (in English):",
        "q_passport_expiry": "Passport expiration date (DD.MM.YYYY):",
        "q_photo": (
            "📸 Send a photo:\n• white or light background, looking straight\n• no glasses, no head covering (except religious)\n"
            "• taken within the last 6 months\n• at least 600×600 pixels\n\n"
            "Send it as a <b>file (document)</b> if possible to keep the quality."
        ),
        "q_in_care_of": "In Care Of (mailing address) — usually left empty:",
        "q_address1": "Address line 1: street and house (Latin letters):",
        "q_address2": "Address line 2 (apartment etc.):",
        "q_city": "City/town:",
        "q_region": "District/province/state (e.g. Tashkent region):",
        "q_postal_code": "Postal code:",
        "q_address_country": "Country of mailing address (in English):",
        "q_residence_country": "Country where you live today (in English):",
        "q_phone": "Phone number (+998...):",
        "q_email": "📧 Email address. <b>Important:</b> it must be yours and you must have access to it:",
        "q_education": "Highest level of education:",
        "q_marital": "Current marital status:",
        "q_children_count": (
            "Number of unmarried children under 21 (including step- and adopted children, except U.S. citizens). "
            "If none — 0:"
        ),
        "opt_gender_0": "Male", "opt_gender_1": "Female",
        "opt_eligibility_same_0": "Yes", "opt_eligibility_same_1": "No",
        "opt_education_0": "Primary school only",
        "opt_education_1": "Some high school, no diploma",
        "opt_education_2": "High school diploma",
        "opt_education_3": "Vocational school",
        "opt_education_4": "Some university courses",
        "opt_education_5": "University degree",
        "opt_education_6": "Some graduate-level courses",
        "opt_education_7": "Master's degree",
        "opt_education_8": "Some doctorate-level courses",
        "opt_education_9": "Doctorate",
        "opt_marital_0": "Unmarried",
        "opt_marital_1": "Married (spouse is NOT a U.S. citizen/LPR)",
        "opt_marital_2": "Married (spouse IS a U.S. citizen/LPR)",
        "opt_marital_3": "Divorced",
        "opt_marital_4": "Widowed",
        "opt_marital_5": "Legally separated",
        "err_latin": "❌ Use Latin letters only (no Cyrillic).",
        "err_too_long": "❌ Too long.",
        "err_date": "❌ Wrong date format. Example: 25.03.1995",
        "err_date_past": "❌ The date must be in the past.",
        "err_child_age": "❌ Children aged 21 or older are not included.",
        "err_passport_expired": "❌ Passport has expired. A valid passport is required.",
        "err_int": "❌ Enter a number from 0 to 15.",
        "err_email": "❌ Invalid email.",
        "err_phone": "❌ Invalid phone number.",
        "err_passport": "❌ Invalid passport number (Latin letters and digits only).",
        "err_choice": "❌ Please choose one of the buttons.",
        "err_need_photo": "❌ Please send a photo.",
        "err_photo_read": "❌ Could not read the photo. Send a JPG or PNG.",
        "err_photo_small": "❌ Photo is too small. At least 600×600 is required — send it as a file.",
        "err_photo_ratio": "❌ The photo must be nearly square (face centered).",
        "err_photo_size": "❌ Could not fit the photo into 240 KB. Send another one.",
        "err_duplicate": "⛔ An entry with this passport number already exists (#{id}). One person — one entry only!",
        "photo_ok": "✅ Photo accepted (600×600, {kb} KB).",
        "review": "📋 <b>Review your form:</b>\n\n{body}\n\nTo edit, send the field number or press a button.",
        "edit_hint": "Which field do you want to change? Send its number (e.g. 3).",
        "edit_bad": "❌ No such number.",
        "submitted": "✅ Form saved (#{id}).\n\nService price: <b>{price}</b>.",
        "pay_manual": (
            "💳 Transfer <b>{price}</b> to this card:\n<code>{card}</code>\n\n"
            "Then send a screenshot of the receipt here."
        ),
        "pay_title": "DV Lottery service",
        "pay_desc": "Filling and submitting entry #{id}",
        "receipt_received": "⏳ Receipt received. We will notify you after the admin checks it.",
        "paid": "✅ Payment confirmed! Your entry is queued. We will send the Confirmation Number after submission.",
        "pay_rejected": "❌ Payment was not confirmed. Contact the admin if you have questions.",
        "done": (
            "🎉 Your entry has been submitted!\n\n<b>Confirmation Number:</b> <code>{conf}</code>\n\n"
            "⚠️ Keep this number! Check results at dvprogram.state.gov (Entrant Status Check) "
            "using this number, your last name and birth year."
        ),
        "rejected": "❌ Problem with your entry: {reason}\nPress /new to fix it or contact the admin.",
        "status_none": "You have no entry yet. Start: /new",
        "status": "Entry #{id}: <b>{status}</b>",
        "st_draft": "in progress", "st_submitted": "awaiting payment", "st_review": "payment under review",
        "st_paid": "queued", "st_done": "submitted", "st_rejected": "rejected",
        "cancelled": "Cancelled. Start again: /new",
        "deleted": "🗑 Your data has been deleted.",
        "help": "/new — new form\n/status — entry status\n/lang — change language\n/cancel — cancel\n/deletedata — delete my data",
        "already_active": "You have an active entry (#{id}, {status}). Check it with /status",
        "no_value": "—",
        "lbl_spouse": "Spouse", "lbl_child": "Child {n}",
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    text = TEXTS.get(lang, TEXTS["uz"]).get(key) or TEXTS["uz"][key]
    return text.format(**kwargs) if kwargs else text
