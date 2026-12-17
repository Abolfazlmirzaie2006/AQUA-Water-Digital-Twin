# AQUA — Water Process Digital Twin

**Siemens S7-1500 · PID_Compact · OPC UA · Python · Three.js**

[English](#english) | [فارسی](#فارسی)

## English

### Overview

AQUA is a fully virtual water-level control project built in a Software-in-the-Loop (SIL) environment, with no physical PLC or field equipment. Siemens PID_Compact executes on the virtual S7-1500 PLC; Python simulates the physical process, and the web HMI displays live process data.

### System architecture

```mermaid
flowchart LR
    PLC["S7-1500 / PID_Compact"] <-->|"OPC UA: commands & feedback"| PY["Python / FastAPI / Physics"]
    PY <-->|"REST API & WebSocket"| HMI["HTML / Three.js / HMI"]
```

- **PLC:** LAD programming, closed-loop level control and Siemens PID tuning.
- **Python:** motor dynamics, centrifugal pump, tank mass balance, consumer valve, OPC UA client and FastAPI server.
- **Web HMI:** interactive 3D process view, live SP/PV/MV trends, control error, flow and volume indicators, operator requests, CSV export and full-screen presentation. A live schematic is available if 3D cannot load.

### Technology stack

| Component | Configuration |
|---|---|
| Engineering software | TIA Portal V21 |
| PLC simulation | S7-PLCSIM Advanced V8.0 |
| Controller | Siemens PID_Compact (LAD) |
| Communication | OPC UA |
| Backend | Python 3.12, asyncua 1.1.8, FastAPI, Uvicorn |
| Frontend | HTML, CSS, JavaScript, Three.js |
| Telemetry | REST API and WebSocket |

### Quick start — Windows

Clone this repository and open its root folder in VS Code. Install Python 3.12, then run in PowerShell:

```powershell
.\setup.cmd
.\run_mock.cmd
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). Mock mode is a standalone test using a simple Python PID, without Siemens software. Three.js is loaded from a CDN and needs internet access for 3D rendering.

For the Siemens controller:

1. Open the included [TIA Portal V21 project archive](TIA%20Portal/PID_3D_SIMU_OPC_V1.0.zap21) in TIA Portal and retrieve it to a local project directory.
2. Start PLCSIM Advanced in TCP/IP mode, configure the virtual network, download the project and set the CPU to RUN. Use the existing DB symbols and OPC UA server configuration.
3. The example endpoint is `opc.tcp://192.168.0.10:4840`. Verify the endpoint and NodeIds in `opcua_nodes.json`.
4. Stop the mock server before switching to PLC mode:

```powershell
.\run_plc.cmd
```

Check communication in a second terminal:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/state
```

Expect `mode: plc`, `connected: True`, and an empty `error`. Monitor the changing Heartbeat in TIA Portal. If the namespace or PLC structure changes, rediscover the eight tags:

```powershell
& ".\.venv312\Scripts\python.exe" discover_opcua.py
```

### OPC UA data contract

The PLC hosts the OPC UA server. Python is the client. Access below is relative to Python; names are symbolic members of `DB_Twin`.

| Tag | Type | Access | Unit |
|---|---|---|---|
| LevelPct | REAL | Write | % |
| MotorRPM | REAL | Write | rpm |
| InletLPM | REAL | Write | L/min |
| OutletLPM | REAL | Write | L/min |
| Heartbeat | INT | Write | Counter |
| SpeedCmd | REAL | Read | % |
| SetpointPct | REAL | Read/write | % |
| Enable | BOOL | Read/write | Run request |

The configuration uses namespace 3 from the demonstrated setup. Namespace indices are server-specific. In PLC mode, Python does not execute PID. Connect `SetpointPct` to SP, `LevelPct` to PV, and the final PLC motor command to `SpeedCmd`. Do not overwrite the five simulation feedback tags in LAD.

### Physics model and commissioning

- Cylindrical tank: diameter 1 m, height 2 m, capacity about 1,571 L.
- Motor: first-order speed response, nominal 1,450 rpm and 1.5 s time constant.
- Pump: simplified head curve and static lift; consumer valve models gravity discharge.
- The tank level is calculated from conservation of volume: `A dh/dt = Qin − Qout − Qspill`.
- Nominal simulation step: 100 ms; the actual OPC UA cycle may differ.

During commissioning on the original setup, Siemens Fine Tuning completed successfully. At the observed steady operating point, SP and PV were both 54% at displayed precision, with inlet and outlet flows of approximately 71.92 L/min. This result is an observed operating point, not validation across all loads and setpoints.

### Repository structure

```text
TIA Portal/            Native TIA V21 project archive (.zap21)
plc/                   Illustrative legacy SCL reference
web/index.html         Live browser dashboard and 3D scene
main.py                FastAPI and OPC UA communication
plant.py               Physics model and mock PID
opcua_write.py          Value-only OPC UA write helper
opcua_nodes.json        Endpoint and tag mapping
discover_opcua.py       Tag discovery / permission checks
requirements.txt       Python dependencies
setup.cmd              Environment setup and tests
run_plc.cmd            PLC mode
run_mock.cmd           Mock mode
test_plant.py          Process-model tests
test_opcua_write.py     OPC UA write encoding tests
```

### Limitations and security

This is an educational, isolated virtual simulation, not a validated industrial safety or hydraulic system. The model is simplified and not calibrated against real equipment. PLC logic must implement stop, interlocks and loss-of-heartbeat handling; an HMI request is not a safety function or confirmation of PLC execution. Anonymous, unencrypted OPC UA is only for the isolated simulation network. Do not expose the web service to the internet or use this application on physical machinery. The original controller commissioning was demonstrated; the archived project and redesigned frontend should be rechecked after restoring or upgrading them.

---

## فارسی

### معرفی پروژه

AQUA یک پروژه دوقلوی دیجیتال و کنترل سطح آب به روش Software-in-the-Loop (SIL) است که بدون استفاده از PLC واقعی یا تجهیزات فیزیکی اجرا می‌شود. کنترلر PID_Compact در PLC مجازی زیمنس اجرا شده، پایتون رفتار فیزیکی فرایند را شبیه‌سازی می‌کند و رابط وب داده‌ها را به‌صورت زنده نمایش می‌دهد.

### معماری سیستم

```mermaid
flowchart LR
    PLC["PLC / PID_Compact"] <-->|"OPC UA"| PY["Python / Physics Engine"]
    PY <-->|"REST API / WebSocket"| HMI["HTML / Three.js / HMI"]
```

- **PLC:** برنامه‌نویسی LAD، کنترل حلقه‌بسته سطح و تیونینگ PID زیمنس.
- **Python:** مدل دینامیکی موتور، پمپ سانتریفیوژ، موازنه حجم مخزن، شیر مصرف‌کننده، کلاینت OPC UA و سرور FastAPI.
- **رابط وب:** محیط سه‌بعدی تعاملی، نمودار زنده SP/PV/MV، نمایش خطای کنترل، دبی و حجم آب، فرمان‌های اپراتوری، خروجی CSV و حالت تمام‌صفحه. در صورت عدم بارگیری گرافیک سه‌بعدی، نمای شماتیک زنده نمایش داده می‌شود.

### تکنولوژی‌های پروژه

| بخش | مشخصات |
|---|---|
| نرم‌افزار مهندسی | TIA Portal V21 |
| شبیه‌ساز PLC | S7-PLCSIM Advanced V8.0 |
| کنترلر | Siemens PID_Compact در LAD |
| ارتباط صنعتی | OPC UA |
| بک‌اند | Python 3.12، asyncua 1.1.8، FastAPI، Uvicorn |
| رابط گرافیکی | HTML، CSS، JavaScript، Three.js |
| تبادل داده وب | REST API و WebSocket |

### نصب و اجرا در ویندوز

پروژه را دانلود یا Clone کنید و پوشه اصلی آن را در VS Code باز کنید. پس از نصب Python 3.12، دستورات زیر را در PowerShell اجرا کنید:

```powershell
.\setup.cmd
.\run_mock.cmd
```

آدرس [http://127.0.0.1:8000](http://127.0.0.1:8000) را در مرورگر باز کنید. حالت Mock بدون PLCSIM و با PID ساده پایتون اجرا می‌شود. برای بارگیری Three.js از CDN و نمایش سه‌بعدی، اینترنت لازم است.

برای اتصال به PLC مجازی:

1. [آرشیو پروژه TIA Portal V21](TIA%20Portal/PID_3D_SIMU_OPC_V1.0.zap21) را در TIA باز و در مسیر محلی بازیابی کنید.
2. PLCSIM Advanced را در حالت TCP/IP راه‌اندازی کنید، شبکه مجازی را تنظیم کنید و پس از دانلود برنامه، CPU را در وضعیت RUN قرار دهید. نمادهای DB و تنظیمات OPC UA را حفظ کنید.
3. آدرس نمونه سرور `opc.tcp://192.168.0.10:4840` است. آدرس و NodeIdها را در `opcua_nodes.json` بررسی کنید.
4. سرور Mock را متوقف کرده و حالت PLC را اجرا کنید:

```powershell
.\run_plc.cmd
```

بررسی ارتباط در ترمینال دوم:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/state
```

در نتیجه باید `mode: plc`، `connected: True` و مقدار خالی `error` مشاهده شود. متغیر Heartbeat را در Watch Table مانیتور کنید. در صورت تغییر Namespace یا ساختار PLC، آدرس‌ها را مجدداً استخراج کنید:

```powershell
& ".\.venv312\Scripts\python.exe" discover_opcua.py
```

### جدول تبادل داده OPC UA

PLC نقش Server و پایتون نقش Client را دارد. دسترسی‌ها نسبت به پایتون هستند و تمام متغیرها در دیتابلاک `DB_Twin` قرار دارند.

| تگ | نوع داده | دسترسی | واحد |
|---|---|---|---|
| LevelPct | REAL | نوشتن | درصد سطح |
| MotorRPM | REAL | نوشتن | دور بر دقیقه |
| InletLPM | REAL | نوشتن | لیتر بر دقیقه |
| OutletLPM | REAL | نوشتن | لیتر بر دقیقه |
| Heartbeat | INT | نوشتن | شمارنده |
| SpeedCmd | REAL | خواندن | درصد فرمان |
| SetpointPct | REAL | خواندن/نوشتن | درصد |
| Enable | BOOL | خواندن/نوشتن | درخواست روشن شدن |

Namespace شماره ۳ مربوط به تنظیمات آزمایش‌شده است و ممکن است در سرور دیگر متفاوت باشد. در حالت PLC، پایتون هیچ محاسبه PID انجام نمی‌دهد. SetpointPct به SP و LevelPct به PV متصل می‌شود و فرمان نهایی PLC در SpeedCmd قرار می‌گیرد. پنج متغیر فیدبک شبیه‌سازی نباید توسط LAD بازنویسی شوند.

### مدل فیزیکی و نتیجه تیونینگ

- مخزن استوانه‌ای با قطر ۱ متر، ارتفاع ۲ متر و ظرفیت تقریبی ۱۵۷۱ لیتر.
- مدل مرتبه اول سرعت موتور با دور نامی ۱۴۵۰ RPM و ثابت زمانی ۱٫۵ ثانیه.
- منحنی ساده‌شده پمپ، ارتفاع استاتیک و خروجی ثقلی از طریق شیر مصرف‌کننده.
- محاسبه سطح از معادله پایستگی حجم: `A dh/dt = Qin − Qout − Qspill`.
- گام اسمی شبیه‌سازی ۱۰۰ میلی‌ثانیه؛ زمان واقعی چرخه OPC UA ممکن است متفاوت باشد.

در راه‌اندازی قبلی، Fine Tuning زیمنس با موفقیت به پایان رسید. در نقطه کاری مشاهده‌شده، SP و PV هر دو با دقت نمایش ۵۴ درصد و دبی ورودی و خروجی تقریباً ۷۱٫۹۲ لیتر بر دقیقه بودند. این نتیجه مربوط به یک نقطه کاری است و عملکرد تمام نقاط تنظیم و بارها را اثبات نمی‌کند.

### ساختار مخزن GitHub

| مسیر | کاربرد |
|---|---|
| `TIA Portal/` | آرشیو پروژه اصلی TIA V21 |
| `plc/` | نمونه مرجع قدیمی SCL |
| `web/index.html` | رابط گرافیکی و محیط سه‌بعدی |
| `main.py` | سرور و ارتباط OPC UA |
| `plant.py` | مدل فیزیکی و PID آزمایشی |
| `opcua_write.py` | نوشتن مقدار بدون Timestamp اضافی |
| `opcua_nodes.json` | تنظیمات آدرس‌ها |
| `discover_opcua.py` | شناسایی تگ‌ها |
| `setup.cmd` | نصب و تست |
| `run_plc.cmd` / `run_mock.cmd` | اجرای حالت PLC یا Mock |
| `test_plant.py` / `test_opcua_write.py` | تست مدل و بسته نوشتن |

### محدودیت‌ها و امنیت

این پروژه صرفاً برای آموزش و شبیه‌سازی مجازی و ایزوله است. مدل فیزیکی ساده‌سازی شده و با تجهیزات واقعی کالیبره نشده است. منطق توقف، اینترلاک و قطع Heartbeat باید در PLC پیاده‌سازی و آزمایش شود. فرمان HMI به معنی تأیید اجرای فرمان یا عملکرد حفاظتی نیست. ارتباط OPC UA بدون رمزنگاری و Anonymous فقط برای شبکه آزمایشی ایزوله است. سرور وب را در اینترنت منتشر نکنید و این برنامه را برای ماشین‌آلات واقعی به کار نبرید. تیونینگ نسخه اولیه مشاهده شده است؛ پس از بازیابی آرشیو یا ارتقای رابط وب، تست‌ها را تکرار کنید.

---

**Developer / توسعه‌دهنده:** [Abolfazl Mirzaie](https://github.com/Abolfazlmirzaie2006)

Independent educational project. Siemens product names are trademarks of their respective owners.
