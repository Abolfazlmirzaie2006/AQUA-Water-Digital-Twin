# OPC UA Water Digital Twin V0.2.2

نسخه کامل اصلاح‌شده برای TIA Portal V21، PLCSIM Advanced V8، PID_Compact و Python 3.12.
این پروژه فقط برای شبیه‌سازی مجازی و شبکه ایزوله است.

## نصب و اجرا در ویندوز

1. سرور نسخه قبلی را با Ctrl+C متوقف کنید. ZIP را در یک پوشه جدید استخراج کنید. در VS Code همان پوشه‌ای را باز کنید که `main.py` و `setup.cmd` داخل آن هستند.
2. PLC مجازی با آدرس 192.168.0.10 در RUN باشد. DB و تنظیمات OPC UA قبلی را حفظ کنید؛ نیازی به دانلود دوباره PLC نیست.
3. در PowerShell داخل پوشه جدید اجرا کنید:

```powershell
.\setup.cmd
```

این فایل محیط مجازی Python 3.12 را داخل همین پوشه ساخته، کتابخانه‌ها را نصب و تست مدل و ساخت بسته OPC UA را اجرا می‌کند. اگر خطا داد، ادامه ندهید. نسخه قبلی محیط مجازی را به پوشه جدید منتقل نکنید.

4. سپس اجرا کنید:

```powershell
.\run_plc.cmd
```

از این پس همین دستور برای اجرای پروژه کافی است. مرورگر: http://127.0.0.1:8000 (برای بارگیری Three.js از CDN اینترنت لازم است). برای تست بدون PLC: `.\run_mock.cmd`.

5. در ترمینال دوم اجرا کنید:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/state
```

معیار موفقیت: `mode: plc`، `connected: True` و `error` خالی. این وضعیت بعد از یک چرخه کامل Read/Write به‌روزرسانی می‌شود. در Watch Table، Heartbeat باید تغییر کند. اگر خطایی رخ دهد، متن کامل آن همراه با NodeId در ترمینال و API نشان داده می‌شود. پذیرش یک فرمان در API به معنی تأیید نوشتن PLC نیست؛ readback را بررسی کنید.

## آدرس‌ها (از خروجی موفق قبلی شما)

Endpoint: `opc.tcp://192.168.0.10:4840`؛ Namespace index: 3.

| Tag DB_Twin | Type | Access by Python |
|---|---|---|
| LevelPct | REAL | Write |
| MotorRPM | REAL | Write |
| InletLPM | REAL | Write |
| OutletLPM | REAL | Write |
| Heartbeat | INT | Write |
| SpeedCmd | REAL | Read |
| SetpointPct | REAL | Read/Write |
| Enable | BOOL | Read/Write |

همه NodeIdها از قبل در opcua_nodes.json وارد شده‌اند. فقط اگر ساختار PLC یا Namespace تغییر کرد، با ` .\.venv312\Scripts\python.exe discover_opcua.py` دوباره آن‌ها را استخراج کنید. اسکریپت شناسایی هیچ مقداری در PLC نمی‌نویسد.

## برنامه LAD

برنامه LAD و PID_Compact با کاربر است. فایل‌های پوشه plc صرفاً مرجع نسخه قبل هستند؛ نیازی به Import یا جایگزینی DB موجود ندارید. PID_Compact را در OB30 با سیکل 100 ms، Input=LevelPct، Setpoint=SetpointPct، Output=PIDOutput و فرمان نهایی SpeedCmd پس از interlock اجرا کنید. در صورت قطع ارتباط یا Stop، خروجی را صفر کنید. PID را همیشه در OB30 فراخوانی کنید. در PLC mode پایتون PID اجرا نمی‌کند. در Mock mode از PID ساده پایتون برای تست استفاده می‌شود.

## اصلاحیه

- main.py برنامه کامل FastAPI است و app دارد؛ twin_server.py فقط ورودی سازگار با نام قبلی است.
- opcua_write.py برای Write، DataValue بدون status/timestamp می‌سازد و encoding mask را پیش از ارسال بررسی می‌کند.
- asyncua 1.1.8 و Python 3.12 برای جلوگیری از مشکل قبلی نسخه 3.14.
- session timeout درخواستی 30000 ms و لاگ اتصال و خطای نوشتن.
- فایل‌های cmd مسیر خودشان را پیدا می‌کنند؛ به فعال‌سازی PowerShell یا مسیر پوشه بالاتر نیاز نیست.
- مدل فیزیکی و محیط HTML نسخه قبلی حفظ شده‌اند. مدل موتور و پمپ ساده‌سازی‌شده و کالیبره نشده است. ساعت مدل هنوز nominal 100 ms است، نه زمان واقعی مستقل.
- ارتباط بدون رمزنگاری و Anonymous فقط برای شبکه شبیه‌سازی ایزوله.

## محدودیت اعتبارسنجی

تست مدل، وارد کردن app، API، WebSocket و اجرای Mock در محیط سازنده انجام شده‌اند. کتابخانه asyncua در محیط سازنده قابل نصب نبود؛ تست باینری DataValue در setup.cmd روی کامپیوتر کاربر اجرا می‌شود. اتصال واقعی به PLCSIM، کامپایل LAD و رندر WebGL در مرورگر کاربر هنوز تأیید نشده‌اند.
