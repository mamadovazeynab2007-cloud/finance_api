# Şəxsi Maliyyə İdarəetməsi REST API (`finance_api`)

Bu layihə şəxsi gəlir və xərc qeydlərini idarə etmək üçün **FastAPI** və **SQLite** (`aiosqlite`) əsasında hazırlanmış REST API-dir. Layihədə ORM istifadə olunmadan birbaşa asinxron SQL sorğuları icra edilir, girişə nəzarət isə `X-Token` başlığı vasitəsilə həyata keçirilir.

## Layihənin Strukturu

- `main.py` — FastAPI tətbiqinin əsas giriş nöqtəsi və router-lərin qoşulması
- `auth.py` — `X-Token` başlığı ilə autentifikasiya məntiqi
- `schemas.py` — giriş və çıxış verilənləri üçün Pydantic modelləri (`RecordCreate`, `RecordResponse`)
- `database.py` — `aiosqlite` vasitəsilə verilənlər bazası bağlantısı və cədvəlin yaradılması
- `routers/records.py` — maliyyə qeydləri üzrə CRUD marşrutları
- `requirements.txt` — layihə üçün tələb olunan Python paketləri
- `screenshots/` — Swagger UI üzərindən çəkilmiş uğurlu və xəta cavablarının ekran görüntüləri

## Quraşdırma və İşə Salma

1. Layihə qovluğuna keçin və virtual mühit yaradıb aktivləşdirin:
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   ```

2. Tələb olunan paketləri quraşdırın:
   ```powershell
   pip install -r requirements.txt
   ```

3. Serveri işə salın:
   ```powershell
   uvicorn main:app --reload
   ```

4. İnteraktiv sənədləşmə və test üçün brauzerdə bu ünvanı açın:
   `[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)`

## API Marşrutları və Ekran Görüntüləri

Bütün sorğularda `X-Token` başlığı ötürülməlidir (`201`, `200`, `401`, `404` və `422` status kodları `screenshots/` qovluğunda sənədləşdirilib):

- `POST /records` — yeni gəlir/xərc qeydi əlavə edir (`201 Created`, səhv məlumatda `422 Unprocessable Entity`)
- `GET /records` — bütün qeydləri qaytarır (`200 OK`)
- `GET /records/{record_id}` — göstərilən `id`-yə uyğun qeydi qaytarır (`200 OK`, tapılmadıqda `404 Not Found`)
- `DELETE /records/{record_id}` — göstərilən `id`-yə uyğun qeydi silir (`200 OK`, tapılmadıqda `404 Not Found`)
- Yanlış və ya boş `X-Token` göndərildikdə `401 Unauthorized` qaytarılır.

## Nəzərdənkeçirmə Sualları və Cavablar

### 1. Token autentifikasiyası üçün niyə dependency (və ya middleware) seçdiniz və bu seçimin bir üstünlüyü nədir?
Token yoxlanışı üçün FastAPI-nin dependency mexanizmindən istifadə etdim, çünki bu yanaşma autentifikasiya məntiqini marşrut funksiyalarının özündən ayrı və səliqəli saxlayır. Lazım olan endpoint-lərə asanlıqla qoşula bilir və token düzgün olmadıqda dərhal `401` cavabı qaytarır. Bunun əsas üstünlüyü kodun təkrarlanmasının qarşısını alması və gələcəkdə autentifikasiya qaydasını yalnız bir yerdə dəyişməyə imkan verməsidir.

### 2. Parametrləşdirilmiş sorğular niyə f-string ilə qurulan SQL sorğularından daha təhlükəsizdir? Zərər vura biləcək giriş nümunəsi göstərin.
SQL sorğularını f-string ilə qurmaq istifadəçidən gələn mətnin birbaşa əmr kimi yorumlanmasına və SQL Injection hücumlarına yol aça bilər. Parametrləşdirilmiş sorğularda isə dəyərlər sorğu strukturundan ayrı ötürülür və verilənlər bazası sürücüsü onları təhlükəsiz şəkildə emal edir. Məsələn, mətn sahəsinə `'; DROP TABLE records; --` kimi bir dəyər daxil edilsə, f-string istifadə edildikdə cədvəlin silinməsi kimi ağır zərər yaranar, parametrləşdirilmiş sorğuda isə bu sadəcə adi mətn kimi qəbul olunur.

### 3. `RecordCreate` və `RecordResponse` modelləri arasındakı fərq nədir və niyə onları ayrı saxlamaq lazımdır?
`RecordCreate` istifadəçidən yeni qeyd yaradılarkən gələn giriş məlumatlarını yoxlayır və bu mərhələdə hələ verilənlər bazası tərəfindən yaradılan `id` sahəsi olmur. `RecordResponse` isə API-dən geri qaytarılan cavabın strukturunu müəyyən edir və yaradılmış qeydin `id` dəyərini də daxil edir. Onları ayrı saxlamaq giriş və çıxış qaydalarını bir-birindən ayırır, artıq və ya daxili sahələrin qəbul edilməsinin qarşısını alır və API müqaviləsini daha aydın edir.

### 4. İstifadəçi düzgün token və body ilə `POST /records` göndərdikdə sorğu addım-addım hansı fayllardan keçir?
Əvvəlcə sorğu `main.py` faylında yaradılmış FastAPI tətbiqinə çatır və `routers/records.py` daxilindəki uyğun marşruta yönləndirilir. Orada `auth.py` vasitəsilə `X-Token` başlığı yoxlanılır, eyni zamanda `schemas.py`-dəki `RecordCreate` modeli ilə göndərilən JSON gövdəsi validasiyadan keçir. Daha sonra `routers/records.py` verilənlər bazası əməliyyatı üçün `database.py` funksiyalarını çağırır, qeyd SQLite bazasına yazılır və nəticə `RecordResponse` formatında istifadəçiyə qaytarılır.

### 5. Qarşılaşdığınız ən çətin xəta hansı oldu və onu necə həll etdiniz?
Ən çətin məqamlardan biri işləmə mühiti və fayl yollarının uyğunsuzluğu ilə bağlı `uvicorn` başladılarkən modulun tapılmaması və xəta ssenarilərinin tam düzgün cavab verdiyinə əmin olmaq idi. Terminalın düzgün layihə qovluğunda işlədiyini yoxladım, virtual mühiti həmin qovluqda yenidən qurub `requirements.txt` ilə paketləri yerləşdirdim. Bundan sonra həm uğurlu sorğuları, həm də `401`, `404` və `422` status kodlarını Swagger UI üzərindən ardıcıl yoxlayıb nəticələri qeyd etdim.